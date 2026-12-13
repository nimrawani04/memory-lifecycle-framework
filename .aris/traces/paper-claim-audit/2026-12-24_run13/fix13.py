p='main.tex'; b=open(p,'rb').read(); assert b==open('publish/main.tex','rb').read()
t=b.decode('utf-8')
E=[
(r"test learned provenance separately: the per-key policies we ran average at most 0.44 over attacked and changed facts of FactConsolidation, while", r"test learned provenance separately: in the main campaign, on FactConsolidation, the per-key policies we ran average at most 0.44 over attacked and changed facts, while"),
(r"in attack campaigns, where one attacker floods key after key, every per-key policy we ran averages at most 0.44 over attacks and changes, as expected", r"in the main attack campaign, where one attacker floods key after key, every per-key policy we ran averages at most 0.44 over attacks and changes (0.48 with free-text reports or merged keys), as expected"),
(r"we wrote the design and predictions of every campaign before it ran", r"we wrote the design and predictions of every campaign on the pipeline before it ran"),
("each event\\'s authenticity","each event's authenticity"),
(r"A record bounds the expected false beliefs one channel forms alone, but an attacker", r"A record bounds the expected false beliefs one channel forms alone, if they are refuted in time and its reports and confirmations are capped, but an attacker"),
(r"On an LLM pipeline the theory's predictions held; attackers", r"On an LLM pipeline the per-key policies stayed on the diagonal and learned provenance left it, as the theory says, though several of our numerical predictions failed; attackers"),
(r"steps and is removed $T_{\text{garbage}}$ steps later.", r"steps and is removed at most $T_{\text{garbage}}$ steps later."),
(r"exactly one of four cases applies", r"exactly one of five cases applies"),
(r"If a belief's confidence remains below $\theta_{\text{garbage}}$ for more than $T_{\text{garbage}}$ steps, the", r"If a belief has been doubted for $T_{\text{garbage}}$ consecutive steps and its confidence is below $\theta_{\text{garbage}}$, the"),
(r"at that threshold the rule loses to the blacklist (Section~\ref{sec:rules_llm})", r"at that threshold the rule loses to the blacklist on live attacks (Section~\ref{sec:rules_llm})"),
(r"on a newer Ollama and with that one reply capped at 256 tokens (a valid", r"on a newer Ollama and with relation-pick replies capped at 256 tokens (a valid"),
(r"were committed relative to its results. Where", r"were committed relative to its results. It leaves out the first simulations, among them the campaign of Appendix~\ref{sec:sim_campaign}: their predictions were written before the runs but not committed before them. Where"),
]
for a,c in E:
    assert t.count(a)==1,(t.count(a),a); t=t.replace(a,c)
n=t.encode('utf-8'); assert n.count(b'\r\n')==b.count(b'\r\n')
for f in (p,'publish/main.tex'): open(f,'wb').write(n)
print('ok',len(E))
