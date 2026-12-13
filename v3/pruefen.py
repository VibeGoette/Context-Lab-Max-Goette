"""Audit the exported scores independently of retrieval and verify the trained binaries."""
import csv, json, hashlib, re, collections
from pathlib import Path
from statistics import mean
P=Path(__file__).resolve().parent
def verify():
 for fn in ['freeze.sha256','freeze2.sha256']:
  for line in open(P/fn):
   h,f=line.strip().split('  ');assert hashlib.sha256((P/f).read_bytes()).hexdigest()==h,f
 for s in (17,31,53):
  for key,sz in [('jepa',860160),('lb',14320),('init',14320),('random',860160)]:
   assert (P/'modell'/f'{s}_{key}.bin').stat().st_size==sz
 allrows={};infos={}
 for file,num in [('test',244),('val',237),('reserve_val',237),('reserve_train',1095)]:
  rows=collections.defaultdict(list)
  for r in csv.DictReader(open(P/'resultate'/(file+'.csv'))):
   q=int(r['meeting']),int(r['qid'])
   assert len(set(map(int,r['windows'].split())))==4
   assert int(r['hits'])/512==float(r['precision'])
   assert (int(r['hits'])==0)==int(r['miss'])
   rows[q].append(r)
  assert len(rows)==num
  allrows[file]=rows
  print(file,num,'questions,',sum(map(len,rows.values())),'selections')
 for k,rr in allrows['val'].items():
  assert next(r['hits'] for r in rr if r['model']=='s2_n1')==next(r['hits'] for r in allrows['reserve_val'][k] if r['k']=='0')
 for k,rr in allrows['test'].items():
  assert all(len([r for r in rr if r['model']==m])==3 for m in ['jepa','lb','lb_mix_tree'])
  h={r['model']:int(r['hits']) for r in rr if r['seed']=='0'}
  assert h['local']==h['s2_n1'] and h['speaker']==h['s2_n0']
  assert max(int(r['hits']) for r in rr)<=h['oracle']
  infos[k]=h
 for k,n in [('bm',54),('speaker',45),('local',52)]:assert sum(h[k]==0 for h in infos.values())==n
 assert infos[3,0]['bm']==227 and infos[3,0]['local']==0 and infos[13,7]['local']==304 and infos[13,7]['bm']==0
 assert sum(h['local']>0 and h['bm']==0 for h in infos.values())==18
 assert sum(h['local']==0 and h['bm']>0 for h in infos.values())==16
 print('tables and frozen configuration OK')
 return allrows
def raw(allrows):
 from daten import get
 seen=set();count=0
 for part in ('train','test','val'):
  for i,(m,qs) in enumerate(get(part)):
   sha=hashlib.sha256(json.dumps(m).encode()).hexdigest()
   assert sha not in seen;seen.add(sha)
   ids=[z for z,(_,t) in enumerate(m) for tok in re.finditer(r'\w+',t.lower())]
   for j,(_,spans) in enumerate(qs):
    selected=set(k for lo,hi in spans for k in range(int(lo),int(hi)+1))
    bywindow=collections.Counter(w//128 for w,v in enumerate(ids) if v in selected)
    assert sum(bywindow.values())>0
    for fn in {'test':['test'],'train':['reserve_train'],'val':['val','reserve_val']}[part]:
     for r in allrows[fn][i,j]:
      assert 0<=min(map(int,r['windows'].split())) and max(map(int,r['windows'].split()))*128<len(ids)
      got=sum(bywindow[k] for k in map(int,r['windows'].split()))
      assert got==int(r['hits']) and got/sum(bywindow.values())==float(r['recall'])
      count+=1
 print('Unique meetings',len(seen),'independently verified selections',count)
if __name__=='__main__':
 import sys
 a=verify()
 if '--raw' in sys.argv:raw(a)
