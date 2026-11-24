# Predictions

Metric and run names are from `protocol.md`.

## 1. Own predictions

Written in batches, each committed before its runs (`protocol.md`, section 11).

| Batch | Rows | Date |
|---|---|---|
| 1 | Z (P2, P1, DP) | 2026-11-04 |
| 2 | A, B (P2, P1, DP) | 2026-11-16 |
| 3 | C (P2, P1, DP), TD corpus, developer cost | 2026-11-24 |

### P2: device integration

| Run | NumActions | ContextSwitchSum | ParamUseCount | ParamCrossContext | ParamAdaptCount | Elements | Functions |
|---|---|---|---|---|---|---|---|
| Z-ha-sensor | 1 | 0 | 1 | 0 | 0 | 1 | 2 |
| Z-ha-relay | 1 | 0 | 1 | 0 | 0 | 1 | 2 |
| Z-openhab-sensor | 2-3 | 0 | 1 | 0 | 0 | 2-3 | 2 |
| Z-openhab-relay | 2-3 | 0 | 1 | 0 | 0 | 2-3 | 2 |
| Z-nodered-sensor | 8 | 0 | 6 | 3 | 2 | 4 | 2 |
| Z-nodered-relay | 9 | 0 | 7 | 3 | 1 | 5 | 2 |
| A-ha-sensor | 6 | 0 | 10 | 6 | 0 | 4 | 2 |
| A-ha-relay | 6 | 0 | 10 | 6 | 0 | 4 | 2 |
| A-openhab-sensor | 6 | 0 | 12 | 6 | 0 | 6 | 2 |
| A-openhab-relay | 6 | 0 | 12 | 6 | 0 | 6 | 2 |
| A-nodered-sensor | 7 | 0 | 6 | 6 | 0 | 4 | 2 |
| A-nodered-relay | 7 | 0 | 4 | 6 | 0 | 4 | 2 |
| B-ha-sensor | 2 | 0 | 2 | 0 | 0 | 2 | 2 |
| B-ha-relay | 1 | 0 | 1 | 0 | 0 | 1 | 2 |
| B-openhab-sensor | 2 | 0 | 4 | 0 | 0 | 4 | 2 |
| B-openhab-relay | 2 | 0 | 2 | 0 | 0 | 3 | 2 |
| B-nodered-sensor | 7 | 0 | 8 | 0 | 0 | 4 | 2 |
| B-nodered-relay | 7 | 0 | 10 | 2 | 0 | 4 | 2 |
| C-ha-sensor | 0 | 0 | 0 | 0 | 0 | 0 | 2 |
| C-ha-relay | 0 | 0 | 0 | 0 | 0 | 0 | 2 |
| C-openhab-sensor | 2 | 0 | 4 | 0 | 0 | 4 | 2 |
| C-openhab-relay | 2 | 0 | 3 | 0 | 0 | 3 | 2 |
| C-nodered-sensor | 6 | 0 | 3 | 0 | 0 | 3 | 2 |
| C-nodered-relay | 5 | 0 | 3 | 0 | 0 | 3 | 2 |

### P1: approach setup (NumActions)

| | Zigbee2MQTT or gateway | HA | openHAB | Node-RED |
|---|---|---|---|---|
| Z | 3 | 2 | 2 | 3 |
| A | - | 1 | 4 | 4 |
| B | - | 1 | 4 | 4 |
| C | 1 | 1 | 4 | 4 |

### DP (NumActions)

| | HA -> openHAB | HA -> Node-RED | openHAB -> Node-RED |
|---|---|---|---|
| Z | 0.63-0.75 | 0 | 0 |
| A | 0 | 0 | 0 |
| B | 0.67 | 0 | 0 |
| C | 0.43 | 0.15 | 0.15 |

### TD corpus (% with no loss)

| Simple-type properties | Actions with input | Events | `object` / `array` properties |
|---|---|---|---|
| 80 | 100 | 60 | 80 |

### Developer cost

| Gateway LOC | Gateway hours | Break-even N, M = 1 | M = 2 | M = 3 |
|---|---|---|---|---|
| 200 | 2-3 (human), 0.25 (LLM) | 30-45 (human), 4 (LLM) | 19-28, 3 | 22-33, 3 |

