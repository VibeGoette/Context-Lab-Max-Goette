"""Lauffähiger, lokaler Nachweis mit zwei SQLite-Dateien. Keine Netzaufrufe.
Die Quelle schreibt in einer Transaktion. Das Archiv ist eine überprüfbare Kopie.
"""
import sqlite3, hashlib, json, os, tempfile, csv
from pathlib import Path
EMPTY=hashlib.sha256(b'').digest()
def advance(prev,case,seq,body):
    payload=json.dumps([case,seq,body],ensure_ascii=False,separators=(',',':')).encode()
    return hashlib.sha256(prev+payload).digest()
def open_pair(base):
    src=sqlite3.connect(Path(base)/'quelle.sqlite');arc=sqlite3.connect(Path(base)/'archiv.sqlite')
    src.executescript("""
      CREATE TABLE IF NOT EXISTS journal (k TEXT, s INTEGER, eid TEXT, payload TEXT NOT NULL, PRIMARY KEY(k,s), UNIQUE(k,eid));
      CREATE TABLE IF NOT EXISTS kopf (k TEXT PRIMARY KEY, s INTEGER, digest BLOB NOT NULL);
      CREATE TABLE IF NOT EXISTS ausgang (k TEXT, s INTEGER, PRIMARY KEY(k,s));
    """)
    arc.execute('CREATE TABLE IF NOT EXISTS kopie (k TEXT, s INTEGER, payload TEXT NOT NULL, PRIMARY KEY(k,s))')
    return src,arc
def head(src,key):
    return src.execute('SELECT s,digest FROM kopf WHERE k=?',(key,)).fetchone() or (0,EMPTY)
def add(src,key,eid,body,crash=False):
    """Der Aufrufer benutzt 'with src'. Ein Fehler verwirft den gesamten Schreibvorgang."""
    old=src.execute('SELECT s,payload FROM journal WHERE k=? AND eid=?',(key,eid)).fetchone()
    if old:
        if old[1]!=body:raise ValueError('Ereignis-ID mit anderem Inhalt')
        return old[0]
    n,prev=head(src,key);n+=1
    src.execute('INSERT INTO journal VALUES(?,?,?,?)',(key,n,eid,body))
    src.execute('INSERT OR REPLACE INTO kopf VALUES(?,?,?)',(key,n,advance(prev,key,n,body)))
    if crash:raise RuntimeError('Testabbruch vor dem Eintrag in die Ausgangstabelle')
    src.execute('INSERT INTO ausgang VALUES(?,?)',(key,n))
    return n
def deliver(arc,event):
    k,n,body=event
    prev=arc.execute('SELECT payload FROM kopie WHERE k=? AND s=?',(k,n)).fetchone()
    if prev:
        if prev[0]!=body:raise ValueError('Konflikt bei Wiederholung')
        return False
    arc.execute('INSERT INTO kopie VALUES(?,?,?)',event)
    return True
def queue(src,k):
    return src.execute('SELECT a.k,a.s,j.payload FROM ausgang a JOIN journal j USING(k,s) WHERE a.k=? ORDER BY s',(k,)).fetchall()
def read(arc,key):
    return arc.execute('SELECT s,payload FROM kopie WHERE k=? ORDER BY s',(key,)).fetchall()
def validate(rows,key,receipt):
    if receipt is None:return 'Quelle_unerreichbar'
    if len(rows)!=receipt[0]:return 'Anzahl'
    chain=EMPTY
    for i,(seq,body) in enumerate(rows,1):
        if i!=seq:return 'Folge'
        chain=advance(chain,key,i,body)
    return 'OK' if chain==receipt[1] else 'Inhalt'
def verified(src,arc,key,online=True,heal=True):
    # Der Bezugspunkt ist der beim Lesen abgefragte Quellstand.
    receipt=head(src,key) if online else None
    local=read(arc,key)
    cause=validate(local,key,receipt)
    if cause=='OK':return cause,local,0
    if not online or not heal:return cause,None,0
    want,checksum=receipt
    existing={i for i,b in local}
    gaps=[i for i in range(1,want+1) if i not in existing]
    cost=0
    with arc:
        for i in gaps:
            e=src.execute('SELECT k,s,payload FROM journal WHERE k=? AND s=?',(key,i)).fetchone()
            if e:deliver(arc,e);cost+=1
        local=read(arc,key)
        if validate(local,key,receipt)!='OK':
            full=src.execute('SELECT s,payload FROM journal WHERE k=? AND s<=? ORDER BY s',(key,want)).fetchall()
            cost+=len(full)
            if validate(full,key,receipt)!='OK':return cause,None,cost
            arc.execute('DELETE FROM kopie WHERE k=?',(key,))
            arc.executemany('INSERT INTO kopie VALUES(?,?,?)',[(key,i,b) for i,b in full])
            local=read(arc,key)
    if validate(local,key,receipt)!='OK' or head(src,key)!=receipt:return cause,None,cost
    return cause,local,cost
