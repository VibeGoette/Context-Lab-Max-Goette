from quelle import *
from llama_cpp import Llama
import sys,time
def run():
 threads=int(sys.argv[1]);llm=Llama(model_path=str(D/'qwen.gguf'),n_gpu_layers=0,n_ctx=4096,n_threads=threads,n_threads_batch=threads,n_batch=1024,seed=20261216,verbose=False)
 t=load();todo={digest(v):v for (_,_,meth),v in t.items() if v['subset'] and meth in ('bm','local')}
 path=O/'qwen.jsonl';old={json.loads(l)['sha'] for l in path.open()} if path.exists() else set()
 tick=time.time()
 with path.open('a') as f:
  for i,(k,v) in enumerate(todo.items()):
   if k in old:continue
   p='<|im_start|>system\nYou are a helpful assistant.<|im_end|>\n<|im_start|>user\n'+prompt(v)+'<|im_end|>\n<|im_start|>assistant\n'
   nt=len(llm.tokenize(p.encode(),special=True));assert nt+64<4096
   llm.reset()
   r=llm(p,max_tokens=64,temperature=0,repeat_penalty=1.0,stop=['<|im_end|>','<|endoftext|>'],seed=20261216)
   f.write(json.dumps(dict(sha=k,text=r['choices'][0]['text'].strip(),n=r['usage']['prompt_tokens'],m=r['usage']['completion_tokens']))+'\n');f.flush()
   print(i,nt,r['usage']['completion_tokens'],round(time.time()-tick,2),flush=True)
if __name__=='__main__':run()
