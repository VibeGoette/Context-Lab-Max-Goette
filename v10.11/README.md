# Wie viel Kontext bleibt? · Kontextlabor V10.11

Max Götte · 14. Dezember 2026 · Forschungsnotiz · Deutsch

[Bericht](../berichte/Kontextlabor-2026-12-14-V10.11.pdf) · [Vollständiges Versuchspaket](Kontextlabor-Experimente-2026-12-14-V10.11.zip)

Die sichtbaren Skripte und Tabellen dienen der Durchsicht. Zum Ausführen bitte das ZIP entpacken. Es enthält auch die numerischen Eingaben und Referenzprüfungen.

**Entscheidung.** Die gleichgewichtete Rangfusion aus der bisherigen Regel und BGE erreicht auf QMSum-Test 32,91 % markierte Wortplätze. Die Regel erreicht 34,89 %, BGE allein 27,17 %. Gegen die Regel beträgt die Differenz −1,98 Prozentpunkte (gepaartes 95-%-Intervall −3,91 bis +0,12). Auch mit vier vollen Blöcken ist kein Vorteil gesichert. Die Fusion erzielt 11 neue Treffer, gleichzeitig verliert sie 12 bisherige Treffer. 41 Fragen bleiben für Regel und Fusion gemeinsam komplett verfehlt. Das vorher festgelegte Erfolgskriterium ist verfehlt. Die Daten lassen einen kleinen Gewinn ebenso zu wie einen Rückgang.

**Gegenbefund.** Auf Validierung und Training sinkt die Zahl komplett verfehlter Fragen um 18 bzw. 33 gegenüber der bisherigen Regel. Die Differenzen der Ausfallquoten in Prozentpunkten betragen −7,59 [−12,76 bis −2,70] und −3,01 [−5,09 bis −0,97]. Auf Test beträgt die Differenz +0,41 [−3,48 bis +4,47]. Unterschiede zwischen Datenteilen wurden hier nicht formal getestet. Keine der drei Stichproben erfüllt die gemeinsame Bedingung für die Fusion. Ein einzelnes markiertes Wort kann schon als Treffer zählen. Wie gut sich eine konkrete Antwort damit belegen lässt, ist offen.

## Änderungen und Einordnung

- V2 und V3 vom 13.12.2026 bilden die Referenz für Langdialoge, vier Blöcke und die Sprecher- und Nachbarregel. Ihre Testtabellen sind bytegleich.
- V10.10 vom 14.12.2026 untersuchte den Rang einzelner Originalzeilen mit einem externen Wortgraphen. Ergebnisse und Plan lagen vor diesem Lauf vor. Die neue Messung verwendet eine andere Aufgabe. Der Graph wird hier nicht getestet.
- V10.11 prüft erstmals in diesem Vergleich BGE-small-en-v1.5 und eine veröffentlichte Rangfusion auf allen drei QMSum-Teilen. Die Anteile und Wechsel lassen sich ohne Netzzugang nachrechnen. Die Blöcke für die Beispiele auf Seite 3 wurden zur Illustration nach der Messung ausgewählt.
- Alle QMSum-Teile wurden bereits im Projekt verwendet. Die 232 normalisierten Transkripte haben verschiedene SHA-256-Werte. Die Daten können trotzdem Themen oder Beteiligte teilen. Auch eine Vortrainingsüberschneidung ist unbekannt. Keine unabhängige Replikation, kein externer Review, keine automatische Neubewertung.
- Die nächste unabhängige Prüfung benötigt lange Gespräche mit neuen Quellenmarkierungen. Vorher ist festzulegen, wie eine unsichere erste Suche erkannt wird. Der gleiche Wortetat muss für alle Varianten gelten. Danach sind die inhaltliche Richtigkeit und der genaue Quellenbeleg je Aussage separat zu prüfen. Dieses Paket misst weder generierte Antworten noch Eingriffe in die Modellgewichte oder reale Laufzeit und Speicherkosten.

## Schnellprüfung ohne Internet

Im entpackten Ordner mit aktivierten Python-Assertions arbeiten. Python 3.12.16 und NumPy 2.3.5 wurden verwendet. Die vollständige Versionsliste steht in requirements.txt. Die erste Prüfung lässt die Dateien unverändert.

```bash
python -B verify.py
python -B verify_samples.py
```

verify.py prüft die Prüfsummen, sortiert die Blockwerte ein zweites Mal mit Python-Listen, zählt die Treffer und rekonstruiert die beiden primären Intervalle je Datenteil über direkt gezogene Sitzungssummen. Erwartet werden 1.708, 1.659 und 7.665 Auswahlen, dazu 732, 711 und 3.285 Auswahlen unter exakt gleichem Wortbudget. verify_samples.py vergleicht die archivierten Werte einer zweiten Ausführung in drei Sitzungen mit der ersten Ausführung. Das ist eine interne Rechenkontrolle.

