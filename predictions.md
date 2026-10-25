# Predictions

Written before the pilot run `Z-ha-sensor`. Metric and run names are from `protocol.md`.

## 1. Own predictions

Date:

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

| | HA | openHAB | Node-RED |
|---|---|---|---|
| Z | | | |
| A | | | |
| B | | | |
| C | | | |

### DP (NumActions)

| | HA → openHAB | HA → Node-RED | openHAB → Node-RED |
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

Model:
Interface:
Date:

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

```
