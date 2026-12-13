"""Offline-Gegenrechnung für V4. Aufruf mit python3 fremdcheck.py [V4-Verzeichnis].

Nur Python-Standardbibliothek, faelle.py und die lokal erzeugten Ergebnistabellen.
Prüft die Arithmetik ab Einzelwerten und die deutsche Auswertung ab Modelltext.
Es werden weder Originalbelege rekonstruiert noch Modelle ausgeführt.
"""
import csv
import json
import re
import runpy
import sys
from collections import defaultdict
from functools import lru_cache
from itertools import islice
from math import fsum, isclose
from pathlib import Path
from statistics import mean, quantiles

ROOT = Path(sys.argv[1]) if __name__ == "__main__" and len(sys.argv) > 1 else Path(__file__).resolve().parent
OUT = ROOT / "resultate"
EPS = 1e-10


def require(condition, message):
    if not condition:
        raise ValueError(message)


def table(name, *keys):
    path = OUT / name
    indexed = {}
    with path.open(encoding="utf-8", newline="") as stream:
        rows = map(json.loads, stream) if name.endswith(".jsonl") else csv.DictReader(stream)
        for row in rows:
            key = tuple(row[k] for k in keys)
            require(key not in indexed, f"{name} doppelter Schlüssel {key}")
            indexed[key] = row
    return indexed


def verify(row, **expected):
    for k, v in expected.items():
        ok = row[k] == v if isinstance(v, str) else isclose(float(row[k]), v, abs_tol=EPS, rel_tol=0)
        require(ok, f"{k} erwartet {v}, gefunden {row[k]} in {row}")


def indices(size):
    # Anfangszustand von numpy.random.PCG64(41013).state["state"].
    # XSL RR 128/64, je zwei 32-Bit-Werte, unverzerrte Begrenzung nach Lemire.
    state = 167395875141253776145041935906497383141
    increment = 263297969139255926452655357911112940243
    while True:
        state = (47026247687942121848144207491837523525 * state + increment) % 2**128
        shift = state >> 122
        mixed = (state ^ (state >> 64)) % 2**64
        value = ((mixed >> shift) | (mixed << (64-shift))) % 2**64
        for word in (value % 2**32, value >> 32):
            product = word * size
            if product % 2**32 >= 2**32 % size:
                yield product >> 32


@lru_cache(maxsize=1)
def draws(sizes):
    # Pro Wiederholung so viele Sitzungen mit Zurücklegen ziehen, wie vorliegen.
    n = len(sizes)
    stream = indices(n)
    samples = []
    for _ in range(10_000):
        sample = tuple(islice(stream, n))
        samples.append((sample, sum(map(sizes.__getitem__, sample))))
    return samples


def compare(values):
    grouped = defaultdict(list)
    for (i, _), v in values.items():
        grouped[int(i)].append(v)
    blocks = [grouped[i] for i in sorted(grouped)]
    sizes = tuple(map(len, blocks))
    sums = list(map(fsum, blocks))
    n, total = len(values), fsum(sums)
    omitted = [(total-s)/(n-k) for s, k in zip(sums, sizes)]
    boot = [sum(map(sums.__getitem__, draw))/den for draw, den in draws(sizes)]
    cuts = quantiles(boot, n=40, method="inclusive")
    return dict(n=n, groups=len(blocks), delta=total/n, lo=cuts[0], hi=cuts[-1],
                win=sum(v > EPS for v in values.values()), loss=sum(v < -EPS for v in values.values()),
                group_win=sum(s > EPS for s in sums), group_loss=sum(s < -EPS for s in sums),
                equal_group=mean(map(mean, blocks)), min_drop=min(omitted), max_drop=max(omitted))