Die folgenden Befehle erzeugen CSV und JSON erneut. Der letzte Schritt prüft in der Referenzumgebung die Bytegleichheit. Plattformabhängige Rundungen sind möglich. Auf anderen Plattformen die unveränderte Kopie zuerst prüfen und die Ergebnisse bei abweichenden Bytes numerisch vergleichen.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B analyse.py
python -B budget.py
python -B tabelle.py
python -B verify.py
```

Für den Bericht zusätzlich ReportLab installieren. Die mitgelieferten Fira-Sans-Dateien sind erforderlich. Das Skript kombiniert Messwerte mit gesetztem Berichtstext für diese Fassung. Es eignet sich ausschließlich für den eingefrorenen Datenstand.

```bash
python -B paper.py ../Nachbau.pdf
```

## Vollständiger Lauf ab öffentlichen Eingaben

In einer Arbeitskopie ausführen. Die fünf Downloads sind nur für eine erneute Modellberechnung notwendig. Das Paket enthält weder Dialogtexte und Musterantworten noch vortrainierte Gewichte. download.py prüft auch manuell abgelegte Dateien. Die Adressen können sich ändern, abweichende Bytes werden abgelehnt. Im vorliegenden Lauf wurden die Eingaben separat beschafft und lokal gegen input.sha256 geprüft.

```bash
python -m pip install -r requirements.txt
export TOKENIZERS_PARALLELISM=false OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B download.py ../inputs
python -B metadata.py ../inputs
python -B encode.py ../inputs
python -B reencode.py ../inputs
python -B analyse.py
python -B budget.py
python -B tabelle.py
python -B verify_samples.py
```

Für die numerische Gegenprüfung bei neu berechneten Modellwerten in der Arbeitskopie die ursprüngliche SHA256SUMS nach außen verschieben und dann verify.py starten. Unveränderte Archivkopie samt Manifest aufbewahren. Die beiden Planprüfsummen bleiben aktiv. Bei anderen ONNX-Laufzeiten oder CPUs zusätzlich die gewählten Blöcke in den drei *_rows.csv vergleichen. Die vollständige Berechnung verwendet für jede Sitzung dieselben festen Gewichte, ohne übergreifenden Zustand. Im Erzeugungslauf wurde der Trainingsanteil auf fünf Prozesse nach Sitzungsindex modulo fünf aufgeteilt und nach Index zusammengesetzt. Das mitgelieferte Skript verarbeitet diesen Teil in einer Folge.

## Was wird verglichen?

Pruefplan.md war vor der Modellmessung lokal fixiert. Zusatzplan.md entstand während der Encoderberechnung vor Einsicht in die neuen Ergebnisse. vorab.sha256 und zusatz.sha256 prüfen den Inhalt. Es gibt keinen externen Zeitstempel. Die Dateien unter vorversionen dokumentieren frühere Pläne der V3-Langdialogaufgabe sowie der V10.10-Graphenaufgabe. Es gab keine neue Abstimmung auf den bekannten Zielwerten.

1. Pro Sitzung bilden kleingeschriebene Wortfolgen nach dem Python-Muster `\w+` zusammenhängende Blöcke von 128 Wörtern. Die Markierung umfasst die Vereinigung der in relevant_text_span genannten Redebeiträge einschließlich beider Grenzen. Überlappungen zählen einmal. Nur specific_query_list wird ausgewertet. Für die Suche sind weder Zielmaske noch Zusammenfassung zugänglich.
2. BM25 verwendet die frühere Implementierung, k1 = 1,2 und b = 0,75, mit englischer scikit-learn-Stoppwortliste und ohne Einzeichenwörter. Die Dokumenthäufigkeiten werden pro Sitzung gezählt. Die alte Regel addiert nach Standardisierung über die Blöcke den BM25-Wert, zweimal den Sprecheranteil und den Mittelwert der benachbarten BM25-Standardwerte. Fehlende Nachbarn tragen null bei. Eine vollständige normalisierte Sprecherbezeichnung muss als Wortfolge in der Frage vorkommen. 75 der 244 Testfragen erfüllen diese Bedingung.
3. BGE verwendet die gleichen Wortfolgen ohne Stoppwortfilter und ohne Sprechermetadaten. Die englische Suchanweisung steht nur vor der Frage. Kosinus der normierten CLS-Vektoren, CPU, FP32, Stapelgröße 16, maximal 512 Modelltoken. In allen drei Teilen trat keine Tokenkürzung auf. Ein Kontrolllauf mit Stapelgröße vier, einem CPU-Thread und Kosinus in doppelter Genauigkeit umfasst 19 Fragen aus den Sitzungen test/8, val/3, train/0. Maximale absolute Abweichung unter 0,00000013, keine Rangfolge geändert.
4. Die Ränge beginnen bei eins. RRF addiert über beide Listen 1 / (60 + Rang), berechnet mit exakten Brüchen. Früherer Block gewinnt bei Gleichstand. Die sieben Kürzel lauten bm für BM25, local für die Regel, bge für das neuronale Modell, mix für die Hauptfusion, plain für BM25 mit BGE, dense_local für BGE mit Sprecher- und Nachbarregel sowie shift für die Fusion mit zyklisch versetzten BGE-Fragen. Jede Sitzung enthält mindestens zwei Fragen.
5. Hauptmaß ist der mittlere prozentuale Anteil markierter Wörter pro 512 Plätze. Unbelegte Plätze im Schlussblock bringen null. recall misst den mittleren Anteil der je Frage gefundenen Zielwörter. miss zählt Fragen ohne ein einziges Zielwort. In der Zusatzprüfung wird ein kurzer Schlussblock vor der Rangbildung ausgeschlossen, die Werte der übrigen Blöcke bleiben unverändert. Damit enthalten alle Auszüge exakt 512 Wörter.
6. 10.000 gepaarte Bootstrap-Ziehungen mit Zurücklegen pro Teil, ganze Sitzungen, Fragegewichtung innerhalb jeder Ziehung. Perzentile 2,5 und 97,5, Seeds 11101 bis 11103. Für den Erfolg müssen auf Test die Untergrenzen der Anteilsdifferenzen gegen beide Einzelverfahren positiv sein und die absolute Zahl der Fehlschläge darf gegenüber keinem steigen. Alle weiteren Ergebnisse sind explorativ, ohne Korrektur für Mehrfachvergleiche.

## Dateien und Herkunft

- ergebnisse.csv enthält die 21 Wertezeilen, uebergaenge.csv die nachträgliche Kreuztabelle für beide Einzelverfahren und die Fusion. In *_report.json stehen alle Kontraste mit Intervallen, Teilgruppen und gleichgewichteten Sitzungsmitteln. archive_wins und archive_losses zählen Sitzungen. Die *_budget-Dateien enthalten die Längenprüfung.
- Pro Teil enthält die NPZ-Datei unter jeder Sitzungsnummer vier Matrizen in der Reihenfolge BM25, BGE-Kosinus, Sprecherwortzahl, markierte Wortzahl. Achsen sind Fragen und Blöcke. *_rows.csv enthält die vier ausgewählten Blocknummern in Rangfolge. Alle IDs beginnen bei null. meetings.json enthält Wortzahl, Prüfsumme des normalisierten Transkripts und Zahl spezifischer Fragen. *_sample.npy enthält die separat berechneten Kosinuswerte.
- Aus dem V3-Paket stammen daten.py, domains.json und parameter.json. referenz.csv ist die Projektion der Zeilen bm und local aus resultate/test.csv auf meeting, qid, model, windows und hits. SHA-256 der ursprünglichen Tabelle in V2 und V3 ist `90c988c8c67d4224e9f346e06972223674cb8a0d9c4385370ffb90dacfc203f9`. Alle 488 historischen Auswahlen stimmen einschließlich Trefferzahl. Die alten Gesamtpakete sind über ihre Prüfsummen in herkunft.txt identifiziert.

## Primärquellen und Lizenzen

- Zhong et al. (2021), [QMSum, NAACL-HLT](https://aclanthology.org/2021.naacl-main.472/). [Yale-LILY, QMSum](https://github.com/Yale-LILY/QMSum/tree/main/data/ALL/jsonl), Dateien test.jsonl, val.jsonl, train.jsonl. Lizenz des Repositoriums in QMSum-LICENSE.txt.
- [BAAI, bge-small-en-v1.5](https://huggingface.co/BAAI/bge-small-en-v1.5), tokenizer.json und onnx/model.onnx, MIT laut Modellkarte. [FlagEmbedding](https://github.com/FlagOpen/FlagEmbedding). Die konkreten Bezugsadressen stehen in download.py, die fünf SHA-256-Werte in input.sha256.
- Cormack, Clarke und Buettcher (2009), [Reciprocal Rank Fusion Outperforms Condorcet and Individual Rank Learning Methods](https://cormack.uwaterloo.ca/cormacksigir09-rrf.pdf), SIGIR, [DOI](https://doi.org/10.1145/1571941.1572114). Die Anwendung auf QMSum ist eine eigene Messung.
- Max Götte, Bericht und Text [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), eigener Code MIT gemäß LICENSE. Fira Sans unter SIL OFL 1.1 gemäß schrift/LICENSE. Die Rechte der jeweiligen Daten- und Modellanbieter bleiben unberührt.
