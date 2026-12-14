"""Sensitivity with four full windows from the same index."""
import json,sys,numpy as np
from analyse import P,local,order,fusion,save
def main(tag):
    sizes=json.loads((P/'meetings.json').read_text())[tag]
    with np.load(P/(tag+'.npz'))as w:xs={int(i):w[i]for i in w.files}
    rows=[];graph=[]
    for i,(l,d,n)in enumerate(sizes):
        b,e,s,g=xs[i];k=l//128
        assert k>=4 and b.shape==(n,(l+127)//128)
        for j in range(n):
            a=local(b[j],s[j])
            old=[order(a)[:4],order(e[j])[:4],fusion(a,e[j])]
            new=[order(a[:k])[:4],order(e[j,:k])[:4],fusion(a[:k],e[j,:k])]
            v=[]
            for name,before,after in zip(['local','bge','mix'],old,new):
                olen=sum(min(128,l-128*p)for p in before)
                assert all(128*(p+1)<=l for p in after)
                h=int(g[j,after].sum());v.append(h)
                rows.append(dict(meeting=i,qid=j,method=name,old_words=olen,full_words=512,full_hits=h,full_ids=' '.join(map(str,after))))
            graph.append([i,*v])
    save(tag+'_budget.csv',rows)
    g,*h=np.array(graph).T
    rng=np.random.default_rng(11101+['test','val','train'].index(tag))
    m=len(sizes);ix=rng.integers(m,size=(10000,m));den=np.bincount(g)[ix].sum(1)
    out={}
    for name,x in zip(['local','bge','mix'],h):
        diff=(h[2]-x)*100/512
        pct=np.bincount(g,weights=diff)[ix].sum(1)/den
        actual=[t['old_words'] for t in rows if t['method']==name]
        out[name]=dict(old_mean=np.mean(actual),short=int(sum(l<512 for l in actual)),share=x.mean()*100/512,miss=int((x==0).sum()),gap=diff.mean(),ci=np.percentile(pct,[2.5,97.5]).tolist())
    (P/(tag+'_budget.json')).write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':
    for s in (sys.argv[1:]or ['test','val','train']):main(s)