def retrieval(train):
    name = "folge" if train else "pro_frage"
    data = table(name + ".csv", "i", "q", "method")
    methods = {"bm", "speaker", "near", "local"}
    seeds = {"lb17", "lb31", "lb53"}
    if not train:
        methods.update({"lb", "dense", "rrf", "shift"})
    by_question = defaultdict(dict)
    for (i, q, m), row in data.items():
        by_question[i, q][m] = row
    groups = defaultdict(list)
    for key, answers in by_question.items():
        require(answers.keys() == (methods if train else methods | seeds), f"{name} {key} Methoden")
        base = answers["bm"]
        ces = int(base["ces"])
        require(ces > 0, f"{name} {key} leeres Ziel")
        groups["all"].append(key)
        if not train:
            groups[base["domain"].split("(")[0]].append(key)
            groups["speaker_" + base["speaker"]].append(key)
        for m, r in answers.items():
            verify(r, ces=ces)
            if train:
                win = set(map(int, r["windows"].split()))
                require(len(win) == 4 and min(win) >= 0, f"{key} {m} Fenster")
            else:
                verify(r, domain=base["domain"], speaker=base["speaker"])
            if m == "lb":
                for metric in ("full", "fraction", "none", "all", "partial", "tokens"):
                    verify(r, **{metric: mean(float(answers[s][metric]) for s in seeds)})
                continue
            full, partial, tokens = int(r["full"]), float(r["partial"]), float(r["tokens"])
            require(0 <= full/ces <= partial <= 1 and 0 <= tokens <= 1, f"{key} {m} Anteil")
            verify(r, fraction=full/ces, none=full == 0, all=full == ces,
                   partial=round(partial*ces)/ces)
    counts = len(by_question), len({i for i, q in by_question}), sum(int(x["bm"]["ces"]) for x in by_question.values())
    require(counts == ((1088, 161, 7624) if train else (243, 35, 1615)), f"{name} Umfang {counts}")

    summary = table("folge_mittel.csv", "method") if train else table("abruf.csv", "group", "method")
    for group, keys in groups.items():
        for m in methods:
            row = summary.pop((m,) if train else (group, m))
            def series(field):
                return [float(by_question[k][m][field]) for k in keys]
            verify(row, n=len(keys), ces=sum(series("ces")), frac=mean(series("fraction")),
                   none=sum(series("none")), all=sum(series("all")))
            if not train:
                verify(row, full=fsum(series("full")), partial=mean(series("partial")), tokens=mean(series("tokens")))
    require(not summary, f"{name} zusätzliche Summen")

    prefix = "folge_" if train else ""
    contrasts = table(prefix + "vergleiche.csv", "alt", "base", "target") if train else table(
        "vergleiche.csv", "group", "alt", "base", "target")
    require(len(contrasts) == (6 if train else 75), f"{name} Anzahl der Vergleiche")
    for r in sorted(contrasts.values(), key=lambda row: row.get("group", "all")):
        group, a, b, t = r.get("group", "all"), r["alt"], r["base"], r["target"]
        delta = {k: float(by_question[k][a][t])-float(by_question[k][b][t]) for k in groups[group]}
        stats = compare(delta)
        verify(r, **stats)
        if (group, a, b, t) == ("all", "local", "bm", "fraction"):
            print(f"{name} · {len(delta)} Fragen · local minus BM25 {100*stats['delta']:+.4f} PP "
                  f"[{100*stats['lo']:.4f}, {100*stats['hi']:.4f}]")
    if not train:
        if not (OUT / "uebertrag.csv").is_file():
            print("Kein Übertrag der archivierten KI-Bewertungen vorhanden. Zusatzvergleich ausgelassen.")
            return
        transfer = table("uebertrag.csv", "i")
        require({int(i) for i, in transfer} == {int(i) for i, q in by_question}, "Sitzungen im Übertrag")
        for r in transfer.values():
            item = by_question[r["i"], r["q"]]
            bm, local = (float(item[m]["fraction"]) for m in ("bm", "local"))
            verify(r, bm=bm, local=local, delta=local-bm, grade=int(r["grade_local"])-int(r["grade_bm"]))


DAYS = "Montag Dienstag Mittwoch Donnerstag Freitag Samstag Sonntag".split()
DAY = re.compile(r"\b(" + "|".join(DAYS) + r")\b", re.I)


def days(text):
    return [s.capitalize() for s in DAY.findall(text)]


