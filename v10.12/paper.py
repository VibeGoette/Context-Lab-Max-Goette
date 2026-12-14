"""Rebuild the German research note from the archived numerical results."""
from pathlib import Path
import sys,json,csv
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
P=Path(__file__).resolve().parent
for f,n in zip('LRB',[300,400,700]):fm.registerFont(TTFont(f,str(P/'schrift'/f'{n}.ttf')))
W,H=A4; X=41; D=W-2*X
c=Canvas(sys.argv[1] if len(sys.argv)>1 else 'Kontextlabor-2026-12-14-V10.12.pdf',pagesize=A4,invariant=1)
c.setTitle('Wie viel Kontext bleibt? · V10.12 · Wann lohnt sich die zweite Suche?');c.setAuthor('Max Götte')
def rect(x,y,w,h,t):
 c.setFillGray(t);c.rect(x,H-y-h,w,h,stroke=0,fill=1)
def line(y):rect(X,y,D,.8,.14)
def txt(x,y,s,f='R',size=11,g=.1,right=False):
 s=str(s); c.setFillGray(g);c.setFont(f,size)
 a=x-fm.stringWidth(s,f,size) if right else x
 assert a>=X-1 and a+fm.stringWidth(s,f,size)<=W-X+1,(s,a)
 c.drawString(a,H-y,s)
def paragraph(y,s,size=11.2,f='R',g=.13,margin=0,lead=1.38):
 t=''
 for w in s.split()+['']:
  if not w or fm.stringWidth(t+' '+w,f,size)>D-2*margin:
   txt(X+margin,y,t,f,size,g);y+=size*lead;t=''
  t=(t+' '+w).strip()
 return y
def start(n,cat,title,lead):
 global p
 p=n;rect(0,0,W,H,.977)
 txt(X,34,'CONTEXT LAB     /     MAX GÖTTE','B',10);txt(W-X,34,'V10.12     /     '+cat,'R',9.5,.18,True);line(46)
 txt(X,86,title,'B',25);return paragraph(116,lead,13.2,'L')
def end(y,note):
 print(p,y)
 assert y<=706,(p,y)
 line(716);assert paragraph(734,note,9.5,'R',.27)<=789
 line(796);txt(X,815,'14.12.2026        Wie viel Kontext bleibt?        /        Forschungsnotiz        /        CC BY 4.0','R',8.9,.26)
 txt(W-X,815,f'{p:02}   /   05','B',9,.12,True);c.showPage()
def head(y,s):
 txt(X,y,s,'B',15);return y+22
def panel(y,title,body,h=78):
 rect(X,y,D,h,.10);txt(X+14,y+23,title,'B',14,1);a=paragraph(y+43,body,10.8,'R',.97,14,1.28)
 assert a<=y+h+6,(title,a,y+h)
 return y+h
def table(y,cols,rows,weights,rh=24,bold=()):
 for i,r in enumerate([cols]+rows):
  rect(X,y,D,rh,.12 if not i else .875 if i in bold else .928 if i%2 else 1)
  pos=X
  for j,(s,w)in enumerate(zip(r,weights)):
   w=w*D/sum(weights);f='B' if not i or i in bold else 'R'
   assert fm.stringWidth(str(s),f,10.2)<w-12,(s,w)
   txt(pos+w-8 if j else pos+8,y+rh/2+3.6,s,f,10.2,1 if not i else .09,j>0);pos+=w
  y+=rh
 return y
def fmt(x,sign=False,n=2):
 return (('%+.*f' if sign else '%.*f')%(n,x)).replace('.',',').replace('-','−')
def interval(v,n=2):return fmt(v['lo'],True,n)+' bis '+fmt(v['hi'],True,n)
with (P/'results.csv').open()as f:data={(r['group'],r['method']):r for r in csv.DictReader(f)}
z=json.loads((P/'report.json').read_text())
d=z['contrasts']['complete'];extra=json.loads((P/'extra.json').read_text())
meta=json.loads((P/'meta.json').read_text())
def val(key,field,group='total'):
 return float(data[group,key][field])
def integer(x):return f'{int(x):,}'.replace(',','.')
def pct(x):return fmt(x)+' %'
def row(name,k):
 return [name,integer(val(k,'complete')),pct(val(k,'rate')),integer(val(k,'all_complete')),integer(val(k,'zero'))]
