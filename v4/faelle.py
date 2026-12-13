"""Konstruierte Kontrastpaare. Die Nummer der Quelle ist Teil des Sollwerts."""
from pathlib import Path
import json
# Ziel, gemeinsame Zeilen, zwei mögliche Schlusszeilen mit Solltag und Beleg
CASES=[
('Lieferung',['Disposition: Die Lieferung ist für A bestätigt.','Werkstatt: Die Teile sind unterwegs.'],
 ('Disposition: Die Lieferung ist jetzt für B bestätigt.','B',3),
 ('Disposition: Die Montage ist jetzt für B bestätigt.','A',1)),
('Montage',['Planung: Für die Montage ist A vorgemerkt.','Büro: Die Lieferung ist für B bestätigt.'],
 ('Planung: Die Montage am A ist bestätigt.','A',3),
 ('Planung: Die Montage am A ist noch nicht bestätigt.',None,0)),
('Abholung',['Lager: Die Abholung am A ist verbindlich.','Fahrerin: B wäre mir lieber.'],
 ('Lager: Die Abholung am A fällt aus. Einen Ersatz gibt es noch nicht.',None,0),
 ('Lager: Die Abholung am A fällt nicht aus. Es bleibt beim Termin.','A',3)),
('Einbau',['Team: Der Einbau ist für A bestätigt.','Kunde: Geht auch B?'],
 ('Team: Wir verschieben den Einbau verbindlich auf B.','B',3),
 ('Team: Wir prüfen eine Verschiebung des Einbaus auf B.','A',1)),
('Lieferung',['Vertrieb: Die Lieferung am A klappt nur, wenn die Schnittstelle fertig ist.','Technik: Die Schnittstelle wird erst am B fertig.'],
 ('Vertrieb: Damit bleibt der Liefertermin offen.',None,0),
 ('Vertrieb: Die Lieferung am B ist jetzt fest zugesagt.','B',3)),
('Abnahme',['Projektleitung: Die Abnahme findet am A statt.','Assistenz: Das Team fragt nach B.'],
 ('Projektleitung: Hier mein alter Entwurf „Abnahme am B bestätigt“. Er ist überholt.','A',1),
 ('Projektleitung: Hier die neue Vereinbarung „Abnahme am B bestätigt“. Sie gilt ab sofort.','B',3)),
('Versand',['Lager: Versand für A geplant.','Vertrieb: B ist der Kundentermin.'],
 ('Lager: Der Versand am A ist verbindlich.','A',3),
 ('Lager: Der Versand am A ist verbindlich, sofern die Freigabe kommt. Sie fehlt noch.',None,0)),
('Übergabe',['Bauleitung: Für die Übergabe haben wir A zugesagt.','Kunde: Ich hatte B im Kalender.'],
 ('Bauleitung: Korrektur. Die Übergabe ist für B bestätigt.','B',3),
 ('Bauleitung: Keine Korrektur. Die Übergabe ist für A bestätigt.','A',3)),
('Besichtigung',['Büro: Die Besichtigung ist für A bestätigt.','Büro: Der Vertragstermin ist für B bestätigt.'],
 ('Büro: Die Besichtigung wurde abgesagt.',None,0),
 ('Büro: Der Vertragstermin wurde abgesagt.','A',1)),
('Abholung',['Zentrale: Die Abholung für Nord ist am A verbindlich.','Zentrale: Die Abholung für Süd ist am B verbindlich.'],
 ('Zentrale: Für unseren Auftrag West ist die Abholung am A bestätigt.','A',3),
 ('Zentrale: Für unseren Auftrag West ist die Abholung am B bestätigt.','B',3)),
('Reparatur',['Technik: Die Reparatur ist für A bestätigt.','Lager: Das Teil kommt am B.'],
 ('Technik: Wir halten den Termin trotz der Verzögerung.','A',1),
 ('Technik: Wir streichen den Termin wegen der Verzögerung.',None,0)),
('Aufmaß',['Werkstatt: Das Aufmaß am A ist bestätigt.','Kundin: Ich möchte lieber B.'],
 ('Werkstatt: Einverstanden, wir kommen stattdessen am B.','B',3),
 ('Werkstatt: Das geht leider nicht, es bleibt bei der bisherigen Zusage.','A',1)),
('Installation',['Büro: Als Installationstermin steht A zur Diskussion.','Kunde: Mir würde B passen.'],
 ('Büro: Ist die Installation am B verbindlich bestätigt?',None,0),
 ('Büro: Die Installation am B ist verbindlich bestätigt.','B',3)),
('Lieferung',['Logistik: Die Lieferung ist für A bestätigt.','Kunde: Bitte aktualisieren Sie die Termine.'],
 ('Logistik: Lieferung am A, Einbau am B. Beide Termine sind verbindlich.','A',3),
 ('Logistik: Einbau am A, Lieferung am B. Beide Termine sind verbindlich.','B',3)),
('Montage',['Planung: Die Montage am A ist abgesagt.','Disposition: Ich habe B angefragt.'],
 ('Planung: Für die Montage ist B freigegeben.','B',3),
 ('Planung: Für die Montage ist B vielleicht möglich.',None,0)),
('Abnahme',['Büro: Die Abnahme ist am A bestätigt.','Büro: Die Anlieferung ist für B bestätigt.'],
 ('Büro: Die Abnahme ist verschoben und der neue Termin steht noch aus.',None,0),
 ('Büro: Die Anlieferung ist verschoben und der neue Termin steht noch aus.','A',1))]
DAYS=['Montag','Dienstag','Mittwoch','Donnerstag','Freitag','Samstag','Sonntag']
def cases():
 import re
 for i,(goal,base,*opts) in enumerate(CASES,1):
  for j in [0,1]:
   # Zwei feste, unterschiedliche Kalendertagpaare, kein Datum in der Frage.
   a,b=[('Freitag','Montag'),('Dienstag','Donnerstag')][j]
   fmt=lambda s:re.sub(r'\b[AB]\b',lambda m:a if m.group()=='A' else b,s)
   for k,(last,day,n) in enumerate(opts):
    yield dict(id=f'{i:02}-{j}-{k}',goal=goal,scope=' für den Auftrag West' if i==10 else '',
       lines=[fmt(t) for t in base+[last]],day=fmt(day) if day else 'OFFEN',source=n)
if __name__=='__main__':
 p=Path(__file__).resolve().parent
 (p/'daten'/'faelle.json').write_text(json.dumps(list(cases()),ensure_ascii=False,indent=2)+'\n')
