"""Exploratory negative control. Reverse identical windows without changing their internal chronology."""
from quelle import *
import sys
def control():
 data=load()
 return {key:dict(v,passage='\n[...]\n'.join(reversed(v['passage'].split('\n[...]\n')))) for key,v in data.items() if v['subset'] and key[2] in ('bm','local')}
def run():
 from flan import model
 g=model(2);path=O/'reverse.jsonl'
 old={json.loads(l)['sha'] for l in path.open()} if path.exists() else set()
 with open(path,'a') as f:
  for v in control().values():
   h=digest(v)
   if h in old:continue
   ans,n,m=g(v);f.write(json.dumps(dict(sha=h,text=ans,n=n,m=m))+'\n');f.flush();old.add(h)
def assess():
 from bewerten import responses,embeds,unknown,write,rouge_scorer,np
 r=responses('reverse');reg=responses('flan')
 rev=control();t=load();a=get()
 refs={(i,j):a[i]['specific_query_list'][j]['answer'].strip() for i,j,k in rev}
 emb=embeds([*refs.values(),*[z['text'] for z in r.values()]])
 sc=rouge_scorer.RougeScorer(['rougeL'],use_stemmer=True)
 out=[]
 for (i,j,k),v in rev.items():
  g=refs[i,j];u=r[digest(v)];text=u['text'];original=reg[digest(t[i,j,k])]['text']
  assert sorted(t[i,j,k]['passage'].split('\n[...]\n'))==sorted(v['passage'].split('\n[...]\n'))
  out.append(dict(i=i,q=j,method=k,changed=int(original!=text),rougeL=100*sc.score(g,text)['rougeL'].fmeasure if not unknown(text) else 0.,cosine=emb[g]@emb[text] if not unknown(text) else 0.))
 write(O/'reverse.csv',out)
 for w in ['changed','rougeL','cosine']:
  x,y=[np.array([b[w] for b in out if b['method']==k]) for k in ('bm','local')]
  ids=np.random.default_rng(20261215).integers(len(x),size=(10000,len(x)))
  print(w,x.sum(),y.sum(),x.mean(),y.mean(),(y-x).mean(),np.quantile((y-x)[ids].mean(1),[.025,.975]))
if __name__=='__main__':
 if sys.argv[1]=='run':run()
 else:assess()
