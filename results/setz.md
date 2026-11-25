# Comparison with Setz et al. [22], Table 10

[22], criterion C3.2, counts the steps to set up the system and to add one MQTT sensor. We compare it with P0 + P1 + P2 of approach A for the sensor (`protocol.md`, section 15, 2026-11-12). [22] defines a step as a significant step of the process, not a click. Our unit is the action of [20].

The [22] values are in an image of the table, page 167343. We copied them from a render of the page (2026-11-25). The text of [22] gives the same minimum (3, Domoticz) and maximum (11, ioBroker).

| Platform | [22] Table 10, steps | P0 | P1-A | A sensor P2 | Our sum | Difference |
|---|---|---|---|---|---|---|
| HA | 5 | 2 | 1 | 8 | 11 | +6 |
| openHAB | 8 | 1 | 3 | 4 | 8 | 0 |

`NumActions` with no corrections. With corrections, A-ha-sensor has 23 actions.

[22] has no value for Node-RED. Domoticz (3) and ioBroker (11) are not in our stand.

On openHAB, our sum is equal to [22]. On HA, our sum is 6 actions more. Our HA sensor has two values. The UI method needs three dialog steps for each value (entity, sensor details, MQTT settings), so the second value adds 3 actions. Also, P0 of HA has 2 actions (the user account and the location).

Differences of method:

- [22] used a virtual MQTT sensor in a Docker container, with random data. We used an ESP32 with two values (temperature and humidity).
- [22] used the platform versions of its time. We used HA 2026.10.2 and openHAB 5.2.3.
- [22] ran each system from its Docker image on a Raspberry Pi 3 Model B+, with Eclipse Mosquitto as the broker. We also used Docker images (HA Container) and Mosquitto, on a Raspberry Pi 4B.
