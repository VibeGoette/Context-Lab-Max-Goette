"""Neue Akten für die Verfeinerung. Fester Seitenkanal mit 160 Byte je Akte.
2 unabhängige Paritätsgleichungen über GF(256), gleich große Kopien als Kontrollen.
"""
from reparatur import Msg,check,pack,unpack,answer,options,parity,fix,receipt,SIZE,OUT
import random as R,csv,itertools
PHRASES=('ist jetzt bestätigt','wurde so festgelegt','ist jetzt storniert','wurde so aufgehoben','ist nur vorgeschlagen','ist nicht bestätigt','wurde nicht festgelegt','wurde nur erwogen')
KINDS=('intakt','ein_verlust','zwei_verteilt','zwei_gleich','drei_verluste','datum_gekippt','vor_aufnahme','offener_text')
PATHS=('Letzte_zwei','Feldkopie','Zwei_Gruppen','Zwei_Gleichungen','Vollkopie')
def idx(e):return int(e.uid.split('-')[-1])
def mul(a,b):
    v=0
    while b:
        if b&1:v^=a
        b>>=1;a<<=1
        if a&256:a^=0x11d
    return v
M=[bytes(mul(i,b) for b in range(256)) for i in range(256)]
INV=[0]+[M[i].index(1) for i in range(1,256)]
def xor(a,b):return (int.from_bytes(a,'little')^int.from_bytes(b,'little')).to_bytes(SIZE,'little')
def linear(seq):
    val=bytes(SIZE)
    for e in seq:val=xor(val,pack(e).translate(M[idx(e)]))
    return val
def fields(items):
    # Gemeinsames Wörterbuch und festes Format, nur bekannte Dreiwort-Meldungen.
    # Schlüssel, Anzahl, dann 5 Bytes pro Zeile. Die jüngsten 25 darstellbaren Meldungen.
    src=[e for e in sorted(items,key=lambda e:(e.arrival,e.uid),reverse=True) if e.text in PHRASES][:25]
    data=bytearray([int(items[0].subject[1:]),len(src)])
    for e in src:
        data.extend([idx(e),e.arrival,e.effective,int(e.code[1:]),PHRASES.index(e.text)])
    assert len(data)<=128
    return bytes(data).ljust(128,b'\0')
def expand(data):
    key=f'K{data[0]:02}'
    for j in range(data[1]):
        p,a,d,k,f=data[2+5*j:7+5*j]
        yield Msg(f'B-{key}-{p:02}',key,a,d,f'K{k:02}',PHRASES[f])
def reserve(items,m):
    if m=='Letzte_zwei':return receipt(items,'Cache_2')
    if m=='Zwei_Gruppen':return receipt(items,'XOR_2')
    if m=='Vollkopie':return receipt(items,'Originalkopie')
    if m=='Feldkopie':return check(items),[fields(items)]
    return check(items),[parity(items),linear(items)]
def recover(recv,side,m):
    sig,parts=side
    if check(recv)==sig:return recv
    if m=='Letzte_zwei':return fix(recv,side,'Cache_2')
    if m=='Vollkopie':return fix(recv,side,'Originalkopie')
    if m=='Zwei_Gruppen':return fix(recv,side,'XOR_2')
    if m=='Feldkopie':
        m1={e.uid:e for e in recv}
        m1.update((e.uid,e) for e in expand(parts[0]))
        return list(m1.values()) if check(m1.values())==sig else None
    # Ein Ausfall oder genau eine korrumpierte Zeile.
    for cand in options(recv,parts[0]):
        if check(cand)==sig:return cand
    # Zwei fehlende Zeilen x und y. s=x XOR y, t=i*x XOR j*y.
    s=xor(parts[0],parity(recv));t=xor(parts[1],linear(recv))
    free=sorted(set(range(1,64))-{idx(e) for e in recv})
    for i,j in itertools.combinations(free,2):
        x=xor(t,s.translate(M[j])).translate(M[INV[i^j]])
        a=unpack(x)
        if a is None:continue
        y=xor(s,x);b=unpack(y)
        if b is None:continue
        attempt=recv+[a,b]
        if check(attempt)==sig:return attempt
    return None

def novel(number,kind,long):
    rng=R.Random(number)
    n=rng.randint(30,58) if long else rng.randint(8,24)
    day=rng.randint(6,n-1)
    key='K%02d'%rng.randrange(32)
    rows=[];states=[]
    for j in range(1,n+1):
        event=rng.choice([0,1,2,3]) if j in (day,1) else rng.randrange(8)
        text=PHRASES[event]
        if j==day and kind=='offener_text':text='wartet noch auf Freigabe';event=7
        code='K%02d'%rng.randrange(32)
        d=Msg(f'B-{key}-{j:02}',key,j+rng.randrange(8),j,code,text)
        if event<4 and j<=day:states.append((d.code if event<2 else 'storniert',(d.uid,)))
        rows.append(d)
    # Eine vor Archivierung unterschlagene Änderung bleibt in diesem Test ohne Sequenzlücke.
    # Beide Welten können einem Beobachter genau dieselbe Folge liefern.
    if kind=='vor_aufnahme':
        hidden=Msg(f'B-{key}-{n+1:02}',key,n+8,day,'K31' if rows[day-1].code!='K31' else 'K30',PHRASES[0])
        gold=('konflikt',tuple(sorted((hidden.uid,rows[day-1].uid))))
    else:gold=states[-1]
    bad={'ein_verlust':[day],'zwei_verteilt':[day,day-1],'zwei_gleich':[day,day-2],'drei_verluste':[day,day-1,day-3]}.get(kind,[])
    visible=[e._replace(effective=day+1) if kind=='datum_gekippt' and e.effective==day else e for e in rows if e.effective not in bad]
    return rows,visible,gold,day
def main():
    report=[];details=[]
    for m in PATHS:
        for long in (False,True):
            hit=wrong=manual=repair=amount=base=0
            for j,kind in enumerate(KINDS):
                for i in range(100):
                    number=910000+int(long)*10000+100*j+i
                    source,recv,gold,day=novel(number,kind,long)
                    side=reserve(source,m)
                    size=32+sum(map(len,side[1]))
                    if m!='Vollkopie':assert size==160
                    amount+=size;base+=len(source)*64
                    fixed=recover(recv,side,m)
                    if fixed is not None:assert sorted(fixed)==sorted(source)
                    recovered=int(source!=recv and fixed is not None)
                    proposal=answer(fixed,day,True)
                    score='offen' if proposal[0]=='offen' else 'exakt' if proposal==gold else 'falsch'
                    hit+=score=='exakt';manual+=score=='offen';wrong+=score=='falsch';repair+=recovered
                    details.append([number,kind,m,int(long),len(source),day,gold[0],' '.join(gold[1]),proposal[0],' '.join(proposal[1]),score,recovered,size])
            report.append([m,int(long),hit,wrong,manual,repair,amount,base])
            print(*report[-1],flush=True)
    for f,heads,data in [('nachtest','verfahren lang exakt falsch offen repariert zusatz_bytes basis_bytes',report),('nachtest_einzel','id fall verfahren lang eingang tag soll sollbelege antwort belege wertung repariert zusatz_bytes',details)]:
        with (OUT/(f+'.csv')).open('w',encoding='utf-8',newline='') as h:
            c=csv.writer(h);c.writerow(heads.split());c.writerows(data)
if __name__=='__main__':main()
