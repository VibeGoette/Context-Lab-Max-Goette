"""Cross-check cosine scores after changing batch size and the cosine calculation."""
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
for tag,i in [('test',8),('val',3),('train',0)]:
    with np.load(P/(tag+'.npz')) as w:
        x=w[str(i)][1]
    y=np.load(P/(tag+'_sample.npy'))
    assert x.shape==y.shape
    d=np.max(abs(x-y))
    a,b=(np.argsort(-v,axis=1,kind='stable') for v in (x,y))
    top=int((a[:,:4]!=b[:,:4]).any(axis=1).sum())
    print(tag,i,'shape',x.shape,'max error',float(d),'changed rankings',int((a!=b).any(axis=1).sum()),'changed top4',top)
    assert d<1e-5 and top==0
