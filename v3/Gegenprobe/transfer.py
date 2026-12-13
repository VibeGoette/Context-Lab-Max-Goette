"""Vergleich im gelesenen Archiv. Parameter vor Testanwendung anhand dev gewählt."""
from lesen import *
from collections import defaultdict
def nearby(msgs,k):
    # Stronger hand-built check. Start from preceding domain cues in the history.
    dom=task(k);last=None;found=[]
    for j,_,t in msgs:
        cues=[d for d,reg in enumerate(CUES) if reg.search(t)]
        if len(cues)==1:last=cues[0]
        elif cues:last=dom if dom in cues else None
        for m in DAY.finditer(t):found.append((int(last==dom),j,m.start(),m[1].lower()))
    return max(found)[-1] if found else ''
def test():
    fitted=fit_rank(dialogues('dev'));dic=dictionary()
    table=[];boot=[]
    for part in ('test','train'):
        x=read(part);states=[];texts=[]
        for name,ts in x:
            states.append((name,[(j,t,'',state) for j,who,t,state in ts if who=='USER']))
            texts.append(select(ts,False))
        memory=Archive(pack(texts,dic))
        rr={name:memory.get(i) for i,(name,_) in enumerate(x)}
        rows=list(replay(fitted,states,rr))
        print(part)
        evaluate_read(rows,2.)
        for r in rows:
            pred=nearby(rr[r['id']],r['slot'])
            r['bereich']='offen' if not pred else 'korrekt' if pred in r['expected'].split('|') else 'falsch'
        save('fragen_'+part+'.csv',rows)
        for group in ('alle','mehrere'):
            sl=[r for r in rows if group=='alle' or r['choices']>1]
            for m in ('suchregel','bereich','sortierung','rueckfrage','einzeln'):
                c=Counter(r[m] for r in sl)
                table.append(dict(data=part,group=group,method=m,n=len(sl),correct=c['korrekt'],wrong=c['falsch'],open=c['offen']))
        for m,b in [('sortierung','suchregel'),('sortierung','bereich'),('rueckfrage','sortierung')]:
            counts=defaultdict(lambda:[0,0,0])
            for r in rows:
                a=counts[r['id']];a[0]+=int(r[m]=='korrekt')-int(r[b]=='korrekt')
                a[1]+=int(r[m]=='falsch')-int(r[b]=='falsch');a[2]+=1
            X=np.array(list(counts.values()))
            rng=np.random.default_rng(12884);arr=[]
            for _ in range(100):
                ss=X[rng.integers(len(X),size=(100,len(X)))].sum(axis=1)
                arr.append(ss[:,:2]/ss[:,2:3])
            for j,t in enumerate(('korrekt','falsch')):
                low,high=np.quantile(np.concatenate(arr)[:,j],[.025,.975])
                boot.append(dict(data=part,method=m,reference=b,target=t,diff=round(float(X[:,j].sum()/len(rows)),6),low=round(float(low),6),high=round(float(high),6),dialogs=len(counts)))
    save('antworten.csv',table);save('differenz_antworten.csv',boot)
if __name__=='__main__':test()
