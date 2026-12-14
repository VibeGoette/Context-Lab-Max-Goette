# Context Lab Max Goette

## When should a second search run? · V10.12

Max Götte · 14 December 2026 · Open research note, pending external review

[German report](berichte/Kontextlabor-2026-12-14-V10.12.pdf) · [Code and results](v10.12/README.md) · [Experiment ZIP](v10.12/Kontextlabor-Experimente-2026-12-14-V10.12.zip) · [Deutsch](README.de.md) · [Data and licenses](SOURCES.md)

We tested 1,527 questions across ten long LoCoMo dialogues. Each excerpt contains exactly 512 words. The search combines two rankings only when the first four blocks score close to the next four. It retrieved at least one complete annotated turn for **969 questions**, compared with 902 under the earlier rule and an expected 925.25 under random switching at the same frequency. The [test plan](https://github.com/VibeGoette/Context-Lab-Max-Goette/blob/a9ed342aa8ee35c4b4b7c072603d0a17c5ac2aa6/v10.12/Pruefplan.md) predates scoring.

A simpler fallback to BM25 reached 955 in a follow-up check. The difference of 0.92 percentage points has a 95% dialogue bootstrap interval from −0.63 to +2.49. The specific benefit of neural retrieval remains uncertain. For questions with multiple annotated turns, only 62 of 405 excerpts contained all of them. Generated answers were outside this test.

[Previous experiment on QMSum, V10.11](v10.11/README.md) · [Report](berichte/Kontextlabor-2026-12-14-V10.11.pdf). V10.11 measured the share of annotated words. Its percentages and the V5 sentence results answer different questions.

## Earlier study · V5


**How much evidence fits in 512 words?** · Max Götte · V5 · 13 December 2026 · Open research note, not peer-reviewed

[**Read V5 in English**](berichte/Context-Lab-Max-Goette-V5-EN.pdf) · [Deutsch](README.de.md) · [Reproduce the experiments](v5/README.md) · [Data and sources](SOURCES.md) · [Cite](CITATION.cff)

## Where do the missing sentences go?

We asked 243 questions about 35 English meetings. For each question, a search method could return four blocks of up to 128 words. People had marked the central sentences supporting the reference response. We checked which of those sentences reached the generator in full.

| What happened with the enhanced rule | Questions |
|---|---:|
| The excerpt contained every central evidence sentence. | **45** |
| A different selection of four blocks could have covered them all. | **131** |
| The evidence spanned more than four blocks, so no selection could cover it all. | **67** |

Eight shorter blocks raised the number of questions for which complete coverage was possible from 176 to 217. In practice, complete coverage fell from 45 to 27. Combining the two scales recovered six cases on net. The original rule remains the reference.

**Do the answers improve?** In normal use, the enhanced search changed FLAN-T5’s ROUGE-L score by −0.145 points out of 100, with a paired 95% meeting interval from −1.053 to +0.776. An annotation-informed oracle raised coverage to 93.43%, yet both answer metrics fell on 33 questions. The [blinded review](v5/review.md) is prepared. No human scores have been collected.

[Previous V4 note](berichte/Kontextlabor-V4-Research-Note-EN.pdf) · [Full V3 report](berichte/Kontextlabor-V3-Research-Report-EN.pdf) · [Corrected V3 pitch](berichte/Kontextlabor-V3-Pitch-EN.pdf)

## A result that changed the direction of the project

The original experiment paired a small compressed JEPA encoder with keyword retrieval and a search tree. The difference from BM25 was inconclusive. Two simpler cues were more promising. Who is speaking? How closely do the adjacent passages match the question?

V4 checks how often a **complete central evidence sentence** reaches the model. In ExplainMeetSum, annotators linked passages in meeting transcripts to individual sentences in reference answers. We count the share of those units retrieved in full for each question. Every question receives equal weight. Each method selects up to four 128-word blocks.

| Method · 243 questions from 35 meetings | Mean share retrieved in full | Questions with no complete match |
|---|---:|---:|
| MiniLM semantic search | 29.41% | 92 |
| BM25 keyword search | 32.30% | 88 |
| Rank fusion of MiniLM and enhanced search | 36.89% | 80 |
| **BM25 with speaker information and adjacent blocks** | **40.76%** | **77** |

The mean gain over BM25 is **8.46 percentage points**, with a 95% paired meeting bootstrap interval of +4.74 to +12.02. Enhanced retrieval finds a first complete match for 26 questions and loses every complete match for 15. A follow-up on 1,088 questions from other meetings in the same corpus yields +9.94 points.

## What happens to the answers?

In a separate experiment the model sees the complete three-message history of each German service request. The 64 constructed cases come from 16 scenarios. In the first run, checking the cited line reduces incorrect commitments from 16 to one. Correct confirmed days also fall from 15 to nine. The rule misses the prespecified 80% retention target.

A subsequent direct search checks every candidate day in the original conversation. It gets 50 of 64 decisions right, including appropriate abstentions. Changing four keywords drops that count to 20. A phrase as simple as “firmly agreed” in place of “confirmed” can change the outcome.

**Whether independent reviewers would rate the answers more highly remains open.** The English retrieval experiment and the German decision test examine separate stages. Neither validates a system for committing to customer appointments.

## Reproduce the V4 comparison

The [replication guide](v4/README.md) shows how to run both comparisons from QMSum and ExplainMeetSum with Python 3.12. The short test needs no model weights. It computes the means, paired intervals and counts of questions that gain or lose all matches.

The accompanying package mentioned on page 8 of V4 is the study’s working archive. This public edition provides the reports, study plans and code. [Datasets and models](SOURCES.md) stay with their providers. The scripts generate measurements and model outputs locally. The original item-level AI ratings remain in the working archive.

| Directory | Contents |
|---|---|
| [berichte](berichte/) | V5 and V4 research notes, V3 report and corrected V3 pitch in English and German |
| [v5](v5/) | New countertests, generated answers, optimal evidence selection and human review design |
| [v4](v4/) | [Study plan](v4/plan.md), retrieval comparisons, decision tests, scripts and replication instructions |
| [v3](v3/) | Earlier experiments on compression, retrieval, generation and dialogue state |
| [pruefung](pruefung/) | Protocol and packet generator for independent human review, still pending |

The English editions preserve the original measurements. Examples from the German experiments are translated for readers. The models were tested on the original German prompts.

## Contributing and citing

For corrections, include the version, table or script, and case ID. Please keep private transcripts and customer data out of issues. For new experiments, retain an unchanged comparator and report unsuccessful attempts.

Götte, Max (2026). *How much evidence fits in 512 words?* Open research note, version 5. [Citation metadata](CITATION.cff).

Max Götte led the project. AI assisted with code, experiments, analysis and writing. A second AI pass checked the calculations. Independent human review is pending.

Original text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Original code is available under the [MIT License](LICENSE). [Scope and third-party material](RECHTE.md).
