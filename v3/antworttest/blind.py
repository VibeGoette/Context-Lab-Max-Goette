from quelle import *
import sys
def items(model):
 t=load();data=get();x={json.loads(l)['sha']:json.loads(l)['text'] for p in O.glob(model+'*.jsonl') for l in p.read_text().splitlines() if l.endswith('}')}
 rng=random.Random(9384157 if model=='flan' else 768277)
 pairs=[]
 for i,j in chosen(data):
  order=['bm','local'];rng.shuffle(order)
  question=data[i]['specific_query_list'][j]
  pairs.append((i,j,order,question['query'],question['answer'],*[x.get(digest(t[i,j,k])) for k in order]))
 return pairs
def show(model,start,stop):
 for i,j,order,q,g,a,b in items(model)[start:stop]:
  if a is None or b is None:continue
  print(f'{i} Q {q}\nRef. {g}\nA {a!r}\nB {b!r}\n')
def report(model):
 import numpy as np
 data=items(model);path=P/(model+'_urteil.csv')
 ans=[]
 for r in csv.DictReader(open(path)):
  i=int(r['i']);mi,j,order,q,g,a,b=data[i];assert mi==i and a is not None and b is not None
  vals=dict(zip(order,[int(r['a']),int(r['b'])]))
  if a==b:assert r['a']==r['b']
  ans.append(dict(meeting=i,qid=j,**vals,reason=r['reason']))
 assert len({r['meeting'] for r in ans})==len(ans)
 with open(O/(model+'_rubrik.csv'),'w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=ans[0]);w.writeheader();w.writerows(ans)
 d=np.array([[r['bm'],r['local']] for r in ans])
 delta=d[:,1]-d[:,0];ix=np.random.default_rng(20261215).integers(len(d),size=(10000,len(d)))
 print(model,len(d),'mean',d.mean(0),'sum',d.sum(0),'full',np.sum(d==2,0),'none',np.sum(d==0,0),'won lost tied',sum(delta>0),sum(delta<0),sum(delta==0),'CI',np.quantile(delta[ix].mean(1),[.025,.975]))
if __name__=='__main__':
 model=sys.argv[1]
 if len(sys.argv)>2:show(model,int(sys.argv[2]),int(sys.argv[3]))
 else:report(model)
