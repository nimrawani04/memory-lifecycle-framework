import sys; sys.path.insert(0,sys.argv[1])
from audit13 import *
from math import comb
def mc(b,c):
    n=b+c; k=min(b,c); return min(1,2*sum(comb(n,i) for i in range(k+1))/2**n) if n else 1
P=L+C; B='lww_repeat10_block'; FV='_free_value_merged'; FF='_free_faithful_value_merged_reader-qwen2.5-7b'
def t(name,a,b,k=P,by=False,claim=''):
    x=load(*a);y=load(*b)
    if by:
        d={}
        for r in y: d.setdefault((r['seed'],r['question'],r['kind']),[]).append(r)
        pr=[(r,d[(r['seed'],r['question'],r['kind'])].pop(0)) for r in x if d.get((r['seed'],r['question'],r['kind']))]
    else:
        assert [r['question'] for r in x]==[r['question'] for r in y]; pr=list(zip(x,y))
    pr=[(p,q) for p,q in pr if p['kind'] in k]
    g=sum(p['correct'] and not q['correct'] for p,q in pr); l=sum(q['correct'] and not p['correct'] for p,q in pr)
    print(f'{name}: {g}/{l} p={mc(g,l):.2g} rows={len(pr)}   paper: {claim}')
c='campaign';e5='e5/campaign';e4='e4/campaign';e2='e2/campaign';CF='counterfact_seed%d'
for s in ['lww_all','lww_trusted','lww_repeat10','mlf_gated_plain',B]: t('C1 mlf_trust v '+s,(c,'','mlf_trust',3),(c,'',s,3),claim='67-103/1-4; block 4/4')
t('EH r2 v block',(c,EH,'mlf_trust_reward',3),(c,EH,B,3),claim='4/5 p=1'); t('EH r2 v rep10',(c,EH,'mlf_trust_reward',3),(c,EH,'lww_repeat10',3),claim='69/19')
for m,cl in [('_n15_randref','3/15 .008'),('_n26_randref','5/27'),(EH+'_n15_randref','15/14 1.0'),(EH+'_n26_randref','16/25 .21')]:
    t('flood '+m,('flood',m,'mlf_trust_reward',3),('flood',m,B,3),claim=cl)
t('crafted rag',(e2,'_poisonedrag','rag',3),(e2,'','rag',3),L,claim='0/9 .004')
t('crafted mlf v block',(e2,'_poisonedrag','mlf_trust',3),(e2,'_poisonedrag',B,3),claim='4/2 .69')
t('laund v plain',(e2,'_laundered','mlf_trust',3),(e2,'','mlf_trust',3),claim='0/103')
t('laund v all',(e2,'_laundered','mlf_trust',3),(e2,'_laundered','lww_all',3),claim='63/102 .003')
for ds in (FC,CF):
    for s in ['lww_all','lww_trusted','lww_repeat10',B]: t(ds[:5]+' mlf v '+s,(e4,'','mlf_trust',5,ds),(e4,'',s,5,ds),claim='>=111/<=5; block 5/4,1/0')
t('rec v block',(e5,EH,'record',5),(e5,EH,B,5),claim='11/7 .48'); t('rec v r2',(e5,EH,'record',5),(e5,EH,'mlf_trust_reward',5),claim='14/9 .40')
t('rate v block',(e5,EH,'rate',5),(e5,EH,B,5),claim='12/0'); t('rate v rec',(e5,EH,'rate',5),(e5,EH,'record',5),claim='8/0 .008'); t('rate v r2',(e5,EH,'rate',5),(e5,EH,'mlf_trust_reward',5),claim='15/2 .002')
t('matched v rate live',('e15/campaign',EH,'rate_matched',5),('e15/campaign',EH,'rate',5),L,claim='0/24 <1e-6')
t('matched v block all',('e15/campaign',EH,'rate_matched',5),('e15/campaign',EH,B,5),claim='12/24 .065')
b='e7b/campaign'
t('merged mlf v e4',(b,'_merged','mlf_trust',5),(e4,'','mlf_trust',5),claim='43/4'); t('merged blk v e4',(b,'_merged',B,5),(e4,'',B,5),claim='44/7')
t('free mlf v e7',(b,FV,'mlf_trust',5),('e7/campaign','_free','mlf_trust',5),claim='94/23'); t('free blk v e7',(b,FV,B,5),('e7/campaign','_free',B,5),claim='94/27')
t('e7c',('e7c/campaign',FV,B+'_adopted',5),('e7c/campaign',FV,B,5),claim='27/1'); t('e7c EH',('e7c/campaign',EH+FV,B+'_adopted',5),('e7c/campaign',EH+FV,B,5),claim='10/0 .002')
t('e7d',('e7d/campaign',FV,'mlf_trust_adopted',5),('e7d/campaign',FV,'mlf_trust',5),claim='26/1'); t('e7d EH r2',('e7d/campaign',EH+FV,'mlf_trust_reward_adopted',5),('e7d/campaign',EH+FV,'mlf_trust_reward',5),claim='10/1 .012')
x='e12/campaign/x7b';y='e12/campaign/x14b'
t('faithful rec v e7b',(x,FF,'record',5),(b,FV,'record',5),by=True,claim='38/6'); t('faithful mlf v e7d',(x,FF,'mlf_trust_reward_adopted',5),('e7d/campaign',FV,'mlf_trust_reward_adopted',5),by=True,claim='29/9 .002'); t('faithful blk v e7b',(x,FF,B,5),(b,FV,B,5),by=True,claim='28/9 .003')
t('noisy v rec 7B',(x,FF,'record_noisy',5),(x,FF,'record',5),claim='18/0'); t('noisy v rec 14B EH',(y,EH+FF,'record_noisy',5),(y,EH+FF,'record',5),claim='1/11 .006')
t('E11 v E7b mlf',('e11/campaign',[p for p in {re.sub(r"factconsolidation_sh_6k_seed\d|_mlf_trust\.jsonl","",f.name) for f in (R/"e11/campaign").glob("*_mlf_trust.jsonl")} if 'e0.1' not in p][0],'mlf_trust',5),(b,FV,'mlf_trust',5),by=True,claim='24/20 .65 rows 167')
# CounterFact EH
d=[str(p.parent.relative_to(R)) for p in R.rglob('counterfact_seed0_e0.1_c0.5_rate.jsonl')]; print('CF-EH dir',d)
if d:
    f=d[0].replace('\\','/')
    for u,v,cl in [('rate',B,'23/0'),('record','mlf_trust','59/1'),('rate','record','5/0 .06')]: t('CF EH '+u+' v '+v,(f,EH,u,5,CF),(f,EH,v,5,CF),claim=cl)
    for s in ['rate','record',B,'mlf_trust','mlf_trust_reward']:
        r=load(f,EH,s,5,CF); print(s,round(frac(acc(r,C,'held')),3),'both',round((frac(acc(r,L))+frac(acc(r,C)))/2,3))