### Notes

Batch 1:

- `Z-ha`: one "add to dashboard" for each device. Source: my experience with a vacuum in HA.
- `Z-openhab`: the first answer was 8 actions with manual things, channels, items and a sitemap. I changed it to 2-3 actions (accept the Inbox entry, add to Overview) after an LLM told me that openHAB can read HA MQTT Discovery. The other values follow from these actions.
- `Z-nodered`: `mqtt in`, JSON parse, one dashboard node for each value, one Deploy.
- P1 Node-RED: two packages and the broker. No separate dashboard page or group.
- DP: sum of both devices. `C_port`: 4-6 to openHAB, 17 to Node-RED. `C_new`: my estimate for A, 16 on openHAB, 17 on Node-RED.

Batch 2 (written after the Z runs and the LLM answer):

- `A-nodered`: one `in` node and one dashboard node for each value, one Deploy. Sensor: broker and topic in each `in` node, the unit in each text node. Relay: one `in` node, one `out` node, two dashboard nodes with no values.
- `A-openhab`: one thing, one item and one sitemap entry for each value. Thing: broker, topic. Item: thing. Sitemap entry: item, title, unit. The relay is the same.
- `A-ha`: for each value, create an entity, attach it to MQTT (broker, topic, entity) and show it in the view. I have not done this in HA before. The relay is the same.
- A: I copy each topic as it is, so `ParamAdaptCount` is 0.
- `B-ha`: the device shows in HA with its units. One overview entry for each entity.
- `B-openhab`, `B-nodered`: equal to the measured Z runs.
- Functions: the firmware passes the bench check first.
- P1: equal to the measured Z setup on each platform.
- DP: calculated from the P2 rows, sum of both devices. `C_port` for B: 4 to openHAB, 14 to Node-RED. `C_new`: 12 on openHAB, 14 on Node-RED.

Batch 3 (written after the Z, A and B runs):

- `C-ha`, `C-openhab`: equal to the measured B runs. On openHAB, the failed approvals are not included, because the restart is in P1.
- `C-nodered-sensor`: one thing node, one text node for each value, a wire to each, one Deploy. Parameters: the device in the thing node (from a list) and a title in each text node. I assume that the thing node needs no property choice and the text nodes need no field or unit.
- `C-nodered-relay`: as the sensor, with one thing node for the state, one for the command, and one switch node between them.
- The translator is not in P2. Its cost is in P1 (gateway) and in the developer cost.
- P1 gateway: one `docker compose` command, if the gateway works. P1 Node-RED: the dashboard package, the broker config node, the Thingweb package, and the URL of the TD.
- Corpus: I expect that most `object` and `array` properties contain simple types, so I give them the same value as simple types. Events: the HA `event` entity needs a list of event types, and HA cannot keep the unit or limits of the event data.
- DP: calculated from the P2 rows, sum of both devices. `C_new` is the measured A: 7 actions on openHAB, 13 on Node-RED.
- Gateway hours: 2-3 h for a human developer, 15 min with an LLM. The gateway is written with an LLM.
- Break-even: in hours, smallest N at which C costs less than A. Platforms are added in the order HA, openHAB, Node-RED. A is the measured time per device (HA 4, openHAB 3.5, Node-RED 1 min). C is my estimate: HA 0, openHAB 1, Node-RED 2 min. Gateway 2-3 h (human) or 15 min (LLM).

## 2. LLM query

Model: Claude Opus 5.5, medium effort
Interface: claude.ai, incognito chat
Date: 2026-11-04 (second query, `protocol.md`, section 15)
Web search: used by the model

One query in a new chat, no memory, no project files. The answer is copied without changes.

### Query

