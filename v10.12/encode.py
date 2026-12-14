"""One fixed inference pass, keeping only scores and positions for offline verification."""
from pathlib import Path
import numpy as np,sys,json,hashlib,re
from collections import Counter
import onnxruntime as rt
from tokenizers import Tokenizer
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS
from core import P
M=Path(sys.argv[1])
for line in (P/'input.sha256').read_text().splitlines():
    h,f=line.split()
    assert hashlib.sha256((M/f).read_bytes()).hexdigest()==h,f
def words(t):
    return re.findall(r'\w+',t.lower())
def content(t):
    return [z for z in t if z not in ENGLISH_STOP_WORDS and len(z)>1]
def bm25(rows,queries):
 df=Counter(k for row in rows for k in row);n=len(rows)
 length=np.array([sum(r.values()) for r in rows])
 den=1.2*(.25+.75*length/max(length.mean(),1e-9))
 scores=np.zeros((len(queries),n))
 for qi,q in enumerate(queries):
  for k in q:
   if not df[k]:continue
   tf=np.array([r[k] for r in rows]);scores[qi]+=np.log((n+1)/(df[k]+.5))*(tf*2.2)/(tf+den)
 return scores
tok=Tokenizer.from_file(str(M/'tokenizer.json'));tok.enable_padding(pad_id=0,pad_token='[PAD]');tok.enable_truncation(max_length=512)
opt=rt.SessionOptions();opt.intra_op_num_threads=2;opt.inter_op_num_threads=1
session=rt.InferenceSession(str(M/'model.onnx'),opt,providers=['CPUExecutionProvider'])
def encode(text):
 y=[];over=0
 for i in range(0,len(text),16):
  batch=tok.encode_batch(text[i:i+16]);over+=sum(bool(t.overflowing)for t in batch)
  a=np.array([v.ids for v in batch],np.int64)
  z=session.run(None,dict(input_ids=a,attention_mask=np.array([v.attention_mask for v in batch],np.int64),token_type_ids=np.zeros_like(a)))[0][:,0,:].copy()
  y.append(z/np.linalg.norm(z,axis=1,keepdims=True))
 return np.concatenate(y),over
meta=[];out={};over=0
for i,d in enumerate(json.loads((M/'locomo10.json').read_text())):
    c=d['conversation']
    ns=sorted(int(k.split('_')[1]) for k in c if re.fullmatch('session_[0-9]+',k))
    turns=[t for n in ns for t in c['session_'+str(n)]]
    ws=[words(t['text']) for t in turns]
    allwords=[w for row in ws for w in row]
    pos=np.cumsum([0]+list(map(len,ws))).tolist()
    byid={t['dia_id']:[a,b] for t,a,b in zip(turns,pos,pos[1:])}
    assert len(byid)==len(turns)
    qs=[];excluded=[];info=[]
    for j,item in enumerate(d['qa']):
        e=item['evidence'];k=item['category']
        why=('adversarial' if k==5 else 'missing' if not e else 'unknown' if not all(x in byid for x in e) else None)
        if why:
            excluded.append([j,why]);continue
        spans=[byid[x] for x in dict.fromkeys(e)]
        assert all(b>a for a,b in spans) and k in [1,2,3,4]
        info.append([j,k,spans])
        qs.append(words(item['question']))
    rows=[allwords[j:j+128]for j in range(0,len(allwords),128)]
    # Only the query and dialogue words enter the text models.
    bm=bm25([Counter(content(r))for r in rows],[Counter(content(q))for q in qs])
    speakers=np.repeat(np.array([' '+' '.join(words(t['speaker']))+' 'for t in turns],object),np.diff(pos))
    who=[]
    for q in qs:
        names={z for z in set(speakers)if z.strip()and z in ' '+' '.join(q)+' '}
        sc=np.zeros(len(rows)*128);sc[:len(speakers)]=[z in names for z in speakers]
        who.append(sc.reshape(len(rows),128).sum(1))
    v,ov=encode([' '.join(r) for r in rows])
    u,oq=encode(['Represent this sentence for searching relevant passages: '+' '.join(q)for q in qs])
    over+=ov+oq
    out[str(i)]=np.stack([bm,u@v.T,who])
    assert np.isfinite(out[str(i)]).all()
    meta.append(dict(id=d['sample_id'],sessions=len(ns),turns=len(turns),words=len(allwords),
        digest=hashlib.sha256(' '.join(allwords).encode()).hexdigest(),items=info,excluded=excluded))
    print(i,len(qs),len(rows),over,flush=True)
assert sum(len(x['items'])for x in meta)==1527 and len(meta)==10 and over==0
assert len(set(d['digest']for d in meta))==10
np.savez_compressed(P/'scores.npz',**out)
(P/'meta.json').write_text(json.dumps(meta,ensure_ascii=True,separators=(',',':'))+'\n')
