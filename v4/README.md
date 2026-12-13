# Reproducing V4 · Versuche nachrechnen

[Research note in English](../berichte/Kontextlabor-V4-Research-Note-EN.pdf) · [Forschungsnotiz auf Deutsch](../berichte/Kontextlabor-V4-Forschungsnotiz.pdf) · [Sources](../SOURCES.md) · [Quellen](../QUELLEN.md)

Der erste Abschnitt reicht für den Hauptvergleich auf beiden Stichproben. Die Befehle im Verzeichnis `v4/` ausführen. Die Texte werden bei den Anbietern abgerufen und anhand von Prüfsummen kontrolliert. Für den kurzen Test sind keine Modellgewichte und kein V3-Training nötig.

## 1. Reproduce the main comparison from transcripts

Start in this directory with Python 3.12. Use a fresh environment. Only the installation and download steps need network access. The last command prints aggregate results without writing individual observations.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install numpy==2.3.5 scipy==1.17.0 scikit-learn==1.8.0
python -B beziehen.py --texte
python -B replicate.py
```

| Split | Questions | BM25 | BM25 with speaker and neighboring blocks | Gain, percentage points | Paired 95% interval |
|---|---:|---:|---:|---:|---:|
| Test | 243 | 32.30% | 40.76% | +8.46 | +4.74 to +12.02 |
| Train, follow-up | 1,088 | 30.55% | 40.49% | +9.94 | +8.05 to +11.88 |

`beziehen.py` checks the QMSum hashes and the individual ExplainMeetSum files at commit d845931. The public edition excludes corpora, weights, item-level results and generated outputs. This short run reuses the scoring functions from the study. It does not evaluate answer quality.

## 2. How the evidence is counted

The join uses the ordered list of questions, then verifies each speaker, turn and word sequence. For each question, we deduplicate central evidence by the pair of turn and sentence indices. A match requires every word position of the evidence unit to lie in the union of the four selected blocks. A unit spanning two selected blocks still counts once. Exact matching uses Python’s Unicode word pattern. A final short block may leave some of the budget unused. The treatment of missing CES is specified in [plan.md](plan.md).

| Split | Available | Evaluation | Exclusions |
|---|---:|---:|---|
| QMSum test | 244 questions | 243 | Bmr023, question 2 lacks CES |
| QMSum train | 1,095 questions | 1,088 | Meeting 156 has no counterpart in the extended corpus. ES2016c, question 1 lacks CES. |

IDs start at zero. The second sample contains different meetings from the same corpus. Neither split is an untouched external replication. The main 95% intervals use 10,000 paired meeting bootstrap samples with seed 41013. Secondary comparisons are exploratory. Some meetings share participants or a project.

### Sensitivity checks

Across the test split, 208 of 1,615 evidence units cross block boundaries. Excluding them leaves 242 questions with a mean advantage of 7.69 percentage points. A further 134 units fall outside the broader annotations used in V3. Counting only units inside the broader annotations leaves 239 questions and +9.67 points. These subsets overlap. The follow-up results are +9.14 and +10.05 points, respectively. These analyses were added after seeing the primary outcome.

## 3. Test the German decision rule without a model

With the environment from step 1, generate the constructed cases locally and verify the study files. The model-free search and word substitution test are exploratory. They are separate from the test of generated answers in step 4.

```sh
mkdir -p daten resultate
python -B faelle.py
for name in plan followup iteration suche sprache; do sha256sum --quiet -c "$name.sha256"; done
python -B direkt.py
python -B sprache.py
```

Across 64 decisions this gives 50 correct before the substitutions and 20 after them, counting correct abstentions.

## 4. Run the models and extended comparisons

For the full historical comparison, first complete [V3 retrieval](../v3/README.md) in a separate environment. Back in the V4 environment, complete steps 1 and 3. The next download checks the original hash of `../v3/resultate/test.csv` before using the locally regenerated selections. If a platform difference changes the hash, investigate the discrepancy. Steps 1 and 3 work independently of V3.

The original CPU environment used Linux, libseccomp and the CPU build of llama-cpp-python 0.3.38. Models are checked against `quellen.sha256`. A compiler may be needed. The inference scripts block new network connections. Run as an ordinary unprivileged user.

```sh
python -m pip install -r requirements.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false
unset DATEN
python -B beziehen.py --modelle
python -B vektoren.py
python -B belege.py
python -B auswertung.py
python -B zweite_stichprobe.py
python -B grenzen.py
python -B generieren.py
python -B zweiter_prompt.py
python -B termine.py
python -B termine2.py
python -B fremdcheck.py
```

The two generator scripts require new output files. They never append to an existing run. CPU time and model outputs may differ across machines. The last command independently checks the arithmetic from locally generated measurements. It explicitly skips the optional transfer analysis if the archived AI ratings are unavailable.

### Interpreting the German runs

The original verification runs retained 60% and 0% of correct commitments, respectively. Neither reached the 80% target. The models received the German prompts in both runs. The English report translates the examples for readers.

A correct day, the prescribed source number, a valid literal format and a correct decision to abstain are distinct outcomes. The first run contains 23 abstentions with a nonzero citation. These count as abstentions. In families 03, 08 and 14, a later message may reconfirm a previous day. Allowing the earlier line in the relevant variants changes the first run’s count of correctly cited days from 8 to 13 before verification and from 7 to 9 after it. The day-level findings are unchanged. The primary protocol did not specify this alternative scoring rule.

The check cannot interpret every paraphrase. In the first run, selecting ten commitments at random from the original 31 would give an expected 5.16 errors. The rule produces one among ten. The second prompt leaves only one commitment after verification, and it is wrong. The direct search is a post hoc comparison. Four lexical substitutions change 60 cases. Correct decisions on those 60 fall from 46 to 16. The language model is not used in that stress test.

## 5. Reading the evidence trail

- [plan.md](plan.md) covers the original V4 comparison. [followup.md](followup.md) adds the second split. [iteration.md](iteration.md), [suche.md](suche.md) and [sprache.md](sprache.md) document subsequent attempts. Local hashes establish file identity, not independent preregistration.
- The full run writes `resultate/pro_frage.csv` and `resultate/folge.csv`. The two main methods are `bm` and `local`. The other labels are `speaker`, `near`, `dense`, `rrf`, `shift` and `lb`. The last averages three encoder initializations.
- The auxiliary comparison with 35 earlier AI ratings requires the archived `daten/qwen_rubrik.csv`. It cannot be reconstructed from the public files alone. New ratings should be reported separately.
- The [human review protocol](../pruefung/README.md) describes the proposed independent check.
