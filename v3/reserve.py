from abruf import bm25, Z
from daten import *
import sys,csv
O=P/'resultate'
def test(splitname,variants):
 rows=[]
 for mid,(m,queries) in enumerate(get(splitname)):
  pos,blocks=split(m);n=len(blocks)
  bm=Z(bm25(blocks,[Counter(content(words(q))) for q,a in queries]))
  who=np.repeat(np.array([' '+' '.join(words(a))+' ' for a,b in m],object),np.diff(pos))
  uniq=set(who)
  for qi,(q,spans) in enumerate(queries):
   g=np.zeros(n*B,bool)
   for a,b in spans:g[pos[int(a)]:pos[int(b)+1]]=1
   assert g.any()
   t=g.reshape(n,B).sum(1)
   qt=' '+' '.join(words(q))+' '
   names={z for z in uniq if z.strip() and z in qt}
   a=np.zeros(n*B);a[:len(who)]=[z in names for z in who]
   u=bm[qi];sp=Z(a.reshape(n,B).mean(1));prior=u+2*sp
   smooth=prior+(np.r_[0,u[:-1]]+np.r_[u[1:],0])/2
   order=lambda v:np.argsort(-v,kind='stable')
   def reserve(k,dist):
    if k==-1:return list(order(u)[:4])
    ids=[]
    for j in order(prior):
     if len(ids)>=k:break
     if all(abs(j-h)>dist for h in ids):ids.append(j)
    for j in order(smooth):
     if len(ids)==4:break
     if j not in ids:ids.append(j)
    return ids
   for k,s in variants:
    ids=reserve(k,s);assert len(set(ids))==4
    h=sum(t[ids]);rows.append([mid,qi,k,s,int(h),h/512,int(h==0),h/g.sum(),' '.join(map(str,ids))])
 with open(O/('reserve_'+splitname+'.csv'),'w') as f:
  w=csv.writer(f);w.writerow(['meeting','qid','k','distance','hits','precision','miss','recall','windows']);w.writerows(rows)
 return rows
def stats(rows):
 variants=sorted(set((a[2],a[3]) for a in rows))
 return {v:np.array([[a[0],a[5],a[6],a[7]] for a in rows if (a[2],a[3])==v]) for v in variants}
def summarize(rows,variant):
 data=stats(rows);a=data[variant];b=data[0,0]
 for key,z in data.items():print(key,len(z),z[:,1:].mean(0),z[:,2].sum())
 assert np.array_equal(a[:,0],b[:,0])
 _,ic,cnt=np.unique(a[:,0],return_counts=True,return_inverse=True)
 sums=np.eye(len(cnt))[ic].T@(a[:,1:]-b[:,1:])
 idx=np.random.default_rng(20261214).integers(len(cnt),size=(10000,len(cnt)))
 pair=sums[idx].sum(1)/cnt[idx].sum(1)[:,None]
 out={'weights':variant,'diff':(a[:,1:]-b[:,1:]).mean(0).tolist(),'interval':np.quantile(pair,[.025,.975],axis=0).tolist(),'solved':int(sum(a[:,2]<b[:,2])),'lost':int(sum(a[:,2]>b[:,2]))}
 print(out);(O/'reserve_kontrast.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':
 if sys.argv[1]=='val':
  a=stats(test('val',[(0,0)]+[(k,s) for k in (1,2,3) for s in (0,1)]))
  for k,v in a.items(): print(k,v[:,1:].mean(0),sum(v[:,2]))
  pick=min([k for k in a if k[0]>0 and a[k][:,1].mean()>=a[0,0][:,1].mean()-.02],key=lambda k:(a[k][:,2].sum(),-a[k][:,1].mean(),k))
  (P/'wahl.json').write_text(json.dumps(pick));print(pick)
 elif sys.argv[1]=='train':
  for l in open(P/'freeze2.sha256'):
   h,f=l.strip().split('  ');assert hashlib.sha256((P/f).read_bytes()).hexdigest()==h,f
  v=tuple(json.load(open(P/'wahl.json')))
  summarize(test('train',[(-1,0),(4,0),(0,0),v]),v)
 elif sys.argv[1]=='offline':
  v=tuple(json.load(open(P/'wahl.json')))
  rows=[[int(r[k]) if k<5 else float(r[k]) for k in range(8)] for r in list(csv.reader(open(O/'reserve_train.csv')))[1:]];summarize(rows,v)