y=start(1,'ERGEBNIS','Wann lohnt sich die zweite Suche?','Eine Frage, vier Textblöcke, genau 512 Wörter. Bei 1.527 Fragen aus zehn langen Dialogen prüfen wir, ob sich eine zweite Suche gezielt einsetzen lässt. Ein Treffer verlangt mindestens einen vollständig enthaltenen, als Beleg markierten Gesprächsbeitrag.')
y=panel(y+8,'67 zusätzliche Treffer gegenüber der bisherigen Regel','Die gezielte Suche findet bei 969 Fragen einen vollständigen Beitrag. Der Vergleich mit derselben Zahl zufällig gewählter Umschaltungen ergibt im Mittel 925 Treffer. Ob für den Gewinn ein neuronales Modell nötig ist, bleibt offen.',85)
y=head(y+36,'Anteil der Fragen mit mindestens einem ganzen Beleg')
for i,(k,name)in enumerate([('gate','Gezielt umschalten'),('mix','Immer kombinieren'),('random','Zufällig umschalten'),('local','Bisherige Regel')]):
 yy=y+i*29;v=val(k,'rate');x=X+134
 txt(X,yy+11,name,'B'if i==0 else 'R',10.7)
 rect(x,yy,296,13,.892);rect(x,yy,296*v/100,13,[.10,.32,.49,.59][i])
 txt(W-X,yy+11,pct(v),'B',10.8,.1,True)
y+=116
for i in range(5):txt(x+i*74,y+3,str(25*i)+' %','R',8.6,.24)
y=head(y+39,'Die zwei vorab festgelegten Vergleiche')
y=table(y,['Gezielte Suche gegenüber','Differenz in Pp.','95-%-Intervall'],[[name,fmt(d['gate-'+k]['delta'],True),interval(d['gate-'+k])] for name,k in [('bisheriger Regel','local'),('Zufall mit gleicher Einsatzzahl','random')]],[238,120,150],24)
y=paragraph(y+22,'Beide Intervalluntergrenzen liegen über null. In 728 von 1.527 Fällen wird die zweite Suche gewählt (47,7 %). Auch die Zusatzbedingung ist erfüllt. Der Auszug enthält bei 784 Fragen alle markierten Beiträge, gegenüber 734 mit der bisherigen Regel.')
end(y,'Pp. bedeutet Prozentpunkte. Der Prüfplan lag vor der Auswertung auf GitHub. Die 95-%-Intervalle beruhen auf 20.000 gepaarten Ziehungen ganzer Dialoge. Bei zehn Dialogen sind sie nur näherungsweise aussagekräftig. Die Studie misst Textauswahl. Die Antwortqualität bleibt offen.')
y=start(2,'VERFAHREN','Was löst den Wechsel aus?','Die bisherige Regel bewertet Stichwörter, genannte Sprecher und Nachbarblöcke. Stehen die vier ausgewählten Blöcke in der Wertung knapp vor den nächsten vier, ist die Auswahl möglicherweise unsicher.')
y=head(y+18,'Ein Abstand aus acht Blockwerten')
y=paragraph(y,'Die Suche mittelt die Punktwerte der ersten vier Blöcke und zieht den mittleren Punktwert der nächsten vier ab. Liegt der Abstand unter 1,7877, kombiniert sie die Rangliste mit der des neuronalen Suchmodells BGE. Sonst behält sie die bisherige Auswahl.')
y=paragraph(y+9,'Der Grenzwert ist der Median von 1.089 früheren Trainingsfragen aus QMSum mit mindestens acht vollen Blöcken. Für die Berechnung genügten die Suchwerte. Der Abstand lässt sich nicht als Trefferwahrscheinlichkeit lesen.')
y=head(y+23,'Was hätte die jeweils andere Auswahl geliefert?')
y=table(y,['Gruppe','Fragen','Regel','Fusion','Gewinn durch Fusion'],[
 ['Kleiner Abstand',728,329,396,'+67 Treffer'],['Großer Abstand',799,573,556,'−17 Treffer']],[133,74,71,75,155],26,(1,))
