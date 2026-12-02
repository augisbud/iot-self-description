# Glossary

The terms that the protocol, the measurements and the results use. Each entry gives a short explanation and, if necessary, the file with the full definition.

## The question and the approaches

| Term | Meaning |
|---|---|
| Device integration | The work to make a device usable on a platform: its values show on a user page, and its commands work. |
| Self-description | The device sends a description of itself (its values, units and commands). The platform reads the description and makes the configuration, so the user does not. |
| DIY device | A device that we built: an ESP32 board with a sensor or a relay, and our firmware. |
| Approach Z | The baseline. Ready-made Zigbee devices on a USB Zigbee stick and Zigbee2MQTT. This is the target level of effort. |
| Approach A | Manual integration. The ESP32 sends MQTT messages, and the user configures each platform by hand. |
| Approach B | The ESP32 also sends HA MQTT Discovery messages. This is the de facto standard. |
| Approach C | The ESP32 sends a W3C WoT Thing Description to our gateway. The gateway translates it to HA MQTT Discovery. On Node-RED, the Thingweb nodes read the TD. This is the de jure standard. |
| De facto / de jure standard | De facto: many products use it, but no standards body published it (HA MQTT Discovery). De jure: a standards body published it (W3C WoT TD). |
| Function | One thing that a device must do on a platform. Sensor: show temperature, show humidity. Relay: show the state, switch on and off. |
| Run | One measurement: one approach, one platform, one device. For example `A-openhab-relay`. There are 24 runs. |

## Hardware and software

| Term | Meaning |
|---|---|
| ESP32 | A small, low-cost microcontroller board with Wi-Fi. We use a Seeed XIAO ESP32-C3 (sensor) and an ESP32 DevKit V1 (relay). |
| Firmware | The program on the ESP32. |
| Relay | An electrical switch that the ESP32 controls. |
| Raspberry Pi | A small Linux computer. It runs all the software of the stand. |
| Stand | The test setup: the Raspberry Pi with the broker, the platforms, Zigbee2MQTT and the gateway, each in a Docker container. |
| Docker, container, Docker Compose | Docker runs each program in its own isolated container. Docker Compose starts all containers from one file with fixed versions, so another person can make the same stand. |
| Platform | Home automation software that shows devices and controls them. We use three: Home Assistant (HA), openHAB and Node-RED. |
| Home Assistant (HA) | The most common open-source home automation platform. It reads HA MQTT Discovery. |
| openHAB | An open-source home automation platform. A device is a thing with channels. A value on a page is an item. The Home Assistant binding lets openHAB read HA MQTT Discovery. Found devices go to the Inbox, and the user approves them. |
| Node-RED | A visual programming tool. The user connects nodes with wires into a flow and clicks Deploy. It does not read HA MQTT Discovery. |
| Binding, add-on, node package | An extension that the user installs on a platform. |
| Zigbee | A low-power radio protocol for home devices. Each network has one coordinator. |
| CC2531 | The USB Zigbee stick that we use as the coordinator. |
| Zigbee2MQTT | Software that connects a Zigbee network to MQTT. It also sends HA MQTT Discovery messages for each Zigbee device. |
| MQTT | A light publish and subscribe message protocol. Devices publish messages to topics. Programs subscribe to topics. |
| Broker | The MQTT server. All messages go through it. We use Mosquitto. |
| Topic | The address of an MQTT message, for example `esp32/sensor`. |
| Payload | The content of an MQTT message, for example `{"temperature": 21.6, "humidity": 38.3}`. |
| Retained message | An MQTT message that the broker keeps and sends to each new subscriber. Devices send discovery messages as retained messages. |
| HA MQTT Discovery | A message format of Home Assistant. A device publishes a retained configuration message to a `homeassistant/...` topic, and the platform makes the entity. |
| Entity | One value or one control in Home Assistant, for example the temperature of a sensor. |

## Web of Things and the gateway

