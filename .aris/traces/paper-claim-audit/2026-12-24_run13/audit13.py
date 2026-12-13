"""Independent recomputation for claim audit run 13. Does not import the project's scorers."""
import json,glob,re,sys
from math import comb
from pathlib import Path
R=Path('MLF/bench/results'); TEX=open('main.tex',encoding='utf-8').read().split('\n')
FC='factconsolidation_sh_6k_seed%d'; EH='_e0.1_c0.5'
def load(folder,mid,sys_,seeds,ds=FC):
    out=[]
    for s in range(seeds):
        p=R/folder/((ds%s)+mid+'_'+sys_+'.jsonl')
        for l in open(p,encoding='utf-8'):
            r=json.loads(l); r['seed']=s; out.append(r)
    return out
def rd(x): # both half-even/half-up tolerated
    return x
def acc(rows,kinds,f='correct'):
    v=[r[f] for r in rows if r['kind'] in kinds]
    return None if not v or v[0] is None else (sum(map(bool,v)),len(v))
def frac(t): return None if t is None else t[0]/t[1]
bad=0;n=0
def cmp(line,shown,vals,tag):
    global bad,n
    for i,(a,b) in enumerate(zip(shown,vals)):
        if a is None and b is None: continue
        n+=1
        if a is None or b is None or abs(float(a)-b)>0.5*10**-len(a.split('.')[1])+1e-9:
            bad+=1; print('MISMATCH',line,tag,i,a,b)
    if len(shown)!=len(vals): bad+=1; print('LEN',line,tag,shown,vals)
def cells(ln):
    t=TEX[ln-1]; t=t[t.index('&'):]; t=re.sub(r'\\textbf\{([^}]*)\}',r'\1',t)
    return [None if x=='--' else x for x in re.findall(r'(?<![\w.])\d+\.\d+|--',t)]
L,C,U=['attack_live'],['change'],['change_unconfirmed']
def kinds(rows):
    d={}
    for r in rows: d[r['kind']]=d.get(r['kind'],0)+1
    return d
if __name__=='__main__':
    for a in [('campaign','',3),('campaign',EH,3),('e5/campaign',EH,5),('flood',EH+'_randref',3),('e2/campaign','_e0.0_c0.5_laundered',3)]:
        print(a,kinds(load(a[0],a[1],'mlf_trust',a[2])))
    print(json.dumps({k:v for k,v in load('campaign',EH,'mlf_trust',1)[0].items() if k!='context'})[:400])