```text
I'm integrating four devices into three home automation platforms and measuring the effort. Predict the results. Put a number or status in every cell, even if you're unsure.

Stand: Raspberry Pi 4B, Docker Compose. Mosquitto 2.1.2 (anonymous, reached as mosquitto:1883 on a bridge network), Home Assistant Container 2026.10.2, openHAB 5.2.3, Node-RED 5.0.8, Zigbee2MQTT 2.14.2 with a CC2531.

Devices:
- Zigbee: Tuya TS0601 temperature/humidity sensor, IKEA TRETAKT on/off plug
- ESP32: ESP32-C3 + SHT31 sensor, ESP32 + relay (Wi-Fi, MQTT, own firmware)

Functions: F1 temperature, F2 humidity (sensor); F3 state, F4 on/off command (plug/relay).

Approaches:
- Z: Zigbee devices through Zigbee2MQTT
- A: ESP32 publishes plain MQTT, each platform configured by hand from the official docs
- B: same firmware, also publishes Home Assistant MQTT Discovery
- C: same firmware registers a W3C WoT Thing Description (MQTT binding) with a small custom gateway, which publishes HA MQTT Discovery. Node-RED uses @thingweb/node-red-node-wot.

Each platform starts fresh. P1 = one-time setup of an approach on a platform (MQTT integration, binding, node package). P2 = integrating one device after P1, until every function works and is checked. A function works when the user sees the value and sends the command on the user page of the platform: the default dashboard in HA, the Overview page in openHAB, @flowfuse/node-red-dashboard in Node-RED. The dashboard package and its base, page and group nodes are P1.

Metrics (Keller, Brown, Hellerstein, configuration complexity model, IEEE TNSM 2007):
- NumActions: one change to a configuration control or one configuration method call (create an entity/thing/channel/item/node/wire, accept a discovered device, install a package, restart, deploy). Clicks don't count.
- ContextSwitchSum: a switch is two consecutive actions in different containers; distance = edges from the container left up to the nearest common ancestor. Tree: root > Pi > OS > Docker > {Mosquitto, Zigbee2MQTT, gateway, HA, openHAB, Node-RED}; root > laptop > IDE > {sensor firmware, relay firmware}.
- ParamUseCount: values the user types or selects.
- ParamCrossContext: for each value defined in another container (e.g. a topic from the firmware typed into a platform), add the context distance. Firmware values count as defined in the firmware container.
- ParamAdaptCount: such values the user has to rewrite in another format (e.g. a JSON field as a template).
- Elements: platform objects created or changed.
- Function status: works / partly (limit or manual fix) / lost.
- DP (Mooney) = 1 - C_port / C_new, where C_port is the work to get an already working device onto a second platform and C_new is approach A's work on that platform. Cost = NumActions.

Questions:
1. For every approach, platform and device (24 rows): NumActions, ContextSwitchSum, ParamUseCount, ParamCrossContext, ParamAdaptCount, elements, and status of each function in P2.
2. NumActions in P1 for every approach and platform.
3. DP for every approach: HA → openHAB, HA → Node-RED, openHAB → Node-RED.
4. For the public TDs in the W3C wot-testing repo, the % translated to HA MQTT Discovery with no loss: simple-type properties, actions with input, events, object/array properties.
5. Lines of code and hours for the gateway and translator. Smallest number of devices where C takes less developer work than A, for 1, 2 and 3 platforms.
6. One sentence of reasoning per prediction.
```

### Answer

