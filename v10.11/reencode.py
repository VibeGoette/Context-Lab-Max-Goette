"""Second CPU pass on selected examples, using single-thread execution and separated batches."""
from encode import P,M,rt,words,data,tok
import numpy as np
opt=rt.SessionOptions();opt.intra_op_num_threads=1
net=rt.InferenceSession(str(M/'model.onnx'),opt,providers=['CPUExecutionProvider'])
def vec(text):
    v=[]
    for j in range(0,len(text),4):
        t=tok.encode_batch(text[j:j+4]);x=np.array([i.ids for i in t],np.int64)
        ans=net.run(None,{'input_ids':x,'attention_mask':np.array([i.attention_mask for i in t],np.int64),'token_type_ids':np.zeros_like(x)})[0]
        v.extend(ans[:,0].copy())
    return np.asarray(v,dtype='d')
for tag,i in [('test',8),('val',3),('train',0)]:
    m,q=data(tag)[i]
    text=words(' '.join(t for _,t in m))
    a=vec([' '.join(text[x:x+128])for x in range(0,len(text),128)])
    b=vec(['Represent this sentence for searching relevant passages: '+' '.join(words(t))for t,_ in q])
    scores=b@a.T/np.outer(np.linalg.norm(b,axis=1),np.linalg.norm(a,axis=1))
    np.save(P/(tag+'_sample.npy'),scores)
