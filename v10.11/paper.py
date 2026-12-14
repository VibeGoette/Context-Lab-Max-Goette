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
c=Canvas(sys.argv[1] if len(sys.argv)>1 else 'Kontextlabor-2026-12-14-V10.11.pdf',pagesize=A4,invariant=1)
c.setTitle('Wie viel Kontext bleibt? · V10.11 · Zwei Ranglisten für vier Plätze');c.setAuthor('Max Götte')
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
 txt(X,34,'CONTEXT LAB     /     MAX GÖTTE','B',10);txt(W-X,34,'V10.11     /     '+cat,'R',9.5,.18,True);line(46)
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
tags=['test','val','train']
z=[json.loads((P/(k+'_report.json')).read_text())for k in tags]
g=z[0]['groups'];a=g['all']['methods'];ct=z[0]['contrasts'];b=json.loads((P/'test_budget.json').read_text())
y=start(1,'ERGEBNIS','Zwei Ranglisten für vier Plätze','Welche vier Ausschnitte aus einer langen Sitzung helfen bei einer konkreten Frage? Wir testen, ob ein neuronales Suchmodell die bisherige Auswahl nach Stichwörtern, Sprechern und benachbarten Beiträgen verbessert.')
y=panel(y+8,'Für den nächsten Vergleich behalten wir die Regel bei.','Mit der Regel stammen im Mittel 179 der 512 Wortplätze aus markierten Passagen. Die Kombination mit BGE erreicht 168. Ein kleiner Vorteil der Kombination bleibt statistisch möglich.') 
y=head(y+37,'Anteil der Wortplätze aus markierten Passagen')
for i,(k,name) in enumerate([('local','Bisherige Regel'),('mix','Kombination'),('bge','BGE allein')]):
 x=X+120;yy=y+i*30;v=a[k]['share']
 txt(X,yy+11,name,'B' if not i else 'R',11);rect(x,yy,300,13,.89);rect(x,yy,300*v/40,13,[.12,.34,.56][i]);txt(W-X,yy+11,fmt(v)+' %','B',11,.1,True)
y+=90
for i in range(5):txt(x+i*75, y+5, str(i*10)+' %','R',8.5,.3)
y=head(y+41,'Erfüllt die Kombination beide Bedingungen?')
y=table(y,['Kombination gegenüber','Differenz in Pp.','95-%-Intervall','Nulltreffer'],[[t,fmt(ct['mix-'+k]['share']['pp'],True),interval(ct['mix-'+k]['share']),'53 zu '+str(a[k]['miss'])]for k,t in [('local','bisheriger Regel'),('bge','BGE allein')]],[160,104,144,96])
y=paragraph(y+23,'Für einen Erfolg müsste die Kombination beide Einzelverfahren mit einer positiven Intervalluntergrenze übertreffen und dürfte jeweils höchstens gleich viele Fragen vollständig verfehlen. Nur gegenüber BGE erfüllt sie beides.')
y=paragraph(y+11,'Die 244 Testfragen stammen aus 35 englischen Sitzungen von QMSum. Alle drei Datenteile waren im Projekt schon in Gebrauch. Der Versuch prüft eine neue Methode auf bekannten Daten. Eine unabhängige Replikation steht aus.')
end(y,'Pp. bedeutet Prozentpunkte. Ein Nulltreffer liegt vor, wenn kein einziges ausgewähltes Wort in einer markierten Passage liegt. Die Intervalle beruhen auf 10.000 gepaarten Ziehungen ganzer Sitzungen. Sie erfassen keine Unsicherheit durch die frühere Verwendung des Korpus.')
y=start(2,'VERGLEICH','Wie viel trägt die neuronale Suche bei?','Das Modell BGE ordnet die Textblöcke nach ihrer Ähnlichkeit zur Frage. Die Rangfusion bevorzugt Blöcke, die in beiden Listen weit oben stehen. Jede Liste erhält das gleiche Gewicht.')
y=head(y+22,'Sieben Varianten auf denselben 244 Fragen')
names=['Stichwortsuche (BM25)','Bisherige Regel','BGE allein','Regel und BGE kombiniert','BM25 und BGE kombiniert','BGE mit Sprecher- und Nachbarregel','Regel und BGE zur nächsten Frage']
y=table(y,['Verfahren','Anteil','Abdeckung','Nulltreffer'],[[t,fmt(a[k]['share'])+' %',fmt(a[k]['recall'])+' %',a[k]['miss']]for k,t in zip(['bm','local','bge','mix','plain','dense_local','shift'],names)],[245,84,95,85],23,(2,4))
y=paragraph(y+19,'Der Anteil bezieht sich auf die 512 Plätze im Auszug. Die Abdeckung gibt an, welcher Teil aller für die jeweilige Frage markierten Wörter im Auszug landet. Beide Größen werden über Fragen gemittelt.',10.4)
y=head(y+27,'Die richtige Frage macht einen Unterschied')
y=paragraph(y,'Die Kontrollsuche erhält für BGE jeweils die nächste Frage derselben Sitzung, nach der letzten wieder die erste. Mit der richtigen Frage gewinnt die Kombination 6,27 Prozentpunkte (95-%-Intervall +3,44 bis +9,05). BGE liefert also ein Signal zur Frage. Gegenüber der bisherigen Regel reicht es für keinen gesicherten Gewinn.')
y=head(y+23,'Was ändert sich bei genau 512 Wörtern?')
y=paragraph(y,'Ein kurzer Schlussblock verkürzt 10 Auszüge der Regel, 9 von BGE und 7 der Kombination. Ohne diese Blöcke erreichen die drei Verfahren 35,09 %, 27,27 % und 33,04 %. Die Kombination liegt 2,055 Punkte unter der Regel (Intervall −3,890 bis +0,002). Regel und Kombination verfehlen jetzt je 52 Fragen.')
end(y,'Die Zusatzprüfung entfernt den unvollständigen Block vor der Rangbildung aus der Kandidatenliste. Alle ursprünglichen Blockwerte bleiben erhalten. Die drei Verfahren liefern durchgehend vier volle Blöcke. Der Test war vor Einsicht in die neuen Ergebnisse festgelegt.')
y=start(3,'FEHLERANALYSE','Wo gehen die Treffer verloren?','Die Summe von 53 statt 52 komplett verfehlten Fragen verdeckt 23 Wechsel. Die Kombination findet bei 11 Fragen erstmals markierten Text und verliert bei 12 anderen den letzten Treffer.')
y=head(y+16,'Welche Treffer bleiben nach der Kombination übrig?')
with (P/'uebergaenge.csv').open()as f:flow=list(csv.DictReader(f))[:4]
y=table(y,['Wer trifft einzeln?','Fragen','Kombination trifft','Verfehlt'],[[name,int(t['mix_hit'])+int(t['mix_miss']),t['mix_hit'],t['mix_miss']] for t,name in zip(flow,['Keines der Verfahren','Nur BGE','Nur die Regel','Beide Verfahren'])],[180,80,150,90],24,(2,))
y=paragraph(y+22,'Bei 20 der 52 bisherigen Fehlschläge hat BGE einen Treffer unter den ersten vier Blöcken. Die Kombination bewahrt nur 9 davon. Zwei weitere Treffer stammen aus Blöcken, die in keiner der beiden Viererlisten vorkamen.')
y=head(y+27,'Zwei Beispiele aus den Ranglisten')
y=table(y,['Sitzung / Frage','Verfahren','Vier Blöcke in Rangfolge','Zielwörter'],[
 ['15 / 0','Regel','3, 2, 22, 10',11],['','BGE','3, 2, 13, 11',256],['','Kombination','3, 2, 22, 1',0],
 ['33 / 2','Regel','6, 5, 3, 42',0],['','BGE','3, 37, 52, 43',0],['','Kombination','3, 43, 7, 42',59]],[113,110,183,95],22,(3,6))
