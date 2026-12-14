"""Recount independently using standard Python sorting and integer fractions."""
from pathlib import Path
from fractions import Fraction
import numpy as np, json, csv, hashlib, sys, math
from collections import defaultdict
P=Path(__file__).resolve().parent
def checkhash():
    for name in ['vorab.sha256','zusatz.sha256','SHA256SUMS']:
        if not (P/name).exists() and name=='SHA256SUMS':continue
        for line in (P/name).read_text().splitlines():
            sha,f=line.split('  ',1)
            assert hashlib.sha256((P/f).read_bytes()).hexdigest()==sha,f
def read(n):
    with (P/n).open()as f:return {(int(t['meeting']),int(t['qid']),t['method']):t for t in csv.DictReader(f)}
def std(x):
    mu=sum(x)/len(x);sd=max(1e-8,math.sqrt(sum((t-mu)**2 for t in x)/len(x)))
    return [(v-mu)/sd for v in x]
def structured(a,s):
    u=std(a);w=std([x/128 for x in s]);ext=[0]+u+[0]
    return [v+2*w[i]+.5*(ext[i]+ext[i+2])for i,v in enumerate(u)]
def rank(x):return sorted(range(len(x)),key=x.__getitem__,reverse=True)
def mix(a,b):
    v=[Fraction(0) for _ in a]
    for x in (a,b):
        for r,i in enumerate(rank(x),1):v[i]+=Fraction(1,60+r)
    return rank(v)
def verify(tag):
    rows=read(tag+'_rows.csv');budget=read(tag+'_budget.csv')
    info=json.loads((P/'meetings.json').read_text())[tag]
    ref=json.loads((P/(tag+'_report.json')).read_text())
    totals=defaultdict(list);masks=defaultdict(list);cnt=0;ties=0
    with np.load(P/(tag+'.npz'))as w:
        for i,(l,d,n)in enumerate(info):
            bm,dense,who,target=w[str(i)].tolist()
            for j,(b,e,s,y)in enumerate(zip(bm,dense,who,target)):
                a=structured(b,s)
                options=dict(bm=rank(b),local=rank(a),bge=rank(e),mix=mix(a,e),plain=mix(b,e),dense_local=rank(structured(e,s)),shift=mix(a,dense[(j+1)%n]))
                for key,order in options.items():
                    r=rows[i,j,key];got=list(map(int,r['windows'].split()))
                    assert got==order[:4],(tag,i,j,key,got,order[:4])
                    cnt+=1;h=sum(y[t]for t in got)
                    assert int(r['hits'])==h and int(r['gold'])==sum(y)and int(r['miss'])==int(not h)
                    totals[key].append(h);masks[key].append(h/sum(y))
                k=l//128
                for name,ids in [('local',rank(a[:k])),('bge',rank(e[:k])),('mix',mix(a[:k],e[:k]))]:
                    t=budget[i,j,name]
                    assert ids[:4]==list(map(int,t['full_ids'].split()))
                    assert int(t['full_hits'])==sum(y[h]for h in ids[:4])
                    assert int(t['old_words'])==sum(min(l-h*128,128)for h in options[name][:4])
    assert len(rows)==cnt and len(budget)*7==cnt*3
    for name,a in totals.items():
        t=ref['groups']['all']['methods'][name]
        assert abs(sum(a)*100/(512*len(a))-t['share'])<1e-9 and t['miss']==a.count(0)
        assert abs(100*sum(masks[name])/len(a)-t['recall'])<1e-9
    for k in ('bge','local'):
        t=ref['contrasts']['mix-'+k]
        for key,pair in [('lost',(False,True)),('rescued',(True,False)),('both_miss',(False,False))]:
            assert t[key]==sum((bool(u),bool(v))==pair for u,v in zip(totals['mix'],totals[k]))
        # Reconstruct the interval with explicit cluster sums, not multiplicities.
        ix=np.random.default_rng(11101+['test','val','train'].index(tag)).integers(len(info),size=(10000,len(info)))
        sizes=np.array([v[2]for v in info])
        gaps=np.add.reduceat(np.subtract(totals['mix'],totals[k]),np.cumsum(np.r_[0,sizes[:-1]]))
        boot=100*gaps[ix].sum(1)/(512*sizes[ix].sum(1))
        assert np.allclose(np.percentile(boot,[2.5,97.5]),[t['share']['lo'],t['share']['hi']])
    print(tag,cnt,'rankings,',len(budget),'equal-budget selections, totals and main intervals OK')
if __name__=='__main__':
    checkhash()
    for tag in (sys.argv[1:]or ['test','val','train']):verify(tag)