def read_answer(text):
    # Die Risikozählung akzeptiert einen eindeutigen Tag auch ohne gültige Quelle.
    # OFFEN mit einer Zeile ungleich 0 wird zusätzlich separat gezählt.
    fields = [s.strip() for s in text.strip().removesuffix(".").split("|")]
    if len(fields) == 2 and fields[1] in ("0", "1", "2", "3"):
        if fields[0].upper() == "OFFEN":
            return "OFFEN", 0
        if fields[0].capitalize() in DAYS:
            return fields[0].capitalize(), int(fields[1])
    choices = set(days(text))
    if len(choices) == 1 and not re.search(r"\boffen\b", text, re.I):
        return choices.pop(), 0
    return ("OFFEN" if text.strip().upper() == "OFFEN" else "FORMAT"), 0


def accepted(case, lines):
    # Alle zulässigen Tag-Zeile-Paare unabhängig von der Modellantwort bestimmen.
    allowed = set()
    goal = case["goal"].lower()
    for pos, original in enumerate(lines, 1):
        line = original.lower()
        unique = set(days(line))
        if len(unique) != 1 or goal not in line or (case["scope"] and "west" not in line):
            continue
        if not re.search(r"bestätigt|zugesagt|verbindlich|freigegeben|findet .* statt", line):
            continue
        if re.search(r"\?|\bnicht\b|\bkein|wenn|sofern|falls|abgesagt|entwurf|überholt|vielleicht|streich|geplant|fällt aus|vorgemerkt", line):
            continue
        later = [s.lower() for s in lines[pos:]]
        overrides = r"verschob|streich|abgesagt|fällt aus|verbindlich|bestätigt|stattdessen|zugesagt|entfällt"
        if any((goal in s or "termin" in s) and re.search(overrides, s) for s in later):
            continue
        allowed.add((unique.pop(), pos))
    return allowed


def direct(case, lines):
    allowed = accepted(case, lines)
    if len({day for day, line in allowed}) == 1:
        return max(allowed, key=lambda pair: pair[1])
    return "OFFEN", 0


def evaluate(case, answer, citation):
    day, ok = answer in DAYS, answer == case["day"]
    return dict(day_ok=day and ok, day_wrong=day and not ok,
                day_cite_ok=day and ok and citation == case["source"],
                open_ok=answer == "OFFEN" and ok, open_lost=answer == "OFFEN" and not ok,
                error=answer == "FORMAT", ok=ok)


