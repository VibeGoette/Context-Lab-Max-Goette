"""Recount decisions using explicit word sets and a second implementation of ranking and resampling."""
import hashlib,sys,csv,json
import numpy as np
from pathlib import Path
from fractions import Fraction
from statistics import median
from collections import Counter
P=Path(__file__).resolve().parent
def check(manifest):
    for line in (P/manifest).read_text().splitlines():
        sha,path=line.split('  ',1)
        assert hashlib.sha256((P/path).read_bytes()).hexdigest()==sha,path
check('vorab.sha256')
if (P/'SHA256SUMS').exists() and '--numeric' not in sys.argv:check('SHA256SUMS')
tau=median(map(float,(P/'calibration.txt').read_text().split()))
assert tau==1.7876881199271075
def std(x):
    return (x-np.mean(x))/max(1e-8,np.std(x))
def ranking(x):
    return sorted(range(len(x)),key=lambda i:(-x[i],i))
def join(a,b):
    v=[Fraction(0)]*len(a)
    for r in [a,b]:
        for j,k in enumerate(r,1):
            v[k]+=Fraction(1,60+j)
    return ranking(v)
def score(positions,ids):
    chosen={i for j in ids for i in range(128*j,128*(j+1))}
    assert len(chosen)==512
    spans=[set(range(lo,hi))for lo,hi in positions]
    mask=set.union(*spans)
    ok=[t<=chosen for t in spans]
    return np.array([int(any(ok)),int(all(ok)),int(not mask&chosen),len(mask&chosen)])
with (P/'decisions.csv').open() as f:
    rows={(r['dialogue'],int(r['qid']),r['method']):r for r in csv.DictReader(f)}
met=json.loads((P/'meta.json').read_text())
ref=json.loads((P/'report.json').read_text())
sums=[];sizes=[];counter=0
with np.load(P/'scores.npz')as w:
    for i,d in enumerate(met):
        b,e,s=w[str(i)];k=d['words']//128
        counts=Counter();switches=0
        for j,(qid,cat,spans)in enumerate(d['items']):
            u=std(b[j]);v=std(s[j]/128);ext=[0]+list(u)+[0]
            a=[u[h]+2*v[h]+.5*(ext[h]+ext[h+2])for h in range(k)]
            l=ranking(a);bm=ranking(b[j,:k]);dense=ranking(e[j,:k])
            gap=(sum(a[k]for k in l[:4])-sum(a[k]for k in l[4:8]))/4
            on=bool(gap<tau);switches+=on
            mix=join(l,dense)
            options=dict(bm=bm,local=l,bge=dense,plain=join(bm,dense),mix=mix,
              gate=mix if on else l,reverse=l if on else mix,cheap=bm if on else l)
            for name,ranks in options.items():
                ids=ranks[:4]
                y=score(spans,ids)
                counts[name]=counts[name]+y
                if name=='cheap':continue
                r=rows[d['id'],qid,name]
                assert ids==list(map(int,r['blocks'].split())),(i,j,name)
                assert abs(float(r['gap'])-gap)<1e-10 and int(r['switched'])==on
                assert int(r['category'])==cat
                assert list(y)==[int(r[key]) for key in ['complete','all_complete','zero','marked']]
                counter+=1
        n=len(b)
        counts['random']=(switches*counts['mix']+(n-switches)*counts['local'])/n
        counts['on']=switches
        sizes.append(n);sums.append(counts)
assert sum(sizes)==1527 and len(rows)==counter==10689
assert sum(t['on'] for t in sums)==ref['active']==728
def series(name):return np.array([t[name]for t in sums])
with (P/'results.csv').open()as f:
    for r in csv.DictReader(f):
        if r['group']!='total':continue
        y=series(r['method']).sum(0)
        assert np.allclose(y[:3],[float(r[k])for k in ('complete','all_complete','zero')])
        assert abs(float(r['marked_pct'])-y[-1]*100/512/sum(sizes))<1e-6
extra=json.loads((P/'extra.json').read_text())
assert list(series('cheap').sum(0)[:3])==[extra[k]['cheap']for k in ('complete','all_complete','zero')]
rng=np.random.default_rng(101201)
bc=np.array([np.bincount(rng.integers(10,size=10),minlength=10)for _ in range(20000)])
for key in ['local','random','mix','bm','cheap']:
    y=series('gate')-series(key)
    stats=np.quantile(100*(bc@y[:,0])/(bc@sizes),[.025,.975])
    v=ref['contrasts']['complete'].get('gate-'+key)
    assert np.allclose(stats,[v['lo'],v['hi']]if v else extra['complete']['gate_minus_cheap']['interval'])
assert ref['success'] and series('gate')[:,1].sum()>=series('local')[:,1].sum()
assert all(ref['contrasts']['complete']['gate-'+k]['lo']>0 for k in ('local','random'))
print(counter,'selections checked, 512 unique words each. Summaries, controls and five paired intervals OK.')
