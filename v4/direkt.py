"""Exploratory application of the frozen check to every proposed day."""
from faelle import cases
from pruefregel import check,days
from belege import table,O
def predict(goal,scope,lines):
 passing={}
 for i,line in enumerate(lines,1):
  for d in days(line):
   if check(goal,scope,lines,d,i,'regel')==d:passing[d]=i
 return next(iter(passing.items())) if len(passing)==1 else ('OFFEN',0)
def run():
 x=[]
 for c in cases():
  d,s=predict(c['goal'],c['scope'],c['lines'])
  ok=int(d==c['day'])
  x.append(dict(id=c['id'],gold=c['day'],source=c['source'],day=d,cite=s,day_ok=int(ok and s>0),day_wrong=int(not ok and s>0),day_cite_ok=int(ok and s>0 and s==c['source']),open_ok=int(ok and not s),open_lost=int(not ok and not s),ok=ok))
 table(O/'direkt.csv',x)
 a={k:sum(r[k] for r in x) for k in ['day_ok','day_wrong','day_cite_ok','open_ok','open_lost','ok']}
 a['pairs']=sum(x[i]['ok']*x[i+1]['ok'] for i in range(0,len(x),2))
 a['families']=sum(all(r['ok'] for r in x[i:i+4]) for i in range(0,len(x),4))
 table(O/'direkt_summe.csv',[a])
 print(a)
if __name__=='__main__':run()
