"""Neuer mechanischer Gegenversuch nach Öffnung des ersten Prüfsatzes.
Ein Protokoll speichert 64 Byte pro Meldung und einen festen Zusatz je Akte.
Die Reparatur bekommt keine Sollantwort, keinen fehlenden Index und keinen Originaltext von außen.
"""
from akten import Msg,digest
from pathlib import Path
import math,csv,random,json,hashlib
from collections import Counter
ROOT=Path(__file__).parent
OUT=ROOT/'resultate'
SIZE=64
CASES=['normal','einer_fehlt','zeit_falsch','zwei_verteilt','zwei_gleich','frueh_verloren','duplikat','konflikt','neue_form','offene_form','spaete_kopie','beliebiger_verlust']
METHODS=['Nur_Hash','Cache_1','XOR_1','Cache_2','XOR_2','Cache_2_verbessert','XOR_2_verbessert','Originalkopie']
def pack(e):
    data='|'.join(map(str,e)).encode('utf-8')
    assert len(data)<=SIZE and b'\0' not in data
    return data.ljust(SIZE,b'\0')
def unpack(data):
    try:
        uid,key,a,d,c,s=data.rstrip(b'\0').decode().split('|')
        item=Msg(uid,key,int(a),int(d),c,s)
        if pack(item)==data:return item
    except (ValueError,UnicodeDecodeError,AssertionError):pass
    return None
def check(docs):
    return hashlib.sha256(b''.join(pack(e) for e in sorted(docs))).digest()
def parity(docs):
    x=0
    for e in docs:x^=int.from_bytes(pack(e),'little')
    return x.to_bytes(SIZE,'little')
def group(e,k):return int(e.uid.split('-')[-1])%k
def receipt(intake,method):
    """Erhält nur die am Archiv ankommenden Meldungen. Tag der Abfrage ist unbekannt."""
    sig=check(intake)
    if method=='Nur_Hash':return sig,[]
    if method=='Originalkopie':return sig,[pack(e) for e in intake]
    k=int(method.split('_')[1])
    if method.startswith('XOR'):
        return sig,[parity(e for e in intake if group(e,k)==g) for g in range(k)]
    # Vergleich mit denselben Bytes. Die neuesten Texte nach Eingang in Kopie behalten.
    return sig,[pack(e) for e in sorted(intake,key=lambda e:(e.arrival,e.uid),reverse=True)[:k]]
def options(rows,block):
    a=parity(rows)
    if a==block:return [rows]
    delta=int.from_bytes(a,'little')^int.from_bytes(block,'little')
    possible=[]
    new=unpack(delta.to_bytes(SIZE,'little'))
    if new:possible.append(rows+[new])
    for i,old in enumerate(rows):
        candidate=unpack((int.from_bytes(pack(old),'little')^delta).to_bytes(SIZE,'little'))
        if candidate:possible.append(rows[:i]+[candidate]+rows[i+1:])
    return possible
def fix(received,side,method):
    sig,blocks=side
    if check(received)==sig:return received
    if not blocks:return None
    if method.startswith('XOR'):
        k=len(blocks)
        subsets=[options([e for e in received if group(e,k)==g],z) for g,z in enumerate(blocks)]
        from itertools import product
        for parts in product(*subsets):
            attempt=sum(parts,[])
            if check(attempt)==sig:return attempt
        return None
    copy={e.uid:e for e in received}
    if method=='Originalkopie':copy={}
    for b in blocks:
        e=unpack(b);copy[e.uid]=e
    return list(copy.values()) if check(copy.values())==sig else None
def classify(text,extra=False):
    if extra and text in ('steht unter Vorbehalt','ist keineswegs bestätigt'):return 'draft'
    parts=text.split()
    if len(parts)!=3 or parts[0] not in ('ist','wurde'):return '?'
    if parts[1] in ('nur','nicht'):return 'draft'
    if parts[1] not in ('jetzt','so'):return '?'
    if parts[2] in ('storniert','aufgehoben'):return 'cancel'
    if parts[2] in ('bestätigt','festgelegt'):return 'ok'
    return '?'
def answer(archive,day,enhanced):
    if not archive:return 'offen',()
    claims=[]
    for e in archive:
        if e.effective>day:continue
        kind=classify(e.text,enhanced)
        if kind=='?':return 'offen',()
        if kind!='draft':claims.append((e,kind))
    if not claims:return 'offen',()
    t=max(e.effective for e,_ in claims)
    latest=[(e,k) for e,k in claims if e.effective==t]
    evidence=tuple(sorted(e.uid for e,_ in latest))
    outcomes={e.code if k=='ok' else 'storniert' for e,k in latest}
    if len(latest)>1 and (not enhanced or len(outcomes)>1):return 'konflikt',evidence
    return outcomes.pop(),evidence
