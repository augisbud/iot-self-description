# Sample check

Translator against the blind rater, 264 affordances in 30 TDs.

| Agreement | Cohen's kappa |
|---|---|
| 263/264 (99.6 %) | 0.991 |

## Confusion (rows: translator, columns: rater)

| | no loss | partial | lost |
|---|---|---|---|
| no loss | 196 | 0 | 0 |
| partial | 1 | 35 | 0 |
| lost | 0 | 0 | 32 |

## Agreement for each group

| Group | Agree |
|---|---|
| action-input | 18/18 |
| action-no-input | 19/19 |
| array | 9/9 |
| event | 19/20 |
| object | 9/9 |
| object-flat | 11/11 |
| other | 115/115 |
| simple | 63/63 |

## Disagreements

| TD | Affordance | Group | Translator | Rater | Rater reason |
|---|---|---|---|---|---|
| `data/input_2018/testing/tests/2019-05/inputs/SmartThings/st-impl-node-red/td-motion-event.json` | `events/MotionEvent` | event | partial | no loss | AMBIGUOUS: event data array with const nested in items; const is not unit/limit/enum → no loss |
