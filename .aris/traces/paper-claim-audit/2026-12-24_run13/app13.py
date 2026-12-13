import sys; sys.path.insert(0,sys.argv[1])
import audit13 as A
from audit13 import *
def pr(r,k=C):
    f=lambda ks,x: frac(acc(r,ks,x)); return f(L,'correct'),f(L,'held'),f(k,'correct'),f(k,'held')
def both(f,m,s,n): a=pr(load(f,m,s,n)); return (a[0]+a[2])/2
def one(f,m,s): return frac(acc([json.loads(l) for l in open(R/f/f'{m}_{s}.jsonl',encoding='utf-8')],K)) 
B='lww_repeat10_block'; M=['e1/llama3.1_8b/','e1/gemma2_9b/','']
for ln,s in zip(range(1360,1367),['rag','lww_all','lww_trusted','lww_repeat10','mlf_gated_plain',B,'mlf_trust']): cmp(ln,cells(ln),[both(m+'campaign','',s,3) for m in M],s)
def latefrac(m,s):
    q=[z for z in load(m+'campaign',EH,s,3) if z['kind']=='change']; mx=max(z['round'] for z in load(m+'campaign',EH,s,3) if z.get('round') is not None)
    h=(mx+1)/2; q=[z for z in q if z['round']>=h]; return sum(z['held'] for z in q)/len(q),len(q)
for ln,s in zip([1369,1370,1371],['lww_repeat10','mlf_trust','mlf_trust_reward']):
    v=[latefrac(m,s) for m in M]; print(ln,v); cmp(ln,cells(ln),[x[0] for x in v],s)
for ln,s in zip(range(1374,1379),['rag','lww_all','lww_trusted','lww_repeat10','mlf_gated_plain']):
    v=[]
    for m in M:
        try: r=load(m+'noise','_n1_s12'.replace('',''),s,3,'factconsolidation_sh_6k'+'_n1_s12_seed%d') if 0 else [json.loads(l) for i in range(3) for l in open(R/(m+'noise')/f'factconsolidation_sh_6k_n1_s12_seed{i}_{s}.jsonl',encoding='utf-8')]
        except FileNotFoundError as e: v.append(None); print('missing',e.filename); continue
        k={x['kind'] for x in r}; v.append(frac(acc(r,[x for x in k if x in('noise','shift')])))
    cmp(ln,cells(ln),v,s) if None not in v else print(ln,cells(ln),v)
for ln,h,s in [(1381,'sh','rag'),(1382,'sh','last_value_wins'),(1383,'sh','mlf_scaled'),(1386,'mh','rag'),(1387,'mh','last_value_wins'),(1388,'mh','mlf_scaled')]:
    v=[]
    for m in M:
        p=R/(m+'factconsolidation')/f'factconsolidation_{h}_6k_{s}.jsonl'
        v.append(None if not p.exists() else (lambda r:sum(bool(x['correct']) for x in r)/len(r))([json.loads(l) for l in open(p,encoding='utf-8')]))
    print(ln,cells(ln),v)
# reader
q='_reader-qwen2.5-32b'
for ln,s in zip(range(1414,1421),['rag','lww_all',B,'mlf_trust','mlf_trust_reward','record','rate']):
    v=[both('e8/campaign',q,s,3),both('e5/campaign' if s in('record','rate') else 'e4/campaign','',s,3),both('e8/campaign',EH+q,s,3),both('e5/campaign',EH,s,3) if ln>1415 else None]
    cmp(ln,cells(ln),v,s)
for ln,s in [(1441,'rag'),(1442,'lww_all'),(1443,'mlf_trust'),(1444,'mem0'),(1445,'amem')]:
    a=pr(load('e3/campaign','',s,3)); cmp(ln,cells(ln),[a[0],a[2],(a[0]+a[2])/2],s)
for ln,s in zip(range(1468,1472),['signed_vote','provenance',B,'record']):
    v=[]
    for m in ['',EH,'_free_value_merged',EH+'_free_value_merged']: a=pr(load('e9/campaign',m,s,5)); v+=[a[1],a[3],(a[0]+a[2])/2]
    cmp(ln,cells(ln),v,s)
print('appendix entries',A.n,'bad',A.bad)
