from pathlib import Path
import csv,json,hashlib,random,re,os,urllib.request
P=Path(__file__).resolve().parent
D=Path(os.environ.get('DATEN',str(P/'cache')));D.mkdir(exist_ok=True,parents=True)
O=P/'resultate';O.mkdir(exist_ok=True)
def get():
 f=D/'test.jsonl'
 if not f.exists():urllib.request.urlretrieve('https://raw.githubusercontent.com/Yale-LILY/QMSum/main/data/ALL/jsonl/test.jsonl',f)
 x=f.read_bytes();assert hashlib.sha1(b'blob '+str(len(x)).encode()+b'\0'+x).hexdigest()=='62a6e28bd984d1e1ebf90cf8ec100041bfbc0913'
 return [json.loads(r) for r in x.decode().split('\n') if r.strip()]
def chosen(meetings):
 rng=random.Random(20261216)
 return [(i,rng.randrange(len(m['specific_query_list']))) for i,m in enumerate(meetings)]
def blocks(m):
 seg=[];n=0
 for tid,t in enumerate(m['meeting_transcripts']):
  s=t['content'];marks=list(re.finditer(r'\w+',s.lower()));assert len(s)==len(s.lower())
  j=0
  while j<len(marks):
   if n%128==0:seg.append([])
   k=min(len(marks),j+128-n%128)
   seg[-1].append((tid,k-j,t['speaker'],s[marks[j].start() if j else 0:marks[k].start() if k<len(marks) else len(s)].strip()))
   n+=k-j;j=k
 return seg,n
def load():
 meetings=get();sub=set(chosen(meetings));out={}
 for x in csv.DictReader(open(P.parent/'resultate'/'test.csv')):
  if x['model'] in ('bm','local','oracle','speaker','near'):
   key=int(x['meeting']),int(x['qid'])
   out.setdefault(key,{})[x['model']]=x
 tasks={}
 for i,m in enumerate(meetings):
  seg,n=blocks(m)
  for qi,v in enumerate(m['specific_query_list']):
   z=out[i,qi];gold={k for l,h in v['relevant_text_span'] for k in range(int(l),int(h)+1)}
   for meth in (['bm','local','shift','oracle'] if (i,qi) in sub else ['bm','local']):
    row=z[meth if meth!='shift' else 'local'];assert int(row['words'])==n
    ids=sorted((int(a)+(len(seg)//2 if meth=='shift' else 0))%len(seg) for a in row['windows'].split())
    hits=sum(c for j in ids for k,c,_,_ in seg[j] if k in gold)
    if meth!='shift':assert hits==int(row['hits'])
    num=sum(c for j in ids for k,c,_,_ in seg[j]);assert num<=512
    passage='\n[...]\n'.join('\n'.join(name+': '+t for k,c,name,t in seg[j]) for j in ids)
    tasks[i,qi,meth]=dict(q=v['query'],passage=passage,hits=hits,n=num,domain=row['domain'],subset=(i,qi) in sub,windows=ids)
 assert len(tasks)==558
 return tasks
def prompt(v):
 return 'Answer the question briefly using only the meeting excerpts below. If the excerpts do not provide an answer, say UNKNOWN.\n\n'+v['passage']+'\n\nQuestion: '+v['q']+'\nAnswer:'
def digest(v):return hashlib.sha256(prompt(v).encode()).hexdigest()
if __name__=='__main__':
 t=load();print(len(t),len(set(digest(v) for v in t.values())))
