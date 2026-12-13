# How much evidence fits in 512 words?

[English report](../berichte/Context-Lab-Max-Goette-V5-EN.pdf) · [Deutscher Bericht](../berichte/Context-Lab-Max-Goette-V5-DE.pdf) · [Data and literature](../SOURCES.md) · [Daten und Quellen](../QUELLEN.md)

**V5 · Max Götte · 13 December 2026 · Exploratory, not peer-reviewed**

Die Kurzprüfung in Abschnitt 1 benötigt nur QMSum und ExplainMeetSum. Sie prüft die Suche, die Blockgrenzen und die Obergrenze des Verfahrens. Für die neu erzeugten Antworten folgt Abschnitt 2. Die Rohdaten, Ausgaben, Bewertungsmappen und Zuordnungsschlüssel bleiben lokal.

## 1. Retrieval, capacity and independent reconstruction

Use a fresh checkout. Run all commands from the **repository root** on Linux with Python 3.12. Keep assertions enabled. Source files are fetched only by the explicit download commands. If a provider changes a file, check its provenance before continuing.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install numpy==2.3.5 scipy==1.17.0 scikit-learn==1.8.0
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false
unset DATEN
(cd v5 && sha256sum -c *.sha256)
python -B v4/beziehen.py --texte
python -B v5/tests.py
python -B v5/independent.py
python -B v5/audit.py
python -B v5/capacity.py
python -B v5/short.py
python -B v5/multiscale.py
```

The standard output contains aggregate results. The short-block run also writes a local prompt bank. Use new output directories for new designs. No V3 training, heavy models or archived rating files are required for these checks.

| Check | Test · 243 | Follow-up · 1,088 |
|---|---:|---:|
| Enhanced rule minus BM25, coverage in percentage points | +8.46 | +9.94 |
| At least one match, difference in percentage points | +4.53 [−0.87, +10.14] | +7.26 [+4.49, +9.97] |
| All evidence sentences retrieved by the rule | 45 | 189 |
| All could fit in four original blocks | 176 | 754 |
| All could fit in eight shorter blocks | 217 | 941 |
| All retrieved by the short rule | 27 | 142 |
| Mean coverage, short minus original in points | −3.55 | −3.23 |
| Mean coverage, combined scales minus original in points | −1.31 | −0.18 |

The [audit](audit.py) checks the original grid against V4, reconstructs four orientations of the block grid, changes the ranker and tests a shuffled-neighbor control. The [independent implementation](independent.py) tokenizes, scores and matches evidence separately before comparing the top four ordered IDs to V4. It matched 972 rankings on test and 4,352 on train, four variants per eligible question. The sample and labels are shared.

The [capacity calculation](capacity.py) takes the union of blocks touched by all central evidence sentences. A union of five or more blocks cannot be covered at the four-block budget. The [oracle](oracle.py) maximizes the number covered. It keeps the best path at each block for each pair of states, the number of blocks used and the current consecutive run length. An evidence interval is complete if the run at its rightmost block is at least as long as that interval. Ties favor the original enhanced selection, then earlier blocks. The tests compare the optimizer with exhaustive enumeration on 360 small examples and test two-pair selection on 560 more.

## 2. Reproduce the generated-answer comparisons

Continue in the same environment after section 1. CPU inference requires Linux and libseccomp. Only the FLAN and MiniLM downloads are needed. The scripts use the V3 tokenizer, prompt, response cache and low-level model code. The optional historical cache can be empty. It is local and is never fetched by the scripts.

```sh
python -m pip install numpy==2.3.5 onnxruntime==1.32.0 tokenizers==0.23.3 rouge-score==0.1.2 nltk==3.10.4 absl-py==2.5.1 six==1.17.0
python -B v3/antworttest/holen.py --ohne-qwen
python -B v5/paired.py
python -B v5/oracle.py prepare
for dir in v5/paired-local v5/local v5/short-local; do
  python -B v5/oracle.py generate --threads 2 --out "$dir"
  python -B v5/oracle.py score --out "$dir"
