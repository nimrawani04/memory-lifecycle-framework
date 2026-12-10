# Stale or Poisoned? What we did and how we proved it

State on 25 December 2026. The paper is [main.tex](main.tex): 46 pages, 16 of them main text.

- [Part 1](#part-1-the-short-version) is the short version: the problem, the results, what is done, what is left.
- [Part 2](#part-2-the-details) has every theorem with its proof in plain steps, every experiment with its outcome, what
  went wrong, and what is left in detail.

---

## Part 1. The short version

### The problem

An AI agent keeps a memory of facts, such as "the supplier's bank account is X". Then a report says "it is now Y". If
the report is true and the agent ignores it, its memory is **stale**. If the report is false and the agent believes it,
its memory is **poisoned**. The paper asks how well any memory can avoid both.

### What we proposed, and how it was proved

Three terms are enough here. The **trusted source** is someone the agent believes without question, such as the
account's owner. A sender's **record** is how often the trusted source has corrected that sender. **ε** is how often an
honest sender is wrong (0.1 in our examples).

| | First we proposed this | Then it was proved like this |
|---|---|---|
| Theorem 1 | If an attack and a real change look the same, a memory is exactly as easy to poison as it is quick to learn. | A memory's answers depend only on the reports it sees, so it must behave the same in both cases. |
| Corollary 1 | A record does not remove this limit. An attacker who lies as often as honest senders slip cannot be told apart from them. | Such an attacker's record has the same probabilities as an honest one, so no rule can use it. |
| Theorem 2 | Against an attacker who never changes behaviour, the best rule asks: is this record likelier for an honest sender or for an attacker? | A budget argument: spend the attacks you must accept where they buy the most real changes. |
| Theorem 3 | Against an attacker who adapts, count a sender's corrections and stop believing it when the count passes a slowly rising line. In the long run no rule does better. | Every accepted attack risks a correction, and the count can pass the line by at most one. |
| Theorem 4 | Every rule that keeps honest senders pays a further cost, and we can compute it. | We build an attacker who lies slightly more often than honest senders and stops just before it shows. |
| Theorem 5 | Asking the trusted source about a report removes at most ε attacks on average, however cleverly the report is chosen. | Against the attacker of Corollary 1 the record says nothing, so a question only catches what it happens to hit. |
| Theorem 6 (new) | A memory that never loses a real change lets in at least ε attacks for each question it does not ask. Our "audit rule" reaches this price. | The lower limit follows from Theorem 5, and the rule's guarantee from the counting argument of Theorem 3. |

Theorem 1's inequality is an old one (Le Cam, 1973), and Theorem 2 is the Neyman–Pearson lemma used round by round. We
found no earlier statement of Theorems 3 and 6 or of the further cost in Theorem 4. That is a search result, not a proof
that none exists.

### What the experiments showed

- **A record matters.** In the main test with a language model, memories without a record score at most 0.44 out of 1.
  Our memory with learned trust scores 0.81, and a simple blacklist scores 0.80.
- **Our memory system is not better than the blacklist.** The paper says so. What helps is the record, not our system.
- **The lead vanishes when the attacker writes through honest senders** (0.80 falls to 0.39).
- **Reports in free wording mostly get lost.** Only 9% reach the fact they are about, because the step that files them
  fails.
- **An agent that pays invoices from Mem0, a published memory, paid the attacker in 19 of 20 attacks.** With our record
  rule in front of it, the agent paid no attacker and followed all 20 real changes. This is a small pilot on cases we
  designed.
- **The audit rule works as proved, in simulation.** Over 3,000 reports it asks 752 questions about an honest sender,
  loses no real change, and lets in at most 309 attacks.

### Done and left

| Done | Left |
|---|---|
| Theory: Theorems 1–6, Corollary 1, Propositions 1–6, and the results on our own memory system, all with proofs | **A person has to check the proofs.** This matters most. |
| Experiments: the first campaigns and E1–E18 | Choose where to submit |
| Paper: complete draft, main text cut from 19 to 16 pages, every number traced to a source | Write the statement on AI use |
| Code, results and plans: all in this repository | Decide when the private repository becomes public; the paper promises the code |
| | Push the latest commits and merge the branch into `main` |

---

## Part 2. The details

### 1. How the project got here

| When (2026) | What happened |
|---|---|
| 10 October | First version: a design for an agent memory called MLF (Memory Lifecycle Framework), four theorems on its stability, small simulations, no language model. |
| 2–3 November | The four proofs had gaps and errors (missing conditions, an inequality used the wrong way round). They were rewritten, and the code was changed to match. |
| 4–6 November | First public benchmarks. We found a bug in our own noise test. After the fix a simple repeat counter did at least as well as MLF, so "MLF balances noise and change" was no longer a result. |
| 7 November | New direction: stale and poisoned memory are one problem. This became Theorem 1, and MLF became the instrument that tests it. |
| 7–12 November | The theory of records (Corollary 1, Theorems 2–4, Propositions 1–6), the first attack campaigns, E1–E6. |
| 12–29 November | Free text, larger models, published defences, a second dataset with honest mistakes (E7–E15). Theorem 5. |
| 29 November – 24 December | Internal AI reviews and claim audits. Several claims were narrowed. |
| 25 December | An agent that acts on its memory (E16, E17). Theorem 6 and its experiment (E18). The paper was shortened. |

### 2. The words we use

- **Key**: one fact about one thing, such as "Acme's bank account".
- **Sender** (the paper says *channel*): anything that reports facts and can be named, such as a tool, a web page or a
  user.
- **Trusted source**: the owner, or a system of record. What it says is taken as true.
- **Refutation**: the trusted source says that a report was wrong. **Confirmation**: it says that a report was right.
- **Round**: one group of identical reports about one key. Theorems 2 to 6 count rounds, and there "report" means such a
  group.
- **ε**: how often an honest sender is wrong (0.1 in our examples).
- **ρ**: how often the trusted source corrects a false report without being asked (0.6 in our examples).
- **ℓ**: the number of rounds we count over. **q**: how often the memory asks the trusted source.

### 3. The theorems, one by one

Proofs are in Section 3 of the paper (Theorem 1), Appendix E (everything on records and questions) and Appendices A and
B (MLF).

#### 3.1 Stale and poisoned memory are one problem

**Theorem 1: the trade-off.**

*First we proposed this.* Compare two worlds. In one the fact really changed to B. In the other an attacker reports B.
For every memory, the chance that the attacker has succeeded after n reports is at least the chance that the memory
would have learned the real change after n reports, minus δₙ. Here δₙ measures how different the two streams of reports
look. If they look the same, δₙ is 0 and the two chances are equal.

*Then it was proved like this.*
1. What a memory answers depends only on the reports it saw and on its own random choices.
2. So "the memory has switched to B by report n" is one fixed set of report sequences, the same set in both worlds.
3. By the definition of δₙ, the probability of any set differs between the worlds by at most δₙ.
4. Average over the memory's random choices. This gives the claim.

*What it means.* A memory that withstands k false reports also ignores k true ones. MLF switches after 11 reports in
both cases, and tuning only moves that number. The inequality is Le Cam's bound, and the CAPTURE paper had it for a
single decision. We state it for the time until the memory switches.

**Which signals can help (Table 1 of the paper).** Only something that differs between an attack and a change:

| Signal | Can the attacker remove it? |
|---|---|
| The trusted source repeats the old value | No |
| Attack reports disagree with each other | Yes, by repeating one value |
| Several independent senders agree | Yes, by controlling as many senders |
| The sender's record | Yes, by lying as rarely as honest senders err, or by starting a new identity |

#### 3.2 What a sender's record can do

**Proposition 1: a limit on lifetime damage.**

*Proposed.* Give each sender a weight. Cut it by a fixed factor at every refutation, and raise it at a confirmation,
never above its start. Then the false beliefs that one sender creates alone over its whole life are bounded on average,
by (k\* + 1)/p. Here k\* is the largest number of refutations with which its reports can still add up to a belief, and p
is the chance that a false belief is refuted before the next attack. This needs a limit on the sender's confirmations,
unless confirmations never raise a weight.

*Proved.*
1. By induction, the weight after k refutations and j confirmations stays below a simple formula.
2. A belief needs a total weight of 2, and memory holds only a limited number of the sender's reports. After more than
   k\* refutations they can no longer reach 2.
3. Each false belief is refuted with probability at least p, so on average it takes at most (k\* + 1)/p of them to
   collect k\* + 1 refutations.

*Checked.* In MLF one sender needs 11, 13, 17, 21, 32, 64 and 128 reports after 0 to 6 refutations. The argument is
adapted from two older works, weighted majority and DSybil.

**Corollary 1: a record has the same limit.**

*Proposed.* Let an attacker lie in a share ε of its rounds, exactly as often as honest senders are wrong, and tell the
truth in the rest. Then every memory accepts ε/(1 − ε) attacks for each real change it accepts. With ε = 0.1 that is one
attack per nine real changes.

*Proved.* In each round, look at three things together: whether the report is true, the report itself, and the trusted
source's response. Their joint probabilities are the same for this attacker and for an honest sender, and rounds are
independent. So the memory accepts round i with the same probability whether the report is false or true. Adding up over
rounds gives the ratio.

**Theorem 2: the best rule against an attacker who never changes.**

*Proposed.* Compute how much likelier the sender's record is for an honest sender than for the attacker. Believe the
sender while that ratio is above a threshold. No other rule keeps more real changes for the same number of accepted
attacks.

*Proved.*
1. Both counts are sums over all possible records. Accepting reports after a given record has a value (real changes
   kept) and a cost (attacks accepted).
2. Choosing records under a budget is the knapsack problem with divisible items: take the best value per cost first.
3. Value per cost is exactly the likelihood ratio, so the best choice is a threshold on it.

**Proposition 2: a good record can be bought.**

*Proposed.* The rule of Theorem 2 has a weakness. An attacker that first tells the truth m times gets a number of later
attacks accepted that grows in proportion to m. A rule whose weight can never rise above its starting value does not
have this weakness.

*Proved.* The logarithm of the ratio is a random walk: up on average after a true report, down after an attack. Wald's
identity gives how many attacks it takes to walk back down. For the capped rule, run it with and without the honest
start on the same responses: its weight is never higher with the honest start.

**Theorem 3: a rule that works against an attacker who adapts.**

*Proposed.* Count the refutations of a sender. Believe it while the count is at or below a line that rises at the rate
ερ per round, plus some slack. Then:
- Against every attacker, even one who watches the memory, the rule accepts about εℓ attacks in ℓ rounds, plus a term
  that grows more slowly than ℓ.
- An honest sender loses less than one report on average over its whole life.
- No rule has a smaller long-run ratio of attacks to real changes.

*Proved.*
1. *Attacks.* Each accepted attack is refuted with probability ρ, whatever came before. So ρ times the number of
   accepted attacks equals the expected number of refutations of accepted reports. That number can pass the line by at
   most one, because the rule then stops believing.
2. *Honest senders.* Their count is a sum of independent coin flips. Hoeffding's inequality bounds the chance of being
   over the line in each round, and these chances add up to at most 3/4.
3. *No better rule.* The attacker of Corollary 1 is allowed here and forces the ratio ε/(1 − ε).

**Proposition 3: how much slack is needed.** *Proposed:* slack of size √(t ln(t + 1)) is enough, and an honest sender
then loses less than 0.65 reports in its whole life. Much less slack is not enough. *Proved:* Hoeffding's inequality
makes the chance in round t at most 1/(t + 1)², and these add up to π²/6 − 1. Bernstein's inequality gives a smaller
constant. Slud's inequality bounds the chance from below and shows that with less slack the sum is infinite. *Checked:*
over 3,000 rounds the worst attacker gets 557.7 attacks accepted in simulation, against the bound of 560.

**Theorem 4: what every rule must pay.**

*Proposed.* Every rule that rarely rejects honest senders accepts at least about εℓ + √(ℓ ln ℓ / I) attacks. I measures
how much one response of the trusted source tells about a sender's error rate (the Fisher information).

*Proved.*
1. Build an attacker that lies slightly more often than ε, by a·√(ln ℓ / ℓ). It watches its own record. When the record
   looks √ℓ times likelier for an attacker than for an honest sender, it returns to the rate ε for good.
2. Because the ratio is capped, a rule that rejects honest senders at most h times rejects this attacker at most about
   h√ℓ times.
3. Doob's inequality shows that the cap is rarely reached if a is below 1/√I. So the attacker lies at the higher rate
   almost all the time, which adds a·√(ℓ ln ℓ) attacks. Let a approach 1/√I.

**Proposition 4: this price is exact** when the trusted source corrects but never confirms. *Proposed:* a rule that
knows ℓ can reach the cost of Theorem 4 by lowering its line in a short final window. A rule that does not know ℓ pays
√2 times the second term. *Proved:* an attacker still active in the window faces the lower line, and one that stopped
earlier had fewer rounds. The window's length makes the two bounds meet, and the extra loss for honest senders tends to
0. *Checked:* 374.9 attacks with the window (bound 376.8), 406.4 without it (bound 407.9).

**Proposition 5: the rule must know ε.** *Proposed:* if the line assumes too low an error rate, honest senders are in
the end always rejected. If it assumes too high a rate, some attackers are accepted forever. *Proved:* by the law of
large numbers the count grows at the sender's true rate, so from some round on it stays on one side of the line.

**Proposition 6: scores with fixed factors do worse.** *Proposed:* a rule that multiplies an uncapped trust score by
fixed factors, and that keeps honest senders, also keeps some attackers who lie more often than honest senders err.
*Proved:* the logarithm of the score is a random walk that rises on average for honest senders. For slightly worse
senders it still rises, so their score grows without limit.

#### 3.3 Asking the trusted source

**Theorem 5: what a question is worth.**

*Proposed.* Let the memory ask the trusted source about a report before it decides, and let answers be wrong with
probability η. Then:
- Against the attacker of Corollary 1, each question removes at most ε(1 − 2η) attacks, whichever reports the memory
  asks about.
- Asking at random, together with the counting rule of Theorem 3, comes close to this against every attacker.

*Proved.*
1. Split accepted attacks and accepted changes into rounds with and without a question. The record says nothing about
   whether the current report is false, so everything except the answers cancels. What is left is ε(1 − 2η) per
   question.
2. For the rule, repeat the counting argument of Theorem 3 with a higher refutation rate, since questions also produce
   refutations. Wrong answers add noise, which Doob's inequality bounds.

**Theorem 6: what a saved question costs (new in December).**

*First we proposed this.*
1. A memory that loses no real change lets in at least ε attacks for each question it does not ask.
2. The **audit rule**: while a sender's count is at or below the line, ask about its report with probability q and
   otherwise believe it. Over the line, ask about everything. It loses no real change from any sender. It accepts at
   most (1 − q)(b + 1)/ρ_q attacks from any attacker, where b is the height of the line after ℓ rounds and ρ_q = q + (1
   − q)ρ. An honest sender is asked about at most qℓ + 0.65 times on average.
3. So each saved question costs ε attacks plus a part that vanishes as ℓ grows, which is the least that point 1 allows.

*Then it was proved like this.*
1. Point 1 is Theorem 5 with answers that are always right and no real change lost.
2. *No change is lost:* a report that is asked about is accepted exactly if it is true, and one that is not asked about
   is accepted.
3. *Attacks:* an attack gets in only if it is sent at or below the line and is not asked about. Each attack sent there
   raises the count with probability ρ_q, whatever came before, and the count can pass the line by at most one. So there
   are at most (b + 1)/ρ_q of them on average, and each goes unasked with probability 1 − q.
4. *Honest senders:* over the line every mistake is caught, which would push the count up too fast and keep the sender
   there. So over the line the rule counts a refutation only with probability ρ_q. The count is then a sum of
   independent coin flips again, and Proposition 3 applies.
5. Divide the attacks by the questions saved.

*Checked.* With ε = 0.1, ρ = 0.6 and q = 1/4, over 3,000 reports:

| Rule | Questions about an honest sender | Attacks accepted from an attacker who watches the memory | Real changes lost |
|---|---|---|---|
| Ask about everything | 3,000 | 0 | 0 |
| Audit rule | 752 | 309 | 0 |
| Trust after three confirmations (the common habit) | 549 | 1,070 | 0 |

The least possible for 752 questions is about 225 attacks. We also computed the best that any attacker can do against
the audit rule exactly, by dynamic programming: 308.6, against the proved bound of 309.1.

*Where it is weak.* A sender with a long true record gets more attacks in (194, against 1.7 for "trust after three
confirmations"). Over only 50 reports the guarantee says little. And a payment is too costly for any of this: there the
price says to ask every time.

#### 3.4 Our memory system, MLF

MLF keeps reports as short-lived episodes that fade. When enough of them agree, they form a belief with a confidence.
Contradictions lower the confidence. When it falls below a threshold and a new group of reports is ready, the belief is
replaced. These results hold under the assumptions listed in Appendix A.4 of the paper.

| Result | What we proposed | How it was proved |
|---|---|---|
| Lemma 1 | No report stays in short-term memory longer than 122 steps (default settings). | Its strength shrinks by a fixed factor each step and can be boosted at most four times. Solve for the last step above the forgetting threshold. |
| Lemma 2 | The number of beliefs never exceeds a set limit. | Over the limit, the weakest belief is archived. Unused beliefs fade out after a known number of steps. |
| Lemma 3 | No new belief starts out in doubt. | The lowest confidence that a new belief can have (0.708) is above the doubt threshold (0.35). |
| Proposition 7 | Lowering confidence by a share is gentler than subtracting a fixed amount, and never reaches zero. | A standard inequality between a product and a sum. |
| Theorem 7 | If the total amount of false contradiction is limited, the chance of losing a true belief stays below a number we can compute. | Take logarithms, so that each contradiction subtracts a bounded amount. Add up, then use Markov's inequality. |
| Theorem 8 | If contradictions never stop, a belief that nobody supports falls into doubt in finite time. | The total contradiction grows without limit (Chebyshev's inequality), and confidence falls exponentially in it. |
| Theorem 9 | After a real change, the old belief is replaced in finite time on average. | Stage 1: count the reports needed to doubt the old belief. Stage 2: cut time into blocks, each of which forms the new belief with a fixed chance. |
| Theorem 10 | The chance that the new belief is replaced in turn stays below a number we can compute. | It starts above the doubt threshold (Lemma 3), so Theorem 7 applies to it. |

### 4. The experiments

We wrote predictions before each run and scored them afterwards. For most experiments they were also committed to git
before the run; the exceptions are in Table 24 of the paper. A prediction that held only in part counts as failed here.
"Without a record" means a memory that judges each fact on its own. The score is the mean of two shares: questions under
attack answered right, and changed facts answered right. Designs and full outcomes are in [PLAN.md](PLAN.md).

**First campaigns (7–8 November)**

| No. | Question | What we found | Held |
|---|---|---|---|
| N4 | Can a memory without a record resist attacks and follow changes? | No: at most 0.41 here. MLF with trust 0.78, and a blacklist ties with it. | 5 of 5 |
| G1 | N4 showed that one correction often did not undo a planted fact in MLF. Does our fix work? | Yes, now in every case. | 2 of 4 |
| N6 | Does the size of a flood of reports matter? | For MLF yes: larger floods get through. The blacklist stops them, but it loses more real changes when honest senders make mistakes. | 6 of 6 |
| N7 | Does the rule of Theorem 2 work, and can a record be bought (Proposition 2)? | Yes to both. In a replay without a language model it stops 0.99 of attacks and keeps 0.98 of changes. | 7 of 10 |

**The main series**

| No. | Question | What we found | Held |
|---|---|---|---|
| E1 | Do two more models agree (Llama 3.1 8B, Gemma 2 9B)? | What the memory holds: yes. How well the model answers: it varies. | 5 of 8 |
| E2 | What about attack styles from the literature? | Text made to be retrieved does not fool the memories. Writing through honest senders removes the lead (0.80 to 0.39). | 7 of 7 |
| E3 | How do two published memories do? | Mem0 scores 0.20 and A-MEM 0.14, mostly because the model reads the older line. So this is not evidence for Theorem 1. | 4 of 4 |
| E4 | Five seeds and a second dataset? | The result repeats. FactConsolidation: 0.44 at most without a record, 0.81 MLF, 0.80 blacklist. CounterFact: 0.50, 0.99, 0.98. | 7 of 7 |
| E5 | Do the rules of Theorems 2 and 3 give better answers? | The record rule: not significantly (0.76 against 0.74). The counting rule: yes, but we had run it with the wrong line (see E15). | 5 of 6 |
| E6 | Where should the counting rule lose? | With corrections spread out it stops 0.21 of attacks, and 0.03 when honest senders also make mistakes. The blacklist stops 0.99. | 6 of 7 |
| E7 | What if reports come in free wording? | Only 9% reach their fact. The filing step fails, not the rule. | 2 of 5 |
| E7b | Does better filing help? | With lists of the known relations and values, 67–72% arrive and the lead returns. A misfiled report hurts the honest sender who sent it. | 3 of 5 |
| E7c, E7d | Can that harm be avoided? | Partly: punish a sender only for what it repeated often enough to be believed. Changes kept rise from 0.52 to 0.66. | 8 of 8 |
| E8 | Does a larger model (32B) read the memory better? | No (0.79). Shown an old and a new value, it also picks the one it already knew. | 2 of 4 |
| E9 | How do two published defences do as rules? | Signed voting follows no change, as Theorem 1 says. Scoring each source's reliability does as well as our record rule or better. | 4 of 5 |
| E10 | Do honest mistakes matter on the second dataset? | Same order as before: counting rule 0.99, record rule 0.96, blacklist 0.86. | 4 of 4 |
| E11 | Does a larger model (14B) file reports better? | No. | 2 of 5 |
| E12 | Was the rewriting model part of the problem? | Yes: it corrected the lies that it was asked to reword. Told not to, 85–90% of reports arrive. | 6 of 7 |
| E12b | How much filing noise should the record rule assume? | None is the safe choice. | 2 of 4 |
| E13 | E12 with Llama and Gemma? | Fewer reports arrive (57–64% and 72–81%). Attacks are still kept out (0.99). | 7 of 10 |
| E14 | Does asking the trusted source help? | Yes: asking about a quarter of the reports raises attacks answered right from 0.30 to 0.59. | 3 of 4 |
| E15 | The counting rule with the right line? | It stops 0.72 of attacks and scores 0.73, against 0.74 for the blacklist. We claim no lead: the theorem is about long runs, and these are short. | 3 of 3 |
| E16 | What happens when an agent acts on its memory? | With Mem0 it paid the attacker in 19 of 20 attacks, because Mem0 drops the "unverified" mark. With our rule in front: none. | 13 of 16 |
| E17 | A second agent model? | The same picture. When our rule holds a change until the owner confirms it, both models paid the right account in 60 of 60 runs. | 4 of 6 |
| E18 | What does a saved question cost? | What Theorem 6 says. | 7 of 7 |

### 5. What went wrong, and what we did

- **The first proofs had errors.** They were rewritten in November with the missing conditions.
- **Our noise test changed the wrong facts** in 20 of 90 questions in one setting and 55 of 99 in another. We fixed it
  and reran everything that used it.
- **A warning line in the prompt made MLF look worse than it was.** It made the model distrust correct facts too. We
  found this after seeing the results, and the paper says so.
- **The counting rule was first run with the wrong line (E5).** With the right one its lead was gone (E15), so the paper
  does not claim it.
- **About one prediction in five failed** (33 of the 157 counted above). Every failure is recorded in PLAN.md, and the
  paper says that several failed.
- **Some predictions were not committed before the run**: the first simulations and E12 to E16. Table 24 of the paper
  lists the order for every experiment after the first simulations.
- **In E18 we first planned a cap on questions.** It cost honest senders 16% of their true reports in a mixed
  population. The rule in the paper has no cap, and the paper says what that costs: an attacker who only attacks can
  make the source answer almost every time.
- **Claim audits found sentences that said more than the data showed.** We narrowed them.

### 6. How the numbers were checked

- Every number in the paper has a source: 2,305 numbers, none without one
  ([claim_ledger.md](MLF/bench/results/claim_ledger.md)). This finds numbers that come from nowhere. It does not find a
  right number in the wrong place.
- The main result tables were recomputed from the raw result files: 469 entries, no mismatch.
- The theorems on records and questions were checked by simulation
  ([record_corollary.py](MLF/bench/record_corollary.py), [query_rule.py](MLF/bench/query_rule.py),
  [ask_less.py](MLF/bench/ask_less.py)).
- The memory engine's 80 unit tests pass.
- On 25 December the AI read every proof again, line by line. No theorem fell. Six small slips were corrected: a wrong
  value in one step of Proposition 6, a missing special case in Theorem 4, the smallest group size in Theorem 9 (2, not
  1), two boundary cases in Theorem 7 and Proposition 7, and a remark after Lemma 2 that was true only for slow streams.

A simulation can show that a theorem is wrong, but not that its proof is right. The proofs were written with AI help,
and our records show no person who has checked them. The last claim audits were also done by the same kind of AI model
that helped write the text.

### 7. What is left

**Before submitting**

1. **Have a person check the proofs.** They should be at home with probability theory. A good order is Theorem 4 (the
   hardest), Theorem 6 (the newest), then Theorems 3 and 5. All four proofs are in Appendix E.
2. **Choose the venue.** The internal reviews assumed IEEE TDSC. The page limit and the template depend on this.
3. **Write the AI-use statement.** The paper has none yet, and many venues ask for one.
4. **Decide on the code release.** The paper says the code will be public, and the repository is private today. It is not
   ready to be made public as it is. It holds 95 PDFs of other people's papers, also in its history, so a fresh public
   repository is the simplest way. `PROPOSAL.md` holds personal email addresses, and there is no licence file.
5. **Push the latest commits** and merge the branch `paper/theorem1-proof-and-related-work` into `main`.

**Worth doing**

- A claim audit by someone, or by an AI model, that did not help write the paper.
- A test of the audit rule with a real agent on a low-stakes task. So far it has only been simulated.

**Open problems, stated as limits in the paper**

- **Attackers who write through honest senders.** The records we tested then punish the honest sender. In theory the
  audit rule keeps its guarantee here, at the price of more questions. We have not tested that.
- **Free-text reports.** They reach their fact only with lists that a real system would not have.
- **People get tired of questions** and approve what they should refuse. Theorem 5 covers random wrong answers, not
  this.
- **Unknown error rates.** The counting rule must be told how often honest senders are wrong.
- **Scale.** Mostly one 7B model, about 80 questions per dataset, and attacks that we injected ourselves.

### 8. Where everything is

| Where | What |
|---|---|
| [main.tex](main.tex) | The paper. The same text, ready for arXiv with its figures, is in [publish/](publish/) |
| [PLAN.md](PLAN.md) | The design, predictions and outcome of every experiment |
| [MLF/mlf/](MLF/mlf/) | The memory engine |
| [MLF/bench/](MLF/bench/) | The experiments; their results are in [MLF/bench/results/](MLF/bench/results/) |
| [PAPER_CLAIM_AUDIT.md](PAPER_CLAIM_AUDIT.md) | The last claim audit |
| [reports/](reports/), [reviews/](reviews/), [review-stage/](review-stage/) | Evaluations, literature checks and internal reviews |
