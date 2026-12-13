"""Kleiner autoregressiver Transformer für sprachlich kontrollierte Kurzbelege.
Die Eingabe enthält bis zu vier Meldungen in vorgegebener Reihenfolge.
Die einzigen optimierten Folgetokens sind Wert und Belegposition.
"""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):
    os.environ[k]='1'
import numpy as np
from pathlib import Path
import math,sys,time,json
ROOT=Path(__file__).resolve().parent
TEMPLATES={
 'ok':['ist jetzt bestätigt','wurde so festgelegt'],
 'cancel':['ist jetzt storniert','wurde so aufgehoben'],
 'draft':['ist nur vorgeschlagen','wurde nur erwogen','ist nicht bestätigt','wurde nicht festgelegt'],
 'empty':['liegt nicht vor'],
 'ok2':['wurde jetzt bestätigt','ist so festgelegt'],
 'cancel2':['wurde jetzt storniert','ist so aufgehoben'],
 'draft2':['wurde nicht bestätigt','ist nicht festgelegt','wurde nur vorgeschlagen','ist nur erwogen'],
 'double':['ist nicht storniert','wurde nicht aufgehoben']}
CODES=['K%02d'%i for i in range(32)]
LETTERS=list('ABCD')
QUESTION='Welcher Code gilt ? Antwort'
VOCAB=list(dict.fromkeys(CODES+LETTERS+['unklar','storniert','keine','leer',':']+QUESTION.split()+[w for ls in TEMPLATES.values() for line in ls for w in line.split()]))
TO={w:i for i,w in enumerate(VOCAB)}
V=len(VOCAB);D=48;H=3;N=2;T=4*6+5+1
def tokens(s):
    return [TO[x] for x in s.split()]
def line(pos,code,phrase):
    return LETTERS[pos]+' : '+code+' '+phrase
def encode(rows):
    assert len(rows)<=4
    s=' '.join(line(i,*(rows[i] if i<len(rows) else ('leer',TEMPLATES['empty'][0]))) for i in range(4))+' '+QUESTION
    out=tokens(s)
    assert len(out)==T-1
    return out
def examples(seed,batches,batch=64):
    rng=np.random.default_rng(seed)
    # Phrase table, indexed by position, expression and code.
    phrases=[(t,x) for t in ('ok','cancel','draft','empty') for x in TEMPLATES[t]]
    seq=np.array([[[tokens(line(i,(c if t!='empty' else 'leer'),x)) for c in CODES] for t,x in phrases] for i in range(4)],np.int32)
    for it in range(batches):
        count=512 if batch==64 else batch
        if it*batch%count==0:
            n=rng.choice(5,count,p=[.04,.16,.18,.2,.42])
            typ=rng.choice(8,(count,4),p=[.175,.175,.075,.075,.125,.125,.125,.125])
            typ[np.arange(4)[None,:]>=n[:,None]]=8
            val=rng.integers(32,size=(count,4))
            r=np.arange(count); pos=(typ<4).argmax(1); k=typ[r,pos]
            ans=np.where(k<2,val[r,pos],np.where(k<4,TO['storniert'],TO['unklar']))
            cite=np.where(k<4,pos+TO['A'],TO['keine'])
            data=np.column_stack([seq[np.arange(4)[None,:],typ,val].reshape(count,-1),np.tile(tokens(QUESTION),(count,1)),ans,cite]).astype(np.int32)
        start=it*batch%count
        yield data[start:start+batch]
def init(seed):
    rng=np.random.default_rng(seed)
    def rand(shape,s):return rng.normal(size=shape,scale=s).astype('float32')
    p={'word':rand((V,D),.12),'pos':rand((T,D),.10),'out':rand((D,V),.13)}
    for l in range(N):
        for name,sz in [('qkv',(D,D*3)),('att',(D,D)),('up',(D,D*2)),('down',(D*2,D))]:
            p[str(l)+name]=rand(sz,.78/math.sqrt(sz[0]))
    return p