def demos():
    with tempfile.TemporaryDirectory() as td:
        src,arc=open_pair(td)
        key='A127'
        with src:add(src,key,'a','Bestätigt um 08:30')
        with arc:deliver(arc,queue(src,key)[0])
        try:
            with src:add(src,key,'b','Geändert auf 10:00',True)
        except RuntimeError:pass
        assert head(src,key)[0]==1 and len(queue(src,key))==1 and src.execute('SELECT COUNT(*) FROM journal').fetchone()[0]==1
        with src:
            add(src,key,'b','Geändert auf 10:00')
            add(src,key,'b','Geändert auf 10:00')
        assert len(queue(src,key))==2
        try:
            with src:add(src,key,'b','Geändert auf 11:00')
        except ValueError:pass
        else:raise AssertionError
        src.close();arc.close()
        src,arc=open_pair(td)
        assert verified(src,arc,key,online=False)[1] is None
        print('Vor dem Abgleich',read(arc,key))
        reason,docs,cost=verified(src,arc,key)
        assert docs[-1][1]=='Geändert auf 10:00' and cost==1
        print('Nach Neustart und Abgleich',docs,'Nachgeladene Zeilen',cost)
        with arc:assert deliver(arc,queue(src,key)[1])==False
        # Eine spätere Änderung ist nur in der Außenwelt passiert. Vom letzten
        # echten Quellstand ist sie aus identischen sichtbaren Daten nicht ableitbar.
        assert verified(src,arc,key)[1]==docs
        src.close();arc.close()
def experiment():
    from archiv import read as corpus
    ds=corpus('test')
    data=[]
    with tempfile.TemporaryDirectory() as td:
        src,arc=open_pair(td)
        with src:
            for name,ts in ds:
                for i,who,text,_ in ts:
                    if who=='USER':add(src,name,str(i),json.dumps([i,text],ensure_ascii=False))
        for mode in ('unveraendert','letzte_fehlt','mitte_fehlt','vertauscht_doppelt','inhalt_gekippt','offline','vor_quelle'):
            exact0=seq_ok=exact1=detected=manual=cost=bad=0
            with arc:
                arc.execute('DELETE FROM kopie')
                for name,ts in ds:
                    seq=queue(src,name)
                    if mode in ('letzte_fehlt','offline'):seq=seq[:-1]
                    if mode=='mitte_fehlt':del seq[(len(seq)-1)//2]
                    if mode=='vertauscht_doppelt':seq=seq[::-1]*2
                    if mode=='inhalt_gekippt':
                        k,i,p=seq[-1];seq[-1]=(k,i,p+'#')
                    for e in seq:deliver(arc,e)
            with arc:
                for name,ts in ds:
                    expected=[json.dumps([i,text],ensure_ascii=False) for i,who,text,_ in ts if who=='USER']
                    if mode=='vor_quelle':expected.append('Nur im Test-Soll vorhandene Änderung')
                    before=read(arc,name)
                    exact0+=int([x for _,x in before]==expected)
                    seq_ok+=int([i for i,x in before]==list(range(1,len(before)+1)))
                    reason,after,n=verified(src,arc,name,online=mode!='offline')
                    detected+=int(reason in ('Anzahl','Inhalt','Folge'))
                    manual+=int(after is None);cost+=n
                    if after is not None:
                        ok=[x for _,x in after]==expected
                        exact1+=int(ok);bad+=int(not ok)
            data.append([mode,len(ds),exact0,seq_ok,detected,exact1,bad,manual,cost])
            print(data[-1])
        src.close();arc.close()
    with (Path(__file__).parent/'ergebnisse'/'transport.csv').open('w',encoding='utf8',newline='') as h:
        w=csv.writer(h);w.writerow('stoerung n exakt_vor nummern_lueckenlos abweichung_erkannt exakt_nach falsch_freigegeben offen nachgeladene_eintraege'.split());w.writerows(data)
if __name__=='__main__':
    import sys
    demos()
    if '--messung' in sys.argv:experiment()
