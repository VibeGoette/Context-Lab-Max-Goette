from pathlib import Path
import numpy as np,sys,json,hashlib
P=Path(__file__).resolve().parent
from daten import words
allseen=set();meta={}
for tag in ['test','val','train']:
 rows=[]
 for line in (Path(sys.argv[1])/(tag+'.jsonl')).read_text().splitlines():
  z=json.loads(line);ts=z['meeting_transcripts']
  l=sum(len(words(t['content']))for t in ts)
  digest=hashlib.sha256(' '.join(x for t in ts for x in words(t['content'])).encode()).hexdigest()
  assert digest not in allseen
  allseen.add(digest);rows.append([l,digest,len(z['specific_query_list'])])
 meta[tag]=rows
 print(tag,len(rows),sum(x[2] for x in rows),np.percentile([x[0]for x in rows],[0,50,100]),sum(x[0]for x in rows),sum(x[0]//128<4 for x in rows))
(P/'meetings.json').write_text(json.dumps(meta,indent=2)+'\n')
