"""Descriptive and paired scoring. References first enter here, outside both generators."""
from offline import lock
lock()
from quelle import *
from putzen import clean
import numpy as np,onnxruntime as ort
ort.disable_telemetry_events()
from tokenizers import Tokenizer
from rouge_score import rouge_scorer
from collections import Counter
import sys
def embeds(texts):
 t=Tokenizer.from_file(str(D/'tokenizer.json'));t.enable_padding(pad_id=0,pad_token='[PAD]');t.enable_truncation(max_length=256)
 opts=ort.SessionOptions();opts.intra_op_num_threads=2;opts.inter_op_num_threads=1
 opts.add_session_config_entry('session.intra_op.allow_spinning','0')
 sess=ort.InferenceSession(str(D/'minilm.onnx'),opts,providers=['CPUExecutionProvider'])
 out={};texts=sorted(set(texts),key=lambda s:(len(s),s))
 for j in range(0,len(texts),12):
  batch=texts[j:j+12];tok=t.encode_batch(batch)
  val=np.array([v.ids for v in tok],np.int64);mask=np.array([v.attention_mask for v in tok],np.int64)
  m=sess.run(None,dict(input_ids=val,attention_mask=mask,token_type_ids=np.zeros_like(val)))[0]
  y=(mask[:,:,None]*m).sum(1)/mask.sum(1)[:,None]
  for a,b in zip(batch,y):out[a]=b/np.linalg.norm(b)
 return out
def unknown(s):return re.sub(r'[^a-z]','',s.lower()) in ('','unknown')
def responses(model):
 d={}
 for file in sorted(O.glob(model+'*.jsonl')):
  for l in file.read_text().splitlines():
   r=json.loads(l)
   assert r['sha'] not in d;d[r['sha']]=r
 return d
def score(model):
 data=get();tasks=load();answers=responses(model)
 if model=="clean":answers.update(responses("flan"))
 vals=[]
 for (i,j,k),v in tasks.items():
  if model=='qwen' and (not v['subset'] or k not in ('bm','local')):continue
  if model=="clean":
   if k not in ("bm","local"):continue
   v=clean(v)
  r=answers[digest(v)]
  gold=data[i]['specific_query_list'][j]['answer'].strip()
  vals.append((i,j,k,v,r,gold))
 assert len(vals)=={'flan':558,'clean':488,'qwen':70}[model]
 e=embeds([s for i,j,k,v,r,g in vals for s in (r['text'],g)])
 scorer=rouge_scorer.RougeScorer(['rouge1','rougeL'],use_stemmer=True)
 rows=[]
 for i,j,k,v,r,g in vals:
  s=r['text'];u=unknown(s);rg=scorer.score(g,s if not u else '')
  rows.append(dict(i=i,q=j,method=k,domain=v['domain'],subset=int(v['subset']),words=v['n'],hits=v['hits'],tokens=r['n'],gen=r['m'],digest=r['sha'],length=len(s.split()),empty=int(u),rougeL=100*rg['rougeL'].fmeasure,rouge1=100*rg['rouge1'].fmeasure,cosine=float(e[g]@e[s]) if not u else 0.,reached64=int(r['m']==64)))
 write(O/(model+'.csv'),rows)
def write(path,rows):
 with open(path,'w',encoding='utf8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
def aggregate(model):
 rows=list(csv.DictReader(open(O/(model+'.csv'))))
 pairs={}
 for r in rows:
  pairs.setdefault((int(r['i']),int(r['q'])),{})[r['method']]=r
 assert len(pairs)==dict(flan=244,clean=244,qwen=35)[model]
 keys=sorted(pairs);out=[];cross=[]
 for k in keys:
  vals=pairs[k];a,b=vals['bm'],vals['local']
  delta=lambda m:float(b[m])-float(a[m])
  cross.append(dict(i=k[0],q=k[1],domain=b['domain'],d_hits=delta('hits'),d_RL=delta('rougeL'),d_cos=delta('cosine'),same=int(a['digest']==b['digest'])))
 write(O/(model+'_paired.csv'),cross)
 for group in ['all','subset','different','full','more','less','equal','Academic','Product','Committee','answered','short','long','both_complete','shift','oracle','local_oracle']:
  if group in ('shift','oracle','local_oracle') and model!='flan':continue
  def inside(k):
   z=pairs[k];a=z['bm'];b=z['local'];d=int(b['hits'])-int(a['hits'])
   return group in ['all','full' if a['words']==b['words']=='512' else 'partial',a['domain'],'more' if d>0 else 'less' if d<0 else 'equal','short' if int(a['tokens'])<=800 else 'long'] or (group in ('shift','oracle','subset','local_oracle') and int(a['subset'])) or (group=='different' and a['digest']!=b['digest']) or (group=='answered' and not (int(a['empty']) or int(b['empty']))) or (group=='both_complete' and all(int(x['gen'])<64 for x in [a,b]))
  subset=[k for k in keys if inside(k)]
  if not subset:continue
  left='local' if group in ('shift','local_oracle') else 'bm'
  right={'shift':'shift','oracle':'oracle','local_oracle':'oracle'}.get(group,'local')
  ids,ic,cnt=np.unique([k[0] for k in subset],return_inverse=True,return_counts=True)
  mat=np.eye(len(ids))[ic].T
  ix=np.random.default_rng(20261215).integers(len(ids),size=(10000,len(ids)))
  denominator=cnt[ix].sum(1)
  for measure in ['rougeL','cosine','rouge1','empty','length','reached64','hits','words','tokens']:
   a,b=[np.array([float(pairs[k][side][measure]) for k in subset]) for side in [left,right]]
   d=b-a;tot=mat@d
   boot=tot[ix].sum(1)/denominator
   lo,hi=np.quantile(boot,[.025,.975])
   out.append(dict(group=group,measure=measure,left=left,right=right,n=len(d),sessions=len(ids),baseline=a.mean(),alt=b.mean(),diff=d.mean(),lo=lo,hi=hi,won=int(sum(d>1e-8)),lost=int(sum(d< -1e-8)),tied=int(sum(abs(d)<=1e-8)),equal_session=np.mean(tot/cnt)))
 write(O/(model+'_stats.csv'),out)
 if model in ('flan','clean'):
  for mode in ('more','less','equal'):
   s=[r for r in cross if mode==('more' if r['d_hits']>0 else 'less' if r['d_hits']<0 else 'equal')]
   print(mode,len(s),'both improve',sum(r['d_RL']>0 and r['d_cos']>0 for r in s),'both decline',sum(r['d_RL']<0 and r['d_cos']<0 for r in s))
 for r in out:
  if (r['group'] in ('all','subset','more','answered','oracle','shift','both_complete') and r['measure'] in ('rougeL','cosine')) or (r['group']=='all' and r['measure'] in ('empty','length','reached64','tokens','words')):
   print(r['group'],r['measure'],r['n'],*[round(r[k],4) for k in ('baseline','alt','diff','lo','hi','won','lost','tied')])
if __name__=='__main__':
 model=sys.argv[1]
 if '--tables' not in sys.argv:score(model)
 aggregate(model)
