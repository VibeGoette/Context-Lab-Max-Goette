"""Descriptive negative control using a local change of scoring, with no BGE."""
from core import P
import numpy as np,csv,json
from collections import defaultdict
t=defaultdict(dict)
with (P/'decisions.csv').open() as f:
    for r in csv.DictReader(f):
        t[r['dialogue'],int(r['qid'])][r['method']]=r
dialogs={d['id']:i for i,d in enumerate(json.loads((P/'meta.json').read_text()))}
g=np.array([dialogs[k[0]]for k in t]);n=np.bincount(g)
ix=np.random.default_rng(101201).integers(len(n),size=(20000,len(n)))
def contrast(a,b):
    v=a-b
    sums=np.bincount(g,weights=v)
    boot=100*sums[ix].sum(1)/n[ix].sum(1)
    return dict(pp=float(v.mean()*100),interval=np.percentile(boot,[2.5,97.5]).tolist(),
        gained=int(sum(v>0)),lost=int(sum(v<0)))
output={}
for k in ['complete','all_complete','zero']:
    l,b,gate=[np.array([int(v[method][k])for v in t.values()])for method in ('local','bm','gate')]
    sw=np.array([int(v['gate']['switched'])for v in t.values()])
    cheap=np.where(sw,b,l)
    output[k]=dict(cheap=int(cheap.sum()),gate_minus_cheap=contrast(gate,cheap),cheap_minus_local=contrast(cheap,l))
(P/'extra.json').write_text(json.dumps(output,indent=2)+'\n')
print(output)
omit=json.loads((P/'duplicates.json').read_text())
tot={m:sum(int(v[m]['complete']) for k,v in t.items() if list(k)not in omit)for m in ('local','gate','mix','bm')}
print(len(t)-len(omit),tot)
