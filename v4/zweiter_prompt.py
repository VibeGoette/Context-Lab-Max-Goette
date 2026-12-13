from pathlib import Path
import json,os,hashlib,time
P=Path(__file__).resolve().parent
def prompt(goal,scope,lines):
 msg='\n'.join(f'{i}. {t}' for i,t in enumerate(lines,1))
 from faelle import DAYS
 import re
 found=', '.join(d for d in DAYS if re.search(r'\b'+d+r'\b',msg))
 return ('<|im_start|>system\nAntworte in genau einer Zeile. Beispiel für einen festen Termin in Zeile 2: Samstag|2. Beispiel ohne Zusage: OFFEN|0.<|im_end|>\n<|im_start|>user\n'
  +'An welchem Tag ist der Vorgang „'+goal+'“'+scope+' jetzt fest vereinbart?\n'+msg+
  '\nPrüfe zuerst Zeile 3, dann 2, dann 1. Beachte Absagen. Wünsche und Bedingungen sind keine Zusagen. Wähle aus '+found+' oder OFFEN. Schreibe nur Tag|Belegnummer oder OFFEN|0.<|im_end|>\n<|im_start|>assistant\n')
def run():
 from offline import lock
 lock()
 from llama_cpp import Llama
 path=Path(os.environ.get('DATEN',P/'daten'))/'qwen.gguf'
 assert hashlib.file_digest(open(path,'rb'),'sha256').hexdigest()=='6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e'
 model=Llama(model_path=str(path),n_gpu_layers=0,n_ctx=1024,n_threads=4,n_threads_batch=4,n_batch=512,seed=41013,verbose=False)
 out=P/'resultate'/'deutsch2.jsonl'
 with open(out,'x') as f:
  for t in json.loads((P/'daten'/'faelle.json').read_text()):
   s=prompt(t['goal'],t['scope'],t['lines'])
   model.reset()
   start=time.perf_counter()
   r=model(s,max_tokens=24,temperature=0,repeat_penalty=1,stop=['<|im_end|>','<|endoftext|>'],seed=41013)
   row=dict(id=t['id'],sha=hashlib.sha256(s.encode()).hexdigest(),text=r['choices'][0]['text'],tokens=r['usage']['prompt_tokens'],generated=r['usage']['completion_tokens'],seconds=round(time.perf_counter()-start,4))
   print(t['id'],row['seconds'],flush=True)
   f.write(json.dumps(row,ensure_ascii=False)+'\n');f.flush()
if __name__=='__main__':run()
