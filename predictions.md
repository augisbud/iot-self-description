# Predictions

Metric and run names are from `protocol.md`.

## 1. Own predictions

Written in batches, each committed before its runs (`protocol.md`, section 11).

| Batch | Rows | Date |
|---|---|---|
| 1 | Z (P2, P1, DP) | |
| 2 | A, B (P2, P1, DP) | |
| 3 | C (P2, P1, DP), TD corpus, developer cost | |

### P2: device integration

| Run | NumActions | ContextSwitchSum | ParamUseCount | ParamCrossContext | ParamAdaptCount | Elements | Functions |
|---|---|---|---|---|---|---|---|
| Z-ha-sensor | | | | | | | |
| Z-ha-relay | | | | | | | |
| Z-openhab-sensor | | | | | | | |
| Z-openhab-relay | | | | | | | |
| Z-nodered-sensor | | | | | | | |
| Z-nodered-relay | | | | | | | |
| A-ha-sensor | | | | | | | |
| A-ha-relay | | | | | | | |
| A-openhab-sensor | | | | | | | |
| A-openhab-relay | | | | | | | |
| A-nodered-sensor | | | | | | | |
| A-nodered-relay | | | | | | | |
| B-ha-sensor | | | | | | | |
| B-ha-relay | | | | | | | |
| B-openhab-sensor | | | | | | | |
| B-openhab-relay | | | | | | | |
| B-nodered-sensor | | | | | | | |
| B-nodered-relay | | | | | | | |
| C-ha-sensor | | | | | | | |
| C-ha-relay | | | | | | | |
| C-openhab-sensor | | | | | | | |
| C-openhab-relay | | | | | | | |
| C-nodered-sensor | | | | | | | |
| C-nodered-relay | | | | | | | |

### P1: approach setup (NumActions)

| | Zigbee2MQTT or gateway | HA | openHAB | Node-RED |
|---|---|---|---|---|
| Z | | | | |
| A | - | | | |
| B | - | | | |
| C | | | | |

### DP (NumActions)

| | HA -> openHAB | HA -> Node-RED | openHAB -> Node-RED |
|---|---|---|---|
| Z | | | |
| A | | | |
| B | | | |
| C | | | |

### TD corpus (% with no loss)

| Simple-type properties | Actions with input | Events | `object` / `array` properties |
|---|---|---|---|
| | | | |

### Developer cost

| Gateway LOC | Gateway hours | Break-even N, M = 1 | M = 2 | M = 3 |
|---|---|---|---|---|
| | | | | |

### Notes

## 2. LLM query

Model: Claude Opus 5.5, medium effort
Interface: claude.ai, incognito chat
Date: 2026-10-25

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

