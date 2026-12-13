"""Explorative Kontrollen der Beleggrenzen mit lokal vorbereiteten Daten.

Aufruf mit python3 grenzen.py [Pfad-zum-Datenordner]. Liest nur train.jsonl,
test.jsonl, [folge_]positionen.csv und [folge_]fenster.csv. Die Satzgrenzen
stammen aus den Positionslisten. Die QMSum-Spannen beziehen sich auf Beiträge
und schließen beide Enden ein. Wortpositionen sind halboffen [start, end).
"""
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean


def records(path):
    with path.open(encoding="utf-8", newline="") as stream:
        yield from csv.DictReader(stream)


def check(data, split, prefix):
    labels = defaultdict(dict)
    selections = defaultdict(dict)
    for row in records(data / (prefix + "positionen.csv")):
        key = int(row["i"]), int(row["q"])
        site = int(row["turn"]), int(row["sentence"])
        if site in labels[key]:
            raise ValueError(f"{split} {key} {site} doppelte Markierung")
        labels[key][site] = int(row["start"]), int(row["end"])
    for row in records(data / (prefix + "fenster.csv")):
        key = int(row["i"]), int(row["q"])
        method = row["method"]
        if method in ("bm", "local"):
            win = set(map(int, row["windows"].split()))
            if len(win) != 4 or method in selections[key]:
                raise ValueError(f"{split} {key} {method} ungültige Auswahl")
            selections[key][method] = win
    if labels.keys() != selections.keys():
        raise ValueError("Fragen in Positions- und Fensterlisten stimmen nicht überein")

    counts = Counter()
    diffs = defaultdict(list)
    with (data / (split + ".jsonl")).open(encoding="utf-8") as stream:
        for i, line in enumerate(filter(str.strip, stream)):
            meeting = json.loads(line)
            # Beitrag aus dem Originaltext rekonstruieren, ohne EMS einzulesen.
            offsets = [0]
            for turn in meeting["meeting_transcripts"]:
                n = len(re.findall(r"\w+", turn["content"].lower()))
                offsets.append(offsets[-1] + n)
            for q, query in enumerate(meeting["specific_query_list"]):
                key = i, q
                if key not in labels:
                    continue
                spans = [(int(a), int(b)) for a, b in query["relevant_text_span"]]
                windows = selections[key]
                if set(windows) != {"local", "bm"} or any(
                    min(w) < 0 or max(w)*128 >= offsets[-1] for w in windows.values()
                ):
                    raise ValueError(f"{split} {key} Fenster fehlen oder liegen außerhalb")
                subsets = defaultdict(list)
                for (turn, _), (a, b) in labels.pop(key).items():
                    if not (0 <= turn < len(offsets)-1 and offsets[turn] <= a < b <= offsets[turn+1]):
                        raise ValueError(f"{split} {key} ungültige Position {(turn, a, b)}")
                    blocks = set(range(a // 128, (b - 1) // 128 + 1))
                    hit = {m: int(blocks <= w) for m, w in windows.items()}
                    delta = hit["local"] - hit["bm"]
                    subsets["alle"].append(delta)
                    if len(blocks) > 1:
                        counts["quer"] += 1
                        counts.update(hit)
                    else:
                        subsets["ohne Blockgrenzen"].append(delta)
                    if any(left <= turn <= right for left, right in spans):
                        subsets["innerhalb QMSum"].append(delta)
                    else:
                        counts["außen"] += 1
                n, inside = len(subsets["alle"]), len(subsets.get("innerhalb QMSum", []))
                counts["gesamt"] += n
                counts["betroffen"] += inside < n
                counts["ganz außen"] += inside == 0
                for name, values in subsets.items():
                    diffs[name].append(mean(values))
    if labels:
        raise ValueError(f"{split} unbekannte Fragen {list(labels)[:5]}")
    print(f"{split} · {counts['gesamt']} CES, davon {counts['quer']} über Blockgrenzen")
    print(f"  Davon vollständig erfasst  BM25 {counts['bm']}  local {counts['local']}")
    print(f"  Außerhalb der QMSum-Spannen {counts['außen']} CES in "
          f"{counts['betroffen']} Fragen, davon {counts['ganz außen']} Fragen ganz außerhalb")
    for name in ("alle", "ohne Blockgrenzen", "innerhalb QMSum"):
        values = diffs[name]
        print(f"  {name} · {len(values)} Fragen · local minus BM25 {100*mean(values):+.4f} PP")


if __name__ == "__main__":
    data = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "daten"
    check(data, "test", "")
    check(data, "train", "folge_")
