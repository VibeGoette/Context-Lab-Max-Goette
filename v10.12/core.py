"""Fixed V10.11 lexical, speaker and neighbour signals. No neural or label input to confidence."""
import numpy as np
from fractions import Fraction
from pathlib import Path
import csv
P=Path(__file__).resolve().parent
def z(x):
    return (x-x.mean())/max(x.std(),1e-8)
def local(b,s):
    u=z(b)
    return u+2*z(s/128)+(np.r_[0,u[:-1]]+np.r_[u[1:],0])/2
def order(x):
    return np.argsort(-x,kind='stable')
def confidence(l):
    assert len(l)>=8
    v=l[order(l)[:8]]
    return float(v[:4].mean()-v[4:].mean())
def fusion(x,y):
    a=order(x).argsort()+61
    b=order(y).argsort()+61
    score=[Fraction(1,int(s))+Fraction(1,int(t)) for s,t in zip(a,b)]
    return sorted(range(len(a)),key=lambda i:-score[i])[:4]
def save(path,rows):
    with (P/path).open('w',newline='',encoding='utf-8')as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
