# Memory Lifecycle Framework Engine

This directory contains the executable research implementation of the Memory
Lifecycle Framework described in `../main.tex`.

The engine is deliberately deterministic and dependency-free for reproducible
local research. It includes a local SQLite-backed dashboard, a semantic
clustering implementation, pre-crystallization safety gates, and a seeded
evaluation harness. External embedding models, LLM synthesizers, contradiction
verifiers, and production evidence sources remain replaceable adapters.

## Implemented in the current research build

- Structured claims with temporal scope and conditions
- Episodic memory with salience, reinforcement, and bounded decay
- Recurrence-based crystallization scoring
- Durable beliefs with graded confidence
- Typed conflict detection:
  - dynamic updates
  - static contradictions
  - conditional conflicts
  - duplicate support
- Evidence-weighted multiplicative belief revision
- Doubt-gated re-crystallization
- Passive belief decay and garbage collection
- Explicit active-memory capacity limits
- In-memory cold archive with provenance links
- Deterministic hash-based embeddings for local testing
- Fact-checking gate with safe `UNKNOWN` default
- Explicit trusted/contradicted claim adapter for offline tests
- Confidence- and validity-aware retrieval
- SQLite persistence for facts, pending episodes, beliefs, archive records, audit events, and dashboard messages
- Restart recovery for the dashboard and engine clock
- Structured JSON/JSONL evidence directory adapter with atomic reload
- Safe multi-source composition that blocks conflicting-source crystallization
- Dependency-free DBSCAN-style semantic clustering using `sigma_cluster`
- Pre-crystallization embedding-variance and salience gates
- Seeded simulation harness with metrics, baselines, ablations, and parameter sweeps
- Generic JSONL benchmark adapter with explicit non-claiming LoCoMo/MemoryAgentBench contract
- Optional HTTP JSON adapters for embeddings, synthesis, and contradiction verification
- Pluggable vector-index protocol with deterministic exact-search fallback
- Stability-guarded hyperparameter calibration with auditable rejected candidates

## Run the tests

From this directory:

```powershell
python -m unittest discover -s tests -v
```

Run the deterministic conflict walkthrough from this directory:

```powershell
python examples/conflict_demo.py
```

Run the paper's local synthetic evaluation protocol. The default uses 50
independent seeds and writes aggregate results without per-seed records:

```powershell
python -m mlf.evaluation --output .\runs\pilot.json --n-seeds 50 --no-seed-results
```

The protocol reports factual accuracy, active footprint, noise resilience, and
clean adaptation latency. It includes clearly labeled local reference
strategies rather than claiming faithful reimplementations of MemoryBank,
RecMem, A-MEM, or other external systems:

```powershell
python -m mlf.evaluation `
  --output .\runs\pilot.csv `
  --format csv `
  --n-seeds 50 `
  --strategies mlf,flat_episodic_retrieval,immediate_overwrite,recurrence_only_no_revision `
  --ablations no_decay,immediate_consolidation,naive_overwrite,no_recrystallization `
  --no-seed-results
```

## Generic benchmark adapter

The project includes a strict, dependency-free JSONL contract for adapting
long-memory datasets. It is intentionally not presented as a faithful
LoCoMo or MemoryAgentBench implementation; it provides the ingestion and
metric boundary needed before official dataset-specific adapters are added.

Each JSONL line contains one isolated case with ordered `turns` and `queries`:

```json
{"case_id":"case-001","turns":[{"content":"The service listens on port 8080.","salience":0.9,"claim":{"subject":"service","predicate":"port","value":"8080"}}],"queries":[{"query":"Which port does the service use?","expected_answer":"The service listens on port 8080.","claim":{"subject":"service","predicate":"port","value":"8080"}}]}
```

Run the adapter with:

```powershell
python -m mlf.benchmark `
  --input .\benchmarks\cases.jsonl `
  --output .\runs\benchmark-report.json `
  --benchmark-name local-adapter-fixture
```

The report includes exact-match accuracy, answered count, query/case counts,
and active-memory footprint. It explicitly records that the protocol uses the
`AllowAllFactChecker` harness and does not claim independent factual
verification or faithful external benchmark results.

## Optional HTTP model adapters

The lifecycle core accepts replaceable `Embedder`, `Synthesizer`, and
`ContradictionVerifier` implementations. For a compatible JSON service, the
following adapters are available:

```python
from mlf import (
    HttpJSONContradictionVerifier,
    HttpJSONEmbedder,
    HttpJSONSynthesizer,
    MemoryLifecycleEngine,
)

engine = MemoryLifecycleEngine(
    embedder=HttpJSONEmbedder(
        "http://127.0.0.1:8080/embed",
        "embedding-model",
        headers={"Authorization": "Bearer <provided-out-of-band>"},
    ),
    synthesizer=HttpJSONSynthesizer("http://127.0.0.1:8080/synthesize"),
    verifier=HttpJSONContradictionVerifier("http://127.0.0.1:8080/verify"),
)
```

These adapters use standard-library HTTP JSON POST requests, validate response
schemas, normalize embeddings, and redact request headers and response bodies
from error messages. Credentials must be supplied at runtime; never commit
them to source, fixtures, or reports. The service response schemas are
documented by the adapter tests in `tests/test_http_adapters.py`.

## Vector indexes and guarded calibration

The engine accepts `vector_index_factory` so deployments can provide separate
episode and belief indexes backed by FAISS, HNSW, or another ANN implementation
without changing lifecycle policy. The default is `ExactVectorIndex`, which is
deterministic and dependency-free:

```python
from mlf import ExactVectorIndex, MemoryLifecycleEngine

