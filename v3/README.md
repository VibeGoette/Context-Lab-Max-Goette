# V3 · Historical experiments

[Data and sources](../SOURCES.md) · [Daten und Quellen](../QUELLEN.md)

[Full report, English](../berichte/Kontextlabor-V3-Research-Report-EN.pdf) · [Pitch, English](../berichte/Kontextlabor-V3-Pitch-EN.pdf) · [Full report, German](../berichte/Kontextlabor-2026-12-13-V3.pdf) · [Corrected pitch](../berichte/Kontextlabor-V3-Pitch-Revision.pdf)

This folder preserves research code and the original plans. The retrieval scripts regenerate the selections used by V4. The upstream datasets, trained binaries, original dialogue content and English model output texts are omitted. The source experiments used separate Python 3.12 environments on Linux. Work on a copy. Fresh runs write result tables.

## Retrieval

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 JAX_PLATFORMS=cpu
sha256sum --quiet -c freeze.sha256
sha256sum --quiet -c freeze2.sha256
python -B train.py
python -B abruf.py val
python -B abruf.py test
python -B reserve.py val
python -B reserve.py train
python -B auswertung.py
python -B pruefen.py --raw
```

The model comparison was locally specified in [plan.md](plan.md). The follow-up used [plan2.md](plan2.md). Network access is needed for upstream data. Regenerating binaries or selections may yield small differences across platforms. The V4 downloader checks the hash of the locally generated test file. If it differs, the [short V4 comparison](../v4/README.md) remains available independently.

## English answer experiments

Run from `antworttest/` with its separate requirements. Linux libseccomp and a CPU build of llama-cpp-python are needed. Inspect [the plan](antworttest/plan.md) and [the follow-up](antworttest/plan_zusatz.md). Generate the V3 test selections above first. The answer scripts write tables and model outputs locally.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false
unset DATEN
python -B holen.py
python -B offline.py
for i in 0 1 2; do python -B flan.py 2 "$i" 3; done
for i in 0 1; do python -B putzen.py 2 "$i" 2; done
python -B qwen.py 4
python -B reihenfolge.py run
python -B reihenfolge.py score
python -B gegenprobe.py frage
for m in flan clean qwen; do
  python -B bewerten.py "$m"
  python -B gegenprobe.py "$m"
  python -B schluessel.py "$m"
done
```

The V4 report summarizes the archived AI ratings. The individual ratings are excluded from this public edition. Re-evaluate newly generated outputs. The historical `blind.py` can display locally generated pairs with `python -B blind.py qwen 0 35`. Its aggregation and `kontrollieren.py` expect the complete original private working tables and rating files. See the [human review protocol](../pruefung/README.md) for a new evaluation.

## Dialogue state, transfer and storage

In `Gegenprobe/` make another isolated environment, install its requirements, create the `ergebnisse` directory, then run `python3 -B daten_holen.py` and `python3 -B wiederholen.py`. The two [plans](Gegenprobe/vorab.md) and [reader protocol](Gegenprobe/leseplan.md) record the scope. To recover the extra analysis, copy the locally generated `fragen_test.csv` and `fragen_train.csv` into a local `v3/archiv/` folder and run `python3 -B nachanalyse.py` from `v3/`. Keep dialogue data out of version control.
