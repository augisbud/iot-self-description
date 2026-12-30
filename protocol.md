# Measurement protocol

v1, 2026-11-04. Tag: `protocol-v1`. Section 15 lists the changes after the pilot.

## 1. Hypotheses

| ID | Question | Hypothesis |
|---|---|---|
| RQ1 | Configuration complexity of each approach on each platform | **H1:** B and C on HA and openHAB have `ParamCrossContext` = 0 and only internal or freeChoice parameters, as Z has. For each function, A needs at least one parameter that the firmware defines. On Node-RED, B has no advantage over A, and C has an advantage. |
| RQ2 | Part of the work that we can use again on a second and third platform | **H2:** Portability depends on whether the target platform uses the description format, not on the format. B: high DP from HA to openHAB, low DP to Node-RED. C: high DP to all platforms. |
| RQ3 | Part of the device description that stays after integration, and part of public TDs that translates to HA MQTT Discovery with no loss | **H3:** Simple-type properties translate with no loss. Actions with input, events, and `object` / `array` properties lose information or do not translate. |
| RQ4 | Developer cost, and the number of devices after which C costs less than A | No hypothesis. We calculate it. |

**Control:** on HA, Z, B and C all use HA MQTT Discovery, so their P2 results must be equal. If they are not equal, the procedure has an error. We correct it and record the change in section 15.

Node-RED does not use HA MQTT Discovery, so B on Node-RED is the A procedure. Thus we know the B part of H1.3 and the Node-RED part of H2 for B before the measurement.

## 2. Approaches, devices, functions

| Approach | Path |
|---|---|
| Z | CC2531 -> Zigbee2MQTT -> MQTT. Node-RED uses `node-red-contrib-zigbee2mqtt`. |
| A | ESP32 publishes MQTT. Manual configuration on each platform. |
| B | A + HA MQTT Discovery messages from the ESP32 |
| C | ESP32 registers a TD in the gateway. The gateway publishes HA MQTT Discovery. Node-RED uses the Thingweb nodes. |

If a Node-RED package does not work, the failure is a result. Then Z uses the core MQTT nodes, and C uses a Node-RED flow generated from the TD. We mark these runs as fallback.

A, B and C use the same topics and payloads. Only the description layer changes. The topics and payloads follow the Zigbee2MQTT convention:

| Device | Topic | Direction | Payload |
|---|---|---|---|
| Sensor | `esp32/sensor` | ESP32 -> broker | `{"temperature": 20.5, "humidity": 57.1}` |
| Relay | `esp32/relay` | ESP32 -> broker | `{"state": "ON"}` or `{"state": "OFF"}` |
| Relay | `esp32/relay/set` | broker -> ESP32 | `{"state": "ON"}` or `{"state": "OFF"}` |

The sensor publishes every 10 s. The relay publishes its state when it connects and after each change. State messages do not use the retain flag. B and C publish HA MQTT Discovery in the same format as Zigbee2MQTT (`measurements/discovery-Z.txt`).

The TD of C describes each topic as one property of the type `object`. The fields of the payload are the fields of the object.

| Pair | Z | ESP32 | Functions |
|---|---|---|---|
| Sensor | HOBEIAN ZG-227Z (Zigbee model `TS0601`, manufacturer code `_TZE200_a8sdabtg`) | XIAO ESP32-C3 + SHT31-F | F1 temperature (read), F2 humidity (read) |
| Switch | IKEA TRETAKT | DevKit V1 + relay | F3 state (read), F4 on/off (write) |

Extra functions of a device (battery, link quality) are recorded but not compared.

A run is one device, one approach, one platform: `<approach>-<platform>-<device>`, for example `A-openhab-sensor`.

## 3. Stand

See `stand/README.md`. Versions are pinned in `stand/docker-compose.yml` and do not change during the measurements.

