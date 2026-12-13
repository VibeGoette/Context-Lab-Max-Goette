from pathlib import Path
import numpy as np,csv,collections
base=Path(__file__).resolve().parent
with open(base/'resultate'/'mehrdeutig.csv','w') as f:
 out=csv.writer(f);out.writerow(['split','gruppe','fragen','dialoge','suchregel','bereich','sortierung','netto_bereich_vs_suchregel','ci_low','ci_high'])
 for part in ['test','train']:
  d=list(csv.DictReader(open(base/'archiv'/('fragen_'+part+'.csv'))))
  for g in ['alle','mehrere','hoechstens_ein']:
   rows=[r for r in d if g=='alle' or (int(r['choices'])>1)==(g=='mehrere')]
   pairs=collections.defaultdict(list)
   for r in rows: pairs[r['id']].append(int(r['bereich']=='korrekt')-int(r['suchregel']=='korrekt'))
   x=np.array([[sum(z),len(z)] for z in pairs.values()])
   rng=np.random.default_rng(20261213)
   bs=np.vstack([x[rng.integers(len(x),size=(100,len(x)))].sum(1) for i in range(100)])
   cnt=[sum(r[k]=='korrekt' for r in rows) for k in ['suchregel','bereich','sortierung']]
   out.writerow([part,g,len(rows),len(x),*cnt,(cnt[1]-cnt[0])/len(rows),*np.quantile(bs[:,0]/bs[:,1],[.025,.975])])
