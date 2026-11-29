# Verdicts

Decision rules: `protocol.md`, section 10. Metrics: `scripts/metrics.py`. DP: `results/dp.md`. Cost: `results/cost.md`. Corpus: `corpus/results/summary.md`. Predictions: `predictions.md` (own batches 1 to 3, and the LLM answer).

## Summary

| Item | Verdict | Deciding numbers |
|---|---|---|
| H1.1 | True | B and C on HA and openHAB: `ParamCrossContext` 0 in all 8 runs. All parameters are internal. |
| H1.2 | True | All 6 A runs: each function has a parameter that the firmware produced. |
| H1.3 | False | B = A, as expected. C on Node-RED: `NumActions` 15 > 13 (A). `ParamCrossContext` 17 < 24 (A). |
| H1 | Partly true | H1.1 and H1.2 are true. The Node-RED part for C is false. |
| H2 | False | B → openHAB: DP 0.43 (actions), 0.76 (parameters), not ≥ 0.8. C → openHAB: the same. C → Node-RED: −0.15, −0.29. Only → HA is ≥ 0.8. |
| H3 | False | Simple types: 84.4 % with no loss, not ≥ 90 %. Second group in total: 45.1 % (< 50 %). Events: 78.4 %. |
| K1 | True | C: all 12 functions "works" (2 devices × 2 functions × 3 platforms). |
| K2 | True | Same runs as the C part of H1.1. |
| K3 | True | The firmware and the TDs did not change during the C runs. |
| K4 | False | Same as the first part of H3. |

## H1: configuration complexity

### H1.1

| Run | `NumActions` | `ParamUseCount` | `ParamCrossContext` | Sources |
|---|---|---|---|---|
| B-ha-sensor, B-ha-relay | 0, 0 | 0, 0 | 0, 0 | none |
| C-ha-sensor, C-ha-relay | 0, 0 | 0, 0 | 0, 0 | none |
| B-openhab-sensor, B-openhab-relay | 2, 2 | 4, 3 | 0, 0 | internal |
| C-openhab-sensor, C-openhab-relay | 2, 2 | 4, 3 | 0, 0 | internal |
| Z-openhab-sensor, Z-openhab-relay | 2, 2 | 4, 2 | 0, 0 | internal, freeChoice |

On openHAB, B and C have the same values as Z. The only difference: Z-openhab-sensor has one freeChoice parameter (the unit, protocol section 15).

### H1.2

| Run | Functions | Firmware parameters for each function | `ParamCrossContext` |
|---|---|---|---|
| A-ha-sensor | F1, F2 | state topic, value template | 12 |
| A-ha-relay | F3, F4 | F3: state topic, value template, state on, state off. F4: command topic, payload on, payload off. | 21 |
| A-openhab-sensor | F1, F2 | state topic, JSONPATH transformation | 12 |
| A-openhab-relay | F3, F4 | F3: state topic, JSONPATH transformation. F4: command topic, outgoing value format. | 12 |
| A-nodered-sensor | F1, F2 | topic (shared), `msg.payload.<field>` | 9 |
| A-nodered-relay | F3, F4 | F3: topic of the `in` node, `msg.payload.state`. F4: topic of the `out` node. | 15 |

### H1.3

| Node-RED, sum of both devices | `NumActions` | `ParamCrossContext` |
|---|---|---|
| A | 13 | 24 |
| B | 13 | 24 |
| C | 15 | 17 |

B = A by construction (protocol section 1). C needs fewer firmware values. The Thingweb nodes read the topics from the TD. But C needs one more action for each device: the consumed-thing config node that fetches the TD (protocol section 15). The read and write property nodes replace the MQTT nodes one for one.

## H2: portability

| Approach | → HA | → openHAB | → Node-RED |
|---|---|---|---|
| B, `NumActions` | 1.00 | 0.43 | 0.00 |
| B, `ParamUseCount` | 1.00 | 0.76 | 0.00 |
| C, `NumActions` | 1.00 | 0.43 | −0.15 |
| C, `ParamUseCount` | 1.00 | 0.76 | −0.29 |

The B part for Node-RED (DP ≤ 0.2) is true by construction. The B part for openHAB is false. openHAB reads HA MQTT Discovery, but the user must still approve the Inbox entry and add the points to the model. C has the same DP as B on HA and on openHAB, because the gateway gives the same discovery messages. On Node-RED, the C path costs more than A. DP in lines has no value, because P2 has 0 lines.

