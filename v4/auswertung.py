"""Recompute the evidence results using only derived positions and fixed selections."""
from belege import *
from statistics import mean
def score(ids,win):
 w=set(win);assert len(w)==4
 sizes=[b-a for a,b in ids];counts=[sum(j//128 in w for j in range(a,b)) for a,b in ids]
 full=sum(v==n for v,n in zip(counts,sizes))
 return dict(full=full,fraction=full/len(ids),none=float(full==0),all=float(full==len(ids)),tokens=sum(counts)/sum(sizes),partial=mean(n>0 for n in counts))
def ci(x,idx):
 u,inv,c=np.unique(idx,return_inverse=True,return_counts=True)
 rng=np.random.default_rng(41013);boot=rng.integers(len(c),size=(10000,len(c)))
 sums=np.bincount(inv,weights=x)
 b=sums[boot].sum(1)/c[boot].sum(1)
 lo,hi=np.quantile(b,[.025,.975])
 return dict(delta=np.mean(x),lo=lo,hi=hi,n=len(x),groups=len(c),win=sum(x>1e-10),loss=sum(x< -1e-10),group_win=sum(sums>1e-10),group_loss=sum(sums< -1e-10),equal_group=mean(sums/c),min_drop=min((sum(sums)-sums)/(len(x)-c)),max_drop=max((sum(sums)-sums)/(len(x)-c)))
def run():
 labels=defaultdict(list);allrows=defaultdict(dict);meta={};out=[]
 key=lambda r:(int(r['i']),int(r['q']))
 for r in rows(D/'positionen.csv'):labels[key(r)].append((int(r['start']),int(r['end'])))
 for r in rows(D/'fenster.csv'):
  k=key(r);meta[k]=r
  allrows[k][r['method']]=score(labels[k],map(int,r['windows'].split()))
 assert len(allrows)==243 and len(labels)==243
 for k,methods in allrows.items():
  methods['lb']={m:mean(methods[z][m] for z in ('lb17','lb31','lb53')) for m in methods['bm']}
  for n,s in methods.items():
   out.append(dict(i=k[0],q=k[1],domain=meta[k]['domain'],speaker=meta[k]['speaker'],method=n,ces=len(labels[k]),**s))
 table(O/'pro_frage.csv',out)
 totals=[];contrasts=[]
 for g in ['all','speaker_1','speaker_0','Academic','Product','Committee']:
  ks=[k for k in allrows if g=='all' or meta[k]['domain'].startswith(g) or g=='speaker_'+meta[k]['speaker']]
  assert len(ks)>1
  def vec(m,t):return np.array([allrows[k][m][t] for k in ks])
  for m in ('bm','speaker','near','lb','local','dense','rrf','shift'):
   totals.append(dict(group=g,method=m,n=len(ks),ces=sum(len(labels[k]) for k in ks),frac=vec(m,'fraction').mean(),full=vec(m,'full').sum(),none=vec(m,'none').sum(),all=vec(m,'all').sum(),tokens=vec(m,'tokens').mean(),partial=vec(m,'partial').mean()))
  comparisons=[('local','bm'),('dense','bm'),('rrf','local'),('rrf','dense'),('local','speaker'),('local','near'),('lb','bm'),('local','shift'),('dense','local'),('rrf','bm'),('speaker','bm')]
  for a,b in comparisons if g=='all' else [('local','bm'),('rrf','local')]:
   for t in (['fraction','none','tokens','all','partial'] if g=='all' else ['fraction','none']):
    x=vec(a,t)-vec(b,t)
    contrasts.append(dict(group=g,alt=a,base=b,target=t,**ci(x,[k[0] for k in ks])))
 table(O/'abruf.csv',totals);table(O/'vergleiche.csv',contrasts)
 if not (D/'qwen_rubrik.csv').is_file():
  print('Skipping the optional comparison with archived AI ratings.')
  return
 rub=rows(D/'qwen_rubrik.csv');qwen=[]
 for r in rub:
  k=int(r['meeting']),int(r['qid'])
  if k not in allrows:continue
  z=allrows[k]
  qwen.append(dict(i=k[0],q=k[1],grade_bm=r['bm'],grade_local=r['local'],bm=z['bm']['fraction'],local=z['local']['fraction'],delta=z['local']['fraction']-z['bm']['fraction'],grade=int(r['local'])-int(r['bm'])))
 table(O/'uebertrag.csv',qwen)
 print('Qwen',len(qwen),Counter((np.sign(r['delta']),np.sign(r['grade'])) for r in qwen))
if __name__=='__main__':run()
