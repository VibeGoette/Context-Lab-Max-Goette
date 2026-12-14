# Context Lab Max Goette

## Wann lohnt sich die zweite Suche? · V10.12

Max Götte · 14. Dezember 2026 · Offene Forschungsnotiz ohne externe Begutachtung

[Bericht](berichte/Kontextlabor-2026-12-14-V10.12.pdf) · [Code und Ergebnisse](v10.12/README.md) · [Versuchspaket](v10.12/Kontextlabor-Experimente-2026-12-14-V10.12.zip) · [English](README.md) · [Daten und Lizenzen](QUELLEN.md)

Der neue Test umfasst 1.527 Fragen aus zehn langen LoCoMo-Dialogen. Jeder Auszug enthält genau 512 Wörter. Nur bei geringem Abstand zwischen den ersten und den folgenden vier Blöcken kombiniert die Suche zwei Ranglisten. Bei **969 Fragen** gelangt mindestens ein vollständiger markierter Beitrag in den Auszug. Die frühere Regel schafft 902, gleich häufiges zufälliges Umschalten im Mittel 925,25. Der [Prüfplan](https://github.com/VibeGoette/Context-Lab-Max-Goette/blob/a9ed342aa8ee35c4b4b7c072603d0a17c5ac2aa6/v10.12/Pruefplan.md) lag vor der Auswertung vor.

Der nachträgliche Wechsel zu BM25 schafft 955 Treffer. Die Differenz von 0,92 Prozentpunkten hat ein 95-%-Intervall von −0,63 bis +2,49. Wie viel das neuronale Modell zusätzlich bringt, bleibt offen. Bei mehreren markierten Beiträgen sind nur in 62 von 405 Fällen alle enthalten. Die Qualität erzeugter Antworten wurde hier nicht gemessen.

[Vorversuch mit QMSum, V10.11](v10.11/README.md) · [Bericht](berichte/Kontextlabor-2026-12-14-V10.11.pdf). V10.11 zählte markierte Wörter, V5 zentrale Belegsätze. Die Prozentwerte sind daher nicht direkt vergleichbar.

## Frühere Arbeit · V5


**Wie viele Belege passen in 512 Wörter?** · Max Götte · V5 · 13. Dezember 2026 · Offene Forschungsnotiz ohne externe Begutachtung

[**V5 auf Deutsch**](berichte/Context-Lab-Max-Goette-V5-DE.pdf) · [English](README.md) · [Versuche nachrechnen](v5/README.md) · [Daten und Quellen](QUELLEN.md) · [Zitation](CITATION.cff)

## Warum fehlen Belegsätze?

Wir untersuchen 243 Fragen aus 35 englischsprachigen Sitzungen. Für jede Frage darf die Suche vier Blöcke mit je höchstens 128 Wörtern auswählen. Menschen haben die Sätze markiert, die die Referenzantwort stützen. Wir prüfen, wie viele zentrale Belegsätze vollständig beim Sprachmodell ankommen.

| Ergebnis der erweiterten Suche | Fragen |
|---|---:|
| Der Auszug enthält alle zentralen Belegsätze. | **45** |
| Eine andere Auswahl von vier Blöcken hätte alle Belege erfasst. | **131** |
| Die Belege verteilen sich auf mehr als vier Blöcke. Keine Auswahl kann alle erfassen. | **67** |

Mit acht kürzeren Blöcken steigt die Zahl der theoretisch vollständig lösbaren Fälle von 176 auf 217. Tatsächlich sinkt die Zahl vollständiger Treffer von 45 auf 27. Eine Kombination beider Größen holt netto sechs Fälle zurück. Die ursprüngliche Regel bleibt der Vergleichsmaßstab.

**Werden die Antworten besser?** Beim Wechsel von BM25 zur erweiterten Suche ändert sich ROUGE-L für FLAN-T5 um −0,145 von 100 Punkten. Das gepaarte 95-%-Intervall über Sitzungen reicht von −1,053 bis +0,776. Mit Zugriff auf menschliche Belegmarkierungen erreicht die Suche 93,43 % Abdeckung. Bei 33 Fragen fallen trotzdem beide Antwortwerte. Die [verblindete Prüfung](v5/review.md) ist vorbereitet. Menschliche Urteile stehen aus.

[Forschungsnotiz V4](berichte/Kontextlabor-V4-Forschungsnotiz.pdf) · [Bericht V3](berichte/Kontextlabor-2026-12-13-V3.pdf) · [Korrigierter V3-Pitch](berichte/Kontextlabor-V3-Pitch-Revision.pdf)

## Was wir gefunden haben

Am Anfang stand eine Idee zur Speicherersparnis. Ein kleiner, stark komprimierter Textencoder sollte zusammen mit einer hierarchischen Suche relevante Passagen besser auffinden. Im Hauptvergleich von V3 blieb der Vorteil unklar. Zwei einfachere Hinweise halfen beim Abruf. Wer spricht gerade? Wie gut passen die Nachbarabschnitte zur Frage?

V4 fragt, wie oft ein **vollständiger Kernbeleg** im Auszug landet. Menschen haben in ExplainMeetSum Stellen markiert, die eine Referenzantwort stützen. Jede Frage zählt gleich. Der Auszug ist auf vier Blöcke mit je 128 Wörtern begrenzt.

| Suche auf 243 Fragen aus 35 englischen Sitzungen | Mittlerer Anteil vollständiger Kernbelege | Fragen ohne vollständigen Treffer |
|---|---:|---:|
| MiniLM als semantische Suche | 29,41 % | 92 |
| BM25 als Stichwortsuche | 32,30 % | 88 |
| Kombinierte Rangliste aus MiniLM und erweiterter Suche | 36,89 % | 80 |
| **BM25 mit Sprecher und Nachbarblöcken** | **40,76 %** | **77** |

Die erweiterte Suche gewinnt im Mittel **8,46 Prozentpunkte** gegenüber BM25. Das gepaarte 95-%-Intervall über Sitzungen reicht von +4,74 bis +12,02. Bei 26 Fragen findet sie erstmals einen ganzen Kernbeleg, bei 15 verliert sie sämtliche vollständigen Treffer. Eine weitere Auswertung auf 1.088 Fragen aus anderen Sitzungen desselben Korpus ergibt +9,94 Punkte.

### Warum das noch keine bessere Antwort garantiert

In einem eigenen Test sieht ein Sprachmodell alle drei Nachrichten eines deutschen Auftrags. Die 64 Fälle stammen aus 16 konstruierten Szenarien. Im ersten Lauf senkt die Prüfung der zitierten Zeile die falschen Zusagen von 16 auf eine. Gleichzeitig sinken die richtigen Tageszusagen von 15 auf neun. Das verfehlt das vorab gesetzte Ziel, mindestens 80 % der richtigen Zusagen zu behalten.

Eine nachträglich erprobte direkte Suche in allen Belegzeilen löst inklusive korrekter Enthaltungen 50 von 64 Fällen. Vier gezielte Wortersetzungen senken das Ergebnis auf 20. Schon „fest vereinbart“ statt „bestätigt“ kann entscheiden.

**Offen bleibt, ob Menschen die generierten Antworten zuverlässiger finden.** Die englische Belegsuche und die deutschen Terminfälle sind getrennte Versuche. Kein Verfahren ist für verbindliche Kundenzusagen validiert.

## Den V4-Vergleich nachrechnen

Die [Anleitung](v4/README.md) zeigt, wie sich beide Stichproben mit Python 3.12 direkt aus QMSum und ExplainMeetSum auswerten lassen. Der kurze Test braucht keine Modellgewichte. Er berechnet die Anteile, die gepaarten Intervalle sowie gewonnene und verlorene Treffer.

Das auf Seite 8 von V4 erwähnte Begleitpaket ist das Arbeitsarchiv der Studie. Diese öffentliche Fassung enthält die Berichte, den Code und die Prüfpläne. Die [Datensätze und Modelle](QUELLEN.md) liegen bei den Anbietern. Einzelmessungen und Modellausgaben werden lokal erzeugt. Die ursprünglichen KI-Einzelbewertungen sind im Arbeitsarchiv geblieben.

| Pfad | Inhalt |
|---|---|
| [v5/](v5/) | Gegenproben, generierte Antworten, optimale Belegauswahl und Prüfplan für Menschen |
| [v4/plan.md](v4/plan.md) | Lokal festgehaltener Hauptvergleich und Entscheidungskriterien |
| [v4/](v4/) | Auswertung, Gegenproben, Modellaufrufe und Versuchsprotokolle |
| [v3/](v3/) | Historische Verfahren und Prüfpläne zu Kompression, Abruf und Dialogen |
| [pruefung/](pruefung/) | Ablauf für eine noch ausstehende unabhängige menschliche Bewertung |
| [berichte/](berichte/) | V5, V4, ausführliche V3 und der korrigierte V3-Pitch |

## Mitwirkung und Zitation

Fehlerberichte sind besonders hilfreich, wenn sie die Version, die betroffene Tabelle und eine Fallnummer enthalten. Bitte keine Kundendaten in Issues einfügen. Neue Varianten mit einer unveränderten Vergleichsmethode testen und Fehlschläge mitberichten.

Götte, Max (2026). *Wie viele Belege passen in 512 Wörter?* Offene Forschungsnotiz, Version 5. [Zitierangaben](CITATION.cff).

Konzeption und Projektverantwortung liegen bei Max Götte. Code, Versuchsdurchführung, Auswertung und Formulierung entstanden mit KI-Unterstützung. Ein zweiter KI-Durchgang prüfte die Zahlen. Eine unabhängige menschliche Bewertung liegt noch nicht vor.

Eigene Texte und Abbildungen stehen unter [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Für eigenen Code gilt die [MIT-Lizenz](LICENSE). [Nutzung und Abgrenzung](RECHTE.md).