- Platforms reach the broker as `mosquitto:1883` on one bridge network. HA sees no mDNS or SSDP devices.
- The broker is anonymous.
- HA is HA Container. On HA OS, the Mosquitto add-on configures MQTT automatically, so the one-time cost can be lower.

## 4. Parts of a measurement

Each session starts from a reset stand (`stand/README.md`, "Reset the stand").

| Part | Content | Use |
|---|---|---|
| P0 | Platform onboarding (administrator, location, units). On openHAB, the administrator only (section 15). | Recorded once for each platform. Not compared. |
| P1 | Approach setup: MQTT integration, binding, node package, Zigbee2MQTT, gateway | One-time cost (RQ4) |
| P2 | Integration of one device | Main measurement (RQ1, RQ2) |

A session has P0, then P1, then P2. A Z or C session has P2 for the sensor, then P2 for the relay. An A or B session has P2 for one device (section 12). We record P0 in the first session on each platform, and P1 in the first session of each approach on each platform. Later sessions repeat P0 and P1 with no records.

Node-RED has no onboarding, so it has no P0.

The Zigbee2MQTT setup and the gateway setup do not depend on the platform. We do them one time and count them one time.

Node-RED configuration nodes (MQTT broker, Zigbee2MQTT server, dashboard base, page and group) are part of P1, also when we create them from the dialog of a P2 node.

In P1, we record the version of each add-on, binding and node package that we install.

## 5. Start and end of P2

Start: P0 and P1 are complete. The Zigbee device is in the CC2531 network and shows in Zigbee2MQTT. The ESP32 runs the firmware for the approach and publishes to the broker. Pairing and Wi-Fi setup are not part of the integration. We record the Zigbee pairing in `pair-Z`.

End: the user checked each function.

| Platform | Read | Write |
|---|---|---|
| HA | entity shows the value on the default dashboard, also on its Devices view | dashboard command changes the device |
| openHAB | item shows the value on the Overview page | item command from the Overview page changes the device |
| Node-RED | `@flowfuse/node-red-dashboard` widget shows each value | dashboard switch changes the device |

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
6. A function check is not an action. Examples: read a value, send a command from the dashboard or the Overview page.
7. P2 has only the actions that the device under test needs. For example, we do not accept an inbox entry for the Zigbee2MQTT bridge.
8. A dialog that the user closes with no value (for example "Skip and finish") is not an action.
9. An action that repairs an earlier error or has no effect is a correction. We log it with the prefix `correction:` and report the total with and without corrections.

`NumActions` = number of actions.

## 7. Context switches

A context switch is two consecutive actions on different containers [20b, III.A]. Distance = tree edges from the left container up to the nearest common ancestor. The distance is asymmetric. This is the definition in the complexity analyzer of [20b, IV.C.1]. [20b, III.A] and [20] use the shortest path between the two containers. `ContextSwitchSum` = sum of distances.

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

HA -> openHAB = 1. HA -> sensor firmware = 4. Sensor firmware -> HA = 3.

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

**List values (our adaptation of [20b]).** For [20b], an internal value is a value that the system produced earlier in the procedure. We also count a value that the platform offers in a list as internal, produced in the platform container.

Memory complexity [20] is not measured. The procedures are short, and `ParamCrossContext` covers values that move between contexts.

## 9. Other metrics

- **Configuration elements:** platform objects that an action creates or changes (HA entity or YAML block, openHAB thing, channel or item, Node-RED node). Objects that the platform creates with no action are not elements. We name them in the `note` column of `functions.csv`.
- **Lines of code** for each layer: 1 firmware, 2 message schema, 3 device description, 4 platform configuration, 5 adapter code (gateway, translator). No blank lines, no comment lines. We keep the diffs.
- **Clicks** from the screen recording. Secondary. [22, C4.1] counts clicks for a different task, an automation rule.
- **Time** from the first action to the end. Secondary, because of the learning effect. [22, C4.2] measures the time for the same automation rule task.
- **DP** = 1 - C_port / C_new [24]. C_port: work to make a working device work on a new platform. C_new: approach A on the new platform. Both use P2 only, as the sum of both devices. P1 is a one-time cost (RQ4). Calculated for `NumActions`, `ParamUseCount` and lines of code. The firmware is not included. The three cost measures are our choice.
  - In [24], the cost to redevelop is the cost to make the same unit again for the target. We use approach A as that cost. This is our adaptation.
  - With this definition, DP depends on the target platform only, not on the source platform. DP for A is 0.
  - DP uses the same counts as H1. H2 is not independent of H1.