y=paragraph(y+21,'Bei kleinem Abstand bringt die Kombination 124 neue vollständige Treffer und verliert 57. Bei großem Abstand würde der zusätzliche Einsatz von BGE 53 neue Treffer liefern und 70 verdrängen. Daher liegt die gezielte Auswahl insgesamt 17 Treffer vor der dauerhaften Kombination.')
y=panel(y+13,'Die dauerhafte Kombination bleibt ein starker Vergleich.','Der Abstand von +1,11 Prozentpunkten hat ein 95-%-Intervall von −0,26 bis +2,48. Ein Qualitätsvorsprung vor der dauerhaften Kombination ist damit nicht gesichert.',78)
y=paragraph(y+23,'Für den Zufallsvergleich bleibt die Anzahl umgeschalteter Fragen je Dialog exakt gleich. Der Erwartungswert folgt aus den Trefferzahlen beider Verfahren, gewichtet mit dem jeweiligen Umschaltanteil. Damit sind keine zufällig günstigen Einzelläufe nötig.',10.7)
end(y,'Der erste Messlauf berechnete alle Kontrollen für jede Frage. Ein zweiter Lauf erzeugte nur die 728 benötigten Fragevektoren und reproduzierte alle vier ausgewählten Blöcke je Frage. Für den Index werden weiterhin die Textblöcke eingebettet. Die Zahl der Anfragen ist kein Laufzeitmaß.')
y=start(3,'GEGENPROBE','Reicht die Stichwortsuche?','Die naheliegende Gegenhypothese lautet, dass bei kleinem Abstand die Gewichtung von Sprechern und Nachbarn stört. Dann könnte schon der Wechsel zur reinen Stichwortsuche BM25 helfen. Diese Variante entstand nach Sichtung der Ergebnisse.')
y=head(y+16,'Gleicher Schalter, andere zweite Suche')
y=table(y,['Verfahren','Treffer','Quote','Alle Belege','Kein Wort'],[
 row('Bisherige Regel','local'),row('BM25','bm'),row('BGE','bge'),row('BM25 mit BGE','plain'),row('Regel mit BGE, immer','mix'),row('Regel mit BGE, gezielt','gate'),
 ['Wechsel zu BM25 *',955,'62,54 %',784,364],row('Umgekehrte Umschaltung','reverse')],[189,65,75,94,83],23,(6,7))
y=paragraph(y+18,'* Nachträgliche Kontrolle. „Alle Belege“ zählt Fragen mit sämtlichen markierten Beiträgen. „Kein Wort“ zählt Fälle ohne jegliche Überschneidung mit den Markierungen. Dazwischen liegen unter anderem angeschnittene Beiträge.',10.1)
y=head(y+24,'Wie viel bleibt vom Vorsprung?')
y=paragraph(y,'Der Wechsel zu BM25 gewinnt gegenüber der alten Regel 53 Treffer. Mit BGE kommen im Vergleich dazu netto 14 hinzu. Dieser Unterschied von +0,92 Punkten ist unsicher (95-%-Intervall −0,63 bis +2,49). Die gezielte Fusion gewinnt 87 Fälle und verliert 73 gegenüber dem Wechsel zu BM25.')
y=paragraph(y+8,'Beide Varianten finden bei 784 Fragen alle Belege. Hinter der gleichen Summe stehen jeweils 62 Fälle, in denen nur eine der beiden Varianten alles findet. Bei vollständigen Fehlschlägen schneidet sogar dauerhaftes BM25 mit 353 Fällen am besten ab.')
end(y,'Der Rangabstand hilft bei der Auswahl auf diesem Material. Der besondere Beitrag von BGE bleibt gegenüber dem einfacheren Wechsel ungeklärt. Der nachträgliche Vergleich belegt keine Gleichwertigkeit. Die Zusatzvergleiche sind explorativ.')
y=start(4,'ROBUSTHEIT','Ein Dialog widerspricht dem Trend','In neun der zehn Dialoge findet die gezielte Umschaltung mehr vollständige Beiträge als die bisherige Regel. In Dialog 42 verliert sie fünf Treffer. Die Zahl der Dialoge begrenzt die Aussagekraft stärker als die hohe Zahl der Fragen vermuten lässt.')
y=head(y+15,'Vollständige Treffer je Dialog')
rows=[]
for item in meta:
 k=item['id'];r=data[k,'gate'];s=lambda m:int(val(m,'complete',k))
 rows.append([k.split('-')[-1],r['n'],r['switches'],s('local'),s('mix'),s('gate'),f"{s('gate')-s('local'):+d}".replace('-','−')])
y=table(y,['Dialog','Fragen','Wechsel','Regel','Immer','Gezielt','Differenz'],rows,[75,71,76,65,67,67,86],20,(4,))
y=paragraph(y+20,'Die letzte Spalte vergleicht die gezielte Auswahl mit der Regel. Bei gleichem Gewicht je Dialog beträgt der Gewinn 4,72 Prozentpunkte. Lässt man jeweils einen Dialog weg, liegt er zwischen 3,85 und 5,41 Punkten. Ohne elf wiederholte Fragen bleiben 959 gegenüber 894 Treffern.',10.6)
y=head(y+26,'Wenn die Antwort mehrere Stellen braucht')
y=table(y,['Markierte Beiträge','Fragen','Mindestens einer','Alle enthalten'],[
 ['Genau einer','1.122','722','722'],['Mehrere','405','247','62']],[160,80,140,126],23,(2,))
