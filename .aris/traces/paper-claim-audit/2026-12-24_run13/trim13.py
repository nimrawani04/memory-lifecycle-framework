b=open('main.tex','rb').read(); assert b==open('publish/main.tex','rb').read()
t=b.decode('utf-8')
E=[
("if they are refuted in time and its reports and confirmations are capped, but an attacker","if refuted in time and with its reports and confirmations capped, but an attacker"),
("On an LLM pipeline the per-key policies stayed on the diagonal and learned provenance left it, as the theory says, though several of our numerical predictions failed; attackers who write through honest channels, and reports that miss their key, remain open.",
 "On an LLM pipeline per-key policies stayed on the diagonal and learned provenance left it, though several numerical predictions failed; attackers who write through honest channels, and reports that miss their key, remain open."),
("any further signal helps by at most the total variation distance it creates between the two report streams. Only signals","any further signal helps by at most the total variation distance between the report streams. Only signals"),
("(0.48 with free-text reports or merged keys)","(0.48 with free text or merged keys)"),
(" At the threshold Theorem~\\ref{thm:minimax} asks for, it loses to the blacklist on live attacks.\r\n\r\n\\emph{The threshold was not the theorem's.}","\r\n\r\n\\emph{The threshold was not the theorem's.}"),
]
for a,c in E:
    assert t.count(a)==1,(t.count(a),a); t=t.replace(a,c)
n=t.encode(); assert n.count(b'\r\n')==b.count(b'\r\n')
for f in('main.tex','publish/main.tex'): open(f,'wb').write(n)
