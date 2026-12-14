"""Re-encode only routed questions and all passages from original inputs, without the original scores for selection."""
from pathlib import Path
import numpy as np,sys,json,hashlib,re
import onnxruntime as rt
from tokenizers import Tokenizer
from core import P,confidence,local,fusion
M=Path(sys.argv[1])
for line in (P/'input.sha256').read_text().splitlines():
    sha,name=line.split()
    assert hashlib.sha256((M/name).read_bytes()).hexdigest()==sha
tok=Tokenizer.from_file(str(M/'tokenizer.json'));tok.enable_padding(pad_id=0,pad_token='[PAD]')
opt=rt.SessionOptions();opt.intra_op_num_threads=3;opt.inter_op_num_threads=1
net=rt.InferenceSession(str(M/'model.onnx'),opt,providers=['CPUExecutionProvider'])
def vec(text):
    v=[]
    for j in range(0,len(text),8):
        t=tok.encode_batch(text[j:j+8]);x=np.array([i.ids for i in t],np.int64)
        ans=net.run(None,{'input_ids':x,'attention_mask':np.array([i.attention_mask for i in t],np.int64),'token_type_ids':np.zeros_like(x)})[0]
        v.extend(ans[:,0].copy())
    return np.asarray(v,dtype='d')
tau=np.median(np.loadtxt(P/'calibration.txt'))
meta=json.loads((P/'meta.json').read_text())
err=[];changed=0;number=0
with np.load(P/'scores.npz')as scores:
    for i,d in enumerate(json.loads((M/'locomo10.json').read_text())):
        c=d['conversation']
        parts=sorted((int(k[8:]),v) for k,v in c.items()if re.fullmatch(r'session_\d+',k))
        text=re.findall(r'\w+',' '.join(t['text']for _,turns in parts for t in turns).lower())
        assert hashlib.sha256(' '.join(text).encode()).hexdigest()==meta[i]['digest']
        k=len(text)//128
        b,ref,s=scores[str(i)]
        l=[local(x,y)[:k]for x,y in zip(b,s)]
        idx=[j for j,t in enumerate(l)if confidence(t)<tau]
        queries=[d['qa'][meta[i]['items'][j][0]]['question']for j in idx]
        docs=vec([' '.join(text[128*t:128*(t+1)])for t in range(k)])
        qs=vec(['Represent this sentence for searching relevant passages: '+' '.join(re.findall(r'\w+',q.lower()))for q in queries])
        new=qs@docs.T/np.outer(np.linalg.norm(qs,axis=1),np.linalg.norm(docs,axis=1))
        err.append(float(np.abs(new-ref[idx,:k]).max()))
        changed+=sum(fusion(l[j],new[u])!=fusion(l[j],ref[j,:k])for u,j in enumerate(idx))
        number+=len(idx)
        print(i,number,max(err),changed,flush=True)
assert number==728 and max(err)<1e-5
