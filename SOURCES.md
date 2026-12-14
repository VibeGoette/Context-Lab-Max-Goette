# Context Lab Max Goette · Data and sources

## V10.12 and V10.11 · 14 December 2026

- [LoCoMo paper](https://aclanthology.org/2024.acl-long.747/) and [Snap Research dataset](https://github.com/snap-research/locomo), data/locomo10.json. The [CC BY-NC 4.0 terms](v10.12/LoCoMo-LICENSE.txt) apply to the derived LoCoMo records, including turn offsets and numerical annotations. No transcripts or reference answers are bundled.
- [QMSum paper](https://aclanthology.org/2021.naacl-main.472/) and [Yale-LILY source](https://github.com/Yale-LILY/QMSum) for V10.11 and for the V10.12 switching threshold. The threshold uses retrieval scores only.
- [BGE-small-en-v1.5](https://huggingface.co/BAAI/bge-small-en-v1.5) and [reciprocal rank fusion](https://cormack.uwaterloo.ca/cormacksigir09-rrf.pdf). [V10.12 checksums](v10.12/input.sha256) · [V10.11 checksums](v10.11/input.sha256) · [Reproduction steps](v10.12/README.md).

## Earlier source list


[Deutsch](QUELLEN.md) · [Study overview](README.md) · [V3 methods](v3/README.md) · [Reproduce V4](v4/README.md)

**Max Götte · 13 December 2026** · [Full report V3](berichte/Kontextlabor-V3-Research-Report-EN.pdf) · [Research note V4](berichte/Kontextlabor-V4-Research-Note-EN.pdf) · [Corrected pitch](berichte/Kontextlabor-V3-Pitch-EN.pdf)

V3 counts how many of 512 word positions fall inside annotated passages. V4 asks what fraction of the central evidence sentences each excerpt contains in full. The two percentages measure different things. Both experiments reuse the same English meeting corpus. The German scheduling experiment gives the model the entire conversation.

## V5 · Sources and validation

[Research note](berichte/Context-Lab-Max-Goette-V5-EN.pdf) · [Implementation, local protocols and reproduction guide](https://github.com/VibeGoette/Context-Lab-Max-Goette/tree/main/v5) · [Human review plan](v5/review.md)

V5 reuses the QMSum and ExplainMeetSum splits below, the original FLAN-T5-base model, MiniLM and ROUGE-L. It introduces no external training data. The source numbers in V5 follow the literature review and are independent of V3 and V4 numbering. [1] and [2] identify the two meeting corpora. [12] identifies BM25. The following additions explain the limits and future comparisons.

- [3] [Liu & Xu (2023) · Learning to Rank Utterances for Query-Focused Meeting Summarization](https://aclanthology.org/2023.findings-acl.538/). A learned ranker to compare against in future work.
- [8] [Kirstein et al. (2024) · What’s under the hood](https://aclanthology.org/2024.findings-emnlp.393/). Automatic evaluation of meeting summaries can miss errors. The task differs from the specific questions here.
- [9] [Hu et al. (2023) · MeetingBank](https://aclanthology.org/2023.acl-long.906/). Proposed independent source of city council meetings. No results reported on it.
- [19] [Gao et al. (2023) · Enabling Large Language Models to Generate Text with Citations](https://aclanthology.org/2023.emnlp-main.398/). Background on separating correctness and citation quality.
- [29] [Dror et al. (2018) · The Hitchhiker’s Guide to Testing Statistical Significance in NLP](https://aclanthology.org/P18-1128/). Statistical testing guidance. The particular meeting bootstrap is a project design decision.

Consensus aided the search. [Wolfram Language](v5/signs.wl) verified aggregate arithmetic and sign probabilities. Neither service was given transcripts, per-question data or individual responses. The [independent program](v5/independent.py) checks ranking agreement. No external peer review is implied.

## 1. Data used in each experiment

| Source | Sample and role | Files and checks |
|---|---|---|
| [QMSum](https://github.com/Yale-LILY/QMSum) · V3, pp. 2–10, 15 · V4, pp. 2–5 | English meeting transcripts, speakers, specific questions, annotated turn spans and reference answers. V3 trains the encoder on 162 meetings, selects rules on 237 validation questions and tests retrieval on 244 questions in 35 meetings. General summaries are excluded. | [Data](https://github.com/Yale-LILY/QMSum/tree/main/data/ALL/jsonl) · `train`, `val`, `test`. [V3](v3/daten.py) hashes the selected fields after normalization. [V4](v4/beziehen.py) checks the source files for train and test. |
| [ExplainMeetSum](https://github.com/hkim-etri/ExplainMeetSum/tree/d8459311a6578cd438a785bf19dd2fa757ade1c5) · V4 | Human evidence annotations on QMSum. Only central evidence sentences (CES) count. Deduplicate by turn and sentence within each question. Exclude peripheral evidence (PES). | Commit `d845931` · [196 SHA-256 checksums](v4/ems.sha256) for 35 test and 161 train files. [Join and checks](v4/belege.py). |
| [MultiWOZ 2.2](https://github.com/budzianowski/multiwoz/tree/master/data/MultiWOZ_2.2) · V3, pp. 11–14, 16 | 1,000 development dialogues (800/200 initially), 1,000 test dialogues and 1,024 dialogues from the first two training files. For the weekday reader, 1,005 eligible questions come from 798 test dialogues and 853 from 675 training dialogues. The queried field is given. | Files 001–002 in each split. [Git blob IDs](v3/Gegenprobe/alle_quellen.json) · [Reader](v3/Gegenprobe/transfer.py) · [Storage](v3/Gegenprobe/archiv.py). |
| [Schema-Guided Dialogue](https://github.com/google-research-datasets/dstc8-schema-guided-dialogue) (SGD) · V3, pp. 12, 16 | 512 dialogues from test files 001–004. The storage experiment compares customer turns with both sides of the dialogue. It does not evaluate answer quality. | [Loader](v3/Gegenprobe/daten_holen.py) · [Git blob IDs](v3/Gegenprobe/alle_quellen.json), keys under `sgd/`. |
| Constructed German cases · V4, pp. 6–7 | 16 scenarios × 2 weekday pairs × 2 endings = 64 cases. Three messages per case. The target is a weekday and a source line or `OFFEN`. No customer records. The same project designed the cases and the rule. | [Generator](v4/faelle.py) · [SHA-256](v4/plan.sha256) · [Verification rule](v4/pruefregel.py) · [Word substitutions](v4/sprache.py). |

**Why V4 uses fewer questions.** The test split has 244 specific questions. Bmr023, question 2 has no CES, leaving 243 questions and 1,615 distinct evidence units. The follow-up starts with 1,095 training questions. Meeting 156 has no matching annotation file (six questions), and ES2016c, question 1 has no CES. That leaves 1,088 questions and 7,624 evidence units. Indices start at zero. The [follow-up](v4/followup.md) uses other meetings from the same corpus.

## 2. Models, prompts and ratings

| Model or assessment | Use in this project | Implementation |
|---|---|---|
| Project text encoder | V3 uses 215,040 weights, three seeds (17, 31, 53) and two binary paths per matrix. V4 reuses its rankings in an exploratory comparison. This model was trained locally. | [Training](v3/train.py) · [Retrieval](v3/abruf.py) · [SHA-256](v3/freeze.sha256) |
| [FLAN-T5-base](https://huggingface.co/google/flan-t5-base) · [Xenova ONNX](https://huggingface.co/Xenova/flan-t5-base) | V3 generates English answers to 244 questions. Quantized encoder and merged decoder, greedy decoding, up to 64 new tokens. A second run removes transcript markers after retrieval. | [Prompt](v3/antworttest/quelle.py) · [ONNX](v3/antworttest/flan.py) · [Control](v3/antworttest/putzen.py) |
| [Qwen2.5-1.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF) · GGUF Q4_K_M | V3 uses one question per meeting, 35 in total, up to 64 new tokens. V4 tests two German prompts on all 64 cases, up to 24 new tokens each. Both versions use CPU inference at temperature zero. | [V3](v3/antworttest/qwen.py) · [V4 A](v4/generieren.py) · [V4 B](v4/zweiter_prompt.py) |
| [all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) · ONNX | V3 compares answers to references using cosine similarity. V4 uses the same encoder for semantic retrieval and rank fusion. Both truncate inputs at 256 tokens. | [V3](v3/antworttest/bewerten.py) · [V4](v4/vektoren.py) |
| AI ratings | V3 scores pairs for one randomly selected question per meeting, with the method labels hidden. The planned human evaluation was not completed. The archive does not establish a separately versioned judge model. Treat the grades as exploratory. | [Selection](v3/antworttest/quelle.py) · [Masking](v3/antworttest/blind.py) · [Human review protocol](pruefung/README.md) |

Exact file paths and SHA-256 digests are recorded in the [V3 downloader](v3/antworttest/holen.py), [V3 manifest](v3/antworttest/quellen.sha256), [V4 downloader](v4/beziehen.py) and [V4 manifest](v4/quellen.sha256). V4 inherits the FLAN entries in the manifest but downloads only MiniLM, its tokenizer and Qwen with the model option. An upstream branch can change. If a checksum differs, the file is a different input.

## 3. Which files can I regenerate?

The public repository contains reports, study plans, source code and checksums. Download the source data from the providers. Keep transcripts, weights, output tables and individual model responses local. The table names below describe files written during a run.

| Experiment | Local files | How to reconstruct them |
|---|---|---|
| V3 retrieval | `v3/resultate/` · `test.csv`, `gruppen.csv`, `kontraste.csv`, `reserve_train.csv` | [Retrieval plan](v3/plan.md) · [Reserved blocks](v3/plan2.md) · [Checks](v3/pruefen.py). |
| V3 model answers | `v3/antworttest/resultate/` · `flan_*.jsonl`, `clean_*.jsonl`, `qwen.jsonl`, `reverse.jsonl`, `*_paired.csv`, `*_stats.csv` | [Protocol](v3/antworttest/plan.md) · [Cleanup](v3/antworttest/plan_zusatz.md) · [Question echo](v3/antworttest/gegenprobe.py) · [Order control](v3/antworttest/reihenfolge.py). |
| V3 dialogues and archives | `v3/Gegenprobe/ergebnisse/` · `fragen_test.csv`, `fragen_train.csv`, `archiv.csv`, `groessen.csv`, `transport.csv` | [Storage plan](v3/Gegenprobe/vorab.md) · [Reader plan](v3/Gegenprobe/leseplan.md) · [Run sequence](v3/Gegenprobe/wiederholen.py). Faults are injected for testing. |
| V4 retrieval | `v4/resultate/` · `vektoren.csv`, `pro_frage.csv`, `abruf.csv`, `vergleiche.csv`, `folge.csv`, `folge_mittel.csv`, `folge_vergleiche.csv` | [Short reproduction](v4/replicate.py) prints the main comparisons. The [full run](v4/README.md) writes the tables. [Boundary checks](v4/grenzen.py) are exploratory. |
| V4 German appointments | `v4/resultate/` · `deutsch*.jsonl`, `deutsch*_je_fall.csv`, `deutsch*_summe.csv`, `deutsch*_kontrolle.json`, `direkt*.csv`, `sprache.csv` | [Plan](v4/plan.md) · [Second prompt](v4/iteration.md) · [Direct search](v4/suche.md) · [Lexical stress test](v4/sprache.md). Fresh generations can vary. |
| V3 → V4 ratings | `v4/daten/qwen_rubrik.csv` → `v4/resultate/uebertrag.csv` | The 35 archived ratings are outside this public edition. The [audit](v4/fremdcheck.py) reports when it skips the comparison. Human judgments remain pending. |

**Checks and scope.** The V4 bootstrap resamples whole meetings 10,000 times with seed 41013. The short run needs only the two meeting sources. The full comparison additionally checks the SHA-256 digest of the V3 selection in [the V3 plan manifest](v3/antworttest/plan.sha256). The plans were recorded locally. A hash can verify file identity but cannot establish priority or external preregistration.

## 4. References keyed to the reports

The numbers match the original PDFs. The corrected pitch summarizes V3 and introduces no separate dataset. The English editions report the same experiments. The German appointment cases were translated for the English edition after testing.

| Report | Primary source | Role |
|---|---|---|
| V3 01 | Budzianowski et al. (2018) · [MultiWOZ](https://aclanthology.org/D18-1547/) | Origin of the dialogue corpus. The experiments use release 2.2. |
| V3 02 | Zang et al. (2020) · [MultiWOZ 2.2](https://aclanthology.org/2020.nlp4convai-1.13/) | Dialogue state annotations for restaurant and hotel bookings and train travel. |
| V3 03 | Rastogi et al. (2020) · [The Schema-Guided Dialogue Dataset](https://arxiv.org/pdf/1909.05855) | Additional storage sample. |
| V3 04 | Collet & Kucherawy (2021) · [Zstandard · RFC 8878](https://www.rfc-editor.org/rfc/rfc8878) | Lossless compression of dialogue blocks. |
| V3 05 | AWS Prescriptive Guidance · [Transactional outbox pattern](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html) | Design reference for the local transfer test. No AWS benchmark. |
| V3 06 · V4 01 | Zhong et al. (2021) · [QMSum](https://aclanthology.org/2021.naacl-main.472/) · [PDF](https://arxiv.org/pdf/2104.05938) | Questions, reference answers and relevant spans. |
| V3 07 | Assran et al. (2023) · [I-JEPA](https://arxiv.org/pdf/2301.08243) | Inspiration for prediction across two masked views of text. |
| V3 08 | Lee et al. (2025) · [LittleBit](https://arxiv.org/pdf/2506.13771) | Binary factors, initialization and residual path. The project tests a small text encoder. |
| V3 09 | Bardes et al. (2022) · [VICReg](https://arxiv.org/pdf/2105.04906) | Variance and covariance terms in the training loss. |
| V3 10 | Balestriero & LeCun (2026) · [Proving and Improving the Platonic Representation Hypothesis with JEPAs](https://arxiv.org/pdf/2610.39302) | Conceptual background on learning from related views. The text study does not test multimodal alignment. |
| V3 11 | Sarthi et al. (2024) · [RAPTOR](https://arxiv.org/pdf/2401.18059) | Inspiration for hierarchical retrieval. The local tree groups adjacent blocks using word counts. |
| V3 12 | Robertson & Zaragoza (2009) · [The Probabilistic Relevance Framework. BM25 and Beyond](https://doi.org/10.1561/1500000019) | Lexical baseline for V3 and V4. |
| V3 13 | Xenova · [FLAN-T5-base ONNX](https://huggingface.co/Xenova/flan-t5-base) | First English answer generator. |
| V3 14 | Lin (2004) · [ROUGE](https://aclanthology.org/W04-1013/) | ROUGE-L F1 compares word sequences. |
| V3 15 · V4 03 | Sentence Transformers · [all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) | Answer similarity in V3 and retrieval in V4. |
| V3 16 · V4 05 | Qwen · [Qwen2.5-1.5B-Instruct-GGUF](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF) | Second English generator and German decisions. |
| V4 02 | Kim, Cho & Na (2023) · [ExplainMeetSum](https://aclanthology.org/2023.acl-long.731/) | Additional evidence annotations for the same meetings. |
| V4 04 | Cormack, Clarke & Büttcher (2009) · [Reciprocal Rank Fusion](https://doi.org/10.1145/1571941.1572114) · [PDF](https://cormack.uwaterloo.ca/cormack/cormacksigir09-rrf.pdf) | Sum of reciprocal ranks with offset 60, using MiniLM and enhanced BM25. |

## 5. Software and rights

Python 3.12. The dependency files list the pinned package versions for [V3 retrieval](v3/requirements.txt), [English generation](v3/antworttest/requirements.txt), [dialogue experiments](v3/Gegenprobe/requirements.txt) and [V4](v4/requirements.txt). The PDFs use [Fira Sans](https://github.com/google/fonts/blob/main/ofl/firasans/METADATA.pb) under the [SIL Open Font License 1.1](berichte/Fira-Sans-OFL.txt).

Max Götte · [Original text and figures, CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [Original code, MIT](LICENSE) · [Citation](CITATION.cff). Please cite the upstream datasets and models separately. Their own terms apply. The linked upstream repositories label QMSum, ExplainMeetSum and MultiWOZ as MIT and SGD as CC BY-SA 4.0. Check the original materials and any component-specific terms before redistributing them.
