from pruefregel import *
from zweiter_prompt import prompt
from belege import *
from math import comb
from statistics import median
def run():
 x=json.loads((D/'faelle.json').read_text())
 y=[json.loads(line) for line in open(O/'deutsch2.jsonl')]
 assert len(x)==len(y)==64
 results=[];scores=[]
 for c,r in zip(x,y):
  assert c['id']==r['id'] and hashlib.sha256(prompt(c['goal'],c['scope'],c['lines']).encode()).hexdigest()==r['sha']
  a,u=parse(r['text'])
  for m in ['letzter','offen','roh','tag','regel']:
   if m=='letzter':pred=days(' '.join(c['lines']))[-1];cite=0
   elif m=='offen':pred='OFFEN';cite=0
   else:
    pred=check(c['goal'],c['scope'],c['lines'],a,u,m)
    cite=u if pred in DAYS else 0
   results.append(dict(id=r['id'],method=m,gold=c['day'],source=c['source'],answer=pred,citation=cite,day_ok=int(pred in DAYS and pred==c['day']),day_wrong=int(pred in DAYS and pred!=c['day']),day_cite_ok=int(pred in DAYS and pred==c['day'] and cite==c['source']),open_ok=int(pred=='OFFEN'==c['day']),open_lost=int(pred=='OFFEN' and c['day']!='OFFEN'),error=int(pred=='FORMAT'),ok=int(pred==c['day'])))
 table(O/'deutsch2_je_fall.csv',results)
 for m in ['letzter','offen','roh','tag','regel']:
  g=[r for r in results if r['method']==m]
  z={k:sum(r[k] for r in g) for k in ('day_ok','day_wrong','day_cite_ok','open_ok','open_lost','error','ok')}
  z['pairs']=sum(g[i]['ok']*g[i+1]['ok'] for i in range(0,len(g),2))
  z['families']=sum(all(r['ok'] for r in g[i:i+4]) for i in range(0,len(g),4))
  assert sum(z[k] for k in ['day_ok','day_wrong','open_ok','open_lost','error'])==64
  scores.append(dict(method=m,**z))
 table(O/'deutsch2_summe.csv',scores)
 raw=scores[2];new=scores[4]
 n=raw['day_ok']+raw['day_wrong'];k=new['day_ok']+new['day_wrong']
 out={'retained':new['day_ok']/raw['day_ok'],'random_err':k*raw['day_wrong']/n,'random_correct':k*raw['day_ok']/n,'median_seconds':median(r['seconds'] for r in y),'input_tokens':sum(r['tokens'] for r in y),'output_tokens':sum(r['generated'] for r in y)}
 (O/'deutsch2_kontrolle.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':run()
