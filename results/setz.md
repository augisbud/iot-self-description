# Comparison with Setz et al. [22], Table 10

[22], criterion C3.2, counts the steps to set up the system and to add one MQTT sensor. We compare it with P0 + P1 + P2 of approach A for the sensor (`protocol.md`, section 15, 2026-11-12). [22] defines a step as a significant step of the process, not a click. Our unit is the action of [20].

The [22] values are in a figure. The author copies them by hand.

| Platform | [22] Table 10, steps | P0 | P1-A | A sensor P2 | Our sum | Difference |
|---|---|---|---|---|---|---|
| HA | | 2 | 1 | 8 | 11 | |
| openHAB | | 1 | 3 | 4 | 8 | |

`NumActions` with no corrections. With corrections, A-ha-sensor has 23 actions.

Differences of method:

- [22] used a virtual MQTT sensor in a Docker container, with random data. We used an ESP32 with two values (temperature and humidity).
- [22] used the platform versions of its time. We used HA 2026.10.2 and openHAB 5.2.3.
- [22] ran each system from its Docker image on a Raspberry Pi 3 Model B+, with Eclipse Mosquitto as the broker. We also used Docker images (HA Container) and Mosquitto, on a Raspberry Pi 4B.