Each platform starts fresh. P1 = one-time setup of an approach on a platform (MQTT integration, binding, node package). P2 = integrating one device after P1, until every function works and is checked. In Node-RED, "works" means a debug node shows values and an inject node sends commands.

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
These are predictions, not measurements. I didn’t run anything, and the versions you list (HA 2026.10.2, openHAB 5.2.3, Z2M 2.14.2, Node-RED 5.0.8) are newer than anything I can verify in detail. The counts follow one consistent rule set, so differences between cells should be more reliable than any single number.
Counting assumptions
Firmware payloads. The SHT31 firmware publishes {"temperature":..,"humidity":..} to one state topic. The relay publishes plain ON/OFF on a state topic and listens on a command topic. Both firmwares run on the laptop side, so a value typed from firmware into a platform has context distance 3 (firmware → IDE → laptop → root). A value from Zigbee2MQTT has distance 1 (Z2M → Docker).
Zigbee pairing. “Each platform starts fresh,” so the Z2M permit-join counts as one action in every Z row of P2. It isn’t counted again when porting.
Home Assistant, approach A. Entities are written as YAML entries in configuration.yaml (one action per entity) plus one YAML reload. The UI “MQTT device” subentry would give similar counts with fewer typos.
openHAB discovery. openHAB’s MQTT binding reads HA MQTT Discovery itself, so B, C and Z land in the openHAB Inbox. In P2 that is two actions: accept the Thing, then “add points to model.”
Node-RED discovery. Node-RED has no native consumer for HA Discovery, so B equals A in Node-RED. Wires count as actions and as elements.
Approach C, devices. The firmware POSTs its Thing Description (TD) to the gateway itself, and the relay is modeled as a writable boolean property on. With this design, HA and openHAB see exactly what they see in B.
Approach C, Node-RED. @thingweb/node-red-node-wot consumes the TD through node-wot’s MQTT binding. Selecting a property from a dropdown still counts as a parameter that was defined in the firmware.
1. P2 per device (24 rows)
Columns: Act = NumActions, CS = ContextSwitchSum, PU = ParamUseCount, PX = ParamCrossContext, PA = ParamAdaptCount, El = elements.
#    Appr.    Platform    Device    Act    CS    PU    PX    PA    El    F1/F3    F2/F4    Reason
1    Z    HA    TS0601    1    0    0    0    0    6    works    works    Permit-join is the only action, and Z2M’s discovery creates the device plus about 5 entities, including battery and linkquality.
2    Z    HA    TRETAKT    1    0    0    0    0    5    works    works    The TRETAKT is a well-supported IKEA router, and the switch entity arrives with state and command already wired.
3    Z    openHAB    TS0601    3    1    3    0    0    4    works    works    Permit-join in Z2M, then accept and add points in openHAB, which is one switch of distance 1.
4    Z    openHAB    TRETAKT    3    1    2    0    0    3    works    works    Same flow as the sensor, but only one Switch item is needed for both state and command.
5    Z    Node-RED    TS0601    7    1    5    3    2    5    works    works    The Z2M topic and two JSON keys are retyped as msg.payload.temperature and msg.payload.humidity paths in debug nodes.
6    Z    Node-RED    TRETAKT    10    1    10    5    3    8    works    works    Two topics, the state key, and {"state":"ON"}/{"state":"OFF"} inject payloads all come from Z2M’s format.
7    A    HA    SHT31    3    0    10    12    2    3    works    works    Two YAML sensors and a reload, with each sensor needing a topic plus a value_json template typed from the firmware.
8    A    HA    Relay    2    0    7    12    0    2    works    works    One YAML switch and a reload, with four firmware values: two topics and the on/off payloads.
9    A    openHAB    SHT31    5    0    16    12    2    5    works    works    A Generic Thing, two channels each with a JSONPATH transform, and two items make openHAB the most parameter-heavy platform.
10    A    openHAB    Relay    3    0    10    12    0    3    works    works    Thing, one switch channel with both topics and on/off values, and one item.
11    A    Node-RED    SHT31    6    0    5    9    2    5    works    works    One mqtt-in with JSON output, two debug nodes with property paths, two wires, and a deploy.
12    A    Node-RED    Relay    9    0    6    12    0    8    works    works    mqtt-in plus debug for state, and two injects plus mqtt-out for commands, which is the most wiring of any device.
13    B    HA    SHT31    0    0    0    0    0    3    works    works    Discovery creates the device and both sensors as soon as the ESP32 connects.
14    B    HA    Relay    0    0    0    0    0    2    works    works    Discovery creates the device and the switch with no user action.
15    B    openHAB    SHT31    2    0    3    0    0    4    works    works    The HA-discovery Thing shows up in the Inbox, and the user only accepts it and creates points.
16    B    openHAB    Relay    2    0    2    0    0    3    works    works    Same Inbox flow with a single Switch item.
17    B    Node-RED    SHT31    6    0    5    9    2    5    works    works    Node-RED ignores the discovery messages, so this row is identical to A.
18    B    Node-RED    Relay    9    0    6    12    0    8    works    works    Identical to A for the same reason.
19    C    HA    SHT31    0    0    0    0    0    3    works    works    The gateway’s discovery output looks the same to HA as B’s.
20    C    HA    Relay    0    0    0    0    0    2    works    works    A writable boolean property maps cleanly to an MQTT switch.
21    C    openHAB    SHT31    2    0    3    0    0    4    works    works    Same Inbox path as B.
22    C    openHAB    Relay    2    0    2    0    0    3    works    works    Same Inbox path as B.
23    C    Node-RED    SHT31    8    0    5    7    0    7    works    works    A consumed-thing node with the TD URL (distance 1) plus two observe-property nodes removes all format adaptation but adds nodes compared with A.
24    C    Node-RED    Relay    10    0    7    13    0    9    works    works    A write-property node takes typed booleans, so there’s no payload rewriting, but the node and wire count is higher than A.
These cells are the most likely to flip:
Rows 1, 3, 5 (TS0601). If your TS0601’s manufacturer ID isn’t in Z2M’s converters, F1 and F2 become “partly” or “lost.” Some variants also report only every few minutes. The CC2531 is deprecated and unreliable during interviews, but two devices are well within its range.
Rows 23 and 24 (C in Node-RED). If node-wot’s MQTT readproperty waits for a retained message that never comes, F1–F3 become “partly.” Using observe instead of read avoids this.
Rows 20 and 24 (relay under C). If the relay is modeled as an action with input instead of a writable property, F4 is lost in HA and openHAB.
2. P1 NumActions
Appr.    HA    openHAB    Node-RED    Reason
Z    3    4    1    Turn on homeassistant in Z2M and restart it, then add the MQTT integration in HA, or the binding and broker bridge in openHAB; Node-RED needs only a broker config node.
A    2    3    1    HA needs the integration plus a restart for the first mqtt: YAML block; openHAB needs the binding, the JSONPath transformation, and a bridge.
B    1    2    1    Discovery is on by default in HA and openHAB, and Node-RED setup is the same as A.
C    4    5    5    Adds the gateway (compose service, broker setting, up) to B; in Node-RED, the WoT package install and restart replace the broker node.
3. Portability (DP)
Cost here is P2 actions summed over both devices; P1 is excluded. Porting an already-working device has the same cost as integrating it fresh on that platform, so the source platform doesn’t change the result.
The baseline C_new is approach A’s P2 work: 5 actions on HA, 8 on openHAB, 15 on Node-RED.
Appr.    HA→openHAB    HA→Node-RED    openHAB→Node-RED    Reason
Z    0.50    0.00    0.00    Pairing is already done, so openHAB needs only accept and points, while Node-RED needs a full hand flow.
A    0.00    0.00    0.00    By definition, porting A is the same work as a fresh A integration.
B    0.50    0.00    0.00    Discovery helps on openHAB but is invisible to Node-RED.
C    0.50    −0.20    −0.20    The WoT nodes take 18 actions in Node-RED against A’s 15, trading lower parameter adaptation for more nodes.
If P1 is included, C’s Node-RED DP drops to about −0.4. Measured with ParamAdaptCount instead of actions, C would come out best in Node-RED.
4. W3C wot-testing TDs translated to HA Discovery with no loss
Category    %    Reason
Simple-type properties    85    Booleans, numbers, strings and enums map to sensor, binary_sensor, switch, number, select or text; the misses are writable numbers without min/max and unusual units or data types.
Actions with input    10    HA’s MQTT button carries no payload, so only single-scalar inputs survive, and only through a number, select or text workaround.
Events    25    The MQTT event entity fits enum-typed or data-less events, but structured event payloads are reduced to attributes.
Object/array properties    5    These end up in json_attributes or as split sensors, which loses writability and structure in almost every case.
5. Implementation effort and break-even
The gateway is about 600 lines of Python. It breaks down into roughly 150 lines for TD registration and storage over HTTP, 100 for MQTT handling, and 350 for the TD → HA Discovery translator, excluding tests. That’s around 30 hours, about 20 of them on the translator. A shared firmware library that generates TDs adds about 150 lines and 6 hours, which brings the fixed cost to roughly 36 hours.
For per-device effort, I estimate approach A at about 12, 17 and 12 minutes per device on HA, openHAB and Node-RED. Approach C costs about 10 minutes per device to declare the TD, then about 0, 3 and 15 minutes on the same three platforms.
Platforms    Break-even devices    Reason
1 (HA)    about 900 (never in practice)    C saves only a couple of minutes per device on HA, which barely dents 36 hours of fixed cost.
2 (HA + openHAB)    about 130    The openHAB Inbox path saves the most per device, about 17 minutes.
3 (+ Node-RED)    about 150    Node-RED makes C slightly worse per device, which pushes break-even back up.
The broader takeaway is that B gets nearly all of C’s benefit on HA and openHAB with no gateway. C only pays off if you need devices from many vendors or semantic metadata beyond what HA Discovery can express, or if Node-RED’s WoT nodes become your main client.
```