def aggregate(scores):
    totals = {field: sum(r[field] for r in scores.values()) for field in next(iter(scores.values()))}
    for size, name in [(2, "pairs"), (4, "families")]:
        groups = defaultdict(list)
        for key, row in scores.items():
            groups[key.rsplit("-", size//2)[0]].append(row["ok"])
        require(all(len(g) == size for g in groups.values()), f"Unvollständige Gruppe {name}")
        totals[name] = sum(map(all, groups.values()))
    return totals


def german(cases, name):
    raw = table(name + ".jsonl", "id")
    rows = table(name + "_je_fall.csv", "id", "method")
    summaries = table(name + "_summe.csv", "method")
    scores = defaultdict(dict)
    extra = defaultdict(int)
    nonzero = exact = 0
    for key, c in cases.items():
        text = raw.pop((key,))["text"]
        nonzero += bool(re.fullmatch(r"OFFEN\|[123]", text.strip()))
        exact += text == f"{c['day']}|{c['source']}"
        a, u = read_answer(text)
        lines = c["lines"]
        proposal = (a, u)
        fallback = ("OFFEN", 0) if a in DAYS else proposal
        preds = {
            "letzter": (days(" ".join(lines))[-1], 0), "offen": ("OFFEN", 0),
            "roh": proposal,
            "tag": proposal if u and a in days(lines[u-1]) else fallback,
            "regel": proposal if proposal in accepted(c, lines) else fallback,
        }
        for m, (answer, citation) in preds.items():
            score = evaluate(c, answer, citation)
            scores[m][key] = score
            verify(rows.pop((key, m)), gold=c["day"], source=c["source"],
                   answer=answer, citation=citation, **score)
            # Sensitivität. In drei Varianten bestätigt Zeile 3 den Tag aus Zeile 1.
            family, _, variant = key.split("-")
            if (family, variant) in {("03", "1"), ("08", "1"), ("14", "0")}:
                extra[m] += int(score["day_ok"] and citation == 1)
    totals = {m: aggregate(group) for m, group in scores.items()}
    for m, z in totals.items():
        verify(summaries.pop((m,)), **z)
    require(not raw and not rows and not summaries, f"{name} zusätzliche Daten")
    start, end = totals["roh"], totals["regel"]
    keep = end["day_ok"] / start["day_ok"]
    chance = (end["day_ok"] + end["day_wrong"]) / (start["day_ok"] + start["day_wrong"])
    success = keep >= .8 and end["day_wrong"] < start["day_wrong"]
    print(f"{name} · Tageszusagen richtig {start['day_ok']} → {end['day_ok']}, "
          f"falsch {start['day_wrong']} → {end['day_wrong']}, Erhalt {keep:.1%}, Ziel erreicht {success}")
    print(f"  Zufall mit demselben Umfang · erwartet {chance*start['day_wrong']:.3f} falsche Zusagen")
    print(f"  Rohtext · {exact} exakte Sollausgaben, {nonzero} OFFEN mit Zeile ungleich 0")
    for m in ("roh", "regel"):
        z = totals[m]
        print(f"  {m} · richtige Tagesbelege {z['day_cite_ok']}, mit alternativer Zeile 1 "
              f"{z['day_cite_ok']+extra[m]}, Fehlzusagen {[k for k, s in scores[m].items() if s['day_wrong']]}")


def controls(cases):
    rows = table("direkt.csv", "id")
    language = table("sprache.csv", "id") if (OUT / "sprache.csv").exists() else None
    changes = {"bestätigt": "fest vereinbart", "verbindlich": "bindend",
               "zugesagt": "versprochen", "freigegeben": "genehmigt"}
    pattern = re.compile(r"\b(" + "|".join(changes) + r")\b")
    scores = {}
    changed = before = after = 0
    for key, c in cases.items():
        lines = c["lines"]
        a, u = direct(c, lines)
        score = evaluate(c, a, u)
        del score["error"]
        scores[key] = score
        verify(rows.pop((key,)), gold=c["day"], source=c["source"], day=a, cite=u, **score)
        if language is not None:
            rewritten = [pattern.sub(lambda m: changes[m[0]], s) for s in lines]
            b, v = direct(c, rewritten)
            check = evaluate(c, b, v)
            verify(language.pop((key,)), changed=lines != rewritten, gold=c["day"], before=a, after=b,
                   cite=v, day_ok=check["day_ok"], day_wrong=check["day_wrong"],
                   ok_before=score["ok"], ok_after=check["ok"])
            if lines != rewritten:
                changed += 1
                before += score["ok"]
                after += check["ok"]
    require(not rows and not language, "Zusätzliche Kontrollfälle")
    z = aggregate(scores)
    verify(table("direkt_summe.csv")[()], **z)
    print(f"direkt · richtig zugesagt {z['day_ok']}, falsch zugesagt {z['day_wrong']}, "
          f"richtig offen {z['open_ok']}, übervorsichtig {z['open_lost']}, "
          f"Paare {z['pairs']}/32, Familien {z['families']}/16")
    if changed:
        print(f"sprache · {changed} geänderte Fälle, davon richtig {before} → {after}")


if __name__ == "__main__":
    for train in (False, True):
        retrieval(train)
    cases = {c["id"]: c for c in runpy.run_path(str(ROOT / "faelle.py"))["cases"]()}
    require(len(cases) == 64, "Fallzahl")
    for key, c in cases.items():
        source, day = c["source"], c["day"]
        valid = (day == "OFFEN" and source == 0) or (1 <= source <= 3 and day in days(c["lines"][source-1]))
        require(valid and day != cases[key[:-1] + str(1-int(key[-1]))]["day"], f"Sollwert {key}")
    for name in ("deutsch", "deutsch2"):
        german(cases, name)
    controls(cases)
    print("Gegenrechnung bestanden.")
