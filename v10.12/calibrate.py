"""Obtain the median of the top-four vs next-four gap. Uses only V10.11 training BM25 and speaker channels."""
from core import confidence,local,P
import numpy as np,sys,json,hashlib
from pathlib import Path
if len(sys.argv)>1:
    src=Path(sys.argv[1])
    assert hashlib.sha256((src/'train.npz').read_bytes()).hexdigest()=='c07e564c2f25bd801c4a7e16abffcc556fb0297aecb9a3c5af69602c23dd59e8'
    gaps=[]
    with np.load(src/'train.npz')as data:
        for i,(l,_,n) in enumerate(json.loads((src/'meetings.json').read_text())['train']):
            a=data[str(i)]
            if l//128 < 8:continue
            for b,s in zip(a[0],a[2]):
                gaps.append(confidence(local(b,s)[:l//128]))
    np.savetxt(P/'calibration.txt',gaps,fmt='%.17g')
v=np.loadtxt(P/'calibration.txt')
print(len(v),np.median(v))