def trial(num,scene):
    # Eine andere Akte pro Versuch. Der Stichtag variiert. Der Seitenkanal sieht ihn nicht.
    rng=random.Random(num);codes=rng.sample([f'K{i:02}' for i in range(32)],26)
    key=codes.pop();query=rng.randint(10,22)
    pivot=rng.randint(5,query-2)
    items=[];labels={}
    def write(t,label,text,a=None,same=None):
        d=Msg(f'B-{key}-{len(items)+1:02}',key,t if a is None else a,t,same if same else codes.pop(),text)
        labels[d.uid]=label;items.append(d)
        return d
    for t in range(1,pivot):
        if t==1 or t==pivot-1 or rng.random()<.58:write(t,'ok','ist jetzt bestätigt')
        else:write(t,'draft','ist nur vorgeschlagen')
    focus=write(pivot,'ok','wurde so festgelegt')
    if scene=='duplikat':write(pivot,'ok','ist jetzt bestätigt',pivot+1,focus.code)
    if scene=='konflikt':write(pivot,'ok','ist jetzt bestätigt',pivot+1)
    if scene=='neue_form':write(query,'draft',rng.choice(['ist keineswegs bestätigt','steht unter Vorbehalt']))
    if scene=='offene_form':write(query,'draft',rng.choice(['gilt vorbehaltlich Zusage','wäre eine Option']))
    if scene=='spaete_kopie':write(2,'ok','ist jetzt bestätigt',40)
    for t in range(rng.randint(0,4)):write(query-1,'draft','ist nicht bestätigt',24+t)
    if rng.random()<.5:write(query+1,'ok','ist jetzt bestätigt',31)
    # Soll aus Autorenlabels, unabhängig vom Textparser.
    approvals=[e for e in items if e.effective<=query and labels[e.uid]=='ok']
    most=max(e.effective for e in approvals)
    active=[e for e in approvals if e.effective==most]
    vals=set(e.code for e in active)
    gold=(active[0].code if len(vals)==1 else 'konflikt',tuple(sorted(e.uid for e in active)))
    intake=[e for e in items if not (scene=='frueh_verloren' and e==focus)]
    drop=set()
    if scene in ('einer_fehlt','zwei_verteilt','zwei_gleich','spaete_kopie'):drop.add(pivot-1)
    if scene=='zwei_verteilt':drop.add(pivot-2)
    if scene=='zwei_gleich':drop.add(pivot-3)
    if scene=='beliebiger_verlust':drop.add(rng.randrange(len(items)))
    received=[(e._replace(effective=1) if scene=='zeit_falsch' and e==focus else e) for i,e in enumerate(intake) if i not in drop]
    return items,intake,received,query,gold
def indistinguishable():
    a=Msg('B-K01-01','K01',1,1,'K02','ist jetzt bestätigt')
    b=Msg('B-K01-02','K01',2,2,'K03','ist jetzt bestätigt')
    worlds=[[a],[a,b]]
    correct=[answer(z,5,True) for z in worlds]
    assert correct[0]!=correct[1]
    obs=[[e for e in z if e!=b] for z in worlds]
    for m in METHODS:
        seen=[(src,receipt(src,m)) for src in obs]
        assert seen[0]==seen[1]
        assert answer(fix(*seen[0],m),5,True)==correct[0]
    return correct
def main():
    print('Identischer Eingang, verschiedene korrekte Werte',indistinguishable())
    logs=[];out=[]
    for method in METHODS:
        ok=w=ref=cost=restored=total=0
        for i in range(150):
            for j,scene in enumerate(CASES):
                num=850000+12*i+j
                items,intake,received,day,gold=trial(num,scene)
                total+=len(items)*SIZE
                side=receipt(intake,method)
                cost+=32+len(side[1])*SIZE
                rows=fix(received,side,method)
                if rows is not None:assert sorted(rows)==sorted(intake)
                repaired=int(received!=intake and rows is not None)
                restored+=repaired
                val=answer(rows,day,'verbessert' in method or method=='Originalkopie')
                rating='exakt' if val==gold else 'offen' if val[0]=='offen' else 'falsch'
                ok+=rating=='exakt';w+=rating=='falsch';ref+=rating=='offen'
                logs.append([num,scene,method,day,gold[0],' '.join(gold[1]),val[0],' '.join(val[1]),rating,repaired,len(items)*SIZE,32+len(side[1])*SIZE])
        out.append([method,ok,w,ref,restored,total,cost])
        print(*out[-1])
    for f,heads,data in [('reparatur','verfahren exakt falsch offen repariert original_bytes zusatz_bytes',out),('reparatur_einzel','id fall verfahren tag soll sollbelege antwort belege wertung repariert original_bytes zusatz_bytes',logs)]:
        with (OUT/(f+'.csv')).open('w',encoding='utf-8',newline='') as h:
            c=csv.writer(h);c.writerow(heads.split());c.writerows(data)
if __name__=='__main__':main()
