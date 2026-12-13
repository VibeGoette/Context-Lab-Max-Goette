"""Exploratory lexical diagnostic. Gold terms enter scoring only."""
from quelle import *
from collections import Counter
import numpy as np,sys
def terms(s):return set(re.findall(r'[a-z0-9]+',s.lower()))
def run(m):
 data=get();tasks=load()
 score={(int(r['i']),int(r['q']),r['method']):r for r in csv.DictReader(open(O/(m+'.csv')))}
 gens={json.loads(l)['sha']:json.loads(l)['text'] for name in (['clean','flan'] if m=='clean' else [m]) for p in O.glob(name+'*.jsonl') for l in p.read_text().splitlines()}
 out=[]
 for i,rec in enumerate(data):
  turns=[terms(t['content']) for t in rec['meeting_transcripts']];df=Counter(w for t in turns for w in t)
  for j,q in enumerate(rec['specific_query_list']):
   if (i,j,'bm') not in score:continue
   ref=terms(q['answer'])-terms(q['query'])
   rare={w for w in ref if (len(w)>=4 or w.isdigit()) and 0<df[w]<=max(1,.02*len(turns))}
   if not rare:continue
   d=dict(i=i,q=j,n=len(rare))
   for key in ['bm','local']:
    a=score[i,j,key];tt=tasks[i,j,key]
    if m=='clean':
     from putzen import clean
     tt=clean(tt)
    article=terms(tt['passage']);gen=terms(gens[a['digest']])
    d[key]=len(rare&article);d[key+'_used']=len(rare&article&gen)
    d[key+'_all']=len(rare&gen);d[key+'_hit']=int(a['hits'])
   out.append(d)
 with open(O/(m+'_woerter.csv'),'w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=out[0]);w.writeheader();w.writerows(out)
 for subset in ('all','more'):
  vals=[r for r in out if subset=='all' or r['local_hit']>r['bm_hit']]
  _,u,c=np.unique([r['i'] for r in vals],return_inverse=True,return_counts=True)
  ix=np.random.default_rng(20261215).integers(len(c),size=(10000,len(c)))
  print(m,subset,len(vals),'terms',sum(r['n'] for r in vals))
  for k in ('','_used','_all'):
   a,b=[np.array([r[x+k]/r['n'] for r in vals]) for x in ('bm','local')]
   diff=(b-a);total=np.eye(len(c))[u].T@diff
   print(k,'mean',round(a.mean()*100,2),round(b.mean()*100,2),'CI',np.quantile(total[ix].sum(1)/c[ix].sum(1)*100,[.025,.975]),'delta',round(100*diff.mean(),3),'won tied lost',sum(diff>0),sum(diff==0),sum(diff<0))
if __name__=='__main__':run(sys.argv[1])
