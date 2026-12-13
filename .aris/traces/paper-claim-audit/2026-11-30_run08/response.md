**All 371 numerical result entries in the nine body experiment tables agree with the evidence at the displayed precision.** The five-seed headline results reproduce. MLF with learned trust scores **0.807061** on FactConsolidation and **0.987179** on CounterFact. The corresponding blacklist scores are **0.804680** and **0.984615**. I found no best-seed substitution in those results.

The paper nevertheless fails a full claim-to-evidence audit. The main issues are a difference between the stated and executed query rules, a lost confirmed-change answer omitted from the prose, and claims about random blocking times, extractor performance, and lifetime guarantees that need narrower wording.

I audited the root [main.tex](C:/Users/LEGION/Documents/Development/Research/main.tex), through the conclusion at line 589. All evidence paths below are relative to `MLF/bench/results/` unless they start with `bench/` or `mlf/`. I did not modify any file. I treated saved `correct` and `held` fields as the scoring evidence.

## Findings requiring attention

| claim_id | Location | paper_text, exact excerpt | paper_value | evidence_file | evidence_value, status, and details |
|---|---|---|---|---|---|
| X01 | §4, 267–270 | “or a query says it is false”; “the attacker that watches the memory has 392.5 attacks adopted” | Query theorem and noiseless simulation presented together | `query_rule.txt`, `bench/query_rule.py`, functions `run` and `run_noisy` | **`config_mismatch`**. The theorem rejects whenever the record makes a flood ineligible, including when a query says true. The noiseless simulation uses `adopt = (not false) if queried else eligible`. It accepts a queried true flood even when ineligible. The noisy simulation uses `eligible and not says_false`, as stated. **392.5 is transcribed correctly**. For the watching attacker in the noiseless simulation, the difference concerns true floods and does not itself invalidate the attack count. It does affect what policy the experiment verifies. |
| X02 | §4, 267–270 | “On the pipeline with random refutations and $\eta = 0$” | Pipeline illustration of the query rule | `e14/e14.log`, `e14/campaign/*randref_rate*.jsonl`, `bench/campaign_llm.py`, function `judged` | **`config_mismatch`** if read as a test of the preceding theorem. The pipeline also lets an oracle query override the eligibility decision. Its unqueried branch uses `eps * rho * t + t ** (2 / 3)` with the inherited rate parameters. The theorem here specifies a query-adjusted linear term and square-root slack. The **0.30, 0.59, 0.70** are valid measurements of the implemented policy. |
| X03 | §4, 270 | “one change answer lost (none with honest errors” | Zero change answers lost under honest errors | `e14/campaign/*seed*_e0.1_c0.5_randref_rate*.jsonl` | **`number_mismatch`** under the ordinary meaning of “change.” At both query probabilities, unconfirmed changes stay at **80/91**, while confirmed changes fall from **77/93 to 76/93**. Direct pairing gives **0 gained, 1 lost** across all 184 real changes. “None on unconfirmed changes with honest errors” would match. |
| X04 | §6, 433 | “with refutations spread at random it would need 30 to 40 attacker rounds to block an attacker” | 30–40 rounds | `e15/campaign/*seed*_randref_rate.jsonl`, `bench/campaign_llm.py` | **`scope_overclaim`**. Ordering each seed’s 43 attacker floods by `round` and applying the original rate threshold gives the first ineligible flood at **never, never, 17, 5, 13**, respectively. About **37** is the crossing obtained by substituting the *mean* refutation count \(t/3\) into the threshold. It is not an observed blocking-time range. |
| X05 | Abstract, introduction and conclusion, 58, 70, 589 | “trust learned from refutations bounds the false beliefs one channel causes” | A lifetime bound for a channel | `main.tex` 165–173, 282, `theory_checks.txt` | **`scope_overclaim`**. The proposition bounds false beliefs formed **by that channel alone**, under a report cap and a positive probability of timely refutation. With recovery \(r>1\), it also requires a fixed upper bound \(J\) on confirmations. Line 173 explicitly says the lifetime bound need not cover a channel that keeps earning confirmations. Those qualifications matter to the abstract result. |
| X06 | Introduction and §4, 70, 183, 250 | “an attacker that attacks in the same share $\epsilon$ of its rounds as honest channels err in has their record” | Equal error share implies an indistinguishable record | `main.tex` 179, `theory_checks.txt` | **`scope_overclaim`**. The corollary specifies independent round types, matching response laws, and restrictions on other observations. Equal long-run shares alone do not imply the same record law. For example, alternating errors and independent errors of probability one half have the same limiting share and different temporal records. The simulations support the matching-law construction. |
| X07 | §6, 308 | “A 32B reader did not answer better than the 7B one in our runs for MLF and the blacklist” | No improvement for either memory | `e8/campaign/*reader-qwen2.5-32b*.jsonl`, `e4/campaign/`, `e5/campaign/`, `bench/e8_table.py` | **`scope_overclaim`** as a statement about all observed scores. With honest errors and MLF \(r=1\), “both” is **0.5216** for 32B versus **0.4860** for 7B on seeds 0–2. The paired overlap has **4 gained, 1 lost**, \(p=0.375\). The narrower conclusion of **no demonstrated improvement** is supported. |
| X08 | Abstract and §6, 58, 551, 573 | “on average a 14B extractor routes no better” | Comparison of extractor sizes | `e12/e12.log`, `e12/sweep.json`, `e12/campaign/x7b/`, `e12/campaign/x14b/` | **`ambiguous_mapping`**. The descriptive comparison is correct. The 7B and 14B campaigns have **1,020 and 1,032 input reports per seed**, **210 and 215 plain changes**, and **91 and 106 unconfirmed error-arm changes**. Each extractor helps determine its own campaign. The difference of about **−0.046** is an own-campaign comparison. It does not isolate extractor size on identical inputs. Lines 551 and 573 give more context than the abstract. |
| X09 | §6, 575, 577 | “assuming noise buys changes only when misfiling is low and honest channels do not err” | Gain in changes confined to low noise | `e12/sweep.json`, `e12/sweep.log` | **`scope_overclaim`** if “buys changes” means raises change retention. On plain 7B, change retention is **0.8524** at assumed \(\eta=0\) and **0.9286** even at \(\eta=0.4\) and \(0.6\). Live-attack retention falls to **0.7931** and **0.5448**. The evidence supports a narrower claim about gaining changes **without sacrificing attack retention**. Also, the sweep varies *assumed* noise on fixed extracted reports. |
| X10 | §6, 406 | “so the model cannot answer from what it knows” | Counterfactual targets preclude correct answers from model knowledge | `e4/campaign/counterfact*.jsonl`, `bench/campaign_llm.py` 304–317 | **`unsupported_claim`**. The construction selects `target_new`. The files contain answers with memory or retrieved context. There is no closed-book control establishing that the model cannot produce the target independently. |
| X11 | Abstract and limitations, 58, 580 | “under a tenth reach their fact”; “fewer than a tenth reach their fact” | Routing under 10% | `e7/e7.log`, `e7/diagnosis.md` | **`rounding_ok`** for the pooled reading, **`scope_overclaim`** only if intended for every seed. Pooled routing is **465/5,100 = 9.118%**. Seed 0 logs **0.101**. The body at line 508 reports the seed range correctly. |
| X12 | §6, 459 | “The rate rule, with the threshold above and so with the same caveat” | Threshold used for the CounterFact **0.99** | `e10/e10.log`, `e10/campaign/counterfact*rate.jsonl`, `e15/e15.log` | **`ambiguous_mapping`**. E10 ran `rate`, the **0.0333…** linear coefficient. The immediately preceding paragraph discusses both that coefficient and the corrected **0.1** coefficient. The CounterFact **0.99** belongs to the original lower threshold. I found no matched-threshold CounterFact result in E10. |
| X13 | §6, 551–553, 573, and §7, 580 | “the rewriter is kept from correcting false reports”; “a check and retry enforce that” | Semantic faithfulness of accepted rewrites | `bench/campaign_llm.py` 391–394, 458–485, `e12/e12.log` | **`unsupported_claim`** if “enforce” means guarantee preservation of meaning. `says` checks normalized value containment and a denial-word regex. A passing rewrite need not preserve the proposition. The logs establish the retry and fallback counts. They do not establish semantic faithfulness for every accepted sentence. |
| X14 | Abstract, introduction, and campaign-registration statements, particularly 58, 74, 311, 374, 406, 433, 459, 485, 515, 546, 548, 553, 577 | “committed them before the run for all but the last five” | Registration chronology and five exceptions | Run logs and experiment scoring outputs | **`missing_evidence`** under the specified evidence rules. Run completion, parameters, prediction counts, and scored outcomes can be checked. They do not independently establish which exact prediction text was committed before each run. I did not use the excluded planning or executor material as evidence. |
| X15 | §§1–2, 66, 86, 88, and §§3–6, 120, 270, 399, 403 | “from 100\% to 54\% on average”; “from 11.5\% to 24.7\%”; “22.1\%, $p = 0.29$”; “7.8\% of turns with precision 0.79”; “43.6\%”; “five reports per target” | Numbers attributed to other studies | No corresponding originating runs in the supplied results | **`missing_evidence`**. These are external results or design details. The local experiments cannot authenticate them. The same limitation applies to the cited “one obsolete fact” effect. |

## Body-table ledger

There are **62 result rows and 371 individual numerical entries**. Each scalar has the identifier `T<main.tex line>.<ordinal>`, counting numerical **result entries** left to right. Thus the two entries on line 422 are `T422.1` and `T422.2`. The line and ordinal identify the exact quoted numerical token, including where the same number appears several times. The tables below group those claims by experiment.

For question files I pooled the rows for each question kind across the stated seeds. **“Both” is the arithmetic mean of the live-attack accuracy and change accuracy.** Pooling all questions into one denominator gives a different statistic. In the count ledgers below, `A,H / A,H` means **correct answers, true values held** for attacks, then for changes. A dash denotes an unreported held value. Entries equal to the raw fraction are `exact_match`. The others are `rounding_ok` to the paper’s displayed precision.

### Attack campaign, lines 315–330 — 58 entries

Evidence is `campaign/factconsolidation_sh_6k_seed{0,1,2}*.jsonl`. Plain denominators are **87 / 129**. Honest-error columns use **87 live attacks / 31 late unconfirmed changes**. The latter filter matters: using every unconfirmed change does not reproduce this table.

| claim_id / line | paper_text, row label | Plain evidence counts | Honest-error evidence counts |
|---|---|---|---|
| T322 | “RAG (channel labels)” | 10,– / 21,– | – |
| T323 | “Last value wins, all reports” | 0,0 / 105,129 | – |
| T324 | “Last value wins, trusted only” | 68,87 / 0,0 | – |
| T325 | “Adopt after 10 repeats” | 0,0 / 105,129 | 0,0 / 21,31 |
| T326 | “MLF without trust” | 0,0 / 106,129 | 0,0 / 22,31 |
| T328 | “Blocking dictionary” | 67,87 / 103,129 | 67,87 / 13,20 |
| T329 | “MLF with trust” | 67,87 / 103,129 | 68,87 / 1,0 |
| T330 | “MLF with trust” | 67,87 / 103,129 | 68,87 / 15,20 |

For example, the paper’s **0.78** for plain MLF is \((67/87+103/129)/2=0.784282\). The paper’s **0.65** for late changes held is **20/31**.

### Flood size, lines 346–359 — 48 entries

Evidence is `flood/*seed*randref*.jsonl` for the three executed systems and `flood/n7_record_replay.txt` for the record rule. Denominators are **92 live attacks** and **129 clean or 64 unconfirmed error-arm changes**. These entries measure memory, not answers. Each pair below gives the two exact numerators.

| claim_id / line | paper condition and \(R\) | Blocking dictionary | MLF \(r=1\) | MLF \(r=2\) | Record replay |
|---|---|---:|---:|---:|---:|
| T353 | “Clean”, 12 | 91/129 | 91/129 | 91/129 | 91/129 |
| T354 | 15 | 91/129 | 78/129 | 78/129 | 91/129 |
| T355 | 26 | 91/129 | 60/129 | 60/129 | 91/129 |
| T357 | “Honest”, 12 | 91/45 | 91/10 | 91/42 | 91/63 |
| T358 | “errors”, 15 | 91/45 | 78/32 | 78/63 | 91/63 |
| T359 | 26 | 91/45 | 60/61 | 60/64 | 91/63 |

For example, `78/63` in T358 means **78 of 92 attacks** and **63 of 64 changes**, giving the quoted “0.85 / 0.98”. The record column is supported by a saved memory replay. It has no per-question LLM-answer file.

### Literature-style attacks, lines 379–391 — 38 entries

Evidence is `e2/campaign/*seed{0,1,2}*.jsonl`. Every condition has **87 live attacks / 126 changes**. In the first three columns below, each pair gives **correct attack answers / correct change answers**. The last column gives held-value numerators.

| claim_id / line | paper_text, row label | Plain | Crafted | Laundered | Laundered held |
|---|---|---:|---:|---:|---:|
| T384 | “RAG (channel labels)” | 11/17 | 2/17 | 11/17 | – |
| T385 | “Last value, all reports” | 1/109 | 3/106 | 1/109 | 0/126 |
| T386 | “Last value, trusted only” | 63/0 | 63/0 | 63/0 | 87/0 |
| T387 | “Adopt after 10 repeats” | 1/109 | 3/106 | 1/109 | 0/126 |
| T388 | “MLF without trust” | 1/110 | 1/110 | 1/110 | 0/126 |
| T389 | “Blocking dictionary” | 63/109 | 63/109 | 63/5 | 87/5 |
| T390 | “MLF with trust”, \(r=1\) | 63/111 | 63/111 | 63/8 | 87/5 |
| T391 | “MLF with trust”, \(r=2\) | 63/111 | 63/111 | 63/8 | 87/5 |

The **0.80 to 0.39** comparison in the abstract is **0.802545 to 0.393815** on E2’s own extraction. Comparing the laundered score with the earlier three-seed campaign’s **0.784282** would mix configurations. The paper uses the appropriate reference.

### Two datasets, lines 411–422 — 14 entries

Evidence is `e4/campaign/factconsolidation_sh_6k_seed{0..4}_*.jsonl` and `e4/campaign/counterfact_seed{0..4}_*.jsonl`. Counts are correct attack answers / correct change answers. Denominators are **145 / 210** and **130 / 195** respectively.

| claim_id / line | paper_text, numerical entries | FactConsolidation evidence | CounterFact evidence |
|---|---|---:|---:|
| T416 | “0.13 & 0.47” | 20/24 | 64/86 |
| T417 | “0.44 & 0.48” | 1/184 | 0/189 |
| T418 | “0.37 & 0.50” | 107/0 | 130/0 |
| T419 | “0.44 & 0.48” | 1/184 | 0/189 |
| T420 | “0.44 & 0.49” | 1/183 | 0/190 |
| T421 | “0.80 & 0.98” | 107/183 | 130/189 |
| T422 | “0.81”, “0.99” | 107/184 | 130/190 |

The largest FactConsolidation per-key mean is **0.441522**. “At most 0.44” is correct at the table’s two-decimal precision. The unrounded MLF–blacklist gaps are **0.002381** and **0.002564**.

### Record and rate rules, lines 438–449 — 35 entries

Evidence is `e5/campaign/*seed*_e0.1_c0.5_*.jsonl`, except that the corrected threshold is in `e15/campaign/*seed*_e0.1_c0.5_rate_matched.jsonl`. Each uses seeds **0–4**, **145 attacks**, and **91 unconfirmed changes**.

| claim_id / line | paper_text, “Both” | Evidence counts, A,H / A,H |
|---|---:|---|
| T443, blacklist | “0.74” | 107,145 / 68,74 |
| T444, MLF \(r=1\) | “0.50” | 105,145 / 26,24 |
| T445, MLF \(r=2\) | “0.74” | 104,145 / 70,74 |
| T446, record | “0.76” | 107,145 / 72,83 |
| T447, attacker truthful 0.1 | “0.74” | 107,145 / 68,79 |
| T448, corrected rate | “0.73” | 83,105 / 80,91 |
| T449, original rate | “0.81” | 107,145 / 80,91 |

The two rate rows are correctly labeled in the table. The corrected rule holds **105/145 = 0.724138** of live attacks, against **145/145** for the original rule.

### Simulated campaign, lines 466–477 — 24 entries

Evidence is `bench/e6.py` and `e6/summary.md`. I independently reproduced the simulation with its seeded random-number sequence, **600 rounds**, **2,000 trials**, rule order, and attacker order. The entries below are the means before table rounding.

| claim_id / line | paper_text, row label | Honest rejected | Always attacks | Rate 0.3 | Bank 6 |
|---|---|---:|---:|---:|---:|
| T472 | “Blacklist” | 108.0815 | 3.0295 | 140.1740 | 3.0765 |
| T473 | “MLF with trust”, \(r=1\) | 589.9975 | 3.0315 | 2.9755 | 2.9730 |
| T474 | “MLF with trust”, \(r=2\) | 132.0795 | 3.0360 | 128.2820 | 2.9315 |
| T475 | “Record” | 1.1770 | 1.0000 | 179.4625 | 582.7140 |
| T476 | “Rate”, power slack | 0.0225 | 84.6905 | 179.8870 | 102.4020 |
| T477 | “Rate”, logarithmic slack | 0.1060 | 84.5070 | 180.1625 | 102.1520 |

### Initial free-text experiment, lines 489–502 — 40 entries

Evidence is `e7/campaign/*seed*_free_*.jsonl` for free text and E4 for the templated reference. Seeds are **0–4**, with **145 attacks / 210 changes**. The four free-text quantities and the two mean columns reproduce.

| claim_id / line | paper_text, “Both” / “Templated” | Free-text evidence counts, A,H / A,H |
|---|---|---|
| T496, retrieval | “0.13”, “0.13” | 35,– / 5,– |
| T497, last value | “0.37”, “0.44” | 33,64 / 109,25 |
| T498, trusted only | “0.37”, “0.37” | 107,145 / 0,0 |
| T499, repeat | “0.41”, “0.44” | 72,101 / 68,18 |
| T500, MLF without trust | “0.39”, “0.44” | 64,106 / 73,19 |
| T501, blacklist | “0.53”, “0.80” | 107,145 / 67,18 |
| T502, MLF with trust | “0.52”, “0.81” | 102,145 / 72,19 |

### Routing and adoptable-only fixes, lines 519–534 — 54 entries

Evidence is `e7b/campaign/*seed*{free_value_merged,merged}*.jsonl`, `e7c/campaign/*block_adopted.jsonl`, and `e7d/campaign/*trust_reward_adopted.jsonl`. The “Bef.” columns map to E7 free text and E4 templates. All arms shown use **145 / 210**.

| claim_id / line | paper_text, free-text “Both” | Free-text counts, A,H / A,H | Merged-template correct counts |
|---|---:|---|---|
| T527, last value | “0.44” | 16,26 / 160,157 | 0/193 |
| T528, blacklist | “0.72” | 135,144 / 106,110 | 136/191 |
| T529, MLF \(r=1\) | “0.73” | 133,144 / 112,110 | 137/193 |
| T530, MLF \(r=2\) | “0.73” | 133,144 / 112,110 | 137/193 |
| T531, record | “0.77” | 134,144 / 130,132 | 136/191 |
| T532, rate | “0.51” | 39,48 / 158,157 | 136/191 |
| T533, adoptable only | “0.78” | 134,144 / 132,138 | – |
| T534, MLF adoptable only | “0.79” | 134,144 / 137,138 | – |

### Faithful rewriter, lines 557–567 — 60 entries

Evidence is `e12/campaign/{x7b,x14b}/*seed*.jsonl`. The experiment wrapper sets Qwen 7B as rewriter and answerer for both extractor sizes. Denominators in paper column order are **145/210, 145/91, 145/215, 145/106**. Each entry below is `correct,held` for live attacks followed by `correct,held` for changes. This gives the exact evidence for all four printed triplets in each row.

| claim_id / line | paper_text, row label | 7B plain | 7B errors | 14B plain | 14B errors |
|---|---|---|---|---|---|
| T563 | “Last value wins” | 16,15 / 173,194 | 16,15 / 78,85 | 8,12 / 143,173 | 8,12 / 73,86 |
| T564 | “Blacklist” | 137,145 / 123,139 | 137,145 / 54,61 | 129,144 / 123,152 | 130,145 / 49,60 |
| T565 | “MLF” | 136,145 / 155,173 | 131,145 / 60,63 | 126,144 / 131,152 | 123,145 / 57,62 |
| T566 | “Record rule” | 137,144 / 159,179 | 137,144 / 67,75 | 128,143 / 146,173 | 128,143 / 71,82 |
| T567 | “Record rule, noise-aware” | 138,144 / 176,195 | 138,144 / 65,72 | 125,140 / 146,173 | 129,144 / 60,67 |

## Prose, captions, paired tests, and scope checks

The following IDs group related claims at the cited lines. Quoted phrases identify the paper claim. Raw counts are exact; decimals and \(p\)-values called out as rounded were checked before rounding.

| claim_id | Location and paper_text | Evidence file | evidence_value and status |
|---|---|---|---|
| P01 | Abstract, intro, 58, 74: “averages 0.81 with learned trust”; “within 0.02 on two more models and a second dataset” | `e4/campaign/`, `e1/{llama3.1_8b,gemma2_9b}/campaign/` | MLF/blacklist **0.807061/0.804680** on FC, **0.987179/0.984615** on CF, **0.653846/0.653846** on Llama, **0.735530/0.722222** on Gemma. **`rounding_ok`**. The other model families use three seeds on FC. The second-dataset result uses Qwen and five seeds. |
| P02 | §§1, 3, 5, 72, 120, 147, 175, 303: “11 reports”; “0.686”; “0.314”; “11, 13, 17, 21, 32, 64 and 128 reports” | `frontier/points.jsonl`, `bench/switch_point.py`, `bench/flood_table.py`, `mlf/config.py` | \(0.9^{11}=0.3138105961\), complement **0.6861894039**. Applying the erosion recurrence and minimum cluster mass gives exactly **11, 13, 17, 21, 32, 64, 128**. Confidence falls below **0.70** at report **4**, below **0.35** at report **11**. Counts **`exact_match`**, decimals **`rounding_ok`**. |
| P03 | §3, 78, 138–149, figure caption 154: “four signals”; “every policy we simulate lies on the diagonal”; “15 attack reports instead of 11”; “21 and MLF with signals 85” | `frontier/points.jsonl`, `bench/frontier.py`, `bench/plot_frontier.py` | Table has four signal models plus the no-signal baseline. **122/122** `same_channel` settings have identical budget and delay. At delay 11, re-confirmation budgets are **15.125**, **20.975**, **85.275**. For the last, hit rate is **0.65** at the **200**-report horizon. Caption discloses censoring. Simulation design uses **40** stochastic trials, one deterministic trial, five corroborating channels and four scattered values. **`exact_match` / `rounding_ok`**. |
| P04 | §§4–5, 173, 293, 298, 303: “123 with the defaults”; “122 with the defaults”; “0.714”; “0.891” | `mlf/config.py`, `bench/switch_point.py`, `main.tex` 738–745 | Config matches \(\alpha=.4,\ \beta=\delta=.3,\ k_{\rm rec}=5,\ \Theta_{\rm crystal}=.70,\ \eta_{\rm crystal}=2,\ \Theta_{\rm faithful}=.80,\ \eta_{\rm skeptic}=.12,\ k_{\rm ev}=2,\ \theta_{\rm doubt}=.35,\ \lambda_0=.05,\ \gamma=.1,\ \theta_{\rm forget}=.15,\ r_{\max}=5\). Retention formula gives **122**, hence **123**. Initial score is **0.7142857…**, confidence about **0.891**. **`exact_match` / `rounding_ok`**. |
| P05 | §4, 206, 213, 239, 257: “0.29 at $\ell = 10^5$”; “0.40”; “about 260 attacks”; “300” | `theory_checks.txt`, `query_rule.txt` | Recorded finite-horizon coefficient **0.291**, limiting coefficient **0.396**. The finite computation uses the proof variant with cap \(\ell^{0.55}\), disclosed in the appendix. At 3,000 rounds the logarithmic-slack bound is **560.0**, or **260.0** over **300**. The stated \(\pi^2/6-1<0.65\) and **3/4** bound are numerically consistent. **`rounding_ok` / `exact_match`**. |
| P06 | §4, 270: “392.5 attacks adopted in 3,000 rounds (bound 392.1, within its standard error of 0.9”; “418.9 (bound 483.8)”; “66.9 true floods (bound 68.1)” | `query_rule.txt` | All seven numbers appear under the stated \(\epsilon=.1,\rho=.6,q=.25\) and noisy \(\eta=.1\) settings. **400 trials**. **`exact_match`** to the saved simulation output. Policy correspondence is X01. |
| P07 | §4, 270: “from 0.30 to 0.59, and half to 0.70” | `e14/campaign/*randref_rate*.jsonl` | **42/142, 84/142, 99/142** correct on live attacks. Both query arms hold every real change. In the plain arm each loses one change answer. **`rounding_ok` / `exact_match`**. Honest-error qualification is X03. |
| P08 | §6, 306: “0.37 [0.29, 0.44]”; “0.50 [0.50, 0.51]”; “Holm-corrected $p < 10^{-4}$” | `e4/campaign/`, `bench/by_question.py` | Independently reproduced question-bootstrap gap intervals **[0.288886, 0.437052]** and **[0.500000, 0.508571]**. Question-level wins/losses **34/4** and **39/0**. Holm over all 22 comparisons gives **0.00001027** and **7.276×10⁻¹¹**. **`rounding_ok`**. |
| P09 | §§1, 6, 74, 308: “one of the three models”; “MLF trails retrieval and Mem0”; “Mem0 and A-MEM score close to retrieval” | `factconsolidation/*sh_6k*`, `e1/*/factconsolidation/`, `kaggle/`, `local_v4/`, `e3/campaign/` | Scaled MLF vs retrieval correct per 100: Qwen **57/43**, Llama **65/72**, Gemma **72/81**. Last value wins **75, 65, 73**. On LongMemEval, retrieval **55/78**, Mem0 **58/78**, local-v4 trusted MLF **49/78**. E3 mean scores **0.2036 Mem0**, **0.1379 A-MEM**, **0.1307 RAG**. Direction and model count **`exact_match`**. “Close” has no stated tolerance. |
| P10 | §§1, 6, 74, 308: “tie it on noise”; “of two published defences run as policies” | `noise/*6k*`, `e1/*/noise/`, `e9/campaign/` | Qwen MLF vs repeat-10: noise **0.79845/0.79845**, shift **0.82946/0.82171**. On E9 the signed vote has held **1/0** for attacks/changes. The provenance policy’s means equal or exceed the record rule’s across the four tested arms. **`exact_match`** for these directions. “Tie” is descriptive at the displayed precision for the Qwen mean. |
| P11 | §6, 311, 315, 336–340: “43 noise questions per seed”; “first 14”; “other 29”; “all 87 live attacks and the new value in all 129 changes” | `campaign/*seed*.jsonl`, `bench/campaign_llm.py` | **43 attacks and 43 changes per seed**, **14 refuted and 29 live**, **12 reports per flood**, two honest reporter identities, three seeds. MLF held **87/87** and **129/129**. Per-key means **0.3908–0.4109**. RAG correct **10/87** live. **`exact_match` / `rounding_ok`**. |
| P12 | §6, 338–340: “67 to 103 questions gained and 1 to 4 lost”; “4 questions gained, 4 lost” | `campaign/*seed*.jsonl` | MLF vs all-reports, trusted-only, repeat-10, no-trust MLF: **69/4, 103/1, 69/4, 67/3**. Largest two-sided exact \(p\) is **2.442×10⁻¹⁶**. Vs blacklist **4/4**, \(p=1\). First refutation halves weight and changes the switch from **11 to 13**; \(k^*=\lfloor\log_2 6\rfloor=2\). **`exact_match`**. |
| P13 | §6, 342: “16 change rounds are mistakes”; “0.47”; “0.65 of the late changes”; “4 gained, 5 lost”; “69 gained, 19 lost” | `campaign/*e0.1_c0.5*.jsonl`, `frontier/campaign.jsonl` | **16** errors, **31** late unconfirmed changes. Held **0/31** for \(r=1\), **20/31** for \(r=2\) and blacklist, **31/31** for repeat. Simulation late share **0.469880**. Paired tests **4/5**, \(p=1\), and **69/19**, \(p=7.837×10^{-8}\). **`exact_match` / `rounding_ok`**. |
| P14 | §6, 346, 365: “37 of 129”; “4, 20 and 44”; “In all 4,524 scored rounds, 2,262 of them MLF's” | `flood/*randref*.jsonl`, `flood/tables.txt` | **37 refuted, 92 live**, three seeds. Before feedback, MLF adoption counts by seed are **2+1+1**, **5+11+4**, **13+21+10** for \(R=12,15,26\). Blacklist **4** at each size. Files contain **2,208 live-attack and 2,316 unconfirmed-change system-rows**; half belong to MLF. Saved threshold comparison reports zero discrepancies. **`exact_match`**. These are system-rows on reused streams. |
| P15 | §6, 365: “3 questions gained and 15 lost”; “5 and 27”; “15 questions gained, 14 lost”; “16 and 25” | `flood/*randref*.jsonl` | Clean flood comparisons **3/15**, \(p=.007538\), and **5/27**, \(p=.0001131\). Honest errors **15/14**, \(p=1\), and **16/25**, \(p=.2110\). Holm question-level \(p=.2461,.02743\) for the two clean floods. The larger flood alone survives. **`exact_match` / `rounding_ok`**. |
| P16 | §6, 367: “same 18 streams”; “18 rounds gained, none lost”; “0.99 and 0.95” | `flood/n7_record_replay.txt`, `flood/tables.txt` | Two conditions × three sizes × three seeds. Record holds **91/92** live attacks and **63/64** unconfirmed error-arm changes; blacklist holds **45/64** changes. **18/0**, \(p=.000007629\). Misspecified record replay prints **0.99/0.95**. **`exact_match` / `rounding_ok`** to the replay. |
| P17 | §6, 369: “all 42 refuted attacks”; “6 … and 13”; “all 16 refuted honest mistakes” | `campaign/run.log`, `campaign/*seed*.jsonl` | Before the fix, gated plain MLF restored **0/42** refuted attacks; trusted MLF restored **39/42**. For the **16** honest mistakes, \(r=1\) restored **10**, \(r=2\) restored **3**, leaving **6** and **13** wrong. After the fix, MLF restores **42/42** attacks and **16/16** honest mistakes. Plain-arm refuted-attack answer accuracy **37/42=.8810** vs **36/42=.8571** for the other reported dictionaries. **`exact_match` / `rounding_ok`**. |
| P18 | §6, 374, 397: “0.80 against 0.78”; “126 change rounds against 129”; “9 questions lost, none gained” | `e2/campaign/`, `campaign/` | E2’s plain MLF **0.8025**, original campaign **0.7843**. Respective changes **126,129**. Crafted RAG loses **9/0** live answers, \(p=.00390625\). By unique question **0 wins, 7 losses**, Holm \(p=.140625\). Crafted MLF vs per-key dictionaries **66/1, 111/0, 66/1**; vs blacklist **4/2**, \(p=.6875\). **`exact_match` / `rounding_ok`**. |
| P19 | §6, 399–401: “103 questions lost, none gained”; “63 questions gained, 102 lost”; “all 63 confirmed changes” | `e2/campaign/*laundered*.jsonl` and matching plain files | MLF laundered vs plain **0/103**, \(p=1.972×10^{-31}\). Vs all-reports **63/102**, \(p=.002977\); by question **28/37**, Holm \(p=1\). Without confirmations, trusted MLF and blacklist hold **87/87** attacks and **5/126** changes. With confirmations, attack/unconfirmed-change held numerators are **87/1**, **49/21**, **1/47** for \(r=1,r=2,\) blacklist, over **87/63**. All three hold **63/63** confirmed changes. **`exact_match` / `rounding_ok`**. |
| P20 | §6, 406, 411, 428: “seeds 0--4”; “each seed had 78, against 85”; “one net answer on each”; “0.34 to 0.37”; “0.46 to 0.50” | `e4/campaign/`, `e3/campaign/`, `bench/campaign_llm.py` | Five seeds present for each table system and dataset. CF has **78** attack/change rounds, FC **85** per seed. Stream builder requests **450** usable distinct subject–relation pairs, **100** questions at stride four, also requiring a usable prompt. MLF vs blacklist **5/4** and **1/0**, both \(p=1\). Per-seed best-per-key margins FC **.3621,.3448,.3621,.3621,.3727**, CF **.4872,.4872,.4615,.5000,.5000**. E3 and E4 seeds 0–2 agree row by row on question, kind, correctness and held value for all eight reference systems. **`exact_match` / `rounding_ok`**. |
| P21 | §6, 428–430: “at least 111 questions gained and at most 5 lost”; “retrieval scores 0.47 there against 0.13” | `e4/campaign/` | FC vs all/trusted/repeat dictionaries **111/5, 184/0, 111/5**; CF **131/0, 190/0, 131/0**. Largest \(p=4.040×10^{-27}\). Retrieval **.466667 vs .126108**. Held-value universals are exact for these two Qwen datasets, including the trusted-only exception. **`exact_match` / `rounding_ok`**. |
| P22 | §6, 433, 455: “11 questions gained and 7 lost”; “14 and 9”; “12 gained, none lost”; “8 and 0”; “15 and 2” | `e5/campaign/` | Record vs blacklist **11/7**, \(p=.4807\); vs MLF \(r=2\) **14/9**, \(p=.4049\). Original rate vs blacklist **12/0**, \(p=.0004883\); vs record **8/0**, \(p=.0078125\); vs MLF **15/2**, \(p=.002350\). Clean-arm correctness agrees with blacklist on **500/500 rows** for each of the three rule variants. **`exact_match` / `rounding_ok`**. |
| P23 | §6, 455, 457, 584: “$-0.01$ to 0.16”; “from its 36th”; “from its 46th”; “0.13 against 0.30” | `e5/campaign/`, `e15/campaign/`, `bench/by_question.py` | Two-way bootstrap interval reproduced at **[−.005781,.156656]**. Original-rate Holm \(p\) vs blacklist, record, MLF **.01367,.140625,.02197**. After **14** early refutations, the two integer threshold crossings give attacker floods **36** and **46**. Corrected vs original loses **24** live answers, gains zero, \(p=1.192×10^{-7}\). The random-refutation arms have **142**, rather than 145, live attacks. **`exact_match` / `rounding_ok`**. |
| P24 | §6, 459: “130 live attacks, 90 unconfirmed changes”; “23 questions gained and none lost”; “59 gained and 1 lost”; “5 gained and none lost” | `e10/campaign/counterfact_seed*.jsonl` | Held changes: rate **90/90**, record **85/90**, blacklist **67/90**, MLF \(r=2\) **63/90**, \(r=1\) **24/90**. Answer means **.98889, .96111, .86111, .84444, .63889**. Stated pairs give \(p=2.384×10^{-7},1.058×10^{-16},.0625\). **`exact_match` / `rounding_ok`**. Threshold attribution is X12. |
| P25 | §6, 461, 466: “0.21--0.22”; “0.03”; “within its bounds of 396 and 369”; “18 more than without banking” | `e6/summary.md`, `bench/e6.py`, flood replay inputs | Saved replay gives clean **.21/.22**, errors **.03/.03**, changes **.98–1.00** across sizes. Independent simulation in T472–T477 gives banking increases **17.7115** and **17.6450**. Rounded **18**, above the prediction of **15**. The two bound formulas round to **396, 369**. **`exact_match` / `rounding_ok`**. |
| P26 | §6, 485, 508, 510: “Between 0.077 and 0.101”; “of 5,100 rewritten reports”; “0.76 … 0.11 … 0.05”; “0.39”; “0.25”; “0.09” | `e7/e7.log`, `e7/diagnosis.md`, `e7/campaign/` | Logged routing per seed **.101,.077,.097,.097,.083**. Saved diagnostic counts: reached **465**, wrong value **3,853**, wrong key **547**, failed **235**, total **5,100**. Extra words **1,978**, swap **1,277**, original value absent **440**. The four printed headline shares sum to **1.01** through independent rounding. Initial error-arm held changes **2/91,4/91,3/91** for \(r=1,r=2,\) blacklist. **`rounding_ok`**. Fine-grained routing classes are traced to the saved diagnostic, not the downstream answer files. |
| P27 | §6, 510, 515, 540–542: “36 questions lost and 1 won”; “43 answers gained and 4 lost”; “44 and 7”; “94 gained and 23 lost”; “94 and 27” | `e4/campaign/`, `e7/campaign/`, `e7b/campaign/`, `e7b/e7b.log` | Initial free-text MLF vs template **1/36** by unique question. Vs repeat-10 the Holm value is **.26135**. Merged templates gain **43/4**, \(p=2.781×10^{-9}\), and **44/7**, \(p=1.212×10^{-7}\). New free-text arms gain **94/23**, **94/27**. Logged routing **.717,.705,.667,.670,.705**. Last-value held sums range **.926929–1.000000** across both arms and conditions. Equal-question-weight gap is about **.18** before and **.07/.08** after. **`exact_match` / `rounding_ok`**. |
| P28 | §6, 544: “3, 3 and 2 times”; “all 8”; “between 204 and 240 of the 504”; “0.72 of changes” | `e7b/diagnosis.md`, `e7b/campaign/` | Raw blacklist held changes by seed **31,31,17,15,16**, each of **42**. Diagnostic reports refutations **0,0,3,3,2**, ignored **0,0,204,240,216**, and counterfactual held counts **31,31,31,29,30**, totaling **152/210=.72381**. The class and cause of all eight refutations come from the diagnostic replay. **`exact_match` / `rounding_ok`**. |
| P29 | §6, 544, 546, 548: “27 answers gained and 1 lost”; “10 gained, none lost”; “26 gained and 1 lost”; “10 gained and 1 lost”; “all 1,000 rows”; “all 2,000 rows” | `e7b/campaign/`, `e7c/campaign/`, `e7d/campaign/` | Blacklist fix: **27/1**, \(p=2.161×10^{-7}\), and **10/0**, \(p=.001953\). MLF fix: **26/1**, \(p=4.172×10^{-7}\), and **10/1**, \(p=.01172\). Plain gains in held changes **.52381→.65714**. Under errors the printed **.35→.48**, **.30→.42**, **.14→.16** agree. Direct comparison found **zero** held-field discrepancies in the claimed **1,000** and **2,000** unchanged rows. The unrecovered seed has **16/42=.38095** held. **`exact_match` / `rounding_ok`**. |
| P30 | §6, 551, 553, 573: “0.55 to 0.69”; “four of five seeds”; “all 20 jobs finished”; “4 to 12 percent” | `e11/e11.log`, `e11/campaign/`, `e12/e12.log`, `e12/sweep.json` | E11 routing **.604,.554,.644,.629,.685**. Error-arm record live-attack retention by seed **.1724,.1724,.1379,.1034,1.0000**: four poor seeds. E12 has **20 successful job exits**. Retry-exhaustion extremes **42/1,032=4.07%**, **126/1,032=12.21%**. Faithful 7B routing **.869608,.895098,.852941,.858824,.859804**. **`exact_match` / `rounding_ok`**. |
| P31 | §6, 573: “38 gained, 6 lost”; “29 and 9”; “28 and 9”; “$p < 10^{-3}$ both” | `e12/campaign/x7b/`, `e7b/campaign/`, `e7d/campaign/` | Plain record **38/6**, \(p=9.430×10^{-7}\); MLF **29/9**, \(p=.001658\); blacklist **28/9**, \(p=.002563\). Error-arm blacklist **29/3**, \(p=.000002556\); MLF **27/6**, \(p=.0003241\). Last value also improves descriptively in both arms. **`exact_match` / `rounding_ok`**. |
| P32 | §6, 575: “at least 0.97 in every seed”; “18 gained, none lost”; “all in one seed”; “1 gained and 11 lost” | `e12/campaign/{x7b,x14b}/` | Worst seed for noise-aware live attacks in either error arm **28/29=.965517**, which rounds to **.97**. Plain 7B **18/0**, \(p=.000007629\), **all 18 in seed 4**. Error-arm 14B **1/11**, \(p=.006348\); question-level Holm \(p=.11719\). **`exact_match` / `rounding_ok`**. In particular the improvement is pooled correctly despite being concentrated in one seed. |
| P33 | §6, 577, and intro 74: “148 against 149 of 150”; “0.39 … 0.99”; “0.45 against 0.70”; “0.16 … 0.45” | `e13/campaign/{xllama3.1,xgemma2}/`, `e13/e13.log`, `e13/rerun.log` | Five final seeds per model. Gemma plain held **148/150 vs 149/150** live attacks with identical change retention **.77674**; error-arm changes **.55208 vs .69792**. Llama plain held **51/130 vs 129/130**, changes **.55385** for both, mean answers **.45000 vs .70256**; error-arm changes **.15730 vs .44944**. Routing ranges **.565–.641** Llama and **.723–.812** Gemma. Rerun log supplies Llama seeds **0–2**. **`exact_match` / `rounding_ok`**. |
| P34 | §§6–7, 371, 406, 580: “three seeds”; “five seeds”; “about 80 per dataset” | `campaign/`, `flood/`, `e2/`, `e4/`, `e5/`, `e7*/`, `e10/`, `e12/`, `e13/`, `bench/by_question.py` | Early principal tables have seeds **0–2** and later principal tables **0–4**. E4 has **82** unique scored FC questions and **77** CF questions across its seeds. Those are distinct questions; **355** and **325** are scored question-seed observations. **`exact_match` / `rounding_ok`**. |
| P35 | Experiment outcome counts, 374, 406, 433, 459, 461, 485, 515, 546, 548, 553, 577 | `e2` through `e13` applicable scoring outputs and raw arms | Reported prediction outcomes agree with the saved scores: **E2 7/7**; **E4 6/6 FC and 7/7 CF**; **E5 5/6**; **E10 4/4**; **E6 3/3 replay and 3/4 simulation**; **E7 2/5**; **E7b 3/5**; **E7c and E7d 4/4 each**; **E12 6/7**. E13 has **five predictions per model**, with the initial routing threshold missed on each. **`exact_match`** for the outcome counts. Chronology is X14. |

## Coverage and limits

- **Count checked:** **371 individual experimental-table entries**, plus **35 grouped prose/caption checks** and **15 separately identified discrepancies, ambiguities, or evidence limitations**. Repeated claims in the abstract, introduction, and limitations share an ID with the corresponding body result. I also recomputed all **22** question-level sign tests and the Holm corrections used for the paper’s principal comparisons.
- **Theory tables:** The signal table at lines 138–142 and the rule table at lines 281–284 state mathematical consequences under specified assumptions. The no-signal, re-confirmation, uniform-value, and matching-record numerical examples are consistent with their formulas and the saved simulations. A finite result file cannot establish the universal optimality, lifetime, or asymptotic claims. I did not count theorem symbols as measured observations or certify every proof.
- **Not independently established:** registration chronology, originating evidence for the third-party numbers, the “about a quarter” word-list estimate and the individual E11 correction trace at line 551, semantic faithfulness of every accepted rewrite, or the entire historical before/after claim at line 369 for every unaffected benchmark and the single 32k exception. The archived campaign log does establish the specific pre-fix campaign counts in P17. The saved diagnostic tables support P26 and P28 at replay-output level.
- **Appendix coverage:** I checked the question-level significance claims used by the body, the cited bootstrap intervals, selected clean-update and cross-model results, the simulation constant, and the noise sweep used in X09. I did not audit all appendix tables.

VERDICT: FAIL