## 10. Decision rules

| Item | True when |
|---|---|
| H1.1 | All B and C runs on HA and openHAB: `ParamCrossContext` = 0, and all sources are internal or freeChoice. |
| H1.2 | All A runs: each function has at least one parameter that the firmware container produced. |
| H1.3 | Node-RED: B >= A in `NumActions` and `ParamCrossContext`. C < A in both. |
| H2 | B: DP >= 0.8 HA -> openHAB, DP <= 0.2 to Node-RED. C: DP >= 0.8 to each platform. Each cost measure separately. |
| H3 | Corpus, description level (section 13): >= 90 % of simple-type properties with no loss. < 50 % of actions with input, events and `object` / `array` properties with no loss. |
| K1 | C: all functions of both ESP32 devices "works" on all platforms. |
| K2 | C on HA and openHAB: `ParamCrossContext` = 0, and all sources are internal or freeChoice, as in Z. |
| K3 | Moving a C integration to another platform changes neither the firmware nor the TD. |
| K4 | H3, first part (gold tier). |

A false hypothesis or criterion is a result. We report its cause.

## 11. Pilot

1. Commit `predictions.md` with the LLM answer for all runs and our batch 1.
2. Pilot run: `Z-ha-sensor`, with `P1-Z-z2m`, `P0-ha` and `P1-Z-ha`.
3. One revision of this protocol is allowed after the pilot. Changes go in section 15.
4. Tag `protocol-v1`. The session continues with `Z-ha-relay`. The pilot data stays in the results, marked as pilot.

The LLM query is sent before the pilot, for all runs. Our own predictions are written in three batches:

1. Z: P2, P1 and DP rows, before `P1-Z-z2m`
2. A and B: P2, P1 and DP rows, before the first A or B run
3. C: P2, P1 and DP rows, the TD corpus and the developer cost, before the first C run

Each batch is committed before its first run. Later batches can use what we learned in earlier runs. The thesis states this.

## 12. Order and second rater

Zigbee is available on one evening only, and C needs the gateway. Order: Z, then A and B, then C.

- Platforms: HA, openHAB, Node-RED for Z and B. Node-RED, openHAB, HA for A and C.
- A and B: A first for the sensor, B first for the relay. Each A or B session has one device. Session order:
  1. `A-nodered-sensor`, `A-openhab-sensor`, `A-ha-sensor`
  2. `B-ha-sensor`, `B-openhab-sensor`, `B-nodered-sensor`
  3. `B-ha-relay`, `B-openhab-relay`, `B-nodered-relay`
  4. `A-nodered-relay`, `A-openhab-relay`, `A-ha-relay`

A second rater counts actions, context switches and parameter sources again from the screen recordings, with this protocol only. We report the agreement for each metric.

## 13. TD corpus