The first sentence of H2 is partly supported: DP is high only where the platform consumes the description with no step from the user (HA). The format (HA Discovery or TD) did not change DP on HA or openHAB.

## H3: TD to HA MQTT Discovery

| Group | No loss % | Rule | Result |
|---|---|---|---|
| Simple-type properties | 84.4 (427/506) | ≥ 90 | false |
| Actions with input | 15.8 | < 50 | true |
| Events | 78.4 | < 50 | false |
| `object` / `array` properties | 49.2 | < 50 | true |
| Second group in total | 45.1 (315/699) | < 50 | true |

73 of the 79 partial simple-type properties are numbers with limits and with the direction "read". The HA `sensor` has no minimum or maximum. The `object` group splits in two: flat objects 94.7 %, other objects and arrays 0 %. The section 10 rule does not say if the second part applies to the total or to each group. This is an open question for the supervisor.

The blind check of the sample agrees with the translator on 263 of 264 affordances (`corpus/results/check.md`).

The check found five cases that the mapping table does not settle (`gateway/mapping.md`, section 9). With the other reading of each case, the simple-type share is 83.4 % to 85.1 %, so the first part stays false. If plain `string` fields are allowed in a flat object, the second group in total is 53.8 %, and the second part is false too (`corpus/results/sensitivity.md`).

## RQ4: developer cost

No hypothesis. See `results/cost.md`. Gateway: 449 lines, 5.75 to 6 hours (estimated). C does not break even in lines. In time, N\* is 58 to 60 for the three platforms, and 47 to 49 for HA and openHAB.

## K criteria

- **K1:** `C-*/functions.csv`: F1 to F4 "works" on HA, openHAB and Node-RED.
- **K2:** see H1.1.
- **K3:** the last change to `firmware/*/src/main.cpp` and `firmware/*/include/td.h` is commit `d33fc0c` (2026-11-24 19:43). The first C run started at 20:03. The gateway changed during the C runs (CORS header, protocol section 15), but the firmware and the TDs did not.
- **K4:** see H3.

## Measurements against predictions

### P2, sum of both devices, `NumActions`

| | Own | LLM | Measured |
|---|---|---|---|
| Z-ha | 2 | 4 | 0 |
| Z-openhab | 4-6 | 11 | 4 |
| Z-nodered | 17 | 22 | 14 |
| A-ha | 12 | 5 | 12 |
| A-openhab | 12 | 10 | 7 |
| A-nodered | 14 | 16 | 13 |
| B-ha | 3 | 0 | 0 |
| B-openhab | 4 | 7 | 4 |
| B-nodered | 14 | 16 | 13 |
| C-ha | 0 | 0 | 0 |
| C-openhab | 4 | 7 | 4 |
| C-nodered | 11 | 6 | 15 |

### `ParamCrossContext`, sum of both devices

| | Own | LLM | Measured |
|---|---|---|---|
| A-ha | 12 | 24 | 33 |
| A-openhab | 12 | 24 | 24 |
| A-nodered | 12 | 21 | 24 |
| C-nodered | 0 | 2 | 17 |

### DP, `NumActions`

| | Own | LLM | Measured |
|---|---|---|---|
| B → openHAB | 0.67 | 0.31 | 0.43 |
| B → Node-RED | 0 | 0 | 0 |
| C → openHAB | 0.43 | 0.31 | 0.43 |
| C → Node-RED | 0.15 | 0.45 | −0.15 |

The LLM put P1 in C_port. The protocol uses P2 only.

### Corpus, % with no loss

| Group | Own | LLM | Measured |
|---|---|---|---|
| Simple-type properties | 80 | 85 | 84.4 |
| Actions with input | 100 | 35 | 15.8 |
| Events | 60 | 25 | 78.4 |
| `object` / `array` | 80 | 10 | 49.2 |

### Developer cost

| | Own | LLM | Measured |
|---|---|---|---|
| Gateway lines | 200 | 800 | 449 |
| Gateway hours | 2-3 (human), 0.25 (LLM) | 40 | 5.75 to 6 (estimated) |
| N\*, M = 3 | 22-33 (human), 3 (LLM) | 80 | 58 to 60 |

The author wrote own batches 2 and 3 after the earlier runs and after the LLM answer (`predictions.md`). The LLM did not have the message schema of protocol section 2.
