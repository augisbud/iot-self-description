# TD corpus results

wot-testing commit `ceeed446f1775658d486db149b1129286a50c97a`. Sample seed 20261124.

## TDs

| Count | TDs |
|---|---|
| Candidates with a TD context and at least one affordance | 1174 |
| Excluded: sdf-wot-converter | 0 |
| Excluded: duplicate | 850 |
| Excluded: validator | 11 |
| Included | 313 |

Not counted as candidates: 374 Thing Models, 1 TDs with no affordance.

## Affordances, description level

| Group | Total | No loss | Partial | Lost | No loss % | MQTT form |
|---|---|---|---|---|---|---|
| simple-type properties | 506 | 427 | 79 | 0 | 84.4 | 16 |
| actions with input | 203 | 32 | 13 | 158 | 15.8 | 13 |
| events | 134 | 105 | 29 | 0 | 78.4 | 15 |
| object / array properties | 362 | 178 | 120 | 64 | 49.2 | 10 |
|   of which flat objects | 188 | 178 | 10 | 0 | 94.7 | 4 |
| other properties | 391 | 284 | 2 | 105 | 72.6 | 7 |
| actions with no input | 235 | 186 | 49 | 0 | 79.1 | 10 |
| H3 second group: actions with input, events, object / array | 699 | 315 | 162 | 222 | 45.1 | 38 |
