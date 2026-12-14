# Context Lab Max Goette · Daten und Quellen

## V10.12 und V10.11 · 14. Dezember 2026

- [LoCoMo-Publikation](https://aclanthology.org/2024.acl-long.747/) und [Daten von Snap Research](https://github.com/snap-research/locomo), data/locomo10.json. Für die abgeleiteten LoCoMo-Daten einschließlich Wortpositionen und numerischer Annotationen gelten die [Bedingungen von CC BY-NC 4.0](v10.12/LoCoMo-LICENSE.txt). Transkripte und Referenzantworten sind nicht enthalten.
- [QMSum-Publikation](https://aclanthology.org/2021.naacl-main.472/) und [Daten von Yale-LILY](https://github.com/Yale-LILY/QMSum) für V10.11 und den Grenzwert in V10.12. Dieser beruht ausschließlich auf Suchwerten.
- [BGE-small-en-v1.5](https://huggingface.co/BAAI/bge-small-en-v1.5) und [Reciprocal Rank Fusion](https://cormack.uwaterloo.ca/cormacksigir09-rrf.pdf). [Prüfsummen V10.12](v10.12/input.sha256) · [Prüfsummen V10.11](v10.11/input.sha256) · [Reproduktionsanleitung](v10.12/README.md).

## Bisheriges Quellenverzeichnis


[English](SOURCES.md) · [Studienübersicht](README.de.md) · [Methoden V3](v3/README.md) · [V4 nachrechnen](v4/README.md)

**Max Götte · 13. Dezember 2026** · [Bericht V3](berichte/Kontextlabor-2026-12-13-V3.pdf) · [Forschungsnotiz V4](berichte/Kontextlabor-V4-Forschungsnotiz.pdf) · [Korrigierter Pitch](berichte/Kontextlabor-V3-Pitch-Revision.pdf)

V3 zählt, wie viele von 512 Wortplätzen in markierten Passagen liegen. V4 misst, welcher Anteil der zentralen Belegsätze pro Frage vollständig im Auszug steht. Die beiden Prozentwerte haben unterschiedliche Bezugsgrößen. Beide Versuche verwenden denselben englischen Sitzungskorpus. Bei den deutschen Terminfragen sieht das Modell den vollständigen Verlauf.

## V5 · Quellen und Gegenprüfung

[Forschungsnotiz](berichte/Context-Lab-Max-Goette-V5-DE.pdf) · [Code, lokale Prüfpläne und Anleitung](https://github.com/VibeGoette/Context-Lab-Max-Goette/tree/main/v5) · [Menschliche Prüfung](v5/review.md)

V5 nutzt die unten beschriebenen Teilmengen von QMSum und ExplainMeetSum, FLAN-T5-base, MiniLM und ROUGE-L. Es kommen keine externen Trainingsdaten hinzu. Die Nummern in V5 folgen der Literaturrecherche und sind unabhängig von der Zählung in V3 und V4. [1] und [2] bezeichnen die beiden Sitzungsquellen, [12] BM25. Die Ergänzungen erläutern Grenzen und künftige Vergleiche.

- [3] [Liu & Xu (2023) · Learning to Rank Utterances for Query-Focused Meeting Summarization](https://aclanthology.org/2023.findings-acl.538/). Ein trainiertes Rangmodell für spätere Vergleiche.
- [8] [Kirstein et al. (2024) · What’s under the hood](https://aclanthology.org/2024.findings-emnlp.393/). Automatische Metriken können Fehler in Sitzungszusammenfassungen übersehen. Die Aufgabe unterscheidet sich von den konkreten Fragen dieser Studie.
- [9] [Hu et al. (2023) · MeetingBank](https://aclanthology.org/2023.acl-long.906/). Vorgeschlagene externe Quelle für Stadtratssitzungen. Keine Messungen daran.
- [19] [Gao et al. (2023) · Enabling Large Language Models to Generate Text with Citations](https://aclanthology.org/2023.emnlp-main.398/). Grundlage für die getrennte Prüfung von Richtigkeit und Belegqualität.
- [29] [Dror et al. (2018) · The Hitchhiker’s Guide to Testing Statistical Significance in NLP](https://aclanthology.org/P18-1128/). Hinweise zu statistischen Tests. Die konkrete Bootstrap-Auswertung über Sitzungen wurde im Projekt festgelegt.

Consensus half bei der Literaturrecherche. [Wolfram Language](v5/signs.wl) prüfte Summen und Vorzeichenwahrscheinlichkeiten. Keiner der beiden Dienste erhielt Protokolle, Einzeldaten oder Modellantworten. Eine [zweite Implementierung](v5/independent.py) prüft die Rangfolgen. Eine externe Begutachtung steht aus.

## 1. Datenbasis der Versuche

| Quelle | Ausschnitt und Funktion | Dateien und Kontrolle |
|---|---|---|
| [QMSum](https://github.com/Yale-LILY/QMSum) · V3, S. 2–10, 15 · V4, S. 2–5 | Englische Sitzungsprotokolle, Sprecher, spezifische Fragen, markierte Redebeiträge und Referenzantworten. V3 trainiert den Encoder an 162 Sitzungen, wählt die Regeln anhand von 237 Validierungsfragen und testet den Abruf an 244 Fragen aus 35 Sitzungen. Allgemeine Zusammenfassungen bleiben außen vor. | [Daten](https://github.com/Yale-LILY/QMSum/tree/main/data/ALL/jsonl) · `train`, `val`, `test`. [V3](v3/daten.py) prüft die normalisierten Felder. [V4](v4/beziehen.py) prüft die Originaldateien für Training und Test. |
| [ExplainMeetSum](https://github.com/hkim-etri/ExplainMeetSum/tree/d8459311a6578cd438a785bf19dd2fa757ade1c5) · V4 | Menschliche Belegmarkierungen auf QMSum. Nur zentrale Belegsätze (CES) zählen. Doppelte Verweise auf denselben Satz im selben Beitrag werden pro Frage zusammengeführt. Periphere Belege (PES) bleiben außen vor. | Commit `d845931` · [196 SHA-256-Prüfsummen](v4/ems.sha256) für 35 Test- und 161 Trainingsdateien. [Zuordnung und Prüfung](v4/belege.py). |
| [MultiWOZ 2.2](https://github.com/budzianowski/multiwoz/tree/master/data/MultiWOZ_2.2) · V3, S. 11–14, 16 | 1.000 Entwicklungsdialoge (anfangs 800/200), 1.000 Testdialoge und 1.024 Dialoge aus den ersten beiden Trainingsdateien. Für die Wochentagsabfrage kommen 1.005 Fragen aus 798 Testdialogen und 853 Fragen aus 675 Trainingsdialogen infrage. Das gesuchte Feld ist vorgegeben. | Dateien 001–002 pro Teilmenge. [Git-Objekt-IDs](v3/Gegenprobe/alle_quellen.json) · [Abfrage](v3/Gegenprobe/transfer.py) · [Speicher](v3/Gegenprobe/archiv.py). |
| [Schema-Guided Dialogue](https://github.com/google-research-datasets/dstc8-schema-guided-dialogue) (SGD) · V3, S. 12, 16 | 512 Dialoge aus den Testdateien 001–004. Der Speicherversuch vergleicht reine Kundenbeiträge mit vollständigen Dialogen. Antwortqualität wurde hier nicht gemessen. | [Import](v3/Gegenprobe/daten_holen.py) · [Git-Objekt-IDs](v3/Gegenprobe/alle_quellen.json) unter `sgd/`. |
| Konstruierte deutsche Fälle · V4, S. 6–7 | 16 Szenarien × 2 Wochentagspaare × 2 Enden = 64 Fälle. Je drei Nachrichten. Sollwert ist ein Wochentag mit Belegzeile oder `OFFEN`. Keine Kundendaten. Fallkonstruktion und Regel stammen aus demselben Projekt. | [Generator](v4/faelle.py) · [SHA-256](v4/plan.sha256) · [Prüfregel](v4/pruefregel.py) · [Wortersetzungen](v4/sprache.py). |

**Warum V4 weniger Fragen auswertet.** Im Testteil fehlt bei Bmr023, Frage 2, ein zentraler Beleg. Von 244 spezifischen Fragen bleiben 243 mit 1.615 verschiedenen Belegeinheiten. Im Folgeversuch gibt es zunächst 1.095 Trainingsfragen. Für Sitzung 156 mit sechs Fragen fehlt die passende Annotationsdatei. Bei ES2016c, Frage 1, fehlt ein zentraler Beleg. Es bleiben 1.088 Fragen mit 7.624 Belegeinheiten. Die Indizes beginnen bei null. Der [Folgeversuch](v4/followup.md) nutzt andere Sitzungen desselben Korpus.

## 2. Modelle, Prompts und Bewertungen

| Modell oder Bewertung | Verwendung im Projekt | Umsetzung |
|---|---|---|
| Eigener Textencoder | V3 nutzt 215.040 Gewichte, drei Startwerte (17, 31, 53) und zwei binäre Pfade pro Matrix. V4 übernimmt die Ranglisten für einen explorativen Vergleich. Das Modell wurde lokal trainiert. | [Training](v3/train.py) · [Abruf](v3/abruf.py) · [SHA-256](v3/freeze.sha256) |
| [FLAN-T5-base](https://huggingface.co/google/flan-t5-base) · [Xenova ONNX](https://huggingface.co/Xenova/flan-t5-base) | V3 erzeugt englische Antworten zu 244 Fragen. Quantisierter Encoder und kombinierter Decoder, gierige Dekodierung, höchstens 64 neue Tokens. Ein weiterer Lauf entfernt Transkriptmarkierungen nach dem Abruf. | [Prompt](v3/antworttest/quelle.py) · [ONNX](v3/antworttest/flan.py) · [Kontrolle](v3/antworttest/putzen.py) |
| [Qwen2.5-1.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF) · GGUF Q4_K_M | V3 verwendet eine Frage pro Sitzung, insgesamt 35, mit höchstens 64 neuen Tokens. V4 testet zwei deutsche Prompts an allen 64 Fällen mit jeweils höchstens 24 neuen Tokens. Beide Fassungen nutzen die CPU bei Temperatur null. | [V3](v3/antworttest/qwen.py) · [V4 A](v4/generieren.py) · [V4 B](v4/zweiter_prompt.py) |
| [all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) · ONNX | V3 vergleicht Antworten und Referenzen per Kosinusähnlichkeit. V4 nutzt denselben Encoder für semantische Suche und Rangfusion. Beide begrenzen Eingaben auf 256 Tokens. | [V3](v3/antworttest/bewerten.py) · [V4](v4/vektoren.py) |
| KI-Bewertungen | V3 bewertet Antwortpaare zu einer zufällig gewählten Frage je Sitzung bei verdeckter Methodenzuordnung. Die geplante menschliche Bewertung steht aus. Ein gesondert versioniertes Bewertungsmodell ist im Archiv nicht belegt. Die Urteile sind explorativ. | [Auswahl](v3/antworttest/quelle.py) · [Verblindung](v3/antworttest/blind.py) · [Prüfplan für Menschen](pruefung/README.md) |

Die genauen Dateipfade und SHA-256-Prüfsummen stehen im [V3-Import](v3/antworttest/holen.py), [V3-Verzeichnis](v3/antworttest/quellen.sha256), [V4-Import](v4/beziehen.py) und [V4-Verzeichnis](v4/quellen.sha256). Die V4-Prüfliste enthält auch die früheren FLAN-Einträge. Die Modelloption lädt nur MiniLM, seinen Tokenizer und Qwen. Ein Quellzweig kann sich ändern. Eine abweichende Prüfsumme kennzeichnet eine andere Eingabedatei.

## 3. Welche Dateien lassen sich nachrechnen?

Im öffentlichen Repository stehen Berichte, Prüfpläne, Code und Prüfsummen. Die Originaldaten kommen von den Anbietern. Transkripte, Modellgewichte, Ergebnistabellen und einzelne Modellantworten bleiben lokal. Die folgenden Dateinamen bezeichnen Ausgaben eines Versuchslaufs.

| Versuch | Lokale Dateien | Rekonstruktion |
|---|---|---|
| V3-Abruf | `v3/resultate/` · `test.csv`, `gruppen.csv`, `kontraste.csv`, `reserve_train.csv` | [Abrufplan](v3/plan.md) · [Reservierte Blöcke](v3/plan2.md) · [Prüfung](v3/pruefen.py). |
| V3-Modellantworten | `v3/antworttest/resultate/` · `flan_*.jsonl`, `clean_*.jsonl`, `qwen.jsonl`, `reverse.jsonl`, `*_paired.csv`, `*_stats.csv` | [Prüfplan](v3/antworttest/plan.md) · [Bereinigung](v3/antworttest/plan_zusatz.md) · [Frage als Antwort](v3/antworttest/gegenprobe.py) · [Reihenfolge](v3/antworttest/reihenfolge.py). |
| V3-Dialoge und Archive | `v3/Gegenprobe/ergebnisse/` · `fragen_test.csv`, `fragen_train.csv`, `archiv.csv`, `groessen.csv`, `transport.csv` | [Speicherplan](v3/Gegenprobe/vorab.md) · [Abfrageplan](v3/Gegenprobe/leseplan.md) · [Ablauf](v3/Gegenprobe/wiederholen.py). Fehler werden für den Test gezielt eingebaut. |
| V4-Abruf | `v4/resultate/` · `vektoren.csv`, `pro_frage.csv`, `abruf.csv`, `vergleiche.csv`, `folge.csv`, `folge_mittel.csv`, `folge_vergleiche.csv` | [Kurztest](v4/replicate.py) gibt die Hauptvergleiche aus. Der [vollständige Lauf](v4/README.md) erzeugt die Tabellen. Die [Kontrollen der Blockgrenzen](v4/grenzen.py) sind explorativ. |
| V4-Termine | `v4/resultate/` · `deutsch*.jsonl`, `deutsch*_je_fall.csv`, `deutsch*_summe.csv`, `deutsch*_kontrolle.json`, `direkt*.csv`, `sprache.csv` | [Plan](v4/plan.md) · [Zweiter Prompt](v4/iteration.md) · [Direktsuche](v4/suche.md) · [Sprachtest](v4/sprache.md). Neue Modellausgaben können abweichen. |
| V3 → V4 Urteile | `v4/daten/qwen_rubrik.csv` → `v4/resultate/uebertrag.csv` | Die 35 archivierten KI-Urteile sind in der öffentlichen Fassung ausgenommen. Die [Gegenrechnung](v4/fremdcheck.py) meldet das Überspringen dieses Vergleichs. Menschliche Urteile stehen aus. |

**Kontrolle und Aussagekraft.** Das V4-Bootstrap zieht 10.000-mal ganze Sitzungen mit Startwert 41013. Für den Kurztest reichen die beiden Sitzungsquellen. Der vollständige Vergleich prüft zusätzlich die SHA-256-Summe der V3-Auswahl aus der [V3-Prüfliste](v3/antworttest/plan.sha256). Die Pläne wurden lokal festgehalten. Ein Hash prüft die Identität einer Datei. Er belegt weder Priorität noch eine externe Vorregistrierung.

## 4. Literatur nach Belegnummern der Berichte

Die Nummern entsprechen den Original-PDFs. Der korrigierte Pitch fasst V3 zusammen und führt keinen zusätzlichen Datensatz ein. Die englischen Ausgaben berichten dieselben Versuche. Die deutschen Terminbeispiele wurden erst nach dem Test für die englische Ausgabe übersetzt.

| Bericht | Primärquelle | Rolle |
|---|---|---|
| V3 01 | Budzianowski et al. (2018) · [MultiWOZ](https://aclanthology.org/D18-1547/) | Ursprung des Dialogkorpus. Verwendet wurde Version 2.2. |
| V3 02 | Zang et al. (2020) · [MultiWOZ 2.2](https://aclanthology.org/2020.nlp4convai-1.13/) | Markierte Wochentage für Tischreservierungen, Hotelbuchungen und Zugfahrten. |
| V3 03 | Rastogi et al. (2020) · [The Schema-Guided Dialogue Dataset](https://arxiv.org/pdf/1909.05855) | Zusätzliche Stichprobe für den Speichervergleich. |
| V3 04 | Collet & Kucherawy (2021) · [Zstandard · RFC 8878](https://www.rfc-editor.org/rfc/rfc8878) | Verlustfreie Kompression der Dialogblöcke. |
| V3 05 | AWS Prescriptive Guidance · [Transactional outbox pattern](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html) | Entwurfsmuster für den lokalen Übertragungstest. Keine Messung eines AWS-Dienstes. |
| V3 06 · V4 01 | Zhong et al. (2021) · [QMSum](https://aclanthology.org/2021.naacl-main.472/) · [PDF](https://arxiv.org/pdf/2104.05938) | Fragen, Referenzantworten und relevante Spannen. |
| V3 07 | Assran et al. (2023) · [I-JEPA](https://arxiv.org/pdf/2301.08243) | Vorbild für die Vorhersage zwischen zwei maskierten Textansichten. |
| V3 08 | Lee et al. (2025) · [LittleBit](https://arxiv.org/pdf/2506.13771) | Binäre Faktoren, Initialisierung und Restfehlerpfad. Getestet wird ein kleiner Textencoder. |
| V3 09 | Bardes et al. (2022) · [VICReg](https://arxiv.org/pdf/2105.04906) | Varianz- und Kovarianzterme der Verlustfunktion. |
| V3 10 | Balestriero & LeCun (2026) · [Proving and Improving the Platonic Representation Hypothesis with JEPAs](https://arxiv.org/pdf/2610.39302) | Theoretischer Hintergrund zum Lernen aus verwandten Ansichten. Die Textstudie prüft keine multimodale Ausrichtung. |
| V3 11 | Sarthi et al. (2024) · [RAPTOR](https://arxiv.org/pdf/2401.18059) | Vorbild für hierarchischen Abruf. Der lokale Baum bündelt Nachbarblöcke über Worthäufigkeiten. |
| V3 12 | Robertson & Zaragoza (2009) · [The Probabilistic Relevance Framework. BM25 and Beyond](https://doi.org/10.1561/1500000019) | Lexikalischer Vergleich für V3 und V4. |
| V3 13 | Xenova · [FLAN-T5-base ONNX](https://huggingface.co/Xenova/flan-t5-base) | Erster englischer Antwortgenerator. |
| V3 14 | Lin (2004) · [ROUGE](https://aclanthology.org/W04-1013/) | ROUGE-L F1 vergleicht Wortfolgen. |
| V3 15 · V4 03 | Sentence Transformers · [all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) | Antwortähnlichkeit in V3 und Suche in V4. |
| V3 16 · V4 05 | Qwen · [Qwen2.5-1.5B-Instruct-GGUF](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF) | Zweiter englischer Generator und deutsche Terminentscheidungen. |
| V4 02 | Kim, Cho & Na (2023) · [ExplainMeetSum](https://aclanthology.org/2023.acl-long.731/) | Zusätzliche Belegmarkierungen für dieselben Sitzungen. |
| V4 04 | Cormack, Clarke & Büttcher (2009) · [Reciprocal Rank Fusion](https://doi.org/10.1145/1571941.1572114) · [PDF](https://cormack.uwaterloo.ca/cormack/cormacksigir09-rrf.pdf) | Summe der Kehrwerte der um 60 erhöhten Ränge aus MiniLM und erweitertem BM25. |

## 5. Software und Nutzungsbedingungen

Python 3.12. Die genauen Paketversionen stehen in den Dateien für die [V3-Suche](v3/requirements.txt), [englische Antwortgenerierung](v3/antworttest/requirements.txt), [Dialogversuche](v3/Gegenprobe/requirements.txt) und [V4](v4/requirements.txt). Die PDFs verwenden [Fira Sans](https://github.com/google/fonts/blob/main/ofl/firasans/METADATA.pb) unter der [SIL Open Font License 1.1](berichte/Fira-Sans-OFL.txt).

Max Götte · [Eigene Texte und Abbildungen, CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [Eigener Code, MIT](LICENSE) · [Zitation](CITATION.cff). Datensätze und Modelle bitte gesondert zitieren. Für sie gelten die Bedingungen der Anbieter. Die verlinkten Repositories führen für QMSum, ExplainMeetSum und MultiWOZ MIT und für SGD CC BY-SA 4.0 an. Vor einer Weitergabe die Angaben am Originalmaterial und mögliche gesonderte Bedingungen für einzelne Bestandteile prüfen.