Source: [w3c/wot-testing](https://github.com/w3c/wot-testing), commit `ceeed446f1775658d486db149b1129286a50c97a` (2026-10-25).

- **Include:** Thing Descriptions with at least one property, action or event. We do not include Thing Models.
- **Exclude:** TDs that `sdf-wot-converter` generated, duplicates (same title and same affordance names), and TDs that the Eclipse Thingweb validator rejects. We report the number for each cause.
- **Simple types:** `boolean`, `number`, `integer`, and `string` with `enum`. We report other properties (`string` with no `enum`, no type) separately.
- **Mapping table:** committed before the first corpus run. The translator uses only this table.
- **Flat objects:** an `object` property that has only simple-type fields becomes one HA entity for each field, with a value template for the field. We report these properties as a subgroup of the `object` group. H3 and its limits do not change.
- **Levels:** description and protocol. Description: HA MQTT Discovery can express the type, unit, limits, values and direction. Protocol: the TD has an MQTT form for the element. H3 uses the description level.
- **Check:** we classify a random sample of 30 TDs by hand and report the agreement with the translator. The seed of the sample is in the repository.

## 14. Records

For each run, in `measurements/<run>/`. P0 and P1 use `P0-<platform>` and `P1-<approach>-<platform>`. The one-time Zigbee2MQTT setup uses `P1-Z-z2m`, and the Zigbee pairing uses `pair-Z`. The `pair-Z` log has the extra container `device`. We do not use `pair-Z` in the metrics.

| File | Columns |
|---|---|
| `actions.csv` | `step,time,container,action,elements` |
| `parameters.csv` | `step,name,value,source,produced_in,adapted` |
| `functions.csv` | `function,status,note` |

The logs are written during the run, checked against the screen recording, and committed after the run. The recording shows the mouse clicks. Recordings stay outside the repository. The script `scripts/metrics.py` calculates the metrics from the logs and the tree.

We save the retained `homeassistant/#` messages one time for each of Z, B and C, in `measurements/discovery-<approach>.txt`.

A follows the official documentation. If a page gives more than one method, A uses the first method on the page. We record the URL and date of each page, and the method:

- HA: [MQTT Sensor](https://www.home-assistant.io/integrations/sensor.mqtt/), [MQTT Switch](https://www.home-assistant.io/integrations/switch.mqtt/)
- openHAB: [MQTT Binding](https://www.openhab.org/addons/bindings/mqtt/), [MQTT Things and Channels](https://www.openhab.org/addons/bindings/mqtt.generic/)
- Node-RED: [MQTT](https://cookbook.nodered.org/mqtt/)

## 15. Changes

| Date | Version | Change | Cause |
|---|---|---|---|
| 2026-11-04 | v0 | openHAB end: Overview page, not any Main UI page. | Same user-page level as the HA dashboard. |
| 2026-11-04 | v0 | Node-RED end: dashboard package, not debug and inject nodes. | Same user-page level on all platforms. |
| 2026-11-04 | v0 | DP uses the sum of both devices. | The earlier text did not give the unit. |
| 2026-11-04 | v0 | LLM query sent again with the new end conditions. | The first answer used the earlier end conditions. It stays in the git history. |
| 2026-11-04 | v1 | HA end includes the Devices view of the default dashboard. | Pilot: HA shows new devices there with no action. |
| 2026-11-04 | v1 | Action rules 8 and 9. | Pilot: "Skip and finish" dialog, and the Zigbee2MQTT frontend correction. |
| 2026-11-04 | v1 | `pair-Z` has the container `device` and is not in the metrics. | Pilot: the factory reset is on the device. |
| 2026-11-04 | after v1 | Deviation: `Z-openhab` and `Z-nodered` runs were in the same session as the HA runs, with no stand reset. openHAB and Node-RED were still at their start state. | Zigbee is available on one evening. |
| 2026-11-04 | after v1 | openHAB end is the Equipment tab of the Overview page, after a page reload. | The Overview tab stayed empty, and the Equipment tab needs a reload. |
| 2026-11-04 | after v1 | Deviation: we checked the logs of the Z runs against recording frames, one frame every 15 to 25 s. The second rater checks the full recordings. | Time. |
| 2026-11-04 | after v1 | Open question: `P1-Z-openhab` has a restart, and the Inbox entries appeared after it. The B session checks if the restart is necessary. | One run does not show the cause. |
| 2026-11-12 | after v1 | Section 2 gives the sensor the name that Zigbee2MQTT shows: HOBEIAN ZG-227Z. | `TS0601` is only the Zigbee model. |
| 2026-11-12 | after v1 | Section 8 marks the rule for list values as our adaptation. The rule did not change. | [20b] defines internal as produced earlier in the procedure. |
| 2026-11-12 | after v1 | Section 9 states that approach A as `C_new` is our adaptation. DP depends on the target platform only, and H2 is not independent of H1. The definition did not change. | [24] uses the cost to redevelop the same unit. |
| 2026-11-12 | after v1 | Section 9 does not cite [22, C4.1] and [22, C4.2] as the source of the click and time metrics. | [22] measures them for an automation rule, not for a device integration. |
| 2026-11-12 | after v1 | Section 1 states that we know the B result on Node-RED before the measurement. | Node-RED does not use HA MQTT Discovery. |
| 2026-11-12 | after v1 | Comparison with [22, Table 10]: C3.2 counts the steps to set up the system and add the sensor. We compare it with P0 + P1 + P2 of A for the sensor. | The earlier plan compared P2 only. |
| 2026-11-12 | after v1 | Deviation: `P0-openhab` has only the administrator. It has no location and no units (section 4). | Found in the log audit. |
| 2026-11-12 | after v1 | All later openHAB sessions repeat `P0-openhab` as logged: the administrator only. | Z on openHAB had this P0, and all approaches must start from the same state. |
| 2026-11-12 | after v1 | Correction of a log: the `unit` parameter of `Z-openhab-sensor` has the source freeChoice, not internal from Zigbee2MQTT. `ParamCrossContext` changes from 1 to 0, and `ParamSourceScore` from 0 to 1. | openHAB offered °F because `P0-openhab` set no units. The user selected °C. openHAB converts the value, so the two units are a free choice. |
| 2026-11-12 | after v1 | The message schema of section 2 stays. The TD of C describes each topic as one `object` property. | TD 1.1 has no term that points a property to one field of a payload. The [WoT MQTT Binding](https://w3c.github.io/wot-binding-templates/bindings/protocols/mqtt/) (read 2026-11-12) gives each affordance its own topic. A schema change after the tag makes A and C easier. |
| 2026-11-12 | after v1 | Section 13 adds the rule for flat objects and the subgroup in the corpus report. H3 and its limits do not change. | Our two devices have `object` properties, and H3 puts `object` properties in the group with loss. |
| 2026-11-12 | after v1 | On Node-RED, the nodes that C needs to get one field from the object are P2 actions. | The Thingweb nodes give the full property value. |
| 2026-11-15 | after v1 | The relay accepts only the JSON command payloads of section 2. The B discovery message gives them in `payload_on` and `payload_off`, and gives `state_on` and `state_off`. | Zigbee2MQTT sends `ON` with no JSON to its `/set` topic. Section 2 has one command payload, so A has one value to supply. |
| 2026-11-15 | after v1 | The relay publishes its state after each valid command, also when the state does not change. | A platform that did not get the first state message gets the state after the first command. |
| 2026-11-15 | after v1 | The B discovery messages have no `availability` field. | Section 2 has no availability topic. |
| 2026-11-12 | after v1 | Limit of the LLM prediction: the query did not give the message schema of section 2. The answer assumed a relay payload of `ON` / `OFF` with no JSON. | Found in the audit. The query is not sent again. |
| 2026-11-16 | after v1 | Deviation: A on Node-RED uses `@flowfuse/node-red-dashboard` 1.37.0. Z used 1.35.0. | The palette manager installs only the latest version. |
| 2026-11-16 | after v1 | The answer to the Node-RED dialog "Enable Update Notifications" is not an action. | The dialog is not part of an approach, and Node-RED has no P0. |
| 2026-11-16 | after v1 | In a dialog with more than one page, each page that the user submits is one action. A menu item that only opens a page is not an action. A menu item that saves the configuration is an action. | The HA dialog for an MQTT device has a page for each group of fields. `P0-ha` counts pages in the same way. |
| 2026-11-16 | after v1 | A on HA uses the first method of the MQTT Sensor page (read 2026-11-16): an MQTT device added in the UI, not YAML. | Section 14: A uses the first method on the page. |
| 2026-11-16 | after v1 | Answer to the open question of 2026-11-04, from `B-openhab-sensor`: the Inbox entry shows with no restart, 2 minutes after the installation of the Home Assistant binding. To accept the entry gave the error Conflict six times, four before a restart of openHAB and two in the first minute after it. It worked 3 minutes after the restart. The log of openHAB shows "No binding found that supports creating a thing of type homeassistant:device". The run does not show if the restart was necessary. A later openHAB session waits 5 minutes with no restart. | The binding starts slowly on the Pi. |
| 2026-11-16 | after v1 | Second check of the restart question, from `B-openhab-relay`: the Inbox entry shows with no restart, 2 minutes after the installation of the Home Assistant binding. To accept the entry gave the error Conflict 2 minutes and 6 minutes after the installation, with no restart. After a restart of openHAB it gave Conflict two times more, and it worked 3 minutes after the restart. A page reload did not remove the error. In both B sessions the entry was accepted only after a restart, so the restart is a P1 action of B and C on openHAB. | 6 minutes with no restart was not sufficient. |
| 2026-11-24 | after v1 | Approach C: the gateway does not change the state messages. The relay state stays without the retain flag, as in A and B. Until the first command, HA and Node-RED show no relay state. | C stays comparable with B. |
| 2026-11-24 | after v1 | The mapping table is `gateway/mapping.md`, written before the first corpus run and before the C runs. The gateway is the Compose service `gateway` (profile `gateway`). Its start, `docker compose --profile gateway up -d`, is the P1 action of the gateway. The reset also deletes `stand/gateway/data`. | Section 13 requires the table before the corpus run. The gateway keeps the registered TDs in this folder. |
| 2026-11-24 | after v1 | Node-RED in C uses `@thingweb/node-red-node-wot` 1.2.4 (2024-07-31, node-wot 0.8.14). This version reads the MQTT topic from the path of `href`. Our TDs give the topic in the path and in `mqv:filter` or `mqv:topic`. | The W3C MQTT binding template puts the topic only in `mqv:filter` or `mqv:topic`. |
| 2026-11-24 | after v1 | Node-RED in C: the consumed-thing config node of the Thingweb nodes holds the TD URL of one device. It is a P2 action of that device, not P1. Shared config nodes (broker, dashboard) stay in P1. | The consumed-thing node is work for each device. Break-even depends on the work for each device. |
| 2026-11-24 | after v1 | The first `C-nodered` session stopped in P2 of the sensor. The Fetch button of the Thingweb consumed-thing node reads the TD with a request from the browser. The gateway sent no CORS header, so the browser blocked the response with no error on the page. We added `Access-Control-Allow-Origin: *` to the gateway (developer cost) and started the session again from the reset. The first attempt has no recording and no log. It is not a run. | A defect of the instrument, found in the run. |
| 2026-11-24 | after v1 | Corpus run (`corpus/run.py`). Validator: `@thing-description-playground/core` 1.4.0, the latest release of the Thingweb Playground validator. A TD is excluded if the JSON or JSON Schema check fails. The JSON-LD check is off. Duplicates are removed before validation. A TD candidate has a TD context and one or more affordances. The sdf-wot-converter folder has only Thing Models, so this cause removes 0 TDs. H3 reports the second group in total and for each group. | Section 13 names the validator, but not its version or checks. The JSON-LD check loads remote contexts, so its result can change with the network. |
| 2026-11-25 | after v1 | An LLM agent did the sample check of section 13, not a person. It classified the 264 affordances of the sample on 2026-11-25. The model was Claude Opus 5.5. The agent was blind: it got only `gateway/mapping.md`, the TD files and the sample with no translator result. Agreement 263/264, Cohen's kappa 0.991 (`corpus/results/check.md`). The one disagreement is a `const` in event data: section 1 of the mapping puts `const` in the values aspect, but section 5 names only `enum`. The rater marked five other gaps in the table. Both raters read them the same way. The gaps are `enums`, a schema on the action or event itself, `uriVariables`, nested `readOnly`, and plain `string` fields in a flat object. Agreement does not show that these readings are correct. The user kept the translator result for the disagreement (2026-11-25): section 1 puts `const` in the values aspect, so the result is partial. A second person can do the check again with the same inputs. We did not change the translator. | Validity limit: the rater is not independent of the author's tools, and both raters use the same table. |
| 2026-11-25 | after v1 | Log correction in `P1-Z-ha`: we removed the parameter `port` 1883. The recording `P1-pair-Z-ha-sensor.mov` (about 21:34) shows that the MQTT form opens with the port 1883 already in the field. The user typed only the broker. `ParamUseCount` of `P1-Z-ha` changes from 3 to 2. | Same rule as `P1-A-ha`: a prefilled value that the user does not change is not a parameter. |
| 2026-11-29 | after v1 | TD writing time t: the LLM wrote both `td.h` files in the 15 minutes of LLM work of 2026-11-24. The same work made the translator and the gateway (the user, 2026-11-29). So H includes the TDs of our two devices, and the break-even in time uses t = 0 (`results/cost.md`). | For a new device, t is not measured. The N\* values are lower limits. |
| 2026-11-29 | after v1 | `gateway/mapping.md` has a new section 9. It gives the reading of the translator for five cases that sections 1 to 8 do not settle. The blind check found them (row of 2026-11-25). `corpus/sensitivity.py` runs the corpus again with the other reading of each case (`corpus/results/sensitivity.md`). The simple-type share stays below 90 % in each reading (83.4 % to 85.1 %). Reading 5 allows plain `string` fields in a flat object. It moves the second group in total from 45.1 % to 53.8 %. It moves the `object` / `array` group from 49.2 % to 66.0 %. We did not change the translator. | The first part of H3 is false in each reading. The second part depends on reading 5. |
| 2026-11-29 | after v1 | Resources on the Pi (platinum tier): five samples of `docker stats` for CPU, 1 minute apart. The memory cgroup of the Pi kernel is off, so the memory is the sum of the process RSS from `docker top` (`results/context.md`). The stand was idle and not reset. Run 1 (2026-11-29) had the gateway and no Zigbee2MQTT. Run 2 (2026-11-30) also had the CC2531 and Zigbee2MQTT. Its container was made again, because it pointed to the network from before the reset. | `docker stats` shows 0 B for memory. RSS values are upper limits. |
| 2026-12-08 | after v1 | Deviation: no second rater counted the actions (section 12). | Decided after the runs. The paper gives it as a limit. |
| 2026-12-30 | after v1 | Deviation: no recording covers 21:37 to 21:44 on 2026-11-04, between two Z runs. | Found when we compared the logs with the recordings. |

## References

- [20] A. B. Brown, A. Keller, J. L. Hellerstein. A model of configuration complexity and its application to a change management system. IM 2005, pp. 631-644. DOI 10.1109/INM.2005.1440836
- [20b] A. Keller, A. B. Brown, J. L. Hellerstein. A configuration complexity model and its application to a change management system. IEEE TNSM 4(1), 2007, pp. 13-27. DOI 10.1109/TNSM.2007.030102
- [22] B. Setz et al. A Comparison of Open-Source Home Automation Systems. IEEE Access 9, 2021, pp. 167332-167352. DOI 10.1109/ACCESS.2021.3136025
- [24] J. D. Mooney. Bringing Portability to the Software Process. West Virginia University, TR 97-1, 1997.
