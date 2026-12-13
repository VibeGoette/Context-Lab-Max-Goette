"""One targeted lexical intervention, retaining the underlying labels."""
from direkt import predict,cases,O,table
import re
def rewrite(s):
 repl={'bestätigt':'fest vereinbart','verbindlich':'bindend','zugesagt':'versprochen','freigegeben':'genehmigt'}
 return re.sub(r'\b('+'|'.join(repl)+r')\b',lambda m:repl[m.group()],s)
def run():
 rows=[]
 for c in cases():
  l=c['lines'];t=list(map(rewrite,l));a,s=predict(c['goal'],c['scope'],l);b,z=predict(c['goal'],c['scope'],t)
  rows.append(dict(id=c['id'],changed=int(l!=t),gold=c['day'],before=a,after=b,cite=z,day_ok=int(z>0 and b==c['day']),day_wrong=int(z>0 and b!=c['day']),ok_before=int(a==c['day']),ok_after=int(b==c['day'])))
 table(O/'sprache.csv',rows)
 for sub in [rows,[r for r in rows if r['changed']]]:
  print(len(sub),{k:sum(r[k] for r in sub) for k in ('day_ok','day_wrong','ok_before','ok_after')})
if __name__=='__main__':run()
