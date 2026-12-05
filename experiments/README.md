# Experiments

No experimental results yet. For each experiment, record the hypothesis, dataset version and rights, source/pose/schema versions, preprocessing, parameters, split strategy, metrics and failure examples. Keep restricted media outside Git.

| ID | Experiment | Measures |
|---|---|---|
| E01 | Pose estimation on original P-position frames | Landmark coverage, visible failures |
| E02 | Held-out session professional retrieval | Top-1, top-3, mean rank, per-golfer results |
| E03 | Same swing from simultaneous camera angles | Vector distance, rank stability, coverage |
| E04 | Coach-blinded similarity judgments | Ranking agreement, uncertainty |
| E05 | Amateur inputs | Rejection rate, match relevance, failure cases |

Same-golfer retrieval is a repeatability test, not proof of mechanical understanding. Use independent recordings and blinded coach judgments to evaluate similarity; do not tune on the final evaluation set.