y=paragraph(y+22,'In Sitzung 15 fallen die Blöcke 10, 13 und 11 heraus. Alle markierten Wörter der beiden Einzellisten gehen damit verloren. In Sitzung 33 rückt Block 7 in die Auswahl auf und liefert allein die 59 markierten Wörter. Die Fusion betrachtet die vollständigen Ranglisten.')
end(y,'Nachträgliche Diagnose im Testteil. Nummerierung ab null wie in test_rows.csv. Die beiden Beispiele illustrieren die seltenen Richtungswechsel. Insgesamt bleiben 41 Fragen für Regel und Kombination ohne Treffer, 30 für alle drei Verfahren.')
y=start(4,'ROBUSTHEIT','Weniger Ausfälle auf zwei Datenteilen','Auf den Validierungs- und Trainingsfragen liefert die Kombination öfter mindestens einen Treffer. Wie viel markierter Text insgesamt im Auszug steht, hängt vom Datenteil ab.')
names=['Test','Validierung','Training']
y=head(y+18,'Markierte Wortplätze im Vergleich zur bisherigen Regel')
r=[]
for v,n in zip(z,names):
 t=v['groups']['all'];u=t['methods'];q=v['contrasts']['mix-local']['share']
 r.append([n,str(t['groups'])+' / '+f"{t['n']:,}".replace(',','.'),fmt(u['local']['share']),fmt(u['mix']['share']),fmt(q['pp'],True),interval(q)])
y=table(y,['Teil','Sitz. / Fragen','Regel %','Kombi %','Pp.','95-%-Intervall'],r,[90,93,65,68,55,130],23,(1,))
y=head(y+32,'Fragen ohne Treffer und Differenz ihrer Anteile')
r=[]
for v,n in zip(z,names):
 u=v['groups']['all']['methods'];t=v['contrasts']['mix-local'];q=t['miss']
 r.append([n,u['local']['miss'],u['mix']['miss'],str(t['rescued'])+' / '+str(t['lost']),fmt(q['pp'],True),interval(q)])
