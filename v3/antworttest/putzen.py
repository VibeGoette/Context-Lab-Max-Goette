from quelle import *
def clean(v):
 chunks=[]
 for block in v['passage'].split('\n[...]\n'):
  new=[]
  for line in block.splitlines():
   name,sep,body=line.partition(': ')
   if not sep:new.append(line);continue
   text=' '.join(re.sub(r'\{(?:disfmarker|vocalsound|nonvocalsound|pause|gap|comment)\}',' ',body).split())
   if text:new.append(name+sep+text)
  if new:chunks.append('\n'.join(new))
 return dict(v,passage='\n[...]\n'.join(chunks))
def run():
 from flan import model
 import time,sys
 threads,shard,num=map(int,sys.argv[1:4]);t=load()
 old={json.loads(l)['sha'] for p in O.glob('flan_*.jsonl') for l in p.read_text().splitlines()}
 todo={digest(clean(v)):clean(v) for (i,q,k),v in t.items() if k in ('bm','local') and digest(clean(v))!=digest(v)}
 path=O/f'clean_{shard}.jsonl'
 old.update(json.loads(l)['sha'] for l in path.open()) if path.exists() else None
 print('total',len(todo),flush=True)
 g=model(threads);tick=time.time()
 with path.open('a') as f:
  for count,(key,v) in enumerate(list(todo.items())[shard::num]):
   if key in old:continue
   answer,nt,m=g(v);f.write(json.dumps(dict(sha=key,text=answer,n=nt,m=m))+'\n');f.flush()
   if count%10==0:print(shard,count,nt,m,round(time.time()-tick,2),flush=True)
if __name__=='__main__':run()
