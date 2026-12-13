"""Offline-Nachzählung aus den Ergebnisdateien, keine externen Pakete nötig."""
import csv,hashlib,sys
from collections import Counter
from pathlib import Path
from journal import demos
BASE=Path(__file__).parent
def read(name):return list(csv.DictReader((BASE/'ergebnisse'/name).open(encoding='utf-8',newline='')))
def run():
    demos()
    for f in ('vorab.sha256','leseplan.sha256'):
        for row in (BASE/f).read_text().splitlines():
            sha,name=row.split('  ')
            assert hashlib.sha256((BASE/name).read_bytes()).hexdigest()==sha,name
    for b in [96,160,256]:
        data=read(f'test_{b}.csv')
        assert len(data)==12000
        for c in read('ergebnis.csv'):
            if int(c['cap'])!=b:continue
            entries=[r for r in data if r['method']==c['method']]
            assert len(set(r['id'] for r in entries))==1000
            assert c['method']=='all' or max(int(r['bytes']) for r in entries)<=b
            for key in ('hit','total','changed','changed_hit','literal','literal_hit','right','silent','wrong','complete','bytes'):
                assert sum(int(r[key]) for r in entries)==int(c[key])
    for c in read('archiv.csv'):
        sub=[int(s['compressed_and_index']) for s in read('groessen.csv') if s['data']==c['data'] and s['speakers']==c['speakers']]
        assert sum(sub)+16+16384==int(c['total'])
        assert sum(k>160 for k in sub)==int(c['over160'])
    chain=read('durchlauf.csv')
    for split in ['train','test']:
        vals=read(f'fragen_{split}.csv')
        co=[r for r in chain if r['data']==split]
        for x,y in zip(co,vals,strict=True):
            assert (x['id'],x['slot'])==(y['id'],y['slot'])
            for col1,col2 in [('bereich','bereich'),('rang','sortierung'),('mit_rueckfrage','rueckfrage')]:
                assert x['nach_'+col1]==y[col2]
            for col,method in [('rank','sortierung'),('baseline','suchregel')]:
                actual='offen' if not y[col] else ('korrekt' if y[col] in y['expected'].split('|') else 'falsch')
                assert actual==y[method]
            assert y['rueckfrage']==('offen' if float(y['margin'])<2 else y['sortierung'])
        for r in read('antworten.csv'):
            if r['data']!=split:continue
            result=Counter(x[r['method']] for x in vals if r['group']=='alle' or int(x['choices'])>1)
            assert [result[k] for k in ['korrekt','falsch','offen']]==[int(r[k]) for k in ['correct','wrong','open']]
    old=read('alter_versuch.csv')
    assert len(old)==2400 and sum(x['schema']=='exakt' for x in old)==1799
    assert sum(x['bisher']=='exakt' for x in old)==1634 and all(x['format_bei_verschiebung_abgelehnt']=='1' for x in old)
    r={x['stoerung']:x for x in read('transport.csv')}
    assert all(int(r[k]['exakt_nach'])==1000 for k in ('letzte_fehlt','mitte_fehlt','vertauscht_doppelt','inhalt_gekippt','unveraendert'))
    assert int(r['offline']['offen'])==1000 and int(r['vor_quelle']['falsch_freigegeben'])==1000
    print('OK · 2.400 Vergleichsfälle, 36.000 Pufferauswertungen, 6 Archivvarianten, 1.858 Wochentagsfragen, 7 Transportbedingungen.')
if __name__=='__main__':run()
