"""Consolidate all results and audit movement across the top-four boundary post hoc."""
from analyse import P,save
from collections import defaultdict, Counter
import csv,json,sys
overview=[];flow=[]
for tag in sys.argv[1:] or ['test','val','train']:
    z=json.loads((P/(tag+'_report.json')).read_text())
    d=json.loads((P/(tag+'_budget.json')).read_text())
    for name,v in z['groups']['all']['methods'].items():
        x=d.get(name,{})
        overview.append(dict(split=tag,method=name,**v,full_share=x.get('share',''),full_miss=x.get('miss','')))
    m=defaultdict(dict)
    with (P/(tag+'_rows.csv')).open()as f:
        for x in csv.DictReader(f):
            m[int(x['meeting']),int(x['qid'])][x['method']]=int(x['hits'])
    c=Counter()
    for (i,j),v in m.items():
        a,b,h=tuple(int(v[n]>0) for n in ('local','bge','mix'))
        c[a,b,h]+=1
    for a in range(2):
        for b in range(2):
            flow.append(dict(split=tag,local_hit=a,bge_hit=b,mix_miss=c[a,b,0],mix_hit=c[a,b,1]))
    assert sum(c.values())==z['groups']['all']['n']
    print(tag,flow[-4:])
save('ergebnisse.csv',overview)
save('uebergaenge.csv',flow)
