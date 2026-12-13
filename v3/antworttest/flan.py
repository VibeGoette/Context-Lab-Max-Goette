from offline import lock
lock()
from quelle import *
import numpy as np,onnxruntime as rt,time,sys
rt.disable_telemetry_events()
from tokenizers import Tokenizer
def model(threads):
 op=rt.SessionOptions();op.intra_op_num_threads=threads;op.inter_op_num_threads=1
 op.add_session_config_entry('session.intra_op.allow_spinning','0')
 enc,dec=[rt.InferenceSession(str(D/f),op,providers=['CPUExecutionProvider']) for f in ['encoder_model_quantized.onnx','decoder_model_merged_quantized.onnx']]
 tok=Tokenizer.from_file(str(D/'t5tok.json'));tok.no_truncation();tok.no_padding()
 keys=[u.name for u in dec.get_inputs() if u.name.startswith('past_')]
 def generate(v):
  ids=np.array([tok.encode(prompt(v)).ids],np.int64);mask=np.ones_like(ids)
  hidden=enc.run(None,dict(input_ids=ids,attention_mask=mask))[0]
  args={'encoder_hidden_states':hidden,'encoder_attention_mask':mask,'use_cache_branch':np.array([False]),'input_ids':np.array([[0]],np.int64)}
  past=dict.fromkeys(keys,np.empty((1,12,0,64),np.float32))
  gen=[]
  for k in range(64):
   res=dec.run(None,{**args,**past})
   latest=int(np.argmax(res[0][0,-1]));gen.append(latest)
   if latest==1:break
   args['use_cache_branch'][0]=True;args['input_ids'][0,0]=latest
   for name,x in zip(keys,res[1:]):
    if k==0 or '.decoder.' in name:past[name]=x
  return tok.decode(gen,skip_special_tokens=True).strip(),len(ids[0]),len(gen)
 return generate
def run():
 threads,shard,num=map(int,sys.argv[1:4]);t=load();generate=model(threads)
 todo={digest(v):v for v in t.values()}
 path=O/f'flan_{shard}.jsonl'
 old={json.loads(l)['sha'] for l in path.open()} if path.exists() else set()
 tick=time.time()
 with path.open('a') as f:
  for count,(key,v) in enumerate(list(todo.items())[shard::num]):
   if key in old:continue
   answer,nt,m=generate(v)
   f.write(json.dumps(dict(sha=key,text=answer,n=nt,m=m))+'\n');f.flush()
   if count%10==0:print(shard,count,nt,m,round(time.time()-tick,2),flush=True)
if __name__=='__main__':run()
