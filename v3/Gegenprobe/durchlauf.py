"""Gezielter Ausfall des letzten expliziten Wochentags. Eine Kette statt Einzelmessungen."""
from transfer import nearby
from lesen import *
from journal import open_pair,head,deliver,queue,verified,add
import tempfile
def pipeline(part,model,dic):
    ds=read(part)
    states=[(k,[(i,t,'',state) for i,w,t,state in ts if w=='USER']) for k,ts in ds]
    raw=[select(ts,False) for _,ts in ds]
    plain=[];healed=[];missing=0
    with tempfile.TemporaryDirectory() as d:
        src,arc=open_pair(d)
        with src:
            for (name,_),turns in zip(ds,raw):
                for i,w,text in turns:add(src,name,str(i),json.dumps([i,w,text],ensure_ascii=False))
        with arc:
            for (name,_),turns in zip(ds,raw):
                last=max((j for j,t in enumerate(turns) if DAY.search(t[2])),default=-1)
                missing+=int(last>=0)
                data=[]
                for j,e in enumerate(queue(src,name)):
                    if j!=last:
                        deliver(arc,e)
                        data.append(tuple(json.loads(e[2])))
                plain.append(data)
        for (name,_),full in zip(ds,raw):
            reason,items,cost=verified(src,arc,name)
            docs=[tuple(json.loads(t)) for _,t in items]
            assert docs==full
            healed.append(docs)
        src.close();arc.close()
    # Full archives only. The direct baseline receives whatever text arrived.
    mem=Archive(pack(healed,dic))
    def score(data):
        rr={key:records for (key,_),records in zip(ds,data)}
        ans=list(replay(model,states,rr))
        for r in ans:
            answer=nearby(rr[r['id']],r['slot'])
            r['bereich']='offen' if not answer else 'korrekt' if answer in r['expected'].split('|') else 'falsch'
            r['rang']='offen' if not r['rank'] else 'korrekt' if r['rank'] in r['expected'].split('|') else 'falsch'
            r['mit_rueckfrage']='offen' if r['margin']<2 else r['rang']
        return ans
    blind=score(plain)
    repaired=score([mem.get(i) for i in range(len(ds))])
    earlier=list(csv.DictReader(open(OUT/f'fragen_{part}.csv',encoding='utf-8')))
    rows=[]
    for a,b,o in zip(blind,repaired,earlier,strict=True):
        assert a['id']==b['id']==o['id'] and a['slot']==b['slot']==o['slot']
        assert b['bereich']==o['bereich'] and b['rang']==o['sortierung'] and b['mit_rueckfrage']==o['rueckfrage']
        rows.append(dict(data=part,id=a['id'],slot=a['slot'],**{stage+'_'+m:r[m] for stage,r in [('vor',a),('nach',b)] for m in ['bereich','rang','mit_rueckfrage']}))
    print(part,missing,'von',len(ds),'Dialogen gezielt gekürzt')
    for key in list(rows[0])[3:]:print(key,Counter(r[key] for r in rows))
    return rows
if __name__=='__main__':
    m=fit_rank(dialogues('dev'));d=dictionary()
    save('durchlauf.csv',pipeline('test',m,d)+pipeline('train',m,d))