y=paragraph(y+22,'Bei 405 Fragen nennt LoCoMo mehrere Beiträge. Die gezielte Suche liefert für nur 62 davon alle Stellen (15,3 %). Ob jede dieser Stellen für eine richtige Antwort notwendig ist, lässt sich an den Markierungen allein nicht ablesen.',10.8)
end(y,'„Immer“ bezeichnet die dauerhafte Kombination. Vier Fragen berühren den ausgeschlossenen kurzen Schlussblock. Lässt man sie ganz weg, bleiben 969 und 902 Treffer bei 1.523 Fragen. Die Prüfung wiederholter Fragen erfolgte nach der Hauptauswertung.')
y=start(5,'METHODE UND QUELLEN','Was dieser Versuch belegt','V10.11 hatte zwei Ranglisten auf bereits bekannten Sitzungen verglichen. V10.12 prüft die gezielte Umschaltung auf einem anderen Korpus. Die neue Zielgröße verlangt einen vollständigen Beitrag. Prozentwerte beider Fassungen sind daher nicht direkt vergleichbar.')
y=head(y+14,'Neues Material und feste Grenzen')
y=paragraph(y,'LoCoMo enthält maschinell erzeugte und von Menschen überarbeitete Gespräche. Die zehn englischen Dialoge umfassen 272 Sitzungen. Von 1.986 Fragen entfallen 446 absichtlich irreführende Fragen, vier ohne Beleg und neun mit unklaren Verweisen. Bilder und Zeitangaben aus Metadaten bleiben außen vor. Die Studie prüft damit nur den Textanteil.',10.9)
y=paragraph(y+8,'Die Suche verwendet vier vollständige Blöcke mit je 128 Wörtern aus demselben Dialog. Die Rangfusion addiert pro Block die beiden Werte 1 / (60 + Rang). Bei Gleichstand gewinnt der frühere Block. Markierungen dienen nur der Bewertung. Ein angeschnittener Beitrag genügt für das Hauptmaß nicht.',10.9)
y=head(y+23,'Nachrechnung und Grenzen')
y=paragraph(y,'Eine zweite Implementierung hat 10.689 Auswahlen mit jeweils 512 verschiedenen Wortpositionen und fünf Intervalle geprüft. Die Rechenkontrolle fand im Projekt statt. Echte Langdialoge, unabhängig geprüfte Antworten, Laufzeiten, Speicherbedarf und eine externe Fachbegutachtung bleiben offen.',10.9)
y=panel(y+10,'Nächster Test auf ungenutzten Dialogen','Kann der einfache Wechsel zu BM25 mit der gezielten Fusion mithalten? Für Fragen mit mehreren Belegen sollten wir zusätzlich prüfen, ob jede Aussage der Antwort von den angegebenen Originalstellen gestützt wird.',85)
y=head(y+28,'Primärquellen und Nachweise')
for title,url in [
 ('Maharana et al. (2024)   /   LoCoMo, ACL · Erzeugung und Prüfung','https://aclanthology.org/2024.acl-long.747/'),
 ('Snap Research   /   LoCoMo-Daten, Beleg-IDs und Lizenz CC BY-NC 4.0','https://github.com/snap-research/locomo'),
 ('Zhong et al. (2021)   /   QMSum, NAACL · Herkunft des Grenzwerts','https://aclanthology.org/2021.naacl-main.472/'),
 ('BAAI   /   bge-small-en-v1.5 · Modell und Suchanweisung','https://huggingface.co/BAAI/bge-small-en-v1.5'),
 ('Cormack, Clarke und Büttcher (2009)   /   Reciprocal Rank Fusion','https://cormack.uwaterloo.ca/cormacksigir09-rrf.pdf'),
 ('Context Lab   /   Prüfplan vor der Auswertung · Commit a9ed342','https://github.com/VibeGoette/Context-Lab-Max-Goette/blob/a9ed342aa8ee35c4b4b7c072603d0a17c5ac2aa6/v10.12/Pruefplan.md')]:
 txt(X,y,title,'R',10.3);txt(W-X,y,'Quelle öffnen','B',9,.25,True);c.linkURL(url,(X,H-y-3,W-X,H-y+11),relative=0);y+=17
end(y,'Änderungen in V10.12 vom 14.12.2026 umfassen den externen Korpustest, den vorab festgelegten Schalter, die Kontrolle mit gleicher Einsatzzahl und die nachträgliche BM25-Gegenprobe. Text CC BY 4.0, eigener Code MIT. Für abgeleitete LoCoMo-Daten gilt CC BY-NC 4.0.')
c.save()
