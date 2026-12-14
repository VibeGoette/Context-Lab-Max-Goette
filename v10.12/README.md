# Wann lohnt sich die zweite Suche?

**Wie viel Kontext bleibt? · V10.12 · Max Götte · 14.12.2026**

[Bericht als PDF](https://github.com/VibeGoette/Context-Lab-Max-Goette/blob/main/berichte/Kontextlabor-2026-12-14-V10.12.pdf) · [Vollständiges Versuchspaket](https://github.com/VibeGoette/Context-Lab-Max-Goette/raw/refs/heads/main/v10.12/Kontextlabor-Experimente-2026-12-14-V10.12.zip) · [Vorab veröffentlichter Prüfplan](https://github.com/VibeGoette/Context-Lab-Max-Goette/blob/a9ed342aa8ee35c4b4b7c072603d0a17c5ac2aa6/v10.12/Pruefplan.md)

## Ergebnis und Einwand

Bei 969 von 1.527 Fragen enthält der Auszug mindestens einen vollständigen, in LoCoMo als Beleg gekennzeichneten Beitrag. Gegenüber der bisherigen Sprecher- und Nachbarregel sind das 124 neue und 57 verlorene Treffer. Der Gewinn beträgt 4,39 Prozentpunkte (gepaartes 95-%-Intervall +1,80 bis +6,83). Gegen die zufällige Auswahl derselben Zahl von Fragen je Dialog beträgt er 2,87 Punkte (+1,59 bis +4,20). Bei allen Belegen zugleich steigt die Zahl der erfolgreichen Fragen von 734 auf 784. Für die Kombination werden 728 der 1.527 Anfragen ausgewählt. Damit sind die Bedingungen im [Prüfplan](Pruefplan.md) erfüllt.

**Was der Test offenlässt.** Beim nachträglich untersuchten Wechsel zur Stichwortsuche BM25 ohne neuronale Vektoren gelingen 955 Treffer. Die gezielte Kombination erzielt 14 mehr (+0,92 Punkte, Intervall −0,63 bis +2,49). Dieser Vergleich belegt weder einen gesicherten Vorteil noch Gleichwertigkeit. Beide erreichen 784 Fälle mit allen Belegen, bei 124 Fragen bestehen sie diese Anforderung unterschiedlich. Vor Einsatz wäre ein Test auf weiterem Material mit festgelegter Mindestdifferenz sinnvoll.

Bei 405 Fragen mit mehreren Belegbeiträgen erreicht die gezielte Kombination 247 Fragen mit mindestens einem vollständigen Beitrag und nur 62 mit allen Beiträgen. Der Auszug kann Text enthalten, der für die Antwort nicht genügt. Die Güte einer erzeugten Antwort wurde hier nicht gemessen. Keine Änderung von Modellgewichten, keine Messung der Laufzeit oder Speicherkosten. Der Schalter beruht ausschließlich auf den Blockwerten der ersten Suche.

## Abgrenzung und Änderungen

V10.11 verglich Verfahren auf dem bekannten QMSum-Korpus. V10.12 friert eine Umschaltregel vor der Messung ein und prüft sie auf LoCoMo. Das Hauptmaß verlangt jetzt mindestens einen vollständigen markierten Gesprächsbeitrag. Das frühere Kriterium zählte markierte Wortplätze. Die Prozentwerte sind daher nicht direkt vergleichbar. Die neue Datengrundlage ersetzt keine unabhängige fachliche Begutachtung.

Vor der Messung waren Schema, IDs, Umfänge, Ausschlüsse sowie die früheren QMSum-Ergebnisse bekannt. Die vollständige Versionsgeschichte des Prüfplans ist über den oben verlinkten Commit zugänglich. Die Prüfsummen in vorab.sha256 sichern den lokalen Plan, die Kalibrierung, den Rechenkern und die Eingabefassung. Das GitHub-Datum gilt nur für den dort veröffentlichten Plan. Die [nachträglichen Prüfungen](Zusatz.md) entstanden nach Einsicht in die Trefferzahlen. Der Grenzwert blieb unverändert. Ohne elf wortgleiche Folgefragen innerhalb eines Dialogs sind es 959 statt 894 Treffer bei 1.516 Fragen.

## Offline nachrechnen

Die Dateien im GitHub-Verzeichnis erlauben eine Durchsicht. Zum Ausführen bitte das vollständige ZIP entpacken und in dessen Ordner wechseln. Das Archiv enthält die numerischen Eingaben und Schriften. Für die Offline-Prüfung genügt NumPy, getestet mit Python 3.12.16 und NumPy 2.3.5. Assertions eingeschaltet lassen. Der erste Aufruf ändert nichts.

```bash
python -B verify.py
python -B calibrate.py
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B analyse.py
python -B extra.py
python -B verify.py
```

verify.py bildet die Rangfolge erneut, rekonstruiert die 512 Wortpositionen pro Auswahl explizit als Mengen, prüft 10.689 Viererlisten sowie eine zusätzliche BM25-Variante und zählt die Treffer selbst. Fünf Intervalle werden mit Sitzungsmultiplizitäten nachgerechnet. Das Manifest SHA256SUMS bezieht sich auf die Archivfassung. Bei systembedingten Rundungsabweichungen bitte die unveränderte Kopie behalten und die numerische Gegenrechnung in der Arbeitskopie mit `python -B verify.py --numeric` starten. Diese Option überspringt nur die vollständige Archivprüfung. Der lokale Vorabstand bleibt geprüft.

Der deutsche Bericht lässt sich mit ReportLab über `python -B paper.py ../Nachbau.pdf` neu setzen. Das Skript kombiniert Tabellen und feste Erläuterungen zum dokumentierten Messstand. Es ist kein allgemeiner Berichtsgenerator für neue Untersuchungen.

## Vollständige Berechnung

In einer zweiten entpackten Kopie ausführen. Die öffentlichen Eingaben werden nur für diesen Schritt benötigt. download.py prüft bereits vorhandene Dateien und lehnt andere Fassungen ab. Im Erzeugungslauf wurden die öffentlichen Dateien zuvor separat beschafft und geprüft. Ein erneuter Download kann andere Bytes liefern, falls eine Quelle geändert wurde.

```bash
python -m pip install -r requirements.txt
export TOKENIZERS_PARALLELISM=false OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B download.py ../inputs
python -B encode.py ../inputs
python -B duplicates.py ../inputs
python -B analyse.py
python -B extra.py
python -B verify.py --numeric
python -B selective.py ../inputs
```

Das erste Verfahren berechnet sämtliche Alternativen im selben Testlauf. Das zweite verwendet die gespeicherten BM25- und Sprecherwerte, berechnet den Schalter erneut und kodiert nur die 728 gewählten Fragen mit dem neuronalen Modell. Passagen werden erneut kodiert. Stapelgröße acht statt 16, drei statt zwei CPU-Threads und Kosinus in doppelter Genauigkeit. In second-run.txt stehen Dialogindex, kumulierte Fragenzahl, größte absolute Abweichung und kumulierte Zahl abweichender Viererlisten. Auf der verwendeten CPU änderte sich keine Liste. Die Anzahl gewählter Fragen sagt wenig über die Gesamtkosten aus, denn der Index benötigt Vektoren für alle vollständigen Blöcke.

## Versuchsaufbau und Dateiformate

- Zehn Gespräche mit 272 Sitzungen, sortiert nach Sitzungsnummer. Nur Text, ohne Zusammenfassungen, Zeitmetadaten und Bildbeschreibungen. Jede Frage durchsucht das gesamte jeweils zugehörige Gespräch. Die synthetisch erzeugten und von Menschen überarbeiteten Dialoge sind keine Stichprobe realer Kundengespräche.
- Von 1.986 Fragen werden 446 der Kategorie 5, vier ohne Beleg und neun mit mindestens einer unbekannten ID ausgeschlossen. Die ID-Prüfung geschieht vor dem Scoring. Keine nachträgliche Ergänzung von Referenzen. Der Test lässt keine Aussagen zur Zurückweisung irreführender Fragen zu.
- Kleingeschriebene Wörter nach `\w+`. Blöcke zu 128 Wörtern, keine Überlappung. Der letzte unvollständige Block wirkt wie in der Längenkontrolle von V10.11 auf die Indexstatistik und seine Nachbarschaft, steht aber nie zur Wahl. Vier Fragen berühren ihn. Ihr Ausschluss verändert die 969 und 902 Treffer nicht.
- BM25 mit k1 = 1,2 und b = 0,75 sowie englischer Stoppwortliste aus scikit-learn, ohne Einzeichenwörter. Die Regel addiert zu den standardisierten BM25-Werten den doppelten standardisierten Wortanteil der in der Frage namentlich erkannten Sprecher und den mittleren BM25-Standardwert der beiden Nachbarn. Fehlende Nachbarn tragen null bei.
- Bei einem Abstand der mittleren Regelwerte auf Rang 1 bis 4 und 5 bis 8 unter 1,7876881199271075 wird die Auswahl durch eine Rangfusion mit BGE ersetzt. Dieser Median ergibt sich aus 1.089 von 1.095 früheren QMSum-Trainingsfragen. Sechs haben weniger als acht volle Blöcke. Nur die beiden Indexkanäle BM25 und Sprecheranteil werden verwendet. Zur separaten Neuberechnung `python -B calibrate.py ../Kontextlabor-V10.11` mit [entpacktem Vorgänger](https://github.com/VibeGoette/Context-Lab-Max-Goette/tree/main/v10.11) ausführen.
- BGE verwendet die englische Suchanweisung nur für die Frage und normalisierte CLS-Vektoren. Kein Eingabetext wurde am Limit von 512 Modelltoken abgeschnitten. Bei Rangfusion zählt pro Liste 1 / (60 + Rang), Ränge ab eins, exakte Brüche, bei Gleichstand zuerst der frühere Block.
- Die Zufallskontrolle verwendet den exakten Erwartungswert statt einer einzelnen Zufallsziehung. Für jeden Dialog mit n Fragen und k Umschaltungen erhält jede Frage das Gewicht k/n für die Fusion und 1 − k/n für die Regel. Die Kontraste verwenden 20.000 gepaarte Ziehungen von zehn ganzen Dialogen, Perzentile 2,5 und 97,5, Seed 101201. Das Ziel ist das Mittel über Fragen. Die Intervalle sind mit nur zehn Clustern unsicher. Alle Zusatzvergleiche sind explorativ und nicht für Mehrfachtests korrigiert.
- scores.npz enthält je Dialog in drei Matrizen BM25, BGE-Kosinus und Sprecherwortzahl. meta.json enthält Längen, Prüfsummen, Ausschlussgründe und je Frage Index, Kategorie sowie Wortintervalle mit exklusivem Ende. Die Wortintervalle bezeichnen ganze Referenzbeiträge. Sprecher und Transkripttexte sind nicht enthalten. Entscheidungen stehen in decisions.csv. Alle Zeilen-, Frage- und Blockindizes beginnen bei null.
- results.csv enthält Gesamtwerte, Gruppen und Dialoge. complete zählt Fragen mit mindestens einem ganzen markierten Beitrag, all_complete solche mit allen, zero solche ohne ein einziges markiertes Wort. marked_pct bezeichnet den mittleren markierten Anteil der 512 Plätze. report.json enthält alle Hauptkontraste, extra.json die nachträgliche BM25-Gegenprobe. In Kontrasten für zero sind positive Differenzen ungünstig.
- local bezeichnet die bisherige Regel, bge und bm die Einzelsuchen, plain die Fusion von BM25 und BGE, mix die dauerhafte Fusion der Regel mit BGE, gate die gezielte Fusion, reverse die umgekehrte Entscheidung und random den Zufallserwartungswert. cheap steht in der Gegenprobe für den Wechsel zu BM25.

## Quellen und Nutzung

- Maharana et al. (2024). [Evaluating Very Long-Term Conversational Memory of LLM Agents](https://aclanthology.org/2024.acl-long.747/). [Snap Research, LoCoMo](https://github.com/snap-research/locomo), data/locomo10.json. Die Gesprächs- und Frageinformationen wurden in anonyme numerische Indizes, Wortintervalle, Ähnlichkeitswerte und daraus abgeleitete Entscheidungen überführt. [CC BY-NC 4.0](https://github.com/snap-research/locomo/blob/main/LICENSE.txt), Text in LoCoMo-LICENSE.txt. Die abgeleiteten LoCoMo-Daten sind für nichtkommerzielle Nutzung bestimmt.
- Zhong et al. (2021). [QMSum](https://aclanthology.org/2021.naacl-main.472/), [Yale-LILY](https://github.com/Yale-LILY/QMSum). Für den Grenzwert werden nur frühere numerische Suchwerte genutzt.
- [BAAI, bge-small-en-v1.5](https://huggingface.co/BAAI/bge-small-en-v1.5), offizielle ONNX-Gewichte und Tokenizer gemäß input.sha256. Keine Modellgewichte im Paket.
- Cormack, Clarke und Büttcher (2009). [Reciprocal Rank Fusion](https://cormack.uwaterloo.ca/cormacksigir09-rrf.pdf). SIGIR. Hier mit der veröffentlichten Konstante 60 angewandt.
- Max Götte, eigene Texte und Abbildungen [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), eigener Code MIT gemäß LICENSE. Fira Sans unter SIL OFL 1.1 gemäß schrift/LICENSE. KI-Unterstützung bei Implementierung, Analyse und Redaktion. Keine externe Begutachtung.