| Term | Meaning |
|---|---|
| W3C WoT | Web of Things, a set of W3C standards that describe devices in a format that does not depend on a platform. |
| Thing Description (TD) | A JSON document that describes one device: its properties, actions and events, and how to reach them (for example an MQTT topic). |
| Affordance | One item in a TD. A property is a value (temperature). An action is a command (switch on). An event is a notification (button pressed). |
| Gateway | Our program on the Pi (approach C). It receives TDs from the devices, translates them, and publishes HA MQTT Discovery messages. It is the prototype of the work. |
| Translator | The part of the gateway that changes a TD to HA MQTT Discovery. The rules are in `gateway/mapping.md`. |
| Thingweb, node-wot | The Eclipse reference implementation of WoT. Its Node-RED nodes read a TD directly. |
| SAREF | An ontology of terms for smart devices, for example `saref:Temperature`. The TD uses it to say what a value means. |
| Simple type | A TD value of type `boolean`, `number`, `integer`, or `string` with a fixed list of values. |
| Flat object | A TD `object` value whose fields all have simple types. The translator makes one HA entity for each field. |
| No loss / partial / lossy | The result of the translation of one affordance. No loss: HA keeps all its information. Partial: HA keeps some (for example, the minimum and maximum of a read-only number go). Lossy: HA cannot show it. |
| TD corpus | 313 public TDs from the W3C `wot-testing` repository. We run the translator on them, so the result is not only about our two devices. |
| Sensitivity analysis | The mapping table does not settle some rules. We run the corpus again with a different reading of each, and we check if the result changes (`corpus/results/sensitivity.md`). |

## Method and metrics

| Term | Meaning |
|---|---|
| Design science research | A research method that builds an artifact (here: the gateway) and evaluates it against criteria. |
| Protocol | The fixed measurement rules (`protocol.md`). We fixed it before the measurements (git tag `protocol-v1`). Later changes are in its section 15. |
| P0, P1, P2 | The three parts of a measurement. P0: the first setup of a platform (recorded, not compared). P1: one-time setup of an approach on a platform, for example a binding install. P2: the integration of one device. P2 is the main result. |
| Action | One configuration change, not one click. For example, one submitted dialog, one node, one Deploy, one approval in the Inbox [20]. `NumActions` is their count. |
| Correction | An action that fixes an earlier error. We report the counts with and without corrections. |
| Parameter | One value that the user types or selects in an action, for example a topic name [20b]. |
| Parameter source | Where the value comes from, on a 0 to 6 scale [20b]. Internal (0): the system made it earlier, or the firmware defined it. freeChoice (1): any value, for example a name. Higher scores: the user must find it in documentation or in the environment. |
| `ParamUseCount` | The number of times the user supplies a parameter. |
| Container (in the metrics) | A place where the user works: the firmware, a platform, the shell. The protocol fixes them in a tree (section 7). |
| `ParamCrossContext` | The key metric for approach A. Some values go from one container to another, for example a topic from the firmware into openHAB. For each such value, the metric adds the distance between the two containers in the tree. 0 means the user carries nothing between containers. |
| `ParamAdaptCount` | The number of values that the user must change in format, for example `temperature` to `{{ value_json.temperature }}`. |
| Context switch | Two actions one after the other in different containers. `ContextSwitchSum` is the sum of their distances. It was 0 in all runs. |
| Element | A platform object that an action makes or changes: an entity, a thing, a channel, an item, a node. Objects that the platform makes with no action are not counted. |
| Function check | The check that a function works (a value shows, the relay clicks). It is not an action. |
| DP (degree of portability) | How much work we save when we move an integration to a new platform [24]. DP = 1 − (cost with the approach) / (cost of manual work, A). 1: no work. 0: as much as A. Below 0: more than A. High: 0.8 or more. Low: 0.2 or less. |
| Developer cost | The one-time work to make approach C possible, and the work for each device (the TD). The gateway has 449 lines, and its time H is 5.75 to 6 hours. |
| Break-even N\* | The number of devices from which C costs less in total than A. 58 to 60 devices on three platforms. In lines of code, C never breaks even. |
| H1, H2, H3 | The hypotheses (`protocol.md`, section 1). H1: complexity. H2: portability. H3: TD to HA translation. |
| K1 to K4 | The success criteria of approach C (`protocol.md`, section 10). |
| Bronze, silver, gold, platinum | The levels of the goal. Bronze: Z, A, B. Silver: plus C and the gateway. Gold: plus the TD corpus. Platinum: plus extra checks, for example the resources on the Pi. |
| Predictions | Before each group of runs, we wrote down the expected results, and we asked an LLM the same questions (`predictions.md`). The results chapter compares them with the measurements. |
| Second rater | A second person who counts the actions again from the screen recordings, to check that the counts do not depend on one person. |
| Cohen's kappa | A number from −1 to 1 that tells how much two raters agree, with chance agreement removed. 1 is full agreement. |
| RSS | Resident set size, the memory that a process uses in RAM. We measured it for each container. |

## References

- [20] A. B. Brown, A. Keller, J. L. Hellerstein. A model of configuration complexity and its application to a change management system. IM 2005.
- [20b] A. Keller, A. B. Brown, J. L. Hellerstein. A configuration complexity model and its application to a change management system. IEEE TNSM 4(1), 2007.
- [24] J. D. Mooney. Bringing Portability to the Software Process. West Virginia University, TR 97-1, 1997.