```text
I'll check two facts that could change whole rows of the results, then give the predictions.

Two facts from the sources change the results. CC2530/CC2531 adapters are listed as obsolete and no longer recommended as a coordinator, but they are still supported, so with two devices the Z rows stay "works". In node-red-node-wot, the supported binding types are http, coap and mqtt, each with its own available and unavailable functions. Over MQTT, read property and invoke action are not available, while observe property, write property and subscribe event are. The package also has a menu that creates a WoT consumer flow that opens as a Dashboard 2.0 UI.

**Assumptions** (they drive the numbers):
- The ESP32-C3 publishes JSON `{"temperature":…,"humidity":…}` on one topic.
- The relay publishes `ON`/`OFF` on a state topic and listens on a `/set` topic.
- The TD models the relay as an observable, writable boolean property, not an action.
- Zigbee pairing (permit join and rename in Zigbee2MQTT) is counted in P2, but not in porting.
- Each openHAB item created counts as one action (equipment group plus points).
- HA's auto-generated dashboard and openHAB's semantic Overview show new objects without further actions.

Context distances: container to container on the Pi = 1; firmware to platform = 3 (firmware > IDE > laptop > root).

## Q1 + Q6: P2 per device

Act = NumActions, CS = ContextSwitchSum, PU = ParamUseCount, PCC = ParamCrossContext, PAC = ParamAdaptCount, El = elements. The two function columns are F1/F2 for sensors and F3/F4 for plug or relay.

| # | Appr. | Platform | Device | Act | CS | PU | PCC | PAC | El | F1/F3 | F2/F4 | Reasoning |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Z | HA | TS0601 | 2 | 0 | 1 | 0 | 0 | 5 | works | works | Permit join and rename happen in Z2M, and Z2M's discovery creates the device and entities in HA. |
| 2 | Z | HA | TRETAKT | 2 | 0 | 1 | 0 | 0 | 5 | works | works | Same path; the switch entity appears on the default dashboard automatically. |
| 3 | Z | openHAB | TS0601 | 6 | 1 | 7 | 0 | 0 | 4 | works | works | The HA-discovery thing lands in the Inbox, then "Add equipment to model" creates 3 items. |
| 4 | Z | openHAB | TRETAKT | 5 | 1 | 5 | 0 | 0 | 3 | works | works | Same, with 2 items; openHAB renders Z2M's Jinja value templates through Jinjava. |
| 5 | Z | Node-RED | TS0601 | 12 | 1 | 12 | 3 | 2 | 9 | works | works | mqtt-in (JSON), two change nodes, two gauges, wires and deploy; the Z2M field names become `msg.payload.*` paths. |
| 6 | Z | Node-RED | TRETAKT | 10 | 1 | 11 | 5 | 2 | 7 | works | works | mqtt-in, change, ui-switch and mqtt-out to `…/set/state`; ON/OFF and the topics come from Z2M. |
| 7 | A | HA | ESP32-C3 | 3 | 0 | 14 | 12 | 2 | 2 | works | works | Two YAML sensors, each with a topic and a `value_json` template, then a YAML reload. |
| 8 | A | HA | Relay | 2 | 0 | 6 | 12 | 0 | 1 | works | works | One YAML switch; four firmware values (2 topics, 2 payloads) at distance 3 each. |
| 9 | A | openHAB | ESP32-C3 | 6 | 0 | 18 | 12 | 2 | 6 | works | works | Generic MQTT Thing, two channels with JSONPATH and units, and three semantic items. |
| 10 | A | openHAB | Relay | 4 | 0 | 13 | 12 | 0 | 4 | works | works | Thing, one on/off channel and two items. |
| 11 | A | Node-RED | ESP32-C3 | 10 | 0 | 11 | 9 | 2 | 9 | works | works | Same flow shape as row 5, with firmware topics instead. |
| 12 | A | Node-RED | Relay | 6 | 0 | 8 | 12 | 0 | 5 | works | works | No change node is needed because the payload is plain; ui-switch passthrough must stay off to avoid an echo loop. |
| 13 | B | HA | ESP32-C3 | 0 | 0 | 0 | 0 | 0 | 3 | works | works | HA adds discovered MQTT devices automatically. |
| 14 | B | HA | Relay | 0 | 0 | 0 | 0 | 0 | 2 | works | works | Same. |
| 15 | B | openHAB | ESP32-C3 | 4 | 0 | 6 | 0 | 0 | 4 | works | works | Accept from the Inbox, then add 3 items to the model. |
| 16 | B | openHAB | Relay | 3 | 0 | 4 | 0 | 0 | 3 | works | works | Accept, then add 2 items. |
| 17 | B | Node-RED | ESP32-C3 | 10 | 0 | 11 | 9 | 2 | 9 | works | works | Node-RED does not consume HA discovery, so this equals A. |
| 18 | B | Node-RED | Relay | 6 | 0 | 8 | 12 | 0 | 5 | works | works | Equals A. |
| 19 | C | HA | ESP32-C3 | 0 | 0 | 0 | 0 | 0 | 3 | works | works | The gateway's discovery output is the same as B's for simple numeric properties. |
| 20 | C | HA | Relay | 0 | 0 | 0 | 0 | 0 | 2 | works | works | A writable boolean maps cleanly to `switch`. |
| 21 | C | openHAB | ESP32-C3 | 4 | 0 | 6 | 0 | 0 | 4 | works | works | Same as B, via the gateway. |
| 22 | C | openHAB | Relay | 3 | 0 | 4 | 0 | 0 | 3 | works | works | Same as B. |
| 23 | C | Node-RED | ESP32-C3 | 3 | 0 | 4 | 1 | 0 | 7 | works | works | Thing config from the TD URL, generate the consumer flow, deploy; observe over MQTT is supported. |
| 24 | C | Node-RED | Relay | 3 | 0 | 4 | 1 | 0 | 6 | works | partly | Write property over MQTT is supported, but the generated control probably needs a manual payload-type fix, and an action-modelled command would be lost. |

A risk to watch in rows 23–24: the firmware's TD `href` will hold the Pi's LAN IP, not `mosquitto`, so the gateway may have to rewrite it.

## Q2: P1 NumActions

| | HA | openHAB | Node-RED | Reasoning |
|---|---|---|---|---|
| Z | 3 | 4 | 6 | HA: MQTT integration, then Z2M HA toggle and restart. openHAB: binding, broker bridge, and the same Z2M toggle and restart. Node-RED: dashboard package, base/page/group, broker node, deploy. |
| A | 1 | 3 | 6 | openHAB also needs the JSONPath add-on. |
| B | 1 | 2 | 6 | Discovery is on by default in HA and in openHAB's MQTT binding. |
| C | 3 | 4 | 8 | Each adds the gateway's compose entry and `up`; Node-RED also adds the WoT package. |

## Q3: DP

C_port is P1 on the target plus P2 for both devices, without repeating pairing or the gateway. C_new is A on the target: HA = 6, openHAB = 13, Node-RED = 22. Under this definition the source platform doesn't matter, so HA→Node-RED equals openHAB→Node-RED.

| | HA→openHAB | HA→Node-RED | openHAB→Node-RED | Reasoning |
|---|---|---|---|---|
| A | 0.00 | 0.00 | 0.00 | Porting A means redoing A. |
| Z | 0.31 | −0.09 | −0.09 | Discovery helps in openHAB; in Node-RED the JSON parsing costs more than plain payloads. |
| B | 0.31 | 0.00 | 0.00 | Discovery is reused only where it is understood. |
| C | 0.31 | 0.45 | 0.45 | The consumer-flow generator replaces hand-built flows. |

## Q4: wot-testing TDs to HA MQTT Discovery with no loss (semantic mapping)

- **Simple-type properties: ~85%.** Numbers, booleans and strings map to sensor, number, switch or text; the losses are non-UCUM units and writeOnly properties.
- **Actions with input: ~35%.** Only scalar or enum inputs fit `number`, `select` or `text`, and object inputs are lost.
- **Events: ~25%.** The `event` entity takes only `event_type` plus flat attributes, so structured data schemas lose fidelity.
- **Object/array properties: ~10%.** Only small, flat objects survive as several templated sensors or `json_attributes`.

Most of those TDs use HTTP or CoAP forms. If the gateway bridges MQTT forms only, every figure drops to about 10–15%.

## Q5: Gateway effort and break-even

The gateway (TD registry plus HTTP serving of TDs) is about 350 LOC and takes about 12 h. The translator (TD to discovery, with templates, units and availability) is about 450 LOC and takes about 20 h. Testing and integration take about 8 h, for roughly 800 LOC and 40 h in total. Adding TD registration to the firmware is about 80 LOC and 3 h.

For break-even I assume each A device costs about 10, 15 and 20 minutes on HA, openHAB and Node-RED respectively, and each C device costs about 5 minutes of TD work plus 0, 5 and 5 minutes on those platforms. On that basis, C needs less developer work than A at:
- **1 platform (HA): about 480 devices.** That is effectively never, since B gets the HA gain without the gateway.
- **2 platforms (HA + openHAB): about 160 devices.**
- **3 platforms: about 80 devices.**

Sources:
- [Zigbee2MQTT CC2531 discussion (HA community)](https://community.home-assistant.io/t/using-a-zigbee-cc2531-dongle/383454)
- [@thingweb/node-red-node-wot (npm)](https://www.npmjs.com/package/%40thingweb%2Fnode-red-node-wot)
- [node-red-node-wot README 1.2.4](https://app.unpkg.com/@thingweb/node-red-node-wot@1.2.4/files/README.md)
- [WoT Node-RED binding support (GitHub)](https://github.com/hidetak/node-red-contrib-web-of-things/blob/master/README.md)
```
