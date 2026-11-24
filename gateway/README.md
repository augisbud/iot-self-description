# Gateway

The gateway is the instrument of approach C. It does two things:

1. It keeps the Thing Descriptions (TDs) of the devices. A device sends its TD with HTTP `PUT /things/{id}`. These are the `createThing` and `retrieveThing` operations of the WoT Discovery Thing Description Directory, without search and without security.
2. It translates each TD to HA MQTT Discovery messages and publishes them on the broker with the retain flag. The rules are in [mapping.md](mapping.md).

## Files

| File | Content |
|---|---|
| `mapping.md` | TD to HA MQTT Discovery mapping table |
| `translator.py` | The mapping. Also a command for the TD corpus. |
| `gateway.py` | HTTP directory and MQTT publisher |
| `Dockerfile`, `requirements.txt` | Image: `python:3.15.1-alpine3.24`, `paho-mqtt` 2.2.0 |

## HTTP API

Port 8088.

| Request | Result |
|---|---|
| `PUT /things/{id}` with the TD | 201 (new) or 204 (replaced). The gateway publishes the discovery messages. |
| `GET /things/{id}` | The TD, `application/td+json` |
| `GET /things` | All TDs |
| `DELETE /things/{id}` | 204. The gateway removes the discovery messages. |

The Node-RED Thingweb nodes read a TD from `http://<pi>:8088/things/{id}`. The browser sends this request from the Node-RED editor page, so each response has the header `Access-Control-Allow-Origin: *`.

## Environment

| Variable | Default |
|---|---|
| `MQTT_HOST` | `mosquitto` |
| `MQTT_PORT` | `1883` |
| `HTTP_PORT` | `8088` |
| `DATA_DIR` | `/data` |

## Translator only

```sh
python3 translator.py td1.json td2.json
```

The output is JSON: the discovery messages and one report row for each affordance (group, description level, missing aspects, protocol level).

## Check on the Mac (2026-11-24)

Before the C runs, we did a check with Docker Desktop on the Mac. We did not use the Pi stand. Containers: `eclipse-mosquitto:2.1.2-alpine`, the gateway, and `ghcr.io/home-assistant/home-assistant:2026.10.2` with the MQTT integration.

- We registered the sensor TD and the relay TD. The broker had three retained messages, in the same format as `measurements/discovery-B.txt`.
- HA made `sensor` entities for temperature (°C, class `temperature`) and humidity (%, class `humidity`), and a `switch` for the relay. The values from `esp32/sensor` and `esp32/relay` showed on the entities.
- `switch.turn_on` and `switch.turn_off` sent `{"state": "ON"}` and `{"state": "OFF"}` on `esp32/relay/set`.
- A test TD with each row of `mapping.md` gave `switch`, `number`, `select`, `sensor` (also with JSON attributes), `button` and `event` entities. HA wrote no MQTT errors in its log.

HA documentation: <https://www.home-assistant.io/integrations/mqtt/>. WoT Discovery: <https://www.w3.org/TR/wot-discovery/>.
