from daten import *
from train import read
import csv,sys
from scipy.special import ndtr
O=P/'resultate'
def Z(a):
 return (a-a.mean(axis=-1,keepdims=True))/np.maximum(a.std(axis=-1,keepdims=True),1e-8)
def embedding(w,x):
 def rms(x):return x/np.sqrt((x*x).mean(1,keepdims=True)+1e-7)
 a=rms(x@w[0]);y=(a*.5*(1+np.tanh(.7978845608028654*(a+.044715*a**3))))@w[1]
 return y/np.maximum(np.linalg.norm(y,axis=1,keepdims=True),1e-8)
def bm25(rows,queries):
 df=Counter(k for row in rows for k in row);n=len(rows)
 length=np.array([sum(r.values()) for r in rows])
 den=1.2*(.25+.75*length/max(length.mean(),1e-9))
 scores=np.zeros((len(queries),n))
 for qi,q in enumerate(queries):
  for k in q:
   if not df[k]:continue
   tf=np.array([r[k] for r in rows]);scores[qi]+=np.log((n+1)/(df[k]+.5))*(tf*2.2)/(tf+den)
 return scores
def choose(levels,recursive):
 cand=None;nodes=0
 for s in (levels[::-1] if recursive else levels[:1]):
  if cand is None:cand=np.arange(len(s))
  else:cand=np.sort(np.array([4*i+j for i in cand for j in range(4) if 4*i+j<len(s)]))
  nodes+=len(cand)
  cand=cand[np.argsort(-s[cand],kind='stable')[:4]]
 assert len(set(cand))==4
 return cand,nodes
def level_blocks(rows):
 a=[rows]
 while len(a[-1])>8:
  b=a[-1];a.append([sum(b[i:i+4],Counter()) for i in range(0,len(b),4)])
 return a
def per_meeting(m,questions,idf):
 pos,blocks=split(m);n=len(blocks);levels=level_blocks(blocks)
 query=[Counter(content(words(q))) for q,a in questions]
 qx=features(query,idf);tx=[features(rows,idf) for rows in levels]
 bm=[Z(bm25(rows,query)) for rows in levels]
 full=np.concatenate([qx,*tx]);offsets=np.cumsum([len(qx)]+[len(x) for x in tx])
 scores={}
 for seed in SEEDS:
  for key in ('random','jepa','init','lb'):
   y=embedding(read(key,seed),full)
   scores[seed,key]=[y[:len(qx)]@y[start:end].T for start,end in zip(offsets,offsets[1:])]
 who=np.repeat(np.array([' '+' '.join(words(a))+' ' for a,b in m],object),np.diff(pos))
 for j,(q,spans) in enumerate(questions):
  gold=np.zeros(n*B,bool)
  for a,b in spans:
   a,b=int(a),int(b);assert 0<=a<=b<len(m);gold[pos[a]:pos[b+1]]=1
  assert gold.any()
  hits=gold.reshape(n,B).sum(1)
  qt=' '+' '.join(words(q))+' '
  found={z for z in set(who) if z.strip() and z in qt}
  match=np.zeros(n*B,float);match[:len(who)]=[z in found for z in who]
  spr=Z(match.reshape(n,B).mean(1))
  base=[z[j] for z in bm];u=base[0];nei=(np.r_[0,u[:-1]]+np.r_[u[1:],0])/2
  out={}
  def add(name,seed,vals,tree=False):
   ids,nodes=choose(vals,tree);c=hits[ids].sum()
   out[name,seed]=(int(c),float(c/512),float(c/gold.sum()),int(c==0),nodes,' '.join(map(str,ids)))
  add('bm',0,base);add('bm_tree',0,base,True)
  add('oracle',0,[hits.astype(float)])
  for a in [0,.25,.5,1,2]:
   for b in [0,.25,.5,1]:
    if PHASE=='val' or (a==A and b in [0,C]):add('s%g_n%g'%(a,b),0,[u+a*spr+b*nei])
  if PHASE=='test':
   add('speaker',0,[u+A*spr]);add('local',0,[u+A*spr+C*nei]);add('shuffle',0,[u+A*np.roll(spr,n//2)+C*nei])
   add('near',0,[u+C*nei])
  for (seed,key),mm in scores.items():
   dense=[s[j].astype(float) for s in mm]
   comb=[b+.25*Z(s) for s,b in zip(dense,base)]
   add(key,seed,dense);add(key+'_tree',seed,dense,True)
   add(key+'_mix',seed,comb);add(key+'_mix_tree',seed,comb,True)
  yield (j,len(who),int(gold.sum()),int(bool(match.any()))),out
def run():
 global A,C
 if PHASE=='test':
  A,C=json.load(open(P/'parameter.json'))
  for l in open(P/'freeze.sha256'):
   h,f=l.strip().split('  ');assert hashlib.sha256((P/f).read_bytes()).hexdigest()==h,f
 idf,_=corpus();dom=json.load(open(P/'domains.json'));vals={}
 with open(O/(PHASE+'.csv'),'w') as f:
  w=csv.writer(f);w.writerow(['meeting','domain','qid','words','gold','speaker','model','seed','hits','precision','recall','miss','nodes','windows'])
  for i,(m,q) in enumerate(get(PHASE)):
   for meta,out in per_meeting(m,q,idf):
    for (name,seed),r in out.items():
     vals.setdefault(name,[]).append(r[1]);w.writerow([i,dom[i] if PHASE=='test' else 'val',*meta,name,seed,*r])
 mean={k:float(np.mean(z)) for k,z in vals.items()}
 if PHASE=='val':
  A=max([0,.25,.5,1,2],key=lambda a:mean['s%g_n0'%a])
  C=max([0,.25,.5,1],key=lambda b:mean['s%g_n%g'%(A,b)])
  print('weights',A,C);(P/'parameter.json').write_text(json.dumps([A,C]))
 print({k:round(z,4) for k,z in mean.items()})
if __name__=='__main__':
 PHASE=sys.argv[1];assert PHASE in ('val','test');run()
