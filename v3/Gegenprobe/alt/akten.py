"""Auftrag -> Partner -> Ziel. Zwei Suchwege. Eigenständiges Soll aus Ereignissen."""
from dataclasses import dataclass
from functools import lru_cache
import random as R
import hashlib,json
from leser import CODES,TEMPLATES
from typing import NamedTuple
DAY=15
SCENES=('sauber','nur_akte','nur_text','fremd','verspaetet','zukunft','stapel','storno','negation','gleichstand','beide_fehlen','umformuliert')
SETS={'entwicklung':(200_000,40),'pruefung':(400_000,150),'mix':(600_000,100)}
class Msg(NamedTuple):
    uid:str
    subject:str
    arrival:int
    effective:int
    code:str
    text:str
class Box(NamedTuple):
    via_a:tuple
    via_b:tuple
    head:int
    fingerprint:bytes
    common:bytes
def digest(msgs):
    return hashlib.sha256(json.dumps(sorted(msgs),separators=(',',':'),ensure_ascii=False).encode()).digest()
class Case(NamedTuple):
    idx:int
    depth:int
    start:str
    scene:str
    salt:int
    tags:tuple
    level:int
    extra:str
def cases(name):
    seed,n=SETS[name]
    out=[]
    for j in range(n):
        for k,scene in enumerate(SCENES):
            ix=seed+j*len(SCENES)+k
            r=R.Random(ix)
            d=j%3+1
            tags=(scene,)
            extra=''
            if name=='mix':
                oth=r.choice([v for v in SCENES if v not in (scene,'sauber','storno','gleichstand','beide_fehlen','nur_text','nur_akte')])
                tags=(scene,oth)
                extra=r.choice(['','', 'blinde_luecke','falsche_warnung','neuer_wortlaut','metadatenfehler'])
            out.append(Case(ix,d,r.choice(CODES),scene,r.randrange(1<<32),tags,r.randrange(d),extra))
    return out

@lru_cache(maxsize=13000)
def build(case,level,key):
    """Erzeugt einen Ausschnitt eines virtuellen Archivs. Auch falsche Abzweige existieren."""
    r=R.Random(case.salt*200+level*40+CODES.index(key))
    tags=set(case.tags if level==case.level else ())
    extra=case.extra if level==case.level else ''
    codes=iter(r.sample(CODES,22))
    events=[]; labels={}
    def add(day,kind,arrival=None,*,phrase=None,subject=key):
        col=next(codes)
        if phrase is None:
            family=kind+'2' if 'umformuliert' in tags else kind
            phrase=r.choice(TEMPLATES[family])
        seq=len(events)+1
        doc=Msg(f'{level}-{subject}-{seq:02}',subject,day if arrival==None else arrival,day,col,phrase)
        events.append(doc);labels[doc.uid]=kind
        return doc
    add(1,'ok');add(3,'draft');add(4,'ok')
    if 'verspaetet' in tags: add(5,'ok',arrival=24)
    if 'zukunft' in tags: add(19,'ok',arrival=20)
    if 'storno' in tags: focus=add(7,'cancel')
    else: focus=add(7,'ok')
    if 'gleichstand' in tags: add(7,'ok',arrival=8)
    for k in range(6 if 'stapel' in tags else r.randrange(0,3)):
        add(8+k,'draft',arrival=9+k)
    if 'negation' in tags: add(14,'draft',arrival=17,phrase=r.choice(TEMPLATES['double']))
    if extra=='neuer_wortlaut': add(15,'draft',arrival=23,phrase=r.choice(['ist keineswegs bestätigt','steht unter Vorbehalt']))
    expected=len(events)
    receipt=digest(events)
    if extra=='falsche_warnung': expected+=1
    # Soll aus dem ungestörten Ereignisjournal. Nur im Bewertungszweig verwendet.
    valid=[e for e in events if e.effective<=DAY and labels[e.uid] in ('ok','cancel')]
    latest=max(e.effective for e in valid)
    target=sorted([e for e in valid if e.effective==latest])
    refs=tuple(sorted(e.uid for e in target))
    want='konflikt' if len(target)>1 else ('storniert' if labels[target[0].uid]=='cancel' else target[0].code)
    a=[];b=[]
    for e in events:
        pivot=e==focus
        if pivot and ('beide_fehlen' in tags or extra=='blinde_luecke'):
            if extra=='blinde_luecke':expected-=1
            continue
        if pivot and extra=='metadatenfehler':e=e._replace(effective=2)
        if not (pivot and 'nur_akte' in tags):a.append(e)
        if not (pivot and 'nur_text' in tags):b.append(e)
    # Gemeinsamer Fehler entsteht vor der Quittung. Andere Ausfälle entstehen im Index.
    common=receipt
    if extra in ('blinde_luecke','metadatenfehler'):
        visible=[e for e in events if extra!='blinde_luecke' or e!=focus]
        common=digest(e._replace(effective=2) if e==focus else e for e in visible)
    if 'fremd' in tags:
        f=add(15,'ok',arrival=25,subject=r.choice([c for c in CODES if c!=key]))
        b.append(f)
    # Suchtreffer erhalten keine Zugriffsmöglichkeit auf labels, target oder want.
    return Box(tuple(a),tuple(b),expected,receipt,common),(want,refs)
def getbox(case,level,key):
    return build(case,level,key)[0]
def oracle(case):
    key=case.start;proof=[]
    for l in range(case.depth):
        value,ids=build(case,l,key)[1]
        proof.extend(ids)
        if value not in CODES:break
        key=value
    return value,tuple(proof)
