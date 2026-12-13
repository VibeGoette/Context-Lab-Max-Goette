"""Recompute cluster intervals and secondary outcomes using only exported tables."""
from pathlib import Path
import numpy as np,csv,collections
P=Path(__file__).resolve().parent
O=P/'resultate'
def calculate():
 r=list(csv.DictReader(open(O/'test.csv')))
 meta={};m=collections.defaultdict(lambda:collections.defaultdict(list))
 for row in r:
  k=int(row['meeting']),int(row['qid']);meta[k]=row
  idx=list(map(int,row['windows'].split()))
  assert len(set(idx))==len(idx)==4 and min(idx)>=0 and max(idx)*128<int(row['words'])
  assert abs(float(row['precision'])-int(row['hits'])/512)<1e-8
  assert abs(float(row['recall'])-int(row['hits'])/int(row['gold']))<1e-8
  m[row['model']][k].append([float(row[n]) for n in ('precision','recall','miss','nodes')])
 keys=sorted(meta);assert len(keys)==244
 scores={name:np.array([np.mean(data[k],axis=0) for k in keys]) for name,data in m.items()}
 for key in scores:assert (scores[key][:,0]<=scores['oracle'][:,0]+1e-8).all()
 with open(O/'gruppen.csv','w') as f,open(O/'kontraste.csv','w') as g:
  w=csv.writer(f);w.writerow(['group','meetings','n','method','precision','recall','miss','nodes','equal_meeting_precision'])
  v=csv.writer(g);v.writerow(['group','method','base','target','difference','p025','p975','better_sessions','worse_sessions','min_leave_one_out','max_leave_one_out'])
  for group in ('All','Product','Academic','Committee','Unscripted','Named','Other','Long','Short'):
   def inside(row):
    dom=row['domain']
    return group in ('All',dom,'Unscripted' if dom!='Product' else '', 'Named' if int(row['speaker']) else 'Other','Long' if int(row['words'])>7141 else 'Short')
   sel=np.array([inside(meta[k]) for k in keys]);ix=np.array([k[0] for k in keys])[sel]
   ids,ic,cnt=np.unique(ix,return_inverse=True,return_counts=True)
   mat=np.eye(len(ids))[ic].T
   rng=np.random.default_rng(20261213);samples=rng.integers(len(ids),size=(10000,len(ids)))
   denom=cnt[samples].sum(1)
   for method,arr in scores.items():
    ar=arr[sel];w.writerow([group,len(ids),len(ar),method,*ar.mean(0),np.mean((mat@ar[:,0])/cnt)])
   for method,base in [('lb_mix_tree','bm'),('local','bm'),('local','lb_mix_tree'),('local','near'),('local','speaker'),('local','shuffle'),('jepa','random'),('lb','jepa'),('lb','init'),('lb_mix_tree','jepa_mix_tree'),('lb_mix_tree','bm_tree'),('lb_mix_tree','lb_mix'),('near','bm'),('speaker','bm')]:
    a=(scores[method]-scores[base])[sel]
    for j,key in enumerate(['precision','recall','miss']):
     tot=mat@a[:,j];loo=(tot.sum()-tot)/(len(ar)-cnt)
     vals=tot[samples].sum(1)/denom
     v.writerow([group,method,base,key,a[:,j].mean(),*np.quantile(vals,[.025,.975]),sum(tot>1e-10),sum(tot< -1e-10),loo.min(),loo.max()])
 with open(O/'starts.csv','w') as f:
  w=csv.writer(f);w.writerow(['seed','method','precision','recall','miss'])
  for seed in ['17','31','53']:
   for name in ['random','jepa','init','lb','lb_mix_tree','jepa_mix_tree']:
    a=[row for row in r if row['model']==name and row['seed']==seed]
    w.writerow([seed,name,*[np.mean([float(row[k]) for row in a]) for k in ['precision','recall','miss']]])
if __name__=='__main__':calculate()
