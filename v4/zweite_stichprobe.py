from belege import *
from auswertung import score,ci,mean
def run():
 x=[];refs=[];zero=[];seen=set()
 for i,name,orig,obj,qs,ends,nt in joined(D/'train.jsonl',D/'ems.zip','train'):
  seen.add(i)
  for j,(q,f) in enumerate(zip(qs,local(orig['meeting_transcripts'],orig['specific_query_list']),strict=True)):
   ids,_=evidence(q,ends)
   if not ids:zero.append((i,j));continue
   for (t,s),(a,b) in ids.items():refs.append(dict(i=i,q=j,turn=t,sentence=s,start=a,end=b))
   for k,v in f.items():
    win=tuple(map(int,top(v)[:4]))
    x.append(dict(i=i,q=j,method=k,ces=len(ids),windows=' '.join(map(str,win)),**score(ids.values(),win)))
 print('exclusions:',len(zero),zero[:5],'unmatched',set(range(162))-seen,'included',len(x)//4,len(seen))
 table(D/'folge_positionen.csv',refs)
 table(D/'folge_fenster.csv',[{k:r[k] for k in ('i','q','method','windows')} for r in x])
 evaluate()
def evaluate():
 labels=defaultdict(list);res=[]
 for r in rows(D/'folge_positionen.csv'):labels[r['i'],r['q']].append((int(r['start']),int(r['end'])))
 for r in rows(D/'folge_fenster.csv'):
  ids=labels[r['i'],r['q']]
  res.append(dict(**r,ces=len(ids),**score(ids,map(int,r['windows'].split()))))
 table(O/'folge.csv',res)
 sel=lambda k:[r for r in res if r['method']==k]
 vec=lambda k,t:np.array([r[t] for r in sel(k)])
 results=[];contrasts=[]
 for k in ('bm','speaker','near','local'):
  assert [(r['i'],r['q']) for r in sel(k)]==[(r['i'],r['q']) for r in sel('local')]
  results.append(dict(method=k,n=len(sel(k)),ces=sum(vec(k,'ces')),frac=mean(vec(k,'fraction')),none=sum(vec(k,'none')),all=sum(vec(k,'all'))))
  if k!='local':
   for t in ('fraction','none'):
    contrasts.append(dict(alt='local',base=k,target=t,**ci(vec('local',t)-vec(k,t),[int(r['i']) for r in sel(k)])))
 table(O/'folge_mittel.csv',results);table(O/'folge_vergleiche.csv',contrasts)
if __name__=='__main__':run()
