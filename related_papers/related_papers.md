# Related papers for the Memory Lifecycle Framework (MLF)

Generated as a standalone literature corpus for:

> **Closed-Loop Memory Lifecycles for LLM Agents: Sigmoidal Crystallization, Graded Belief Revision, and Stability Guards**

The corpus contains **120 related records**. It is organized by how each work relates to MLF: long-term agent memory, retrieval and context extension, neural/cognitive memory, continual learning, factuality and belief revision, and emerging 2025--2026 memory systems. The first seven papers below are the direct baselines and context references already discussed in `main.tex`; the remaining records broaden the comparison set. DOI and arXiv links are included where available. PDFs that have an arXiv identifier are downloaded into `related_papers/pdfs/`.

## Direct baselines already discussed in the paper

1. **MemoryBank: Enhancing Large Language Models with Long-Term Memory** — Zhong et al., AAAI 2024. Ebbinghaus-inspired decay and reinforcement for long-term LLM memory. [DOI](https://doi.org/10.1609/aaai.v38i17.29946)
2. **RecMem: Recurrence-based Memory Consolidation for Efficient and Effective Long-Running LLM Agents** — Dai et al., Findings of ACL 2026. Recurrence-triggered consolidation. [DOI](https://doi.org/10.18653/v1/2026.findings-acl.1619)
3. **Agentic Memory: Learning Unified Long-Term and Short-Term Memory Management for Large Language Model Agents** — Yu et al., ACL 2026. Learned memory-operation policy. [DOI](https://doi.org/10.18653/v1/2026.acl-long.981)
4. **A-MEM: Agentic Memory for LLM Agents** — Xu et al., NeurIPS 2025. Associative, evolving memory records. [DOI](https://doi.org/10.52202/085713-0593)
5. **TRUSTMEM: Learning Trustworthy Memory Consolidation for LLM Agents with Long-Term Memory** — Yang et al., arXiv 2026. Verification of memory transitions. [arXiv](https://arxiv.org/abs/2606.25161)
6. **Augmenting Language Models with Long-Term Memory (LONGMEM)** — Wang et al., NeurIPS 2023. Retriever-reader architecture for external long-term context. [DOI](https://doi.org/10.52202/075280-3259)
7. **Memory Matters: The Need to Improve Long-Term Memory in LLM-Agents** — Hatalis et al., AAAI Symposium Series 2024. Survey of agent-memory requirements. [DOI](https://doi.org/10.1609/aaaiss.v2i1.27688)

## 1. Long-term agent memory, reflection, and agent architectures

8. **MemGPT: Towards LLMs as Operating Systems** — Packer et al., 2023. Virtualized working and archival memory. [arXiv](https://arxiv.org/abs/2310.08560)
9. **Generative Agents: Interactive Simulacra of Human Behavior** — Park et al., UIST 2023. Memory stream, reflection, and retrieval. [DOI](https://doi.org/10.1145/3586183.3606763)
10. **Reflexion: Language Agents with Verbal Reinforcement Learning** — Shinn et al., NeurIPS 2023. Verbal episodic reflection used as memory. [arXiv](https://arxiv.org/abs/2303.11366)
11. **Voyager: An Open-Ended Embodied Agent with Large Language Models** — Wang et al., 2023. Lifelong skill and experience accumulation. [arXiv](https://arxiv.org/abs/2305.16291)
12. **ReAct: Synergizing Reasoning and Acting in Language Models** — Yao et al., ICLR 2023. Interleaved reasoning and tool interaction. [arXiv](https://arxiv.org/abs/2210.03629)
13. **Tree of Thoughts: Deliberate Problem Solving with Large Language Models** — Yao et al., NeurIPS 2023. Search over intermediate reasoning states. [arXiv](https://arxiv.org/abs/2305.10601)
14. **Language Agent Tree Search Unifies Reasoning, Acting, and Planning in Language Models** — Zhou et al., 2023. Search-based long-horizon agent control. [arXiv](https://arxiv.org/abs/2310.04406)
15. **Self-Refine: Iterative Refinement with Self-Feedback** — Madaan et al., NeurIPS 2023. Self-generated critique and revision loop. [arXiv](https://arxiv.org/abs/2303.17651)
16. **CRITIC: Large Language Models Can Self-Correct with Tool-Interactive Critiquing** — Gou et al., ICLR 2024. External verification before revision. [arXiv](https://arxiv.org/abs/2305.11738)
17. **Toolformer: Language Models Can Teach Themselves to Use Tools** — Schick et al., NeurIPS 2023. Tool calls as external information access. [arXiv](https://arxiv.org/abs/2302.04761)
18. **A Survey on the Memory Mechanism of Large Language Model Based Agents** — Zhang et al., 2024. Taxonomy of memory forms and operations. [arXiv](https://arxiv.org/abs/2404.13501)
19. **Evaluating the Long-Term Memory of Large Language Models** — Jia et al., Findings of ACL 2025. Long-term memory evaluation. [DOI](https://doi.org/10.18653/v1/2025.findings-acl.1014)
20. **Evaluating Very Long-Term Conversational Memory of LLM Agents** — Maharana et al., ACL 2024. LoCoMo benchmark and long-dialogue evaluation. [DOI](https://doi.org/10.18653/v1/2024.acl-long.747)
21. **AgentBench: Evaluating LLMs as Agents** — Liu et al., ICLR 2024. Multi-environment agent evaluation. [arXiv](https://arxiv.org/abs/2308.03688)
22. **Zep: A Temporal Knowledge Graph Architecture for Agent Memory** — Rasmussen et al., 2025. Temporal graph memory and provenance. [arXiv](https://arxiv.org/abs/2501.13956)
23. **Mem0: Building Production-Ready AI Agents with Scalable Long-Term Memory** — Chhikara et al., 2025. Production-oriented persistent memory. [arXiv](https://arxiv.org/abs/2504.19413)
24. **HippoRAG: Neurobiologically Inspired Long-Term Memory for Large Language Models** — Gutiérrez et al., NeurIPS 2024. Graph retrieval inspired by hippocampal indexing. [DOI](https://doi.org/10.52202/079017-1902)
25. **τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains** — Yao et al., 2024. Stateful agent interaction benchmark. [arXiv](https://arxiv.org/abs/2406.12045)
26. **AutoGen: Enabling Next-Gen LLM Applications via Multi-Agent Conversation** — Wu et al., 2023. Conversational multi-agent orchestration. [arXiv](https://arxiv.org/abs/2308.08155)
27. **MetaGPT: Meta Programming for Multi-Agent Collaborative Framework** — Hong et al., ICLR 2024. Structured roles and shared artifacts. [arXiv](https://arxiv.org/abs/2308.00352)
28. **ChatDev: Communicative Agents for Software Development** — Qian et al., ACL 2024. Multi-agent task memory and collaboration. [arXiv](https://arxiv.org/abs/2307.07924)
29. **CAMEL: Communicative Agents for Mind Exploration of Large Scale Language Model Society** — Li et al., 2023. Role-playing agent communication. [arXiv](https://arxiv.org/abs/2303.17760)
30. **AgentVerse: Facilitating Multi-Agent Collaboration and Exploring Emergent Behaviors** — Chen et al., 2023. Agent collaboration framework. [arXiv](https://arxiv.org/abs/2308.10848)

## 2. Retrieval, external memory, and long-context modeling

31. **Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks** — Lewis et al., NeurIPS 2020. Foundational parametric/non-parametric memory combination. [arXiv](https://arxiv.org/abs/2005.11401)
32. **REALM: Retrieval-Augmented Language Model Pre-Training** — Guu et al., ICML 2020. Learned retrieval during pretraining. [arXiv](https://arxiv.org/abs/2002.08909)
33. **Latent Retrieval for Weakly Supervised Open Domain Question Answering** — Lee et al., ACL 2019. ORQA latent retrieval. [arXiv](https://arxiv.org/abs/1906.00300)
34. **Dense Passage Retrieval for Open-Domain Question Answering** — Karpukhin et al., EMNLP 2020. Dense semantic retrieval. [arXiv](https://arxiv.org/abs/2004.04906)
35. **Leveraging Passage Retrieval with Generative Models for Open Domain Question Answering** — Izacard and Grave, ICLR 2021. Fusion-in-Decoder retrieval. [arXiv](https://arxiv.org/abs/2007.01282)
36. **Improving Language Models by Retrieving from Trillions of Tokens** — Borgeaud et al., TMLR 2022. RETRO retrieval-augmented transformer. [arXiv](https://arxiv.org/abs/2112.04426)
37. **Atlas: Few-Shot Learning with Retrieval Augmented Language Models** — Izacard et al., JMLR 2023. Retrieval-augmented few-shot learning. [arXiv](https://arxiv.org/abs/2208.03299)
38. **Memorizing Transformers** — Wu et al., ICLR 2022. External key-value memory for transformers. [arXiv](https://arxiv.org/abs/2203.08913)
39. **Generalization through Memorization: Nearest Neighbor Language Models** — Khandelwal et al., ICLR 2020. kNN external language-model memory. [arXiv](https://arxiv.org/abs/1911.00172)
40. **Transformer-XL: Attentive Language Models beyond a Fixed-Length Context** — Dai et al., ACL 2019. Segment-level recurrence. [arXiv](https://arxiv.org/abs/1901.02860)
41. **Compressive Transformers for Long-Range Sequence Modelling** — Rae et al., ICLR 2020. Compressed historical activations. [arXiv](https://arxiv.org/abs/1911.05507)
42. **Recurrent Memory Transformer** — Bulatov et al., 2022. Recurrent memory tokens for long context. [arXiv](https://arxiv.org/abs/2207.06881)
43. **Longformer: The Long-Document Transformer** — Beltagy et al., 2020. Sparse attention for long documents. [arXiv](https://arxiv.org/abs/2004.05150)
44. **Big Bird: Transformers for Longer Sequences** — Zaheer et al., NeurIPS 2020. Block-sparse attention. [arXiv](https://arxiv.org/abs/2007.14062)
45. **LongNet: Scaling Transformers to 1,000,000,000 Tokens** — Ding et al., 2023. Dilated attention for extreme context. [arXiv](https://arxiv.org/abs/2307.02486)
46. **Mamba: Linear-Time Sequence Modeling with Selective State Spaces** — Gu and Dao, ICLR 2024. Selective state-space sequence memory. [arXiv](https://arxiv.org/abs/2312.00752)
47. **Leave No Context Behind: Efficient Infinite Context Transformers with Infini-Attention** — Munkhdalai et al., 2024. Compressive attention memory. [arXiv](https://arxiv.org/abs/2404.07143)
48. **Efficient Streaming Language Models with Attention Sinks** — Xiao et al., ICLR 2024. Streaming-context retention. [arXiv](https://arxiv.org/abs/2309.17453)
49. **Landmark Attention: Random-Access Infinite Context Length for Transformers** — Mohtashami and Jaggi, 2023. Random-access long context. [arXiv](https://arxiv.org/abs/2305.16300)
50. **Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection** — Asai et al., ICLR 2024. Retrieval decision and self-critique tokens. [arXiv](https://arxiv.org/abs/2310.11511)
51. **Active Retrieval Augmented Generation** — Jiang et al., EMNLP 2023. Retrieval triggered by generation uncertainty. [arXiv](https://arxiv.org/abs/2305.06983)
52. **Corrective Retrieval Augmented Generation** — Yan et al., 2024. Retrieval-quality correction. [arXiv](https://arxiv.org/abs/2401.15884)
53. **RAGAs: Automated Evaluation of Retrieval Augmented Generation** — Es et al., EACL 2024. RAG evaluation metrics. [DOI](https://doi.org/10.18653/v1/2024.eacl-demo.16)
54. **ARES: An Automated Evaluation Framework for Retrieval-Augmented Generation Systems** — Saad-Falcon et al., 2024. Reference-free RAG evaluation. [arXiv](https://arxiv.org/abs/2311.09476)
55. **REPLUG: Retrieval-Augmented Black-Box Language Models** — Shi et al., NAACL 2024. Black-box retrieval augmentation. [arXiv](https://arxiv.org/abs/2301.12652)
56. **Precise Zero-Shot Dense Retrieval without Relevance Labels** — Gao et al., ACL 2023. HyDE hypothetical-document retrieval. [arXiv](https://arxiv.org/abs/2212.10496)
57. **Query2doc: Query Expansion with Large Language Models** — Wang et al., EMNLP 2023. LLM-generated retrieval expansion. [arXiv](https://arxiv.org/abs/2303.07678)
58. **From Local to Global: A Graph RAG Approach to Query-Focused Summarization** — Edge et al., 2024. Graph-based global retrieval. [arXiv](https://arxiv.org/abs/2404.16130)
59. **LightRAG: Simple and Fast Retrieval-Augmented Generation** — Guo et al., Findings of EMNLP 2025. Graph and vector retrieval. [DOI](https://doi.org/10.18653/v1/2025.findings-emnlp.568)
60. **Lost in the Middle: How Language Models Use Long Contexts** — Liu et al., TACL 2024. Positional degradation in long context. [arXiv](https://arxiv.org/abs/2307.03172)

## 3. Neural and cognitive memory foundations

61. **Neural Turing Machines** — Graves, Wayne, and Danihelka, 2014. Differentiable external memory. [arXiv](https://arxiv.org/abs/1410.5401)
62. **Hybrid Computing Using a Neural Network with Dynamic External Memory** — Graves et al., Nature 2016. Differentiable Neural Computer. [DOI](https://doi.org/10.1038/nature20101)
63. **Memory Networks** — Weston, Chopra, and Bordes, 2014. Explicit read/write memory for QA. [arXiv](https://arxiv.org/abs/1410.3916)
64. **End-To-End Memory Networks** — Sukhbaatar et al., NeurIPS 2015. End-to-end differentiable memory hops. [arXiv](https://arxiv.org/abs/1503.08895)
65. **Key-Value Memory Networks for Directly Reading Documents** — Miller et al., EMNLP 2016. Key-value semantic memory. [arXiv](https://arxiv.org/abs/1606.03126)
66. **Ask Me Anything: Dynamic Memory Networks for Natural Language Processing** — Kumar et al., ICLR 2016. Iterative attention and episodic memory. [arXiv](https://arxiv.org/abs/1506.07285)
67. **Neural Episodic Control** — Pritzel et al., ICML 2017. Fast episodic value memory. [arXiv](https://arxiv.org/abs/1703.01988)
68. **Neural Map: Structured Memory for Deep Reinforcement Learning** — Parisotto and Salakhutdinov, 2018. Spatially structured external memory. [arXiv](https://arxiv.org/abs/1702.08360)
69. **Why There Are Complementary Learning Systems in the Hippocampus and Neocortex** — McClelland, McNaughton, and O'Reilly, Psychological Review 1995. Episodic/semantic consolidation theory. [DOI](https://doi.org/10.1037/0033-295X.102.3.419)
70. **Retrograde Amnesia and Memory Consolidation: A Neurobiological Perspective** — Squire and Alvarez, Current Opinion in Neurobiology 1995. Systems-consolidation theory.
71. **The Organization of Recent and Remote Memories** — Frankland and Bontempi, Nature Reviews Neuroscience 2005. Memory transfer over time. [DOI](https://doi.org/10.1038/nrn1607)
72. **Schemas and Memory Consolidation** — Tse et al., Science 2007. Schema-guided consolidation. [DOI](https://doi.org/10.1126/science.1135935)
73. **What Learning Systems Do Intelligent Agents Need? Complementary Learning Systems Theory Updated** — Kumaran, Hassabis, and McClelland, Trends in Cognitive Sciences 2016. Modern complementary-learning account. [DOI](https://doi.org/10.1016/j.tics.2016.02.005)
74. **Can Sleep Protect Memories from Catastrophic Forgetting?** — van de Ven et al., eLife 2020. Consolidation and forgetting model. [DOI](https://doi.org/10.7554/eLife.51005)
75. **Brain-Inspired Replay for Continual Learning with Artificial Neural Networks** — Kudithipudi et al., Nature Communications 2020. Replay and memory consolidation. [DOI](https://doi.org/10.1038/s41467-020-17866-2)

## 4. Continual learning and catastrophic forgetting

76. **Catastrophic Interference in Connectionist Networks: The Sequential Learning Problem** — McCloskey and Cohen, 1989. Early formalization of sequential interference.
77. **An Empirical Investigation of Catastrophic Forgetting in Gradient-Based Neural Networks** — Goodfellow et al., 2013. Empirical analysis of catastrophic forgetting. [arXiv](https://arxiv.org/abs/1312.6211)
78. **Continual Learning through Synaptic Intelligence** — Zenke, Poole, and Ganguli, ICML 2017. Importance-weighted parameter protection. [arXiv](https://arxiv.org/abs/1703.04200)
79. **Memory Aware Synapses: Learning What (Not) to Forget** — Aljundi et al., ECCV 2018. Unsupervised parameter importance. [arXiv](https://arxiv.org/abs/1711.09601)
80. **Learning without Forgetting** — Li and Hoiem, ECCV 2016. Distillation-based retention. [arXiv](https://arxiv.org/abs/1606.09282)
81. **Gradient Episodic Memory for Continual Learning** — Lopez-Paz and Ranzato, NeurIPS 2017. Constraint-based episodic replay. [arXiv](https://arxiv.org/abs/1706.08840)
82. **Efficient Lifelong Learning with A-GEM** — Chaudhry et al., ICLR 2019. Averaged gradient episodic memory. [arXiv](https://arxiv.org/abs/1812.00420)
83. **iCaRL: Incremental Classifier and Representation Learning** — Rebuffi et al., CVPR 2017. Exemplars and class-incremental learning. [arXiv](https://arxiv.org/abs/1611.07725)
84. **Experience Replay for Continual Learning** — Rolnick et al., ICLR 2019. Replay buffer for continual learning. [arXiv](https://arxiv.org/abs/1811.11682)
85. **Online Continual Learning with Maximally Interfered Retrieval** — Aljundi et al., NeurIPS 2019. Retrieval prioritized by interference. [arXiv](https://arxiv.org/abs/1908.04742)
86. **Dark Experience for General Continual Learning: A Strong, Simple Baseline** — Buzzega et al., NeurIPS 2020. Logit replay and replay regularization. [arXiv](https://arxiv.org/abs/2004.07211)
87. **Overcoming Catastrophic Forgetting with Hard Attention to the Task** — Serra et al., PNAS 2018. Parameter isolation. [DOI](https://doi.org/10.1073/pnas.1611835114)
88. **PackNet: Adding Multiple Tasks to a Single Network by Iterative Pruning** — Mallya and Lazebnik, CVPR 2018. Pruning-based task isolation. [arXiv](https://arxiv.org/abs/1711.05769)
89. **Progress and Compress: A Scalable Framework for Continual Learning** — Schwarz et al., ICML 2018. Fast learning and slow consolidation. [arXiv](https://arxiv.org/abs/1805.06370)
90. **Variational Continual Learning** — Nguyen et al., ICLR 2018. Bayesian continual learning. [arXiv](https://arxiv.org/abs/1710.10628)
91. **Continual Lifelong Learning with Neural Networks: A Review** — Parisi et al., Neural Networks 2019. Continual-learning taxonomy. [DOI](https://doi.org/10.1016/j.neunet.2019.01.012)
92. **A Continual Learning Survey: Defying Forgetting in Classification Tasks** — De Lange et al., IEEE TPAMI 2022. Comprehensive continual-learning survey. [DOI](https://doi.org/10.1109/TPAMI.2021.3057446)
93. **Three Scenarios for Continual Learning** — van de Ven and Tolias, NeurIPS 2019. Task, domain, and class-incremental settings. [arXiv](https://arxiv.org/abs/1904.07734)

## 5. Factuality, contradiction detection, belief revision, and knowledge updates

94. **FEVER: A Large-Scale Dataset for Fact Extraction and Verification** — Thorne et al., NAACL 2018. Claim/evidence verification. [arXiv](https://arxiv.org/abs/1803.05355)
95. **SciFact: A Dataset for Scientific Claim Verification** — Wadden et al., EMNLP 2020. Scientific claim contradiction and entailment. [DOI](https://doi.org/10.18653/v1/2020.emnlp-main.609)
96. **Get Your Vitamin C! Robust Fact Verification with Contrastive Evidence Ranking** — Schuster et al., NAACL 2021. Robust evidence ranking. [DOI](https://doi.org/10.18653/v1/2021.naacl-main.52)
97. **TruthfulQA: Measuring How Models Mimic Human Falsehoods** — Lin, Hilton, and Evans, ACL 2022. Truthfulness and false-belief evaluation. [DOI](https://doi.org/10.18653/v1/2022.acl-long.229)
98. **FActScore: Fine-Grained Atomic Evaluation of Factual Precision in Long Form Text Generation** — Min et al., EMNLP 2023. Atomic factuality scoring. [DOI](https://doi.org/10.18653/v1/2023.emnlp-main.741)
99. **SelfCheckGPT: Zero-Resource Black-Box Hallucination Detection** — Manakul, Liusie, and Gales, EMNLP 2023. Sampling-based inconsistency detection. [arXiv](https://arxiv.org/abs/2303.08896)
100. **Detecting Hallucinations in Large Language Models Using Semantic Entropy** — Farquhar et al., Nature 2024. Uncertainty from semantic entropy. [DOI](https://doi.org/10.1038/s41586-024-07421-0)
101. **Chain-of-Verification Reduces Hallucination in Large Language Models** — Dhuliawala et al., ACL Findings 2024. Multi-step answer verification. [arXiv](https://arxiv.org/abs/2309.11495)
102. **RARR: Researching and Revising What Language Models Say, Using Language Models** — Gao et al., ACL 2023. Retrieval-supported revision. [arXiv](https://arxiv.org/abs/2210.08726)
103. **On the Difference between Updating a Knowledge Base and Revising It** — Katsuno and Mendelzon, KR 1991. Formal distinction between update and revision. [Proceedings](https://www.aaai.org/Papers/KR/1991/KR91-041.pdf)
104. **On the Logic of Iterated Belief Revision** — Darwiche and Pearl, Artificial Intelligence 1997. Iterated belief revision. [DOI](https://doi.org/10.1016/S0004-3702(96)00038-0)
105. **Locating and Editing Factual Associations in GPT** — Meng et al., NeurIPS 2022. ROME model editing. [arXiv](https://arxiv.org/abs/2202.05262)
106. **Mass-Editing Memory in a Transformer** — Meng et al., ICLR 2023. MEMIT multi-fact editing. [arXiv](https://arxiv.org/abs/2210.07229)
107. **Fast Model Editing at Scale** — Mitchell et al., ICLR 2022. MEND editing method. [arXiv](https://arxiv.org/abs/2110.11368)
108. **EasyEdit: An Easy-to-Use Knowledge Editing Framework for Large Language Models** — Wang et al., ACL 2024. Unified model-editing framework. [arXiv](https://arxiv.org/abs/2308.07269)
109. **LongBench: A Bilingual, Multitask Benchmark for Long Context Understanding** — Bai et al., ACL 2024. Long-context evaluation. [arXiv](https://arxiv.org/abs/2308.14508)
110. **On Calibration of Modern Neural Networks** — Guo et al., ICML 2017. Confidence calibration. [Proceedings](https://proceedings.mlr.press/v70/guo17a.html)

## 6. Emerging 2025--2026 memory systems and conflict-aware work

111. **Preference-Aware Memory Update for Long-Term LLM Agents** — Sun, Zhang, and Zeng, Findings of ACL 2026. Preference-sensitive memory update. [DOI](https://doi.org/10.18653/v1/2026.findings-acl.38)
112. **PACMI: Provenance-Aware Cascading Memory Invalidation for Long-Term LLM Agents** — Wang et al., 2026. Provenance graph and cascading invalidation. [DOI](https://doi.org/10.2139/ssrn.7480138)
113. **HiGMem: A Hierarchical and LLM-Guided Memory System for Long-Term Conversational Agents** — Cao, He, and Tan, Findings of ACL 2026. Hierarchical conversational memory. [DOI](https://doi.org/10.18653/v1/2026.findings-acl.1690)
114. **H-MEM: Hierarchical Memory for High-Efficiency Long-Term Reasoning in LLM Agents** — Sun, Zeng, and Zhang, EACL 2026. Hierarchical long-term reasoning memory. [DOI](https://doi.org/10.18653/v1/2026.eacl-long.15)
115. **RICO-Mem: Conflict-Aware Memory Management for Long-Term LLM Agents** — Chen et al., 2026. Conflict-aware memory management. [DOI](https://doi.org/10.1109/ccsb71176.2026.11716419)
116. **HeLa-Mem: Hebbian Learning and Associative Memory for LLM Agents** — Zhu et al., ACL 2026. Associative memory updates. [DOI](https://doi.org/10.18653/v1/2026.acl-long.625)
117. **MemOS: An Operating System for Memory-Augmented Generation in Large Language Models** — 2025. Memory operating-system abstraction. [arXiv](https://arxiv.org/abs/2505.22101)
118. **MemLong: Memory-Augmented Retrieval for Long Text Modeling** — 2024. Long-text memory retrieval. [arXiv](https://arxiv.org/abs/2408.16967)
119. **Long-Term Memory for Large Language Models Through Topic-Based Vector Database** — Zhang et al., IALP 2023. Topic-organized vector memory. [DOI](https://doi.org/10.1109/ialp61005.2023.10337079)
120. **MemConflict: Evaluating Long-Term Memory Systems Under Memory Conflicts** — 2026. Conflict-focused long-term memory evaluation. [arXiv](https://arxiv.org/abs/2605.20926)

## Corpus notes

- The numbered list contains **120 records** including the direct baselines and emerging records.
- **83 arXiv PDFs** were downloaded successfully into `related_papers/pdfs/`; DOI-only records remain linked above.
- The list intentionally separates peer-reviewed conference/journal papers from arXiv and SSRN records; publication status should be checked again before a submission.
- `main.tex` was not modified for this corpus. The downloadable PDF collection is confined to `related_papers/pdfs/`.
- An arXiv PDF may not be available for every DOI-only record. DOI-only records remain in this Markdown file as verified bibliographic targets and should be retrieved through the publisher or institutional access when full text is needed.
