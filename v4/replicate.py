"""Recompute the two primary BM25 comparisons directly from the source corpora."""
import numpy as np

from auswertung import ci, score
from belege import D, evidence, joined, local, top


def compare(split):
    pairs = []
    for i, _, meeting, _, questions, ends, _ in joined(
        D / (split + ".jsonl"), D / "ems.zip", split
    ):
        ranks = local(meeting["meeting_transcripts"], meeting["specific_query_list"])
        for question, rank in zip(questions, ranks, strict=True):
            units, _ = evidence(question, ends)
            if not units:
                continue
            baseline, enhanced = (
                score(units.values(), top(rank[key])[:4])["fraction"]
                for key in ("bm", "local")
            )
            pairs.append((i, baseline, enhanced))

    meetings, baseline, enhanced = zip(*pairs)
    a, b = np.array(baseline), np.array(enhanced)
    result = ci(b - a, meetings)
    print(f"{split} | {len(pairs):,} questions in {len(set(meetings))} meetings")
    print(f"BM25 {a.mean():.2%}, with speaker and neighbors {b.mean():.2%}")
    print(f"Difference {result['delta'] * 100:+.4f} pp "
          f"(95% paired bootstrap CI {result['lo'] * 100:+.2f} to "
          f"{result['hi'] * 100:+.2f} pp)")
    print(f"No complete match {sum(a == 0)} → {sum(b == 0)}, "
          f"first match {sum((a == 0) & (b > 0))}, "
          f"lost all matches {sum((a > 0) & (b == 0))}")


if __name__ == "__main__":
    for split in ("test", "train"):
        compare(split)
