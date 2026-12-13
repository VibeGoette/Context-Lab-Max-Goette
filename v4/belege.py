"""Reconstruct query-level CES positions and full ranks. No gold in selection."""
import zipfile,json,re,csv,hashlib
from pathlib import Path
from collections import Counter,defaultdict
import numpy as np
P=Path(__file__).resolve().parent
D=P/'daten';O=P/'resultate'
def rows(f):
 with open(f,encoding='utf-8') as fp:return list(csv.DictReader(fp))
def table(f,x):
 with open(f,'w',encoding='utf-8',newline='') as fp:
  w=csv.DictWriter(fp,fieldnames=x[0]);w.writeheader();w.writerows(x)
def words(s):return re.findall(r'\w+',s.lower())
def z(x):return (x-x.mean())/max(x.std(),1e-8)
def local(m,qs):
 from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS
 def cnt(x):return Counter(k for k in x if k not in ENGLISH_STOP_WORDS and len(k)>1)
 toks=[];speakers=[]
 for v in m:
  t=words(v['content']);toks+=t;speakers+=[' '+' '.join(words(v['speaker']))+' ']*len(t)
 blocks=[cnt(toks[u:u+128]) for u in range(0,len(toks),128)]
 n=len(blocks);df=Counter(k for t in blocks for k in t)
 length=np.array([sum(b.values()) for b in blocks])
 den=1.2*(.25+.75*length/max(length.mean(),1e-9))
 for q in qs:
  v=words(q['query']);query=' '+' '.join(v)+' ';s=np.zeros(n)
  for k in cnt(v):
   if not df[k]:continue
   tf=np.array([b[k] for b in blocks]);s+=np.log((n+1)/(df[k]+.5))*(tf*2.2)/(tf+den)
  selected={p for p in set(speakers) if p.strip() and p in query}
  matched=np.zeros(n*128);matched[:len(toks)]=[p in selected for p in speakers]
  bare=z(s);speak=bare+2*z(matched.reshape(n,128).mean(1));neighbor=(np.r_[0,bare[:-1]]+np.r_[bare[1:],0])/2
  yield dict(bm=bare,speaker=speak,near=bare+neighbor,local=speak+neighbor)
def top(x):return np.argsort(-x,kind='stable')
def rank(x):return 1+np.argsort(top(x))
def joined(source,archive,split='test'):
 meetings=[json.loads(line) for line in open(source) if line.strip()]
 key=lambda qs:tuple(q['query'] for q in qs)
 where={key(m['specific_query_list']):i for i,m in enumerate(meetings)}
 assert len(where)==len(meetings)
 reads=set()
 with zipfile.ZipFile(archive) as zipf:
  for f in sorted(zipf.namelist()):
   if not ('/ExplainMeetSum/'+split+'/' in f and f.endswith('.json')):continue
   obj=json.loads(zipf.read(f))
   qs=obj['explainable_qmsum']['specific_query_list']
   i=where[key(qs)]
   assert i not in reads
   reads.add(i);original=meetings[i]
   assert len(obj['meeting_transcripts'])==len(original['meeting_transcripts'])
   ends={};nt=0
   for ti,(t,ref) in enumerate(zip(obj['meeting_transcripts'],original['meeting_transcripts'])):
    assert t['content']==ref['content'] and t['speaker']==ref['speaker']
    flat=[]
    for si,s in enumerate(t['sentence_level_content']):
     st=s['dialogue_sentence'];tokens=words(st);flat+=tokens
     ends[ti,si]=(nt,nt+len(tokens),st);nt+=len(tokens)
    assert flat==words(ref['content'])
   yield i,Path(f).stem,original,obj,qs,ends,nt
 if split=='test':assert len(reads)==len(meetings)==35
def evidence(q,ends):
 ids={};n=0
 for a in q['explainable_answer']:
  for e in a['evidence']:
   if e['type']!='CES':continue
   loc=(e['turn_index'],e['sent_index'])
   start,end,s=ends[loc]
   assert e['content']==s and end>start
   n+=1;ids[loc]=(start,end)
 return ids,n
def build():
 fixed=defaultdict(list);vectors=defaultdict(list)
 for r in rows(D/'auswahl.csv'):
  if r['model'] in ('bm','speaker','near','local','lb_mix_tree'):
   fixed[int(r['meeting']),int(r['qid']),r['model']].append(r)
 for r in rows(O/'vektoren.csv'):
  s=vectors[int(r['i']),int(r['q'])];assert int(r['window'])==len(s);s.append(float(r['cosine']))
 out=[];labels=[];zero=[];nref=0
 for i,name,orig,obj,qs,ends,nt in joined(D/'test.jsonl',D/'ems.zip'):
  base=local(orig['meeting_transcripts'],orig['specific_query_list'])
  for j,(q,rankings) in enumerate(zip(qs,base,strict=True)):
   f=fixed[i,j,'bm'][0];assert int(f['words'])==nt
   methods={}
   for k,x in rankings.items():
    ids=tuple(int(u) for u in top(x)[:4])
    assert ids==tuple(map(int,fixed[i,j,k][0]['windows'].split())),(i,j,k,ids)
    methods[k]=ids
   for r in fixed[i,j,'lb_mix_tree']:methods['lb'+r['seed']]=tuple(map(int,r['windows'].split()))
   dense=np.asarray(vectors[i,j]);assert len(dense)==len(rankings['bm'])
   methods['dense']=top(dense)[:4]
   methods['rrf']=top(1/(60+rank(dense))+1/(60+rank(rankings['local'])))[:4]
   methods['shift']=[(u+len(dense)//2)%len(dense) for u in methods['local']]
   ids,m=evidence(q,ends);nref+=m
   if not ids:zero.append((i,name,j));continue
   for (t,s),(a,b) in ids.items():labels.append(dict(i=i,q=j,turn=t,sentence=s,start=a,end=b))
   for k,selected in methods.items():
    out.append(dict(i=i,q=j,file=name,domain=obj['domain'],speaker=f['speaker'],method=k,windows=' '.join(map(str,selected)),size=nt))
 assert len(labels)==1615 and nref==1651 and len(zero)==1
 print('excluded (no CES):',zero)
 table(D/'positionen.csv',sorted(labels,key=lambda x:(x['i'],x['q'],x['turn'],x['sentence'])))
 table(D/'fenster.csv',sorted(out,key=lambda x:(x['i'],x['q'],x['method'])))
if __name__=='__main__':build()
