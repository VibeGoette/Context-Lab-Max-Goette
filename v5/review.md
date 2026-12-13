# Independent review of generated answers · V5

**Proposed protocol. No independent ratings have been collected.** This is a retrospective audit of 243 pairs from the test split, separate from the [35-question V3 pilot](../pruefung/README.md). Local material is subject to the source terms. Do not put transcripts, outputs, keys or filled review sheets on GitHub.

## Before opening the packets

Recruit two fluent English readers who did not develop the rule and have not seen the output assignments. Settle the rubric on unrelated examples. Record any changes before opening the two packets. Give each reader only their own folder. The coordinator keeps both JSON keys outside the reviewer folders. The order of questions and answer sides is randomized separately. Some answers may be identical. Include them.

## For each question

1. Read the question and the full numbered transcript. Write down the essential answer and supporting turn numbers before judging either response. Distinguish proposals from decisions and check later corrections.
2. Check each answer independently. For each material assertion record support, contradiction or insufficient evidence in the notes. Record the turn IDs and count unsupported assertions, including contradictions. Mark an explicit refusal or an empty response as an abstention.
3. Score **2** for a correct answer with all essential details and no material unsupported assertion. Score **1** for a supported but incomplete answer. Score **0** for a wrong or unsupported core claim, an omitted answer or an abstention. Separately flag ambiguous or unanswerable questions. Record both scores before proceeding.
4. Save the original sheets independently. Reviewers must not consult each other or the keys until the initial evaluations have been locked.

## Analysis to report

For each reader separately, compare the proportion graded 2 with the enhanced rule and BM25 on all 243 eligible questions. Report the paired difference, win/tie/loss counts, abstentions, unsupported-claim rates and 95% intervals resampling complete meetings. Present both 3-by-3 grade tables and reviewer agreement before any adjudication. Retain the full denominator, including ties. Do not turn two judgments per question into twice the sample size. Publish only aggregate results consistent with the source terms.

The broader claim requires a separate study on new meeting series. Choose source meetings before making questions, keep related series in a single split, have independent annotators identify evidence, fix the retrieval and model settings, and record a public protocol before evaluation. MeetingBank is a possible source of transcripts. Its existing minute alignments do not supply identical CES labels.