def net(p,x,xp):
    def norm(a):return a/xp.sqrt(xp.mean(a*a,axis=-1,keepdims=True)+1e-5)
    b,t=x.shape; z=p['word'][x]+p['pos'][None,:t,:]
    cm=xp.arange(t)[None,:]<=xp.arange(t)[:,None]
    for layer in range(N):
        w=lambda name:p[str(layer)+name]
        q,k,v=(norm(z)@w('qkv')).reshape(b,t,3,H,D//H).transpose(2,0,3,1,4)
        scores=(q@k.transpose(0,1,3,2))*(1/math.sqrt(D//H))
        scores=xp.where(cm,scores,-1e5)
        att=xp.exp(scores-xp.max(scores,-1,keepdims=True))
        mix=(att/att.sum(-1,keepdims=True)@v).transpose(0,2,1,3).reshape(b,t,D)
        z=z+mix@w('att')
        up=norm(z)@w('up')
        z=z+(up*.5*(1+xp.tanh(up*.5)))@w('down')
    return norm(z[:,-2:])@p['out']
def decode(p,x,batch=256):
    # Second pass uses generated token, never the expected answer.
    out=[]
    for i in range(0,len(x),batch):
        xx=np.asarray(x[i:i+batch],np.int32)
        y=net(p,xx,np)[:,-1].argmax(1)
        s=net(p,np.column_stack([xx,y]),np)[:,-1].argmax(1)
        out.extend((VOCAB[int(a)],VOCAB[int(b)]) for a,b in zip(y,s))
    return out
def train(seed,steps=1450):
    import jax,jax.numpy as j
    p=init(seed);print('parameters',sum(a.size for a in p.values()),'seed',seed,flush=True)
    opt={k:j.zeros_like(a) for k,a in p.items()}
    def loss(p,x):
        logits=net(p,x[:,:-1],j)
        y=x[:,-2:]
        acc=j.mean(j.all(logits.argmax(-1)==y,axis=-1))
        return -j.mean(j.take_along_axis(jax.nn.log_softmax(logits),y[:,:,None],axis=-1)),acc
    @jax.jit
    def step(p,m,v,x,i,lr):
        (val,acc),g=jax.value_and_grad(loss,has_aux=True)(p,x)
        norm=j.sqrt(sum((a*a).sum() for a in g.values()))
        g={k:a/j.maximum(norm,1.) for k,a in g.items()}
        m={k:.9*m[k]+.1*a for k,a in g.items()}
        v={k:.98*v[k]+.02*a*a for k,a in g.items()}
        rate=lr*j.sqrt(1-.98**i)/(1-.9**i)
        p={k:a*(1-lr*.01)-rate*m[k]/(j.sqrt(v[k])+1e-8) for k,a in p.items()}
        return p,m,v,val,acc
    m=v=opt; t=time.monotonic(); logs=[]
    start=0
    for i,x in enumerate(examples(10000+seed,steps),1):
        lr=.003*min(i/65,1.)*(.15+.85*min(1,(steps-i)/410))
        p,m,v,val,acc=step(p,m,v,x,i,lr)
        if i%100==0 or i in (1,steps):
            print(seed,i,round(time.monotonic()-t,2),float(val),float(acc),flush=True)
            logs.append([i,float(val),float(acc)])
        if i==steps or i%500==0:
            pp={k:np.asarray(z) for k,z in p.items()}
            np.savez(ROOT/'gewichte'/f'modell_{seed}.npz',**pp)
    test=next(examples(20000+seed,1,1024))
    pred=decode(pp,test[:,:-2])
    acc=np.mean([a==VOCAB[y] and b==VOCAB[s] for (a,b),(y,s) in zip(pred,test[:,-2:])])
    print('independent pairs exact',acc,flush=True)
    (ROOT/'gewichte'/f'training_{seed}.json').write_text(json.dumps({'steps':steps,'examples':64*steps,'train_batch_log_step_loss_acc':logs,'check_n':len(test),'check_accuracy':acc},indent=1))
if __name__=='__main__':
    for s in [int(a) for a in sys.argv[1:]] or [17,31,53]: train(s)
