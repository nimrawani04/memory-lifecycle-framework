import sys; sys.path.insert(0,sys.argv[1])
import audit13 as A
from audit13 import *
def pr(r,k=C):  # acc, held for live & change
    f=lambda ks,x: frac(acc(r,ks,x))
    return f(L,'correct'),f(L,'held'),f(k,'correct'),f(k,'held')
def mean(a,b): return (a+b)/2
B='lww_repeat10_block'
# T1 campaign
late={}
for ln,s in zip([322,323,324,325,326,328,329,330],['rag','lww_all','lww_trusted','lww_repeat10','mlf_gated_plain',B,'mlf_trust','mlf_trust_reward']):
    a=pr(load('campaign','',s,3)); v=[a[0],a[1],a[2],a[3],mean(a[0],a[2])]
    if s in('rag','lww_all','lww_trusted'): v+=[None,None]
    else:
        r=load('campaign',EH,s,3); x=pr(r)
        # late: unconfirmed changes in second half of rounds
        q=[z for z in r if z['kind']=='change' and z['round']>=43]
        late[s]=len(q); v+=[x[0],x[1],sum(z['correct'] for z in q)/len(q),sum(z['held'] for z in q)/len(q)]
    cmp(ln,cells(ln),v,s)
print('late n',late)
# flood
for ln,m in zip([353,354,355,357,358,359],['_randref','_n15_randref','_n26_randref']*2):
    m=(EH if ln>356 else '')+m; v=[]
    for s in [B,'mlf_trust','mlf_trust_reward']:
        a=pr(load('flood',m,s,3)); v+=[a[1],a[3]]
    cmp(ln,cells(ln)[:6],v,m)
# E2
for ln,s in zip(range(384,392),['rag','lww_all','lww_trusted','lww_repeat10','mlf_gated_plain',B,'mlf_trust','mlf_trust_reward']):
    v=[]
    for m in ['','_poisonedrag','_laundered']:
        a=pr(load('e2/campaign',m,s,3)); v.append(mean(a[0],a[2]))
    v+=[a[1]] if a[1] is None else [a[1],a[3]]
    cmp(ln,cells(ln),v,s)
# E4
for ln,s in zip(range(416,423),['rag','lww_all','lww_trusted','lww_repeat10','mlf_gated_plain',B,'mlf_trust']):
    v=[]
    for ds in [FC,'counterfact_seed%d']:
        a=pr(load('e4/campaign','',s,5,ds)); v.append(mean(a[0],a[2]))
    cmp(ln,cells(ln),v,s)
# E5
for ln,(f,s) in zip(range(443,450),[('e5',B),('e5','mlf_trust'),('e5','mlf_trust_reward'),('e5','record'),('e5','record_0.9'),('e15','rate_matched'),('e5','rate')]):
    a=pr(load(f+'/campaign',EH,s,5)); sh=cells(ln)[-5:]; cmp(ln,sh,[*a,mean(a[0],a[2])],s)
# E7
for ln,s in zip(range(496,503),['rag','lww_all','lww_trusted','lww_repeat10','mlf_gated_plain',B,'mlf_trust']):
    a=pr(load('e7/campaign','_free',s,5)); b=pr(load('e4/campaign','',s,5)); cmp(ln,cells(ln),[*a,mean(a[0],a[2]),mean(b[0],b[2])],s)
# routing
FV='_free_value_merged'
def both(f,m,s): a=pr(load(f,m,s,5)); return mean(a[0],a[2])
for ln,f,s in [(527,'e7b','lww_all'),(528,'e7b',B),(529,'e7b','mlf_trust'),(530,'e7b','mlf_trust_reward'),(531,'e7b','record'),(532,'e7b','rate'),(533,'e7c',B+'_adopted'),(534,'e7d','mlf_trust_adopted')]:
    a=pr(load(f+'/campaign',FV,s,5)); v=[*a,mean(a[0],a[2])]
    v+=[both('e7/campaign','_free',s)] if ln<531 else [None]
    v+=[both('e7b/campaign','_merged',s)] if ln<533 else [None]
    v+=[both('e4/campaign','',s)] if ln<531 else [None]
    cmp(ln,cells(ln),v,s)
a=pr(load('e7d/campaign',FV,'mlf_trust_reward_adopted',5)); print('E7d r=2',a)
# faithful
for ln,s in zip(range(563,568),['lww_all',B,'mlf_trust_reward_adopted','record','record_noisy']):
    v=[]
    for x in ['x7b','x14b']:
        for e in ['',EH]:
            a=pr(load('e12/campaign/'+x,e+'_free_faithful_value_merged_reader-qwen2.5-7b',s,5)); v+=[a[1],a[3],mean(a[0],a[2])]
    cmp(ln,cells(ln),v,s)
print('entries',A.n,'bad',A.bad)
# E13 prose
for x,rr in [('xgemma2','gemma2-9b'),('xllama3.1','llama3.1-8b')]:
    for e in ['',EH]:
        for s in ['lww_all',B,'mlf_trust_reward_adopted','record','record_noisy']:
            r=load('e13/campaign/'+x,e+'_free_faithful_value_merged_reader-'+rr,s,5); a=pr(r); print(x,e or 'plain',s,'live held %.3f (%s) chg held %.3f both %.3f'%(a[1],acc(r,L,'held'),a[3],mean(a[0],a[2])))
# every per-key policy, every arm, FC
print('per-key max both, by arm:')
import glob,collections
g=collections.defaultdict(list)
for p in R.glob('e*/campaign/**/factconsolidation_sh_6k_seed*'):
    m=re.match(r'factconsolidation_sh_6k_seed\d_?(.*?)_?(lww_all|lww_repeat10|lww_trusted|mlf_gated_plain|signed_vote|rag)\.jsonl',p.name)
    if m: g[(str(p.parent.relative_to(R)),m[1],m[2])]+= [json.loads(l) for l in open(p,encoding='utf-8')]
for k,r in sorted(g.items()):
    a=pr(r); b=mean(a[0],a[2])
    if b>0.4449: print(k,round(b,3))
