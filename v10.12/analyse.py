"""Offline evaluation. The random control is the exact conditional expectation."""
from core import P,local,confidence,order,fusion,save
from collections import Counter
import json,numpy as np
meta=json.loads((P/'meta.json').read_text())
tau=float(np.median(np.loadtxt(P/'calibration.txt')))
def score(ids,spans):
    ids=set(ids)
    assert len(ids)==4
    whole=[all(i in ids for i in range(a//128,(b-1)//128+1)) for a,b in spans]
    hits=sum(max(0,min(b,(i+1)*128)-max(a,i*128)) for i in ids for a,b in spans)
    return int(any(whole)),int(all(whole)),int(hits==0),hits
def main():
    rows=[];g=[];cats=[];active=[];obs=[];detail=[]
    with np.load(P/'scores.npz')as scores:
        for i,d in enumerate(meta):
            k=d['words']//128
            b,e,s=scores[str(i)]
            assert len(b)==len(d['items'])
            for j,(qid,cat,spans)in enumerate(d['items']):
                a=local(b[j],s[j])[:k]
                gap=confidence(a)
                switch=gap<tau
                bx,ex=b[j,:k],e[j,:k]
                l=order(a)[:4];m=fusion(a,ex)
                methods=dict(bm=order(bx)[:4],local=l,bge=order(ex)[:4],plain=fusion(bx,ex),mix=m,
                             gate=m if switch else l,reverse=l if switch else m)
                g.append(i);cats.append(cat);active.append(switch)
                values=[]
                for name,ids in methods.items():
                    assert all(0<=idx<k for idx in ids)
                    hit,allhit,miss,words=score(ids,spans)
                    values.append([hit,allhit,miss,words])
                    rows.append(dict(dialogue=d['id'],qid=qid,category=cat,gap=gap,switched=int(switch),method=name,
                        blocks=' '.join(map(str,ids)),complete=hit,all_complete=allhit,zero=miss,marked=words))
                obs.append(values)
                detail.append([len(spans),int(any(b>128*k for a,b in spans))])
    save('decisions.csv',rows)
    g=np.asarray(g);cats=np.asarray(cats);active=np.asarray(active)
    n=len(g);sizes=np.bincount(g);m=len(sizes);assert n==1527 and m==10
    counts=np.bincount(g[active],minlength=m);prob=counts[g]/sizes[g]
    mat=dict(zip(methods,np.array(obs,dtype=float).transpose(1,0,2)))
    mat['random']=mat['local']+prob[:,None]*(mat['mix']-mat['local'])
    groups={'total':np.ones(n,bool),'switched':active,'unchanged':~active}
    groups.update({str(x['id']):g==i for i,x in enumerate(meta)})
    groups.update({'cat'+str(i):cats==i for i in range(1,5)})
    detail=np.array(detail)
    groups.update(single=detail[:,0]==1,multi=detail[:,0]>1,without_tail=detail[:,1]==0)
    summary=[]
    for group,idx in groups.items():
        for name,values in mat.items():
            a,b,c,w=values[idx].sum(0)
            summary.append(dict(group=group,n=int(sum(idx)),switches=int(active[idx].sum()),method=name,
                complete=round(float(a),6),rate=round(float(a*100/idx.sum()),6),all_complete=round(float(b),6),
                zero=round(float(c),6),marked_pct=round(float(w*100/512/idx.sum()),6)))
    save('results.csv',summary)
    ix=np.random.default_rng(101201).integers(m,size=(20000,m))
    def compare(x,y):
        v=x-y
        by=np.bincount(g,weights=v)
        lo,hi=np.percentile(100*by[ix].sum(1)/sizes[ix].sum(1),[2.5,97.5])
        drop=100*(v.sum()-by)/(n-sizes)
        r=dict(delta=float(100*v.mean()),lo=float(lo),hi=float(hi),equal=float(100*np.mean(by/sizes)),
            wins=int(sum(by>1e-8)),losses=int(sum(by< -1e-8)),leave_one=[float(drop.min()),float(drop.max())])
        if set(y)<=set([0,1]):
            r.update(gained=int(sum(x>y)),lost=int(sum(x<y)),neither=int(sum((x==0)&(y==0))))
        return r
    contrasts={}
    for i,k in enumerate(['complete','all_complete','zero']):
        contrasts[k]={a+'-'+b:compare(mat[a][:,i],mat[b][:,i]) for a,b in
          [('gate',b)for b in mat if b!='gate']+[('mix','local'),('bge','local'),('bm','local'),('plain','local'),('plain','bge')]}
    ok=all(contrasts['complete']['gate-'+b]['lo']>0 for b in ('local','random')) and active.sum()<n and mat['gate'][:,1].sum()>=mat['local'][:,1].sum()
    report=dict(n=n,active=int(active.sum()),threshold=tau,success=bool(ok),exclusions=dict(Counter(reason for d in meta for _,reason in d['excluded'])),
        tail=int(detail[:,1].sum()),contrasts=contrasts)
    (P/'report.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    print(n,int(sum(active)),bool(ok))
if __name__=='__main__':main()
