| Rule | cases | TP | FP | FN | Precision | Recall |
|---|---|---|---|---|---|---|
| `X_EAR_CONFLICT` | 320 | 80 | 0 | 40 | 1.000 | 0.667 |
| `X_GEOM_CROSSING` | 240 | 88 | 0 | 32 | 1.000 | 0.733 |
| `X_GEOM_INNER_OUTSIDE` | 120 | 40 | 0 | 40 | 1.000 | 0.500 |

seed=21, n=40 per template, synthetic faces only (`synth.py`).
- FN `X_EAR_CONFLICT`: label-closed-grey-ear#0, label-closed-grey-ear#1, label-closed-grey-ear#2, label-closed-grey-ear#3, label-closed-grey-ear#4, label-closed-grey-ear#5, label-closed-grey-ear#6, label-closed-grey-ear#7, label-closed-grey-ear#8, label-closed-grey-ear#9
- FN `X_GEOM_CROSSING`: swap-adjacent-24-25#0, swap-adjacent-24-25#1, swap-adjacent-15-16#3, swap-adjacent-34-35#4, swap-adjacent-24-25#5, swap-adjacent-34-35#7, swap-adjacent-15-16#8, swap-adjacent-24-25#9, swap-adjacent-34-35#11, swap-adjacent-34-35#12
- FN `X_GEOM_INNER_OUTSIDE`: inner-barely-out#0, inner-barely-out#1, inner-barely-out#2, inner-barely-out#3, inner-barely-out#4, inner-barely-out#5, inner-barely-out#6, inner-barely-out#7, inner-barely-out#8, inner-barely-out#9
