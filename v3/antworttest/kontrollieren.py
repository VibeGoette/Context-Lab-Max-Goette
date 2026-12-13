"""Recount all reported primary metrics, outputs and paired cases offline using the standard library."""
from pathlib import Path
import hashlib, csv, json, statistics, collections
P=Path(__file__).resolve().parent
O=P/'resultate'
def read(f):return list(csv.DictReader(open(O/(f+'.csv'))))
def verify():
 for file in ('plan.sha256','ergaenzung.sha256'):
  for l in (P/file).read_text().splitlines():
   sha,name=l.split('  ');assert hashlib.sha256((P/name).read_bytes()).hexdigest()==sha,name
 original={(int(r['meeting']),int(r['qid']),r['model']):r for r in csv.DictReader(open(P.parent/'resultate/test.csv')) if r['model'] in ('bm','local','oracle')}
 for m,expected,n in [('flan',536,244),('clean',377,244),('qwen',70,35)]:
  gen={r['sha']:r for f in O.glob(m+'*.jsonl') for r in map(json.loads,f.read_text().splitlines())}
  assert len(gen)==expected and all(r['m']<=64 for r in gen.values())
  if m=='clean':
   gen.update({r['sha']:r for f in O.glob('flan_*.jsonl') for r in map(json.loads,f.read_text().splitlines())})
  table=read(m);by={}
  for r in table:
   k=int(r['i']),int(r['q']);name=r['method']
   assert r['digest'] in gen and int(r['tokens'])==gen[r['digest']]['n']
   if name!='shift':
    assert int(r['hits'])==int(original[k+(name,)]['hits'])
   assert int(r['words'])<=512
   by.setdefault(k,{})[name]=r
  assert len(by)==n and len(table)==2*n+(70 if m=='flan' else 0)
  assert len(set(i for i,j in by))==35
  for s in read(m+'_stats'):
   if s['group']!='all':continue
   a,b=[statistics.mean(float(z[k][s['measure']]) for z in by.values()) for k in ('bm','local')]
   assert abs(a-float(s['baseline']))<1e-8 and abs(b-float(s['alt']))<1e-8 and abs(b-a-float(s['diff']))<1e-8
  if m!='clean':
   ratings=read(m+'_rubrik')
   assert len(ratings)==35 and len({r['meeting'] for r in ratings})==35
   assert all(int(r[k]) in range(3) for r in ratings for k in ('bm','local'))
  paired=read(m+'_paired');more=[r for r in paired if float(r['d_hits'])>0]
  win=sum(float(r['d_RL'])>0 and float(r['d_cos'])>0 for r in more)
  loss=sum(float(r['d_RL'])<0 and float(r['d_cos'])<0 for r in more)
  if m=='flan':assert (len(more),win,loss)==(100,24,23)
  if m=='clean':assert (len(more),win,loss)==(100,26,26)
  print(m,n,'pairs. More marked text',len(more),'both better',win,'both worse',loss)
 assert len(read('reverse'))==70 and len(read('frage_als_antwort'))==244
 assert sum(int(x['changed']) for x in read('reverse') if x['method']=='local')==25
 print('Verified offline.')
if __name__=='__main__':verify()

def qwen_abstention():
 grades={int(r['meeting']):int(r['local'])-int(r['bm']) for r in read('qwen_rubrik')}
 off={(int(r['i']),r['method']):int(r['empty']) for r in read('qwen')}
 both=[k for k in grades if not off[k,'bm'] and not off[k,'local']]
 assert len(both)==24
 assert sum(v>0 for v in grades.values())==9 and sum(v<0 for v in grades.values())==1
 assert sum(v>0 and off[k,'bm'] for k,v in grades.items())==5
 assert sum(grades[k]>0 for k in both)==4 and sum(grades[k]<0 for k in both)==1
 print('Qwen answers in both arms',len(both),'better 4 / tied 19 / worse 1')
if __name__=='__main__':qwen_abstention()
