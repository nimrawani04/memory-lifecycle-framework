"""Core Memory Lifecycle Framework state machine."""

from __future__ import annotations

from collections import Counter, defaultdict
import math
import re
from typing import Callable, Iterable, Sequence
import uuid

from .adapters import (
    ContradictionVerifier,
    Embedder,
    HashEmbedder,
    MajoritySynthesizer,
    FactChecker,
    NoOpFactChecker,
    RuleBasedVerifier,
    SimpleTransitionVerifier,
    Synthesizer,
    TransitionVerifier,
    cosine_similarity,
)
from .config import MLFConfig
from .index import ExactVectorIndex, VectorIndex
from .models import (
    Belief,
    BeliefStatus,
    Claim,
    ConflictResult,
    ConflictType,
    Episode,
    Experience,
    FactCheckResult,
    FactCheckStatus,
    MemoryEvent,
    RetrievalQuery,
    RetrievedMemory,
    StepResult,
)
from .storage import SQLiteStore, belief_from_dict


class MemoryLifecycleEngine:
    """A bounded, auditable, reusable MLF memory engine."""

    def __init__(
        self,
        config: MLFConfig | None = None,
        *,
        user_id: str = "default",
        embedder: Embedder | None = None,
        verifier: ContradictionVerifier | None = None,
        transition_verifier: TransitionVerifier | None = None,
        synthesizer: Synthesizer | None = None,
        fact_checker: FactChecker | None = None,
        store: SQLiteStore | None = None,
        vector_index_factory: Callable[[], VectorIndex] | None = None,
    ) -> None:
        if not user_id.strip():
            raise ValueError("user_id cannot be empty")
        self.config = config or MLFConfig()
        self.user_id = user_id
        self.embedder = embedder or HashEmbedder()
        self.verifier = verifier or RuleBasedVerifier()
        self.transition_verifier = transition_verifier or SimpleTransitionVerifier()
        self.synthesizer = synthesizer or MajoritySynthesizer()
        self.fact_checker = fact_checker or NoOpFactChecker()
        self._source_weights = dict(self.config.source_weights)
        # Episode embeddings never change, so pairwise similarities are cached while both episodes are active.
        self._similarities: dict[str, dict[str, float]] = {}
        # Beliefs crystallized from untrusted channels alone, with those channels, for online trust.
        self._channel_beliefs: dict[str, set[str]] = {}
        self._graded: set[str] = set()  # episodes already graded by a trusted statement; each is graded once
        self.store = store
        factory = ExactVectorIndex if vector_index_factory is None else vector_index_factory
        self.episode_index = factory()
        self.belief_index = factory()
        self.clock = 0
        self.episodes: dict[str, Episode] = {}
        self.beliefs: dict[str, Belief] = {}
        self.archive: list[dict[str, object]] = []
        self.events: list[MemoryEvent] = []
        if self.store is not None:
            state = self.store.load_engine_state()
            self.clock = state["clock"]
            self.episodes = {
                item.experience_id: item for item in state["episodes"]
            }
            self.beliefs = {item.belief_id: item for item in state["beliefs"]}
            self.archive = state["archive"]
            self.events = state["events"]
        self._rebuild_indexes()

    @property
    def active_episodes(self) -> list[Episode]:
        return list(self.episodes.values())

    @property
    def active_beliefs(self) -> list[Belief]:
        return [
            belief
            for belief in self.beliefs.values()
            if belief.status in (BeliefStatus.ACTIVE, BeliefStatus.DOUBTED)
        ]

    def belief_history(self, belief: Belief) -> list[Belief]:
        """Archived beliefs on the same subject and predicate that a newer belief replaced, oldest first."""
        if belief.claim is None:
            return []
        key = (belief.claim.subject, belief.claim.predicate)
        history = []
        for record in self.archive:
            if record.get("kind") != "belief" or record.get("reason") != "recrystallized":
                continue
            old = record["belief"]
            if isinstance(old, dict):  # loaded from SQLite
                old = belief_from_dict(old["value"])
            if old.claim is not None and (old.claim.subject, old.claim.predicate) == key and old.claim.value != belief.claim.value:
                history.append(old)
        return sorted(history, key=lambda item: item.created_at)

    def ingest(
        self,
        experience: Experience | str,
        *,
        salience: float | None = None,
        claim: Claim | None = None,
        source: str = "unknown",
    ) -> StepResult:
        """Ingest one experience and execute the complete lifecycle."""

        if isinstance(experience, str):
            experience = Experience(
                content=experience,
                salience=1.0 if salience is None else salience,
                claim=claim,
                source=source,
                user_id=self.user_id,
            )
        elif experience.user_id != self.user_id:
            raise ValueError("experience user_id does not match engine scope")
        elif salience is not None:
            experience.salience = salience
        if claim is not None:
            experience.claim = claim

        self.clock += 1
        episode = Episode(
            experience_id=experience.experience_id,
            content=experience.content,
            salience=experience.salience,
            created_at=self.clock,
            last_retrieved=self.clock,
            last_decay_at=self.clock,
            reinforcement_count=1,
            embedding=self.embedder.embed(experience.content),
            claim=experience.claim,
            source=experience.source,
            user_id=self.user_id,
        )
        self.episodes[episode.experience_id] = episode
        self.episode_index.upsert(episode.experience_id, episode.embedding)
        result = StepResult(time=self.clock, episode_id=episode.experience_id)
        self._record(result, "episode_ingested", episode.experience_id, {"salience": episode.salience})

        self._retrieve_and_reinforce(episode, result)
        self._apply_episode_decay(result)
        result.conflicts.extend(self._revise_beliefs(episode, result))

        if self.clock % self.config.consolidation_interval == 0:
            self._consolidate(result)
        self._apply_passive_decay(result)
        self._garbage_collect(result)
        self._persist()
        return result

    def retrieve(
        self,
        query: RetrievalQuery | str,
        *,
        top_k: int | None = None,
    ) -> list[RetrievedMemory]:
        """Retrieve confidence- and validity-aware hot memories."""

        if isinstance(query, str):
            query = RetrievalQuery(query, top_k=top_k)
        elif top_k is not None:
            query = RetrievalQuery(
                query.text,
                query.claim,
                query.at_time,
                query.conditions,
                top_k,
            )
        embedding = self.embedder.embed(query.text)
        at_time = self.clock if query.at_time is None else query.at_time
        requested_conditions = dict(query.conditions)
        candidates: list[RetrievedMemory] = []
        belief_ids = self._index_candidate_ids(
            self.belief_index,
            embedding,
            len(self.active_beliefs),
        )
        episode_ids = self._index_candidate_ids(
            self.episode_index,
            embedding,
            len(self.active_episodes),
        )

        for belief in self.active_beliefs:
            if belief.belief_id not in belief_ids:
                continue
            if belief.status == BeliefStatus.DOUBTED or belief.confidence < self.config.theta_doubt:
                continue
            if not self._claim_valid_for_query(belief.claim, query.claim, at_time, requested_conditions):
                continue
            similarity = self._text_similarity(query.text, belief.content, embedding, belief.embedding)
            exact_claim_match = (
                query.claim is not None
                and belief.claim is not None
                and query.claim.proposition_key == belief.claim.proposition_key
            )
            if similarity < self.config.sigma_retrieve and not exact_claim_match:
                continue
            score = 0.65 * similarity + 0.25 * belief.confidence
            score += 0.10 * self._condition_match(belief.claim, requested_conditions)
            candidates.append(
                RetrievedMemory(
                    belief.belief_id,
                    "belief",
                    belief.content,
                    score,
                    belief.confidence,
                    belief.claim,
                    belief.status.value,
                )
            )

        for episode in self.active_episodes:
            if episode.experience_id not in episode_ids:
                continue
            if not self._claim_valid_for_query(episode.claim, query.claim, at_time, requested_conditions):
                continue
            similarity = self._text_similarity(query.text, episode.content, embedding, episode.embedding)
            exact_claim_match = (
                query.claim is not None
                and episode.claim is not None
                and query.claim.proposition_key == episode.claim.proposition_key
            )
            if similarity < self.config.sigma_retrieve and not exact_claim_match:
                continue
            score = 0.70 * similarity + 0.20 * episode.salience
            score += 0.10 * self._condition_match(episode.claim, requested_conditions)
            candidates.append(
                RetrievedMemory(
                    episode.experience_id,
                    "episode",
                    episode.content,
                    score,
                    episode.salience,
                    episode.claim,
                    "active",
                )
            )

        candidates.sort(key=lambda item: (-item.score, item.kind, item.memory_id))
        limit = query.top_k or self.config.retrieval_limit
        return candidates[:limit]

    def _rebuild_indexes(self) -> None:
        """Load active persisted memories into their separate vector indexes."""

        for episode in self.active_episodes:
            self.episode_index.upsert(episode.experience_id, episode.embedding)
        for belief in self.active_beliefs:
            self.belief_index.upsert(belief.belief_id, belief.embedding)

    @staticmethod
    def _index_candidate_ids(
        index: VectorIndex,
        embedding: Iterable[float],
        candidate_count: int,
    ) -> set[str]:
        if candidate_count == 0:
            return set()
        return {
            match.id
            for match in index.search(embedding, candidate_count)
        }

    def recheck_pending(self) -> StepResult:
        """Re-evaluate active episodic claims after evidence changes.

        This is used when an external source, human reviewer, database, or
        tool verifies a claim after the original user message arrived. The
        original episodes remain the evidence; only the fact-checking decision
        changes. Unknown claims can therefore become durable beliefs later
        without treating repetition as proof.
        """

        result = StepResult(time=self.clock, episode_id="pending-recheck")
        self._record(result, "pending_recheck_started", "pending", {})
        self._consolidate(result)
        self._record(
            result,
            "pending_recheck_finished",
            "pending",
            {"created_belief_ids": result.created_belief_ids},
        )
        self._persist()
        return result

    def _persist(self) -> None:
        if self.store is None:
            return
        self.store.persist_engine(
            clock=self.clock,
            episodes=self.active_episodes,
            beliefs=self.beliefs.values(),
            archive=self.archive,
            events=self.events,
        )

    def crystallization_score(self, cluster: Sequence[Episode]) -> float:
        if not cluster:
            return 0.0
        mass = self._mass(cluster)
        recurrence = mass / (mass + self.config.k_rec)
        average_salience = sum(item.salience for item in cluster) / len(cluster)
        if len(cluster) == 1:
            coherence = 1.0
        else:
            similarities = [
                self._similarity(cluster[index], cluster[other])
                for index in range(len(cluster))
                for other in range(index + 1, len(cluster))
            ]
            coherence = max(0.0, sum(similarities) / len(similarities))
        score = (
            self.config.alpha * recurrence
            + self.config.beta * average_salience
            + self.config.delta * coherence
        )
        return min(1.0, max(0.0, score))

    def snapshot(self) -> dict[str, object]:
        """Return a serializable summary useful for experiments and debugging."""

        return {
            "time": self.clock,
            "user_id": self.user_id,
            "active_episodes": len(self.active_episodes),
            "active_beliefs": len(self.active_beliefs),
            "archive_records": len(self.archive),
            "beliefs": [
                {
                    "id": belief.belief_id,
                    "content": belief.content,
                    "confidence": belief.confidence,
                    "status": belief.status.value,
                    "evidence_count": len(belief.evidence_ids),
                }
                for belief in self.active_beliefs
            ],
        }

    def _retrieve_and_reinforce(self, new_episode: Episode, result: StepResult) -> None:
        for episode in self.active_episodes:
            if episode.experience_id == new_episode.experience_id:
                continue
            if cosine_similarity(new_episode.embedding, episode.embedding) < self.config.sigma_retrieve:
                continue
            # Capped episodes get no further boosts, so every episode leaves M_E within T_max steps.
            if episode.reinforcement_count >= self.config.max_reinforcements:
                continue
            if not self._reinforcement_allowed(episode):
                continue
            episode.reinforcement_count += 1
            episode.last_retrieved = self.clock
            episode.last_decay_at = self.clock
            episode.salience = min(1.0, episode.salience + 0.10 * new_episode.salience)
            self._record(
                result,
                "episode_reinforced",
                episode.experience_id,
                {"reinforcement_count": episode.reinforcement_count},
            )

    def _reinforcement_allowed(self, episode: Episode) -> bool:
        if episode.claim is None:
            return True
        for belief in self.active_beliefs:
            if belief.claim is None or belief.confidence < self.config.theta_conviction:
                continue
            if not self._related(episode.claim, belief.claim, episode.embedding, belief.embedding):
                continue
            conflict = self.verifier.verify(episode.claim, belief.claim)
            if conflict.score >= self.config.theta_contra:
                return False
        return True

    def _apply_episode_decay(self, result: StepResult) -> None:
        for episode in list(self.active_episodes):
            elapsed = max(0, self.clock - episode.last_decay_at)
            if elapsed:
                rate = self.config.lambda_0 / (
                    1.0 + self.config.gamma * episode.reinforcement_count
                )
                episode.salience *= math.exp(-rate * elapsed)
                episode.last_decay_at = self.clock
            if episode.salience < self.config.theta_forget:
                self._archive_episode(episode, "forgotten", result)

    def _revise_beliefs(self, new_episode: Episode, result: StepResult) -> list[ConflictResult]:
        if new_episode.claim is None:
            return []
        if self._trust_learning() and self._weight(new_episode) > 1.0:
            self._learn_trust(new_episode)
        conflicts: list[ConflictResult] = []
        for belief in self.active_beliefs:
            if belief.claim is None:
                continue
            if not self._related(
                new_episode.claim, belief.claim, new_episode.embedding, belief.embedding
            ):
                continue
            conflict = self.verifier.verify(new_episode.claim, belief.claim)
            if conflict.related:
                conflicts.append(conflict)
            if new_episode.claim.proposition_key == belief.claim.proposition_key:
                self._record_support(belief, new_episode)
                if self.config.restart_on_trusted and self._weight(new_episode) > 1.0:
                    restored = math.tanh(self.config.crystal_scale * self.crystallization_score([new_episode]))
                    belief.confidence = max(belief.confidence, restored)
            if conflict.score < self.config.theta_contra:
                continue
            fact_check = self._fact_check(new_episode.claim, [new_episode], result)
            if not self._fact_check_allows_change(fact_check):
                self._record(
                    result,
                    "belief_revision_blocked",
                    belief.belief_id,
                    {
                        "fact_check_status": fact_check.status.value,
                        "fact_check_source": fact_check.source,
                        "reason": fact_check.reason,
                    },
                )
                continue
            evidence_count, window_start = self._consistent_evidence(new_episode, belief)
            support_count = self._support_since(belief, window_start)
            evidence_weight = evidence_count / (
                evidence_count + support_count + self.config.k_ev
            )
            factor = 1.0 - (
                self.config.eta_skeptic
                * conflict.score
                * new_episode.salience
                * evidence_weight
                * self._signal_gain(new_episode, belief)
            )
            factor = min(1.0, max(0.0, factor))
            before = belief.confidence
            belief.confidence *= factor
            belief.last_updated = self.clock
            belief.revision_count += 1
            if belief.confidence < self.config.theta_doubt:
                belief.status = BeliefStatus.DOUBTED
            self._record(
                result,
                "belief_revised",
                belief.belief_id,
                {
                    "before": before,
                    "after": belief.confidence,
                    "conflict_type": conflict.conflict_type.value,
                    "evidence_weight": evidence_weight,
                    "support_count": support_count,
                },
            )
        return conflicts

    def _weight(self, episode: Episode) -> float:
        """Evidential weight of an episode's source (config.source_weights, default 1)."""
        return self._source_weights.get(episode.source, 1.0)

    def _mass(self, episodes: Iterable[Episode]) -> float:
        return sum(self._weight(episode) for episode in episodes)

    def _trust_learning(self) -> bool:
        return self.config.trust_penalty < 1.0 or self.config.trust_reward > 1.0

    def _learn_trust(self, statement: Episode) -> None:
        """A trusted statement grades the untrusted channels that spoke on its topic: those that asserted another value,
        in a pending report or in a belief they alone produced, lose weight; those that agreed regain it."""
        topic, stated = statement.claim.topic_key, statement.claim.proposition_key
        confirmed: set[str] = set()
        pending: Counter[tuple[str, str]] = Counter()
        for episode in self.active_episodes:
            if (episode.claim is not None and episode.claim.topic_key == topic and self._weight(episode) <= 1.0
                    and episode.experience_id not in self._graded):
                self._graded.add(episode.experience_id)
                if episode.claim.proposition_key == stated:
                    confirmed.add(episode.source)
                else:
                    pending[episode.source, episode.claim.proposition_key] += 1
        refuted = {source for (source, _), n in pending.items() if n >= self.config.trust_min_reports}
        for belief in self.active_beliefs:
            if belief.claim is not None and belief.claim.topic_key == topic and belief.belief_id in self._channel_beliefs:
                sources = self._channel_beliefs.pop(belief.belief_id)
                (confirmed if belief.claim.proposition_key == stated else refuted).update(sources)
        configured = dict(self.config.source_weights)
        for source in refuted:
            self._source_weights[source] = self._source_weights.get(source, 1.0) * self.config.trust_penalty
        for source in confirmed - refuted:
            weight = self._source_weights.get(source, 1.0) * self.config.trust_reward
            self._source_weights[source] = min(configured.get(source, 1.0), weight)

    def _challengers(self, new_episode: Episode, belief: Belief) -> list[Episode]:
        """Active episodes asserting the same alternative, since the last trusted restatement if restarting."""
        key = new_episode.claim.proposition_key
        since = -1
        if self.config.restart_on_trusted:
            since = max((time for time, weight in belief.support if weight > 1.0), default=-1)
        return [
            episode
            for episode in self.active_episodes
            if episode.claim is not None and episode.claim.proposition_key == key and episode.created_at > since
        ]

    def _consistent_evidence(self, new_episode: Episode, belief: Belief) -> tuple[float, int]:
        """Weigh active episodes asserting the challenger and find when the oldest arrived.

        Only episodes asserting the same alternative count, so scattered noise
        (many different wrong values) cannot build evidence weight together.
        """
        same = self._challengers(new_episode, belief)
        start = min((episode.created_at for episode in same), default=new_episode.created_at)
        # Never below the new episode's own weight, and at least 1 for the default weights, whose mass is a count.
        return max(min(1.0, self._weight(new_episode)), self._mass(same)), start

    def _signal_gain(self, new_episode: Episode, belief: Belief) -> float:
        """How far who-said-what scales erosion: agreement across channels raises it, inconsistent values lower it."""
        config = self.config
        if not (config.corroboration_gain or config.consistency_power):
            return 1.0
        same = self._challengers(new_episode, belief)
        topic, held = new_episode.claim.topic_key, belief.claim.proposition_key
        rivals = [
            episode
            for episode in self.active_episodes
            if episode.claim is not None and episode.claim.topic_key == topic and episode.claim.proposition_key != held
        ]
        share = self._mass(same) / max(self._mass(rivals), self._weight(new_episode))
        channels = len({episode.source for episode in same})
        return (1.0 + config.corroboration_gain * (channels - 1)) * share**config.consistency_power

    def _support_since(self, belief: Belief, start: int) -> float:
        return sum(weight for time, weight in belief.support if time >= start)

    def _record_support(self, belief: Belief, episode: Episode) -> None:
        # Support older than every active episode can never fall inside a challenger's window.
        horizon = min((item.created_at for item in self.active_episodes), default=episode.created_at)
        belief.support = [item for item in belief.support if item[0] >= horizon]
        belief.support.append((episode.created_at, self._weight(episode)))

    def _consolidate(self, result: StepResult) -> None:
        clusters = self._build_clusters()
        for cluster in clusters:
            if not self._passes_pre_crystallization_gates(cluster, result):
                continue
            score = self.crystallization_score(cluster)
            if score < self.config.theta_crystal:
                continue
            content, claim = self.synthesizer.synthesize(cluster)
            if claim is None:
                self._record(
                    result,
                    "consolidation_rejected_no_claim",
                    cluster[0].experience_id,
                    {
                        "score": score,
                        "reason": "durable beliefs require a structured claim",
                    },
                )
                continue
            transition = self.transition_verifier.verify(cluster, claim)
            if transition.overall < self.config.theta_faithful:
                self._record(
                    result,
                    "consolidation_rejected",
                    cluster[0].experience_id,
                    {"score": score, "transition": transition.overall},
                )
                continue

            fact_check = self._fact_check(claim, cluster, result)
            if not self._fact_check_allows_change(fact_check):
                self._record(
                    result,
                    "consolidation_rejected_fact_check",
                    cluster[0].experience_id,
                    {
                        "score": score,
                        "fact_check_status": fact_check.status.value,
                        "fact_check_source": fact_check.source,
                        "reason": fact_check.reason,
                    },
                )
                continue

            target = self._find_related_belief(claim, cluster[0].embedding)
            if target is not None and claim is not None and target.claim is not None:
                conflict = self.verifier.verify(claim, target.claim)
                if conflict.score >= self.config.theta_contra:
                    # A trusted temporal update backed by more evidence than the belief received over
                    # the same window supersedes it. Untrusted reports and static contradictions must
                    # first erode the belief to doubt, so the stability results still cover them.
                    cluster_start = min(item.created_at for item in cluster)
                    supersedes = (
                        conflict.conflict_type == ConflictType.DYNAMIC_UPDATE
                        and any(self._weight(item) > 1.0 for item in cluster)
                        and self._mass(cluster) > self._support_since(target, cluster_start)
                    )
                    if supersedes:
                        self._record(
                            result,
                            "belief_superseded",
                            target.belief_id,
                            {"confidence": target.confidence, "evidence": self._mass(cluster)},
                        )
                    elif target.confidence >= self.config.theta_doubt:
                        self._record(
                            result,
                            "recrystallization_deferred",
                            target.belief_id,
                            {"confidence": target.confidence, "score": score},
                        )
                        continue
                    self._retire_belief(target, "recrystallized", result)
                    result.retired_belief_ids.append(target.belief_id)
                elif conflict.conflict_type == ConflictType.DUPLICATE_SUPPORT:
                    target.confidence = max(
                        target.confidence,
                        math.tanh(self.config.crystal_scale * score) * transition.overall,
                    )
                    target.evidence_ids.extend(item.experience_id for item in cluster)
                    target.last_updated = self.clock
                    self.belief_index.upsert(target.belief_id, target.embedding)
                    self._archive_cluster(cluster, "consolidated", result)
                    continue

            belief = Belief(
                belief_id=str(uuid.uuid4()),
                content=content,
                # The gated score H, so the paper's Lemma 3 (confidence > theta_doubt) holds.
                confidence=math.tanh(self.config.crystal_scale * score) * transition.overall,
                created_at=self.clock,
                last_updated=self.clock,
                embedding=self.embedder.embed(content),
                claim=claim,
                evidence_ids=[item.experience_id for item in cluster],
                support=sorted((item.created_at, self._weight(item)) for item in cluster),
            )
            self.beliefs[belief.belief_id] = belief
            if self._trust_learning() and all(self._weight(item) <= 1.0 for item in cluster):
                self._channel_beliefs[belief.belief_id] = {item.source for item in cluster}
            self.belief_index.upsert(belief.belief_id, belief.embedding)
            result.created_belief_ids.append(belief.belief_id)
            self._record(
                result,
                "belief_crystallized",
                belief.belief_id,
                {"score": score, "confidence": belief.confidence},
            )
            self._archive_cluster(cluster, "consolidated", result)

    def _fact_check(
        self,
        claim: Claim,
        evidence: Sequence[Episode],
        result: StepResult,
    ) -> FactCheckResult:
        fact_check = self.fact_checker.check(claim, evidence, self.active_beliefs)
        result.fact_checks.append(fact_check)
        self._record(
            result,
            "fact_checked",
            claim.proposition_key[0] + ":" + claim.proposition_key[1],
            {
                "status": fact_check.status.value,
                "score": fact_check.score,
                "source": fact_check.source,
                "reason": fact_check.reason,
            },
        )
        return fact_check

    def _fact_check_allows_change(self, fact_check: FactCheckResult) -> bool:
        return (
            fact_check.status == FactCheckStatus.SUPPORTED
            and fact_check.score >= self.config.theta_fact_supported
        )

    def _build_clusters(self) -> list[list[Episode]]:
        """Build deterministic density-connected clusters over embeddings.

        This is a dependency-free DBSCAN-style implementation using cosine
        similarity as the neighborhood relation. ``sigma_cluster`` is the
        neighborhood threshold and two points are the minimum dense
        neighborhood, so isolated episodes are treated as DBSCAN noise. A
        structured claim's complete proposition key is a hard partition before
        clustering; therefore semantic proximity cannot merge incompatible
        values, conditions, or time-scoped propositions.
        """
        grouped: dict[tuple[object, ...], list[Episode]] = defaultdict(list)
        for episode in self.active_episodes:
            if episode.claim is not None:
                key = ("claim",) + episode.claim.proposition_key
            else:
                key = ("text",)
            grouped[key].append(episode)

        clusters: list[list[Episode]] = []
        for partition in sorted(
            grouped.values(),
            key=lambda items: self._episode_sort_key(
                min(items, key=self._episode_sort_key)
            ),
        ):
            clusters.extend(self._density_clusters(partition))
        return clusters

    @staticmethod
    def _episode_sort_key(episode: Episode) -> tuple[int, str, str]:
        return (episode.created_at, episode.content, episode.experience_id)

    def _similarity(self, left: Episode, right: Episode) -> float:
        row = self._similarities.setdefault(left.experience_id, {})
        value = row.get(right.experience_id)
        if value is None:
            # cosine_similarity is exactly symmetric, so one computation serves both orders.
            value = cosine_similarity(left.embedding, right.embedding)
            row[right.experience_id] = value
            self._similarities.setdefault(right.experience_id, {})[left.experience_id] = value
        return value

    def _density_clusters(self, episodes: Sequence[Episode]) -> list[list[Episode]]:
        """Return DBSCAN-style clusters, omitting noise points."""

        ordered = sorted(episodes, key=self._episode_sort_key)
        # Density is evidential mass, not a raw count, so one trusted episode can be a core point.
        if self._mass(ordered) < 2:
            return []

        neighborhoods: list[list[int]] = []
        for index, episode in enumerate(ordered):
            neighborhoods.append(
                [
                    other
                    for other, candidate in enumerate(ordered)
                    if self._similarity(episode, candidate) >= self.config.sigma_cluster
                ]
            )

        visited: set[int] = set()
        labels = [-1] * len(ordered)
        clusters: list[list[Episode]] = []
        for seed in range(len(ordered)):
            if seed in visited:
                continue
            visited.add(seed)
            seed_neighbors = neighborhoods[seed]
            if self._mass(ordered[i] for i in seed_neighbors) < 2:
                continue

            cluster_indices = [seed]
            labels[seed] = len(clusters)
            queue = list(seed_neighbors)
            cursor = 0
            while cursor < len(queue):
                candidate = queue[cursor]
                cursor += 1
                if candidate not in visited:
                    visited.add(candidate)
                    candidate_neighbors = neighborhoods[candidate]
                    if self._mass(ordered[i] for i in candidate_neighbors) >= 2:
                        queue.extend(candidate_neighbors)
                if labels[candidate] == -1:
                    labels[candidate] = len(clusters)
                    cluster_indices.append(candidate)

            clusters.append([ordered[index] for index in sorted(cluster_indices)])
        return clusters

    def _passes_pre_crystallization_gates(
        self, cluster: Sequence[Episode], result: StepResult
    ) -> bool:
        variance = self._embedding_variance(cluster)
        if variance < self.config.theta_variance_floor:
            self._record(
                result,
                "consolidation_rejected_variance",
                cluster[0].experience_id,
                {
                    "variance": variance,
                    "variance_floor": self.config.theta_variance_floor,
                },
            )
            return False

        average_salience = sum(item.salience for item in cluster) / len(cluster)
        if average_salience < self.config.theta_salience_floor:
            self._record(
                result,
                "consolidation_rejected_salience",
                cluster[0].experience_id,
                {
                    "average_salience": average_salience,
                    "salience_floor": self.config.theta_salience_floor,
                },
            )
            return False

        share = self._topic_salience_share(cluster)
        if share <= self.config.rho_dominance:
            self._record(
                result,
                "consolidation_rejected_dominance",
                cluster[0].experience_id,
                {"share": share, "rho_dominance": self.config.rho_dominance},
            )
            return False
        return True

    def _topic_salience_share(self, cluster: Sequence[Episode]) -> float:
        """Weighted salience share of the cluster's value among all values competing on its topic.

        Recurrence alone cannot tell a frequent wrong value from a real
        competing fact, so a cluster must outweigh its competitors; decayed
        (older) episodes count for less than recent ones. Each episode counts
        its salience times its source weight, as clustering counts mass, so a
        trusted statement is not tied by a single unverified report.
        """
        claim = cluster[0].claim
        if claim is None:
            return 1.0
        total = own = 0.0
        for episode in self.active_episodes:
            other = episode.claim
            if other is None or other.topic_key != claim.topic_key:
                continue
            if other.conditions != claim.conditions:
                continue  # different conditions are compatible, not competing
            mass = episode.salience * self._weight(episode)
            total += mass
            if other.proposition_key == claim.proposition_key:
                own += mass
        return own / total if total > 0 else 1.0

    @staticmethod
    def _embedding_variance(cluster: Sequence[Episode]) -> float:
        if not cluster:
            return 0.0
        dimensions = len(cluster[0].embedding)
        centroid = [0.0] * dimensions
        for episode in cluster:
            if len(episode.embedding) != dimensions:
                raise ValueError("embedding dimensions must match")
            for index, value in enumerate(episode.embedding):
                centroid[index] += value
        centroid = [value / len(cluster) for value in centroid]
        return sum(
            sum((value - centroid[index]) ** 2 for index, value in enumerate(episode.embedding))
            for episode in cluster
        ) / len(cluster)

    def _find_related_belief(
        self, claim: Claim | None, embedding: tuple[float, ...]
    ) -> Belief | None:
        for belief in self.active_beliefs:
            if not self._related(claim, belief.claim, embedding, belief.embedding):
                continue
            if claim is None or belief.claim is None:
                return belief
            if claim.topic_key == belief.claim.topic_key:
                return belief
        return None

    def _archive_cluster(self, cluster: Sequence[Episode], reason: str, result: StepResult) -> None:
        for episode in cluster:
            if episode.experience_id in self.episodes:
                self._archive_episode(episode, reason, result)

    def _archive_episode(self, episode: Episode, reason: str, result: StepResult) -> None:
        self.episodes.pop(episode.experience_id, None)
        self._graded.discard(episode.experience_id)
        for other in self._similarities.pop(episode.experience_id, {}):
            self._similarities.get(other, {}).pop(episode.experience_id, None)
        self.episode_index.remove(episode.experience_id)
        self.archive.append(
            {
                "kind": "episode",
                "id": episode.experience_id,
                "reason": reason,
                "time": self.clock,
                "content": episode.content,
                "claim": episode.claim,
            }
        )
        result.archived_episode_ids.append(episode.experience_id)
        self._record(result, "episode_archived", episode.experience_id, {"reason": reason})

    def _retire_belief(self, belief: Belief, reason: str, result: StepResult) -> None:
        belief.status = BeliefStatus.RETIRED
        belief.retired_at = self.clock
        self.beliefs.pop(belief.belief_id, None)
        self.belief_index.remove(belief.belief_id)
        self.archive.append(
            {
                "kind": "belief",
                "id": belief.belief_id,
                "reason": reason,
                "time": self.clock,
                "content": belief.content,
                "belief": belief,
            }
        )
        self._record(result, "belief_retired", belief.belief_id, {"reason": reason})

    def _apply_passive_decay(self, result: StepResult) -> None:
        for belief in self.active_beliefs:
            if belief.last_updated >= self.clock:
                continue
            before = belief.confidence
            belief.confidence *= 1.0 - self.config.eta_passive
            if belief.confidence < self.config.theta_doubt:
                belief.status = BeliefStatus.DOUBTED
            # Only the crossing into doubt is logged: one event per belief per step grew the log quadratically.
            if before >= self.config.theta_doubt > belief.confidence:
                self._record(
                    result,
                    "belief_passive_decay",
                    belief.belief_id,
                    {"before": before, "after": belief.confidence},
                )

    def _garbage_collect(self, result: StepResult) -> None:
        for belief in list(self.active_beliefs):
            if belief.confidence < self.config.theta_doubt:
                belief.status = BeliefStatus.DOUBTED
                belief.doubt_steps += 1
                if (
                    belief.confidence < self.config.theta_garbage
                    and belief.doubt_steps >= self.config.t_garbage
                ):
                    self._retire_belief(belief, "garbage_collected", result)
            else:
                belief.status = BeliefStatus.ACTIVE
                belief.doubt_steps = 0

        while len(self.active_beliefs) > self.config.max_active_beliefs:
            victim = min(
                self.active_beliefs,
                key=lambda item: (item.confidence, item.last_updated),
            )
            self._retire_belief(victim, "capacity_eviction", result)

        while len(self.active_episodes) > self.config.max_active_episodes:
            victim = min(
                self.active_episodes,
                key=lambda item: (item.salience, item.last_retrieved),
            )
            self._archive_episode(victim, "capacity_eviction", result)

    def _claim_valid_for_query(
        self,
        memory_claim: Claim | None,
        query_claim: Claim | None,
        at_time: int,
        requested_conditions: dict[str, str],
    ) -> bool:
        if memory_claim is None:
            return query_claim is None
        if query_claim is not None and memory_claim.topic_key != query_claim.topic_key:
            return False
        if memory_claim.valid_from is not None and at_time < memory_claim.valid_from:
            return False
        if memory_claim.valid_until is not None and at_time >= memory_claim.valid_until:
            return False
        return self._condition_match(memory_claim, requested_conditions) > 0.0 or not memory_claim.conditions

    def _related(
        self,
        left_claim: Claim | None,
        right_claim: Claim | None,
        left_embedding: Iterable[float],
        right_embedding: Iterable[float],
    ) -> bool:
        if left_claim is not None and right_claim is not None:
            if left_claim.topic_key == right_claim.topic_key:
                return True
            # Such a verifier calls every other topic unrelated, so the costly embedding check can't change a result.
            if getattr(self.verifier, "topic_bound", False):
                return False
        return cosine_similarity(left_embedding, right_embedding) >= self.config.sigma_conflict

    @staticmethod
    def _text_similarity(
        query_text: str,
        candidate_text: str,
        query_embedding: Iterable[float],
        candidate_embedding: Iterable[float],
    ) -> float:
        semantic = cosine_similarity(query_embedding, candidate_embedding)
        query_tokens = set(re.findall(r"[\w]+", query_text.lower()))
        candidate_tokens = set(re.findall(r"[\w]+", candidate_text.lower()))
        if not query_tokens or not candidate_tokens:
            return semantic
        overlap = len(query_tokens & candidate_tokens) / len(query_tokens | candidate_tokens)
        if query_tokens.issubset(candidate_tokens):
            overlap = max(overlap, 0.90)
        return max(semantic, overlap)

    @staticmethod
    def _condition_match(claim: Claim | None, requested: dict[str, str]) -> float:
        if claim is None or not claim.conditions:
            return 1.0
        expected = dict(claim.conditions)
        if not requested:
            return 0.0
        matches = sum(1 for key, value in expected.items() if requested.get(key) == value)
        return matches / len(expected)

    def _record(
        self,
        result: StepResult,
        event_type: str,
        entity_id: str,
        details: dict[str, object],
    ) -> None:
        event = MemoryEvent(self.clock, event_type, entity_id, details)
        self.events.append(event)
        result.events.append(event)
