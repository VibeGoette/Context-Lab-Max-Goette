"""One fixed open dense comparator. No retrieval labels are used here."""
from pathlib import Path
import os,json,re,csv,hashlib
from offline import lock
lock()
import numpy as np,onnxruntime as ort
ort.disable_telemetry_events()
from tokenizers import Tokenizer
P=Path(__file__).resolve().parent
D=Path(os.environ.get('DATEN',P/'daten'))
sums={n:h for h,n in (ln.split('  ') for ln in (P/'quellen.sha256').read_text().splitlines())}
for n in ('minilm.onnx','tokenizer.json'):
 assert hashlib.sha256((D/n).read_bytes()).hexdigest()==sums[n]
t=Tokenizer.from_file(str(D/'tokenizer.json'))
t.enable_padding(pad_id=0,pad_token='[PAD]')
t.enable_truncation(max_length=256)
op=ort.SessionOptions();op.intra_op_num_threads=3;op.inter_op_num_threads=1
op.add_session_config_entry('session.intra_op.allow_spinning','0')
session=ort.InferenceSession(str(D/'minilm.onnx'),op,providers=['CPUExecutionProvider'])
def vector(texts):
 a=[];over=0
 for start in range(0,len(texts),16):
  enc=t.encode_batch(texts[start:start+16]);over+=sum(bool(v.overflowing) for v in enc)
  ids=np.asarray([v.ids for v in enc],np.int64);mask=np.asarray([v.attention_mask for v in enc],np.int64)
  z=session.run(None,dict(input_ids=ids,attention_mask=mask,token_type_ids=np.zeros_like(ids)))[0]
  raw=(z*mask[:,:,None]).sum(1)/mask.sum(1)[:,None]
  a.append(raw/np.linalg.norm(raw,axis=1,keepdims=True))
 return np.concatenate(a),over
with open(P/'resultate'/'vektoren.csv','w') as f:
 w=csv.writer(f);w.writerow(['i','q','window','cosine'])
 for i,line in enumerate(open(P/'daten'/'test.jsonl')):
  m=json.loads(line);qs=[a['query'] for a in m['specific_query_list']]
  words=[s for a in m['meeting_transcripts'] for s in re.findall(r'\w+',a['content'])]
  windows=[' '.join(words[j:j+128]) for j in range(0,len(words),128)]
  z,n=vector(qs+windows)
  for q,row in enumerate(z[:len(qs)]@z[len(qs):].T):
   for j,score in enumerate(row):w.writerow([i,q,j,float(score)])
  print(i,len(qs),len(windows),n,flush=True)
