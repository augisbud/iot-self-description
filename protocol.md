# Measurement protocol

v0, 2026-10-25. Becomes v1 with the tag `protocol-v1` after the pilot (section 11).

## 1. Hypotheses

| ID | Question | Hypothesis |
|---|---|---|
| RQ1 | Configuration complexity of each approach on each platform | **H1:** B and C on HA and openHAB have `ParamCrossContext` = 0, as Z has. A needs at least one cross-context parameter for each function. On Node-RED, B has no advantage over A, and C has an advantage. |
| RQ2 | Part of the work that we can use again on a second and third platform | **H2:** Portability depends on whether the target platform uses the description format, not on the format. B: high DP from HA to openHAB, low DP to Node-RED. C: high DP to all platforms. |
| RQ3 | Part of the device description that stays after integration, and part of public TDs that translates to HA MQTT Discovery with no loss | **H3:** Simple-type properties translate with no loss. Actions with input, events, and `object` / `array` properties lose information or do not translate. |
| RQ4 | Developer cost, and the number of devices after which C costs less than A | No hypothesis. We calculate it. |

**Control:** on HA, Z, B and C all use HA MQTT Discovery, so their P2 results must be equal. If they are not equal, the procedure has an error. We correct it and record the change in section 14.

## 2. Approaches, devices, functions

| Approach | Path |
|---|---|
| Z | CC2531 → Zigbee2MQTT → MQTT |
| A | ESP32 publishes MQTT. Manual configuration on each platform. |
| B | A + HA MQTT Discovery messages from the ESP32 |
| C | ESP32 registers a TD in the gateway. The gateway publishes HA MQTT Discovery. Node-RED uses the Thingweb nodes. |

A, B and C use the same topics and payloads. Only the description layer changes.

| Pair | Z | ESP32 | Functions |
|---|---|---|---|
| Sensor | Tuya TS0601 `_TZE200_a8sdabtg` | XIAO ESP32-C3 + SHT31-F | F1 temperature (read), F2 humidity (read) |
| Switch | IKEA TRETAKT | DevKit V1 + relay | F3 state (read), F4 on/off (write) |

Extra functions of a device (battery, link quality) are recorded but not compared.

A run is one device, one approach, one platform: `<approach>-<platform>-<device>`, for example `A-openhab-sensor`.

## 3. Stand

See `stand/README.md`. Versions are pinned in `stand/docker-compose.yml` and do not change during the measurements.

- Platforms reach the broker as `mosquitto:1883` on one bridge network. HA sees no mDNS or SSDP devices.
- The broker is anonymous.
- HA is HA Container. On HA OS, the Mosquitto add-on configures MQTT automatically, so the one-time cost can be lower.

## 4. Parts of a measurement

Each approach on each platform starts from a reset stand (`stand/README.md`, "Reset the stand").

| Part | Content | Use |
|---|---|---|
| P0 | Platform onboarding (administrator, location, units) | Recorded once for each platform. Not compared. |
| P1 | Approach setup: MQTT integration, binding, node package, Zigbee2MQTT, gateway | One-time cost (RQ4) |
| P2 | Integration of one device | Main measurement (RQ1, RQ2) |

Order: P0, P1, P2 sensor, P2 relay.

## 5. Start and end of P2

Start: P0 and P1 are complete. The Zigbee device is in the CC2531 network and shows in Zigbee2MQTT. The ESP32 runs the firmware for the approach and publishes to the broker. Pairing and Wi-Fi setup are not part of the integration.

End: the user checked each function.

| Platform | Read | Write |
|---|---|---|
| HA | entity shows the value on the default dashboard | dashboard command changes the device |
| openHAB | item shows the value in Main UI | item command from Main UI changes the device |
| Node-RED | debug node shows each value | inject node command changes the device |

We compare values with the serial monitor (ESP32) or the Zigbee2MQTT web interface (Zigbee). We check commands on the relay LED or the plug LED.

Function status: **works** (no manual correction), **partly** (limit or manual correction, recorded), **lost**.

## 6. Actions

Source: [20], [20b]. If the two papers differ, [20b] applies.

An action is one change to one configuration control or one call of one configuration method:

- create, change or delete an object: entity, thing, channel, item, node, wire, YAML block
- accept a discovered device or an inbox entry
- install an add-on, binding or node package
- restart, reload, or Node-RED Deploy
- change the firmware and upload it

Rules:

1. Clicks, key presses and menu navigation are not actions.
2. The same change in the GUI or in a file is the same action [20, 2.2].
3. One submitted dialog is one action. Each field in it is a parameter.
4. Reading documentation is not an action.
5. Things the system does automatically are not actions.

`NumActions` = number of actions.

## 7. Context switches

A context switch is two consecutive actions on different containers [20b, III.A]. Distance = tree edges from the left container up to the nearest common ancestor [20b, IV.C]. The distance is asymmetric. [20] uses the shortest path instead. `ContextSwitchSum` = sum of distances.

```text
(root)
├── Raspberry Pi
│   └── OS (shell)
│       └── Docker
│           ├── Mosquitto
│           ├── Zigbee2MQTT
│           ├── gateway
│           ├── Home Assistant
│           ├── openHAB
│           └── Node-RED
└── Laptop
    └── IDE (PlatformIO)
        ├── firmware: sensor
        └── firmware: relay
```

HA → openHAB = 1. HA → sensor firmware = 4. Sensor firmware → HA = 3.

## 8. Parameters

A parameter is a value that the user supplies to an action [20b, IV.B.3].

