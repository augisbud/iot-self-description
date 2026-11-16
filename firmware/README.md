# Firmware

| Project | Board | Use |
|---|---|---|
| `check-sensor/` | Seeed XIAO ESP32-C3 + SHT31-F | hardware check, no network |
| `check-relay/` | ESP32 DevKit V1 + relay | hardware check, no network |
| `sensor/` | Seeed XIAO ESP32-C3 + SHT31-F | measured firmware, approaches A and B |
| `relay/` | ESP32 DevKit V1 + relay | measured firmware, approaches A and B |

## Versions

| Component | Version |
|---|---|
| PlatformIO Core | 6.1.18 |
| `platformio/espressif32` | 7.1.3 |
| `knolleary/PubSubClient` | 2.8 |
| `bblanchon/ArduinoJson` (relay only) | 7.4.2 |

## Approaches

Each project has one PlatformIO environment for each approach. The topics and payloads are the same in all environments (`protocol.md`, section 2).

| Environment | Approach | Difference |
|---|---|---|
| `a` | A | none |
| `b` | B | `-DHA_DISCOVERY`: the device publishes the messages in `include/discovery.h` with the retain flag after each MQTT connection |

The discovery messages have the same fields as the Zigbee2MQTT messages in `measurements/discovery-Z.txt`, with these differences:

- They have no `availability` field, because the devices have no availability topic.
- The relay gives JSON payloads in `payload_on` and `payload_off`, and gives `state_on` and `state_off`.

## Files and layers

`protocol.md`, section 9, counts lines of code for each layer.

| Layer | File |
|---|---|
| 1 firmware | `src/main.cpp` |
| 2 message schema | `include/schema.h` |
| 3 device description | `include/discovery.h` |

## Configuration

Copy `include/config.example.h` to `include/config.h` in the project and set the values. Git ignores `config.h`.

| Value | Meaning |
|---|---|
| `WIFI_SSID`, `WIFI_PASSWORD` | Wi-Fi network of the stand |
| `MQTT_HOST` | IP address of the Pi |
| `MQTT_PORT` | 1883 |

## Build and upload

See the [PlatformIO Core documentation](https://docs.platformio.org/en/latest/core/userguide/cmd_run.html).

```sh
cd firmware/sensor
pio run -e a -t upload
pio device monitor
```

Use `-e b` for approach B. Use `firmware/relay` for the relay.

The serial monitor shows each payload that the device publishes. We compare these values with the values on the platform (`protocol.md`, section 5).

## Behaviour

- **Sensor:** publishes to `esp32/sensor` every 10 s.
- **Relay:** starts with the relay off. It publishes its state to `esp32/relay` after each MQTT connection and after each valid command. It ignores a command that is not `{"state": "ON"}` or `{"state": "OFF"}`.

Before a session with approach A, make sure that the broker has no retained discovery messages from approach B. The stand reset deletes them (`stand/README.md`).
