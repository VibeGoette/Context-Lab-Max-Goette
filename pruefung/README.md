# Human evaluation · Proposed protocol

**Status: no independent human ratings collected.** The current tables must not be interpreted as human judgments. This protocol describes a pilot on the same 35 meeting questions used in V3. A later confirmation study should use new conversations and reviewers who have not seen the outputs.

## Prepare the materials

After generating the English Qwen outputs locally as described in [V3](../v3/README.md), run `python3 -B pruefung/vorbereiten.py` from the repository root. This produces two private review folders under `pruefung/lokal/`. Each has its own shuffled question order and randomized answer order. Keep the key separate from the reviewers. The script checks the hashes of the original prompts. Fresh model outputs can differ from the original run.

Only authorized reviewers should receive local copies of the original material, subject to the upstream terms. Do not commit the generated folders, personal information or private transcripts.

## Review independently

1. Read the question and both answers. Consult the complete numbered transcript. Split each answer into material factual claims.
2. In `claims.csv` list one claim per row. Enter the item ID, answer letter, a short paraphrase of the claim, supporting turn numbers, and one label from **supported**, **contradicted**, **insufficient evidence**. For abstentions write **abstained** and note whether the question could have been answered.
3. In `ratings.csv` score each answer as **0** for no usable answer or an incorrect main claim, **1** for a correct but incomplete answer, **2** for the material details with no major unsupported claims. Record unsupported commitments separately. A fluent response can still be wrong.
4. Save the two independent ratings before discussing disagreements. The coordinator can then open the key, report the distribution of grades, reviewer agreement, paired wins, losses and ties, and the number of unanswered but answerable questions. Report adjudicated ratings separately.

## Planned decision

The primary human comparison is the paired difference in the proportion of answers scoring 2. Report both reviewers before adjudication, agreement, the full contingency table and a meeting-level paired uncertainty interval. Record any changes to the protocol before review starts. With only 35 questions, treat the exercise as a pilot. Keep wrong commitments and unnecessary abstentions visible even if the average score rises.
