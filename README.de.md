# Context Lab Max Goette

**Kontextlabor · Wie viel Kontext bleibt?**

[English](README.md) · [Research note V4](berichte/Kontextlabor-V4-Research-Note-EN.pdf) · [Full report V3](berichte/Kontextlabor-V3-Research-Report-EN.pdf) · [Pitch](berichte/Kontextlabor-V3-Pitch-EN.pdf)

**Max Götte · Offene Forschungsnotiz V4 · 13. Dezember 2026 · Vorläufig, ohne externes Peer-Review**

[**Forschungsnotiz V4**](berichte/Kontextlabor-V4-Forschungsnotiz.pdf) · [Pitch zur Ausgangsidee](berichte/Kontextlabor-V3-Pitch-Revision.pdf) · [Ausführlicher Bericht V3](berichte/Kontextlabor-2026-12-13-V3.pdf) · [Versuche nachrechnen](v4/README.md) · [Daten und Quellen](QUELLEN.md)

> Die Werkstatt bestätigt das Aufmaß für Freitag. Die Kundin fragt nach Montag. Die Werkstatt schreibt „Einverstanden, wir kommen stattdessen am Montag.“ Welcher Termin gilt?

Im konstruierten [Fall 12-0-0](v4/faelle.py) antwortet das Sprachmodell in beiden Versuchen mit Freitag. Die Prüfregel lässt den Fehler durch. Der ursprüngliche Satz bestätigt den Freitag ausdrücklich. In der späteren Änderung fehlt das Wort „Aufmaß“. Genau an solchen Fällen lässt sich untersuchen, wo eine Suche endet und das Verstehen einer Zusage beginnt.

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

## Den Hauptvergleich nachrechnen

Die [Anleitung](v4/README.md) zeigt, wie sich beide Stichproben mit Python 3.12 direkt aus QMSum und ExplainMeetSum auswerten lassen. Der kurze Test braucht keine Modellgewichte. Er berechnet die Anteile, die gepaarten Intervalle sowie gewonnene und verlorene Treffer.

Das auf Seite 8 erwähnte Begleitpaket ist das Arbeitsarchiv der Studie. Diese öffentliche Fassung enthält die Berichte, den Code und die Prüfpläne. Die [Datensätze und Modelle](QUELLEN.md) liegen bei den Anbietern. Einzelmessungen und Modellausgaben werden lokal erzeugt. Die ursprünglichen KI-Einzelbewertungen sind im Arbeitsarchiv geblieben.

| Pfad | Inhalt |
|---|---|
| [v4/plan.md](v4/plan.md) | Lokal festgehaltener Hauptvergleich und Entscheidungskriterien |
| [v4/](v4/) | Auswertung, Gegenproben, Modellaufrufe und Versuchsprotokolle |
| [v3/](v3/) | Historische Verfahren und Prüfpläne zu Kompression, Abruf und Dialogen |
| [pruefung/](pruefung/) | Ablauf für eine noch ausstehende unabhängige menschliche Bewertung |
| [berichte/](berichte/) | V4, ausführliche V3 und der korrigierte V3-Pitch |

## Mitwirkung und Zitation

Fehlerberichte sind besonders hilfreich, wenn sie die Version, die betroffene Tabelle und eine Fallnummer enthalten. Bitte keine Kundendaten in Issues einfügen. Neue Varianten mit einer unveränderten Vergleichsmethode testen und Fehlschläge mitberichten.

Götte, Max (2026). *Kontextlabor. Wie viel Kontext bleibt?* Offene Forschungsnotiz, Version 4. [Zitierangaben](CITATION.cff).

Konzeption und Projektverantwortung liegen bei Max Götte. Code, Versuchsdurchführung, Auswertung und Formulierung entstanden mit KI-Unterstützung. Ein zweiter KI-Durchgang prüfte die Zahlen. Eine unabhängige menschliche Bewertung liegt noch nicht vor.

Eigene Texte und Abbildungen stehen unter [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Für eigenen Code gilt die [MIT-Lizenz](LICENSE). [Nutzung und Abgrenzung](RECHTE.md).
