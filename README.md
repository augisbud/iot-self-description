# iot-self-description

Materials of a coursework project at Vilnius University (Faculty of Mathematics and Informatics, 2026/2027): *IoT device integration platform prototype using ESP controllers and Raspberry Pi*.

The question: does self-description make a DIY ESP32 device as easy to integrate as a ready-made Zigbee device, and at what cost?

## Approaches

| | Approach | Path |
|---|---|---|
| Z | Ready-made Zigbee device | Zigbee2MQTT |
| A | Manual integration | ESP32, MQTT configured by hand |
| B | HA MQTT Discovery | ESP32 publishes discovery messages |
| C | W3C WoT Thing Description | ESP32 sends a TD to the gateway, which translates it to HA MQTT Discovery. Node-RED reads the TD directly. |

Each approach was measured on Home Assistant, openHAB and Node-RED. There are 24 runs, with a sensor and a relay (for Z, a sensor and a plug).

## Results

Actions to integrate both devices, without corrections:

| Approach | Home Assistant | openHAB | Node-RED |
|---|---|---|---|
| Z | 0 | 4 | 14 |
| A | 12 | 7 | 13 |
| B | 0 | 4 | 13 |
| C | 0 | 4 | 15 |

- 84.4 % of the simple-type properties in 313 public TDs translate with no loss.
- The gateway has 449 lines. Compared with approach A on three platforms, it saves time from 58 to 60 devices.

All metrics: [results/criteria.md](results/criteria.md). Hypotheses: [results/verdicts.md](results/verdicts.md).

## Contents

| Path | Content |
|---|---|
| [protocol.md](protocol.md) | Measurement protocol. Tag `protocol-v1` is the version before the measurements, section 15 lists the changes. |
| [predictions.md](predictions.md) | Predictions of the author and of a language model |
| [stand/](stand/README.md) | Raspberry Pi setup and Docker Compose file |
| [firmware/](firmware/README.md) | ESP32 firmware, one PlatformIO environment for each approach |
| [gateway/](gateway/README.md) | TD directory and translator, [mapping rules](gateway/mapping.md) |
| `measurements/` | Logs of each run: actions, parameters, function checks |
| [corpus/](corpus/README.md) | Translation of the public TDs |
| `results/` | Calculated results |
| `scripts/` | Scripts that calculate the results from the logs |
| [GLOSSARY.md](GLOSSARY.md) | Terms |

## Calculate the results again

Python 3, standard library only:

```sh
python3 scripts/metrics.py
python3 scripts/dp.py
python3 scripts/cost.py
python3 scripts/criteria.py
```

For the TD corpus, see [corpus/README.md](corpus/README.md).

The stand has no authentication on the MQTT broker and on the gateway. Use it only in a private network.
