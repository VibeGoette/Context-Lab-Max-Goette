"""Nachträgliche, absichtlich schemaspezifische Gegenprobe zum alten Schlusslauf."""
import sys,random,csv,hashlib
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).parent
sys.path.insert(0,str(ROOT/'alt'))
from nachtest import novel,KINDS,PHRASES,Msg,check,answer,reserve,recover,idx

def encode(rows):
    # Der alte Generator hat eine besonders enge Struktur. Unbekannte Formen
    # führen zur Ablehnung des Formats. Kein Raten bei einer Schemaabweichung.
    if not 1<=len(rows)<=63:return None
    key=rows[0].subject
    block=bytearray([1,len(rows),int(key[1:])]);bits=0;free=bytearray()
    for i,e in enumerate(rows,1):
        if (e.uid!=f'B-{key}-{i:02}' or e.subject!=key or e.effective!=i or not 0<=e.arrival-i<=7
            or not 0<=int(e.code[1:])<32):return None
        cat=PHRASES.index(e.text) if e.text in PHRASES else 8
        if cat==8:
            q=e.text.encode()
            if len(q)>255:return None
            free.append(len(q));free.extend(q)
        n=(int(e.code[1:])<<7)|((e.arrival-i)<<4)|cat
        bits=(bits<<12)|n
    block+=bits.to_bytes((len(rows)*12+7)//8,'big')+free
    if len(block)>128:return None
    return check(rows)+block.ljust(128,b'\0')
def decode(buf):
    if buf is None:return None
    sig=buf[:32];data=buf[32:];fmt,n,x=data[:3]
    assert fmt==1 and len(buf)==160
    key=f'K{x:02}';end=3+(n*12+7)//8
    val=int.from_bytes(data[3:end],'big')
    rows=[]
    for j in range(1,n+1):
        p=(val>>((n-j)*12)) & 4095
        code='K%02d'%(p>>7);arrival=j+((p>>4)&7);tag=p&15
        if tag==8:
            size=data[end];end+=1
            text=data[end:end+size].decode();end+=size
        else:text=PHRASES[tag]
        rows.append(Msg(f'B-{key}-{j:02}',key,arrival,j,code,text))
    if check(rows)!=sig:raise ValueError('Prüfsumme')
    return rows
def main():
    demo=[];r=random.Random(358909)
    for i in range(2400):
        case_id=1200000+i
        long=r.random()<.5
        kind=r.choice(KINDS)
        src,recv,gold,day=novel(case_id,kind,long)
        method='Feldkopie' if len(src)<=25 and all(e.text in PHRASES for e in src) else 'Zwei_Gleichungen'
        original=recover(recv,reserve(src,method),method)
        compact=decode(encode(src))
        assert compact==src
        def grade(obj):
            a=answer(obj,day,True)
            return 'offen' if a[0]=='offen' else 'exakt' if a==gold else 'falsch'
        demo.append([case_id,kind,grade(original),grade(compact),int(original==None),int(encode([src[0]._replace(effective=2)]+src[1:]) is None)])
    for k in (2,3,4,5):print(k,Counter(r[k] for r in demo))
    with (ROOT/'ergebnisse'/'alter_versuch.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f);w.writerow('id fall bisher schema vorher_nicht_repariert format_bei_verschiebung_abgelehnt'.split());w.writerows(demo)
if __name__=='__main__':main()