y=table(y,['Teil','Regel','Kombi','Neu / verloren','Pp.','95-%-Intervall'],r,[88,55,55,110,53,140],23,(1,))
y=paragraph(y+21,'Negative Werte in der zweiten Tabelle bedeuten weniger Fehlschläge. In keinem Teil liegt die Untergrenze für den markierten Wortanteil über null. Die Stärke des Effekts auf Fehlschläge lässt sich aus dem Haupttest allein nur ungenau bestimmen.',10.9)
y=head(y+24,'Hängt der Hauptbefund an einer einzelnen Sitzung?')
y=paragraph(y,'Die Kombination gewinnt in 10 Sitzungen, verliert in 23 und liegt in 2 gleichauf. Gewichtet man jede Sitzung gleich, beträgt der Abstand −1,65 Punkte. Lässt man jeweils eine Sitzung weg, reicht er von −2,47 bis −1,48 Punkten.',10.9)
y=paragraph(y+9,'Bei 75 Fragen mit erkanntem Sprechernamen liegen die Anteile eng beieinander (Regel 30,83 %, Kombination 30,47 %). Bei den übrigen 169 Fragen beträgt der Abstand 2,70 Punkte zugunsten der Regel.',10.9)
end(y,'Alle Vergleiche außerhalb des Hauptkriteriums sind explorativ. Keine Korrektur für Mehrfachvergleiche. Die 232 normalisierten Transkripte sind paarweise verschieden. Ähnliche Themen, wiederkehrende Beteiligte oder Überschneidungen mit Vortrainingsdaten bleiben möglich.')
y=start(5,'METHODE UND QUELLEN','Was sich nachprüfen lässt','V10.11 kehrt zum Langdialogversuch aus V2 und V3 zurück. V10.10 prüfte einen Wortgraphen anhand einzelner Antwortzeilen. Die Kennzahlen der beiden Aufgaben lassen sich nicht direkt vergleichen.')
y=head(y+14,'Versuchsaufbau')
y=paragraph(y,'Jede Frage durchsucht nur die eigene Sitzung. Die 35 Testsitzungen umfassen 1.744 bis 20.454 Wörter (Median 7.141). Wir teilen das Transkript in feste Blöcke zu 128 Wörtern. Die Markierung umfasst alle Wörter der von QMSum ausgewiesenen Redebeiträge. Überlappungen zählen einmal. Die Suche erhält keine Zielmarkierungen oder Musterantworten.',10.8)
y=paragraph(y+7,'Die Regel addiert den standardisierten BM25-Wert, den doppelten standardisierten Wortanteil namentlich genannter Sprecher und den Mittelwert beider benachbarter BM25-Standardwerte. BGE vergleicht normalisierte Vektoren per Kosinus. Die Fusion addiert je Block 1 / (60 + Rang) aus jeder Liste. Bei Gleichstand gewinnt der frühere Block.',10.8)
y=head(y+23,'Rechenprüfung und Grenzen')
y=paragraph(y,'Alle 488 historischen Auswahlen von BM25 und Regel stimmen in Blockfolge und Trefferzahl überein. Eine zweite Berechnung prüft 11.032 Rangentscheidungen und 4.728 Auswahlen mit exakt 512 Wörtern. Ein erneuter Encoderlauf für 19 Fragen in drei Sitzungen liefert dieselben Rangfolgen. Alle Prüfungen gehören zum selben Projekt.',10.8)
y=panel(y+8,'Offene Frage für die nächste unabhängige Stichprobe','Kann eine gezielte zweite Suche bei unsicheren Fragen Ausfälle senken? Dafür braucht es ein ungenutztes Langdialogkorpus. Anschließend muss jede Antwort mit einer tatsächlich stützenden Originalstelle geprüft werden.',86)
y=head(y+30,'Primärquellen und Versuchspaket')
for title,url in [
 ('Zhong et al. (2021)   /   QMSum, NAACL-HLT · Aufgaben und Annotation','https://aclanthology.org/2021.naacl-main.472/'),
 ('Yale-LILY   /   QMSum · englische Sitzungen und spezifische Fragen','https://github.com/Yale-LILY/QMSum'),
 ('BAAI   /   bge-small-en-v1.5 · Modellkarte, Tokenizer und ONNX-Modell','https://huggingface.co/BAAI/bge-small-en-v1.5'),
 ('Cormack, Clarke und Buettcher (2009)   /   Reciprocal Rank Fusion, SIGIR','https://cormack.uwaterloo.ca/cormacksigir09-rrf.pdf')]:
 txt(X,y,title,'R',10.2);txt(W-X,y,'Quelle öffnen','B',9,.25,True);c.linkURL(url,(X,H-y-3,W-X,H-y+11),relative=0);y+=18
y=paragraph(y+2,'Neu im Paket sind Prüfpläne, sieben Verfahren, die Längenkontrolle und alle Einzelentscheidungen. Die README beschreibt den erneuten Lauf.',10.2)
end(y,'Dieses Kapitel misst den Abruf. Die Eignung einzelner Passagen als Beleg, die Qualität formulierter Antworten, Modellkompression, Speicherbedarf und Laufzeit bleiben offen. Es fand keine externe Begutachtung statt.')
c.save()