| Score | Source | Meaning |
|---|---|---|
| 0 | internal | an earlier action produced it |
| 1 | freeChoice | any value, for example a name |
| 2 | documentationDirect | taken directly from the documentation |
| 3 | documentationAdapted | adapted from a documentation example |
| 4 | bestPractice | clear to an experienced administrator |
| 5 | environmentFixed | set by the environment, for example a server port |
| 6 | environmentConstrainedChoice | limited by the environment to a set, for example a legal host name |

For internal parameters, we also record the producing container and whether the user adapts the format (1 or 0). Example: `temperature` becomes `{{ value_json.temperature }}`.

| Metric | Value |
|---|---|
| `ParamCount` | different parameters |
| `ParamUseCount` | uses of parameters |
| `ParamSourceScore` | sum of source scores |
| `ParamCrossContext` | sum of distances from producing to consuming container, internal parameters only |
| `ParamAdaptCount` | adapted internal parameters |

**Firmware values (our adaptation of [20b]).** [20b] counts a parameter as internal only if an action in the same procedure produced it. The firmware exists before P2. We count values that the firmware defines (topics, payload fields) as internal, produced in the firmware container. Without this rule, A always has `ParamCrossContext` = 0.

A value that the platform offers in a list is internal, produced in the platform container.

Memory complexity [20] is not measured. The procedures are short, and `ParamCrossContext` covers values that move between contexts.

## 9. Other metrics

- **Configuration elements:** platform objects created or changed (HA entity or YAML block, openHAB thing, channel or item, Node-RED node).
- **Lines of code** for each layer: 1 firmware, 2 message schema, 3 device description, 4 platform configuration, 5 adapter code (gateway, translator). No blank lines, no comment lines. We keep the diffs.
- **Clicks** from the screen recording [22, C4.1]. Secondary.
- **Time** from the first action to the end [22, C4.2]. Secondary, because of the learning effect.
- **DP** = 1 − C_port / C_new [24]. C_port: work to make a working device work on a new platform. C_new: approach A on the new platform. Calculated for `NumActions`, `ParamUseCount` and lines of code. The firmware is not included. The three cost measures are our choice.

## 10. Decision rules

| Item | True when |
|---|---|
| H1.1 | All B and C runs on HA and openHAB: `ParamCrossContext` = 0, and all sources are internal or freeChoice. |
| H1.2 | All A runs: cross-context parameters ≥ number of functions. |
| H1.3 | Node-RED: B ≥ A in `NumActions` and `ParamCrossContext`. C < A in both. |
| H2 | B: DP ≥ 0.8 HA → openHAB, DP ≤ 0.2 to Node-RED. C: DP ≥ 0.8 to each platform. Each cost measure separately. |
| H3 | Corpus: ≥ 90 % of simple-type properties with no loss. < 50 % of actions with input, events and `object` / `array` properties with no loss. |
| K1 | C: all functions of both ESP32 devices "works" on all platforms. |
| K2 | C on HA and openHAB: `ParamCrossContext` = 0, only freeChoice parameters, as Z. |
| K3 | Moving a C integration to another platform changes neither the firmware nor the TD. |
| K4 | H3, first part (gold tier). |

A false hypothesis or criterion is a result. We report its cause.

## 11. Pilot

1. Commit `predictions.md`.
2. Pilot run: `Z-ha-sensor`, with P0 and P1 on HA.
3. One revision of this protocol is allowed after the pilot. Changes go in section 14.
4. Tag `protocol-v1`. The pilot data stays in the results, marked as pilot.

## 12. Order and second rater

Zigbee is available on one evening only, and C needs the gateway. Order: Z, then A and B, then C.

- A and B: A first for the sensor, B first for the relay.
- Platforms: HA, openHAB, Node-RED for Z and B. Node-RED, openHAB, HA for A and C.

A second rater counts actions, context switches and parameter sources again from the screen recordings, with this protocol only. We report the agreement for each metric.

## 13. Records

For each run, in `measurements/<run>/`:

| File | Columns |
|---|---|
| `actions.csv` | `step,time,container,action,elements` |
| `parameters.csv` | `step,name,value,source,produced_in,adapted` |
| `functions.csv` | `function,status,note` |

The logs are written during the run, checked against the OBS screen recording, and committed after the run. Recordings stay outside the repository. A script calculates the metrics from the logs and the tree.

A follows the official documentation. We record the URL and date of each page:

- HA: [MQTT Sensor](https://www.home-assistant.io/integrations/sensor.mqtt/), [MQTT Switch](https://www.home-assistant.io/integrations/switch.mqtt/)
- openHAB: [MQTT Binding](https://www.openhab.org/addons/bindings/mqtt/), [MQTT Things and Channels](https://www.openhab.org/addons/bindings/mqtt.generic/)
- Node-RED: [MQTT](https://cookbook.nodered.org/mqtt/)

## 14. Changes

| Date | Version | Change | Cause |
|---|---|---|---|
| | | | |

## References

- [20] A. B. Brown, A. Keller, J. L. Hellerstein. A model of configuration complexity and its application to a change management system. IM 2005, pp. 631–644. DOI 10.1109/INM.2005.1440836
- [20b] A. Keller, A. B. Brown, J. L. Hellerstein. A configuration complexity model and its application to a change management system. IEEE TNSM 4(1), 2007, pp. 13–27. DOI 10.1109/TNSM.2007.030102
- [22] B. Setz et al. A Comparison of Open-Source Home Automation Systems. IEEE Access 9, 2021, pp. 167332–167352. DOI 10.1109/ACCESS.2021.3136025
- [24] J. D. Mooney. Bringing Portability to the Software Process. West Virginia University, TR 97-1, 1997.
