"""CPU JEPA-style encoder with a VICReg penalty. Two independent masked views.
Dual-SVID, residual path and SmoothSign follow LittleBit (arXiv 2506.13771).
This small model is independent of the large-language-model implementation.
"""
from daten import *
import jax, jax.numpy as j
from jax import lax
import time, csv
J=P/'modell';J.mkdir(exist_ok=True);(P/'resultate').mkdir(exist_ok=True)
SHAPES=[(1024,192),(192,96)]
RANKS=[(32,16),(16,8)]
def norm(y):return y/j.sqrt((y*y).mean(-1,keepdims=True)+1e-7)
def encode(w,x):
 a,b=w
 return norm(jax.nn.gelu(norm(x@a))@b)
def reg(y):
 u=y-y.mean(0);c=u.T@u/(len(y)-1)
 return jax.nn.relu(1-j.sqrt(j.diag(c)+1e-4)).mean()+.04*((c-j.diag(j.diag(c)))**2).sum()/c.shape[0]
def loss(params,batch):
 w,p=params
 x,z=batch;u=encode(w,x);v=encode(w,z)
 return .5*(((u@p-v)**2).mean()+((v@p-u)**2).mean())+.7*(reg(u)+reg(v))
def dual(w,r):
 u,d,v=np.linalg.svd(w,full_matrices=False)
 u=u[:,:r]*np.sqrt(d[:r]);v=v[:r,:].T*np.sqrt(d[:r])
 def mag(x):
  a,s,b=np.linalg.svd(abs(x),full_matrices=False)
  return np.abs(a[:,0])*np.sqrt(s[0]),np.abs(b[0])*np.sqrt(s[0])
 h,lu=mag(u);g,lv=mag(v)
 return (u,v,h,g,lu*lv)
def matrix(z):
 a,b,h,g,l=z
 return (np.where(a>=0,1.,-1.).astype('f')*h[:,None]*l)@(np.where(b>=0,1.,-1.).astype('f')*g[:,None]).T
def start(w,rs):
 a=dual(w,rs[0]);return (a,dual(w-matrix(a),rs[1]))
def smooth(a):
 soft=j.tanh(100*a)
 return soft+lax.stop_gradient(j.where(a>=0,1.,-1.)-soft)
def binary(z):
 a,b,h,g,l=z
 return (smooth(a)*h[:,None]*l)@(smooth(b)*g[:,None]).T
def qat(params,batch):
 x,t=batch
 w=[binary(a)+binary(b) for a,b in params]
 return ((encode(w,x)-t)**2).mean()
def train(pars,lossfun,batches,lr):
 tree=jax.tree.map
 m=tree(j.zeros_like,pars);v=tree(j.zeros_like,pars)
 @jax.jit
 def step(p,m,v,k,pair):
  cost,g=jax.value_and_grad(lossfun)(p,pair)
  m=tree(lambda u,d:.9*u+.1*d,m,g);v=tree(lambda u,d:.999*u+.001*d*d,v,g)
  rate=lr*j.sqrt(1-.999**k)/(1-.9**k)
  p=tree(lambda a,b,c:a-rate*b/(j.sqrt(c)+1e-8),p,m,v)
  return p,m,v,cost
 trace=[]
 for k,batch in enumerate(batches,1):
  pars,m,v,cost=step(pars,m,v,k,batch)
  if k==1 or k%50==0:trace.append((k,float(cost)))
 return tree(np.asarray,pars),trace
def pack(file,bp):
 with file.open('wb') as f:
  for paths in bp:
   for z in paths:
    for m in z[:2]:f.write(np.packbits(m>=0).tobytes())
    for s in z[2:]:f.write(s.astype('<f2').tobytes())
def unpack(file):
 out=[]
 with file.open('rb') as f:
  for (m,n),rs in zip(SHAPES,RANKS):
   w=np.zeros((m,n),'f')
   for r in rs:
    a,b=[(2*np.unpackbits(np.frombuffer(f.read(d*r//8),'u1')).astype('f')-1).reshape(d,r) for d in (m,n)]
    h,g,l=[np.frombuffer(f.read(2*d),'<f2').astype('f') for d in (m,n,r)]
    w+=matrix((a,b,h,g,l))
   out.append(w)
  assert f.read()==b''
 return out
def read(k,seed):
 file=J/f'{seed}_{k}.bin'
 if k in ['lb','init']:return unpack(file)
 with file.open('rb') as f:return [np.frombuffer(f.read(m*n*4),'<f4').reshape((m,n)) for m,n in SHAPES]
def storew(k,seed,w):(J/f'{seed}_{k}.bin').write_bytes(b''.join(a.astype('<f4').tobytes() for a in w))
def run():
 idf,d=corpus();X=features(d,idf);print('blocks, features',X.shape,len(idf),flush=True)
 with open(P/'resultate'/'training.csv','w') as f:
  o=csv.writer(f);o.writerow(['seed','phase','step','loss'])
  for seed in SEEDS:
   t0=time.time();rng=np.random.default_rng(seed)
   w=[rng.normal(size=(m,n)).astype('f')/np.float32(np.sqrt(m)) for m,n in SHAPES]
   storew('random',seed,w)
   def batches(n):
    for _ in range(n):
     a=X[rng.integers(len(X),size=128)]
     def mask():return a*(rng.random(a.shape,dtype='f')>.30)
     yield (mask(),mask())
   (w,pred),tr=train((w,np.eye(96,dtype='f')),loss,batches(500),.001)
   storew('jepa',seed,w)
   for step,v in tr:o.writerow([seed,'JEPA',step,v])
   bp=[start(a,rs) for a,rs in zip(w,RANKS)]
   pack(J/f'{seed}_init.bin',bp)
   Y=np.array(encode(w,X))
   def dist():
    for _ in range(350):
     idx=rng.integers(len(X),size=128)
     yield X[idx],Y[idx]
   bp,trace=train(bp,qat,dist(),.00075)
   for step,v in trace:o.writerow([seed,'QAT',step,v])
   pack(J/f'{seed}_lb.bin',bp);f.flush()
   print(seed,tr[0],tr[-1],trace[0],trace[-1],time.time()-t0,flush=True)
if __name__=='__main__':run()
