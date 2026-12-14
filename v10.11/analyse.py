"""Numerical replay from the three archived score matrices."""
from pathlib import Path
import numpy as np, csv,json,sys
from fractions import Fraction
P=Path(__file__).resolve().parent
def z(x):return (x-x.mean())/max(x.std(),1e-8)
def local(v,s):
    u=z(v)
    return u+2*z(s/128)+(np.r_[0,u[:-1]]+np.r_[u[1:],0])/2
def order(x):return np.argsort(-x,kind='stable')
def fusion(x,y):
    # Exact rational arithmetic, tie by original block number.
    a=order(x).argsort()+61;b=order(y).argsort()+61
    score=[Fraction(1,int(s))+Fraction(1,int(t))for s,t in zip(a,b)]
    return sorted(range(len(a)),key=lambda i:-score[i])[:4]
def rank(b,e,s,other):
    l=local(b,s)
    return dict(bm=order(b)[:4],local=order(l)[:4],bge=order(e)[:4],mix=fusion(l,e),
        plain=fusion(b,e),dense_local=order(local(e,s))[:4],shift=fusion(l,other))
def save(f,rows):
    with (P/f).open('w',newline='')as o:
        w=csv.DictWriter(o,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def analyze(tag):
    with (P/'referenz.csv').open()as f:ref={(int(x['meeting']),int(x['qid']),x['model']):(x['windows'],int(x['hits'])) for x in csv.DictReader(f)}
    dom=json.loads((P/'domains.json').read_text())
    rows=[];hits=[];meta=[];checked=0;single=0
    with np.load(P/(tag+'.npz'))as w:
        for i in sorted(map(int,w.files)):
            bm,dense,sp,truth=w[str(i)];single+=len(bm)==1
            for j,(b,e,s,y)in enumerate(zip(bm,dense,sp,truth)):
                methods=rank(b,e,s,dense[(j+1)%len(bm)])
                meta.append((i,j,int(y.sum()),int(s.any()),dom[i] if tag=='test' else 'na'))
                counts=[]
                for name,ids in methods.items():
                    assert len(set(ids))==4
                    h=int(y[ids].sum());windows=' '.join(map(str,ids))
                    if tag=='test' and name in ('local','bm'):
                        assert (windows,h)==ref[i,j,name],(i,j,name,windows,h,ref[i,j,name]);checked+=1
                    counts.append(h)
                    rows.append(dict(meeting=i,qid=j,domain=meta[-1][-1],speaker=int(s.any()),gold=int(y.sum()),method=name,hits=h,miss=int(h==0),windows=windows))
                hits.append(counts)
    if tag=='test':assert checked==len(ref)==488
    save(tag+'_rows.csv',rows)
    g,j,total,who,domains=map(np.asarray,zip(*meta));hh=np.array(hits);labels=list(methods)
    def summary(ids):
        x=hh[ids];a=total[ids];ret={}
        for i,label in enumerate(labels):
            v=x[:,i];ret[label]=dict(share=100*v.mean()/512,miss=int(sum(v==0)),recall=100*(v/a).mean(),words=float(v.mean()))
        return dict(n=len(x),groups=len(set(g[ids])),methods=ret)
    groups={'all':summary(np.ones(len(g),bool))}
    if tag=='test':
        groups.update({d:summary(domains==d)for d in sorted(set(domains))})
    for v in (0,1):
        if (who==v).any():groups['speaker'+str(v)]=summary(who==v)
    key=['test','val','train'].index(tag)
    ng=int(g.max()+1);sizes=np.bincount(g)
    assert sizes.min()>0
    rng=np.random.default_rng(11101+key)
    ix=rng.integers(ng,size=(10000,ng))
    bc=np.bincount((ix+np.arange(10000)[:,None]*ng).ravel(),minlength=ng*10000).reshape(-1,ng)
    den=bc@sizes
    comparisons={}
    for l,r in [('mix',k)for k in labels if k!='mix']+[('bge','local'),('dense_local','local'),('dense_local','mix'),('local','bm')]:
        u,v=[hh[:,labels.index(k)] for k in (l,r)]
        delta=np.stack([(u-v)*100/512,100*((u==0).astype(int)-(v==0)),100*(u-v)/total],axis=1)
        m=np.stack([np.bincount(g,weights=x)for x in delta.T],axis=1)
        u0=m[:,0]/sizes
        loo=(m[:,0].sum()-m[:,0])/(len(g)-sizes)
        lo,hi=np.percentile((bc@m)/den[:,None],[2.5,97.5],axis=0)
        rec={name:dict(pp=a,lo=b,hi=c)for name,a,b,c in zip(['share','miss','recall'],delta.mean(0),lo,hi)}
        rec.update(archive_mean=u0.mean(),archive_wins=int((u0>0).sum()),archive_losses=int((u0<0).sum()),loo=[min(loo),max(loo)],rescued=int(((u>0)&(v==0)).sum()),lost=int(((v>0)&(u==0)).sum()),both_miss=int(((v==0)&(u==0)).sum()),more=int(sum(u>v)),less=int(sum(u<v)))
        comparisons[l+'-'+r]=rec
    success=all(comparisons['mix-'+k]['share']['lo']>0 and groups['all']['methods']['mix']['miss']<=groups['all']['methods'][k]['miss']for k in ('local','bge'))
    d=dict(tag=tag,groups=groups,contrasts=comparisons,one_question_meetings=single,reference_checks=checked,criterion=bool(success))
    (P/(tag+'_report.json')).write_text(json.dumps(d,indent=2,allow_nan=False)+'\n')
    print(tag,groups['all'],comparisons['mix-local'],comparisons['mix-bge'],success)
if __name__=='__main__':
    for t in (sys.argv[1:] or ['test','val','train']):analyze(t)
