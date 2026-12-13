"""Reine Textauswahl. Der Fragesteller nennt Dienst und Feld, jedoch keinen Wert."""
from multi import *
from archiv import read,select,pack,dictionary,Archive
from sklearn.feature_extraction import DictVectorizer
from sklearn.linear_model import LogisticRegression
DAY=re.compile(r"\b("+'|'.join(DAYS)+r")s?\b",re.I)
CUES=(r"hotel|room|guest ?house|night\w*|stay\w*|bed|lodg\w*|accommodation|check in|star\w*|parking",
      r"train\w*|depart\w*|leav\w*|station|rail\w*|arriv\w*|ticket\w*|travel\w*|journey|return|going|go to",
      r"restaurant\w*|dinn\w*|eat\w*|table|lunch|food|dine|cuisine|reservation|meal|hungry")
CUES=[re.compile(r'\b(?:'+s+r')\b',re.I) for s in CUES]
def task(k):return ['hotel','train','restaurant'].index(k.split('-')[0])
def candidates(msgs,slot):
    d=task(slot);words=[s for j,who,s in msgs]
    matches=[(pos,m) for pos,s in enumerate(words) for m in DAY.finditer(s)]
    out=[]
    for i,(pos,m) in enumerate(matches):
        day=m[1].lower()
        x={'first':float(i==0),'last':float(i==len(matches)-1),'same_earlier':float(i>0 and matches[i-1][0]==pos),
           'same_later':float(i+1<len(matches) and matches[i+1][0]==pos),
           'instead':float(bool(re.search(r'\b(instead|actually|rather|how about|different|change|try|switch|then|what about)\b',words[pos],re.I)))}
        for off in (0,-1,-2,1):
            t=pos+off
            if 0<=t<len(words):
                found=[bool(reg.search(words[t])) for reg in CUES]
                x[f'{off}self']=int(found[d]);x[f'{off}other']=int(any(v for j,v in enumerate(found) if j!=d))
        for j,reg in enumerate(CUES):
            hit=[k for k in range(pos+1) if reg.search(words[k])]
            x['recent'+('self' if j==d else 'other'+str(j))]=(1./(1+pos-hit[-1])) if hit else 0
        # The dialogue is already over at query time. No system turn or label is passed.
        out.append((day,msgs[pos][0],x))
    return out
def questions(dialogs):
    for name,ts in dialogs:
        for k,vals,i,chg,lit in targets(ts):
            if k in SLOTS and vals&set(DAYS):yield name,k,vals
def as_user(d):
    return {name:[(j,'USER',text) for j,text,p,v in ts] for name,ts in d}
def fit_rank(dialogs):
    data=as_user(dialogs);feat=[];lab=[]
    for name,key,values in questions(dialogs):
        cs=candidates(data[name],key)
        if len(set(d for d,i,z in cs))<2:continue
        for d,i,z in cs:feat.append(z);lab.append(int(d in values))
    vec=DictVectorizer()
    clf=LogisticRegression(C=1.,max_iter=500,random_state=0).fit(vec.fit_transform(feat),lab)
    return vec,clf
def replay(model,ds,records):
    vec,clf=model
    for name,slot,values in questions(ds):
        t=records[name]
        ref=reader([(j,s) for j,who,s in t],slot)
        cs=candidates(t,slot)
        rank={}
        if cs:
            score=clf.decision_function(vec.transform([c[2] for c in cs]))
            for (day,j,_),s in zip(cs,score):rank[day]=max((s,j),rank.get(day,(-1e10,-1)))
        order=sorted(rank,key=lambda d:rank[d],reverse=True)
        a=order[0] if order else ''
        gap=rank[a][0]-rank[order[1]][0] if len(order)>1 else 999.
        yield dict(id=name,slot=slot,choices=len(rank),expected='|'.join(sorted(values)),baseline=ref,rank=a,turn=rank[a][1] if a else -1,margin=round(gap,6))
def evaluate_read(rows,thresh):
    def score(y,r):return 'offen' if not y else 'korrekt' if y in r['expected'].split('|') else 'falsch'
    for r in rows:
        a=r['rank'];gap=r['margin']
        pred={'suchregel':r['baseline'],'einzeln':a if r['choices']<2 else '','sortierung':a,'rueckfrage': a if gap>=thresh else ''}
        for method,value in pred.items():r[method]=score(value,r)
    for k in ['suchregel','einzeln','sortierung','rueckfrage']:
        print(k,Counter(r[k] for r in rows),Counter(r[k] for r in rows if r['choices']>=2))
def develop():
    a,b=split_dev(dialogues('dev'))
    rows=list(replay(fit_rank(a),b,as_user(b)))
    for threshold in [0,.5,1.,1.5,2.,2.5,3.]:
        print('threshold',threshold)
        evaluate_read(rows,threshold)
    save('leserentwicklung.csv',rows)
if __name__=='__main__':develop()