done
```

The three directories correspond to enhanced minus BM25, oracle minus enhanced and short minus enhanced. Within the first comparison, `by_change` reports both metrics conditional on the observed change in coverage. With the historical V3 paired table there is a second way to reproduce the first comparison, `python -B v5/audit.py --answers v3/antworttest/resultate/flan_paired.csv`. The two calculations agreed to six reported decimal places in the original environment.

The recorded runs reused previous FLAN replies only by exact prompt digest. Of 440 distinct prompts in the oracle comparison, 195 required new inference. For 484 distinct prompts in the short comparison, 242 required new inference. These 437 new prompt hashes were unique. A clean checkout generates more responses. For the original worker layout, replace each generate call with three workers using `--shards 3` and respective `--shard 0`, `--shard 1` and `--shard 2`. Wait for all three before scoring. Do not mix model versions or shard layouts in a working directory.

| Enhanced vs BM25, test | Estimate | Paired meeting 95% interval |
|---|---:|---:|
| ROUGE-L F1 on 0–100 | −0.145 | −1.053 to +0.776 |
| MiniLM cosine | −0.008 | −0.031 to +0.015 |
| Fraction of questions with every CES, percentage points | +7.41 | +2.93 to +11.65 |

The model receives the excerpts in time order with names, punctuation and separators. The 512-word cap excludes this formatting. The oracle uses 511.37 transcript words per question on average, versus 508.98 for the enhanced selection. The baseline FLAN implementation uses no input truncation and caps new output at 64 tokens. Empty responses and UNKNOWN receive zero. MiniLM truncates at 256 tokens. The oracle increased coverage on 198 questions. Both automatic scores rose on 45 of these and fell on 33. Empty or UNKNOWN outputs increased from 59 to 73 of 243. No outcome here establishes factual accuracy.

## 3. How the tests evolved

| Stage | What was already known | Plan and implementation |
|---|---|---|
| Initial robustness checks | V3 and V4, including component scores | [Plan](protocol.md) · [Audit](audit.py) · [Independent reconstruction](independent.py) |
| Label-informed ceiling | 18 of 67 coverage gains coincided with lower scores on both metrics | [Oracle plan](oracle-plan.md) · [Optimizer](oracle.py) |
| Short blocks | 67 test questions had evidence in more than four blocks, yet at most 512 evidence words | [Short-block plan](short-plan.md) · [Implementation](short.py) |
| Two scales | Short blocks improved potential coverage but hurt retrieval | [Combined plan](multiscale-plan.md) · [Implementation](multiscale.py) |

All four plans are local records, without independent time registration. The coverage ceiling by budget and the no-name subset excluding committee meetings are further post hoc diagnostics. No family-wise adjustment was made. These are repeated analyses of the same benchmark. The train split had previously been used in V3. The four offsets and the 50 randomized neighborhood orders are not additional independent samples.

## 4. Statistical checks and human review

[signs.wl](signs.wl) reproduces the Wolfram Language checks with aggregate counts. It tests positive against negative within-meeting differences after removing ties. For test coverage the counts are 25 vs 6 (four ties). For at least one match they are 13 vs 8 (14 ties). The two-sided sign probabilities are 0.000878 and 0.383310. For oracle minus enhanced ROUGE-L they are 20 vs 11, giving 0.149613. This tests direction across meetings, while the paired bootstrap estimates question-weighted magnitudes. Both assume sufficient independence between meetings. Wolfram did not inspect the transcripts or validate the study design.

After generating the paired outputs, run `python -B v5/review.py` once locally. Read the [human evaluation protocol](review.md) first. Each reviewer receives a different randomized set of 243 pairs. Both keys belong only to the coordinator. No ratings are supplied.

For background and sources see the [English index](../SOURCES.md) and [German index](../QUELLEN.md). The derived measurements, model files, prompt caches and any review materials remain outside this repository.