engine = MemoryLifecycleEngine(vector_index_factory=ExactVectorIndex)
```

Candidate hyperparameters can be calibrated without mutating the active
configuration. Unsafe candidates are rejected before scoring by the strict
stability margin:

```python
from mlf import MLFConfig, StabilityGuard, calibrate

result = calibrate(
    MLFConfig(),
    {"eta_skeptic": (0.10, 0.12, 0.14), "theta_doubt": (0.30, 0.35)},
    scorer=lambda config: -config.eta_skeptic,
    guard=StabilityGuard(epsilon=0.05),
)
safe_config = result.best_config
```

`CalibrationResult` retains accepted and rejected candidates, reasons, scores,
and a JSON-safe `to_dict()` report for experiment provenance.

Run a small parameter sweep over the stability/plasticity control:

```powershell
python -m mlf.evaluation `
  --output .\runs\eta-sweep.json `
  --n-seeds 50 `
  --strategies mlf `
  --sweep eta_skeptic=0.10,0.12,0.14 `
  --no-seed-results
```

The anti-paraphrase gate is configurable through `MLFConfig`. For a deployment
profile matching the paper's recommended semantic variance floor, use
`--mlf-param theta_variance_floor=0.05`. The default remains `0.0` for
backward-compatible deterministic repeated-claim tests; production profiles
should enable the non-zero floor and supply a semantic embedding adapter.

## Run the graphical dashboard

Start the local browser dashboard:

```powershell
python -m mlf.ui
```

From the workspace root, the equivalent direct-file command is:

```powershell
& ".\MLF\.venv\Scripts\python.exe" ".\MLF\mlf\ui.py"
```

Do not combine `-m` with a filesystem path. For example,
`python -m .\MLF\mlf\ui.py` is invalid because `-m` accepts a dotted module
name, not a file path.

Then open:

```text
http://127.0.0.1:8765
```

By default, the dashboard stores its local state in `MLF/mlf.sqlite3`. Use a
different database path when running experiments:

```powershell
python -m mlf.ui --db .\runs\experiment-01.sqlite3
```

The default evidence directory is `MLF/evidence`. Use a separate source
directory when needed:

```powershell
python -m mlf.ui --db .\runs\experiment-01.sqlite3 --evidence-dir .\evidence\operations
```

Connect read-only external sources at startup:

```powershell
python -m mlf.ui --evidence-sqlite .\evidence\operations.sqlite3
python -m mlf.ui --evidence-url http://127.0.0.1:8080/facts
```

You may repeat either option to compose multiple sources. See
`evidence/README.md` for SQLite schema and HTTP response formats.

Place structured `.json` or `.jsonl` records in that directory. The dashboard
has a **Reload evidence** action; malformed files are rejected atomically and
the previous valid evidence snapshot remains active. See `evidence/README.md`
for the record schema.

For example, copy `evidence/example.json.example` to a `.json` file, edit the
claim, and reload the dashboard. This is the first real evidence adapter; the
same checker interface can later be connected to an operations database,
document retriever, or external tool API without changing the lifecycle core.

The database is intentionally ignored by Git. Delete it, or use **Reset
dashboard**, to start a clean local run. Facts, pending evidence, active
beliefs, archived provenance, audit events, and the user-message view survive
restarts when the same database path is used.

The dashboard has three primary spaces:

1. **Facts** — add supported or contradicted claims and identify their source.
2. **Beliefs** — inspect confidence, status, evidence count, revisions, and claim structure.
3. **User messages** — submit messages and see fact-check outcomes, conflicts, and lifecycle events.

The dashboard uses the current deterministic engine, persistent SQLite facts,
and the structured evidence provider. It is local-only and does not call an
external API. A later adapter can connect the same fact-checker interface to a
trusted database, tool API, or document-grounded verifier.

## Final-build boundary

This build includes the complete local lifecycle policy and reproducible
synthetic evaluation path. It does not pretend to provide results from live
LLM agents or external benchmarks without their datasets and credentials.
The following interfaces remain intentionally replaceable:

- `Embedder` for dense production embeddings
- `Synthesizer` for LLM-backed belief synthesis
- `ContradictionVerifier` for calibrated logical verification
- `FactChecker` for independently trusted evidence
- `mlf.benchmark` for dataset-specific benchmark loading and answer policies

The local evaluation baselines are implementation references for regression
testing, not reproductions of the cited papers. LoCoMo, MemoryAgentBench, and
live API evaluation should be connected through separate benchmark adapters
before reporting empirical claims.

## Design boundary

The engine treats the paper as a policy specification, not as a claim that
every theorem is already proven in software. Capacity limits are explicit in
the configuration, and all lifecycle transitions are recorded as audit events.
External adapters can later replace the deterministic embedder, synthesizer,
verifier, and fact checker without changing the core state machine.

## Fact-checking behavior

By default, `MemoryLifecycleEngine` uses `NoOpFactChecker`. It returns
`UNKNOWN` for every claim. Repeated unverified claims stay in episodic memory
and are rejected at crystallization; they do not become active durable beliefs.

For tests or an offline demo, inject `StaticFactChecker` with explicit trusted
claims:

```python
from mlf import Claim, MemoryLifecycleEngine, StaticFactChecker

claim = Claim("server", "port", "8080")
engine = MemoryLifecycleEngine(
    user_id="demo",
    fact_checker=StaticFactChecker(supported=[claim]),
)
```

An actual deployment should replace this adapter with a checker backed by a
trusted database, domain API, document retrieval system, or an independently
validated evidence-verification model. Repeated observations alone are not
treated as proof.
