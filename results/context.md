# Context criteria

Link properties of the devices on the stand (`kursinis-planas.md`, section 4, context row). The values come from the datasheets and the documentation below, read on 2026-11-29. We did not measure them. Currents are typical values at 3.3 V and 25 °C for the radio chip, not for the board, unless the row says other.

## Link properties

| Device | Approach | Radio | Power supply | Role in the network | Maximum TX power | RX sensitivity | TX current | RX current | Lowest sleep current |
|---|---|---|---|---|---|---|---|---|---|
| HOBEIAN ZG-227Z (sensor) | Z | Zigbee, 2.4 GHz | battery | not given. A battery device is usually an end device [Z2M-net]. | not given | not given | not given | not given | not given |
| IKEA TRETAKT E2204 (plug) | Z | Zigbee 3.0 (spec 3.0.1), 2405 to 2480 MHz [CSA] [IKEA] | mains, 220 to 240 V [IKEA] | not given. A mains device can be a router [Z2M-net]. | 10 dBm [IKEA] | not given | not given | not given | not given |
| TI CC2531 (coordinator, USB) | Z | IEEE 802.15.4, 250 kbps [TI] | USB of the Pi | coordinator [Z2M-net] | 4.5 dBm [TI] | −97 dBm [TI] | 28.7 mA at 1 dBm, 33.5 mA at 4.5 dBm [TI] | 24.3 mA [TI] | 1 µA, power mode 2 [TI] |
| Seeed XIAO ESP32-C3 (sensor) | A, B, C | Wi-Fi 802.11b/g/n, 2.4 GHz [C3] | USB-C 5 V, or a 3.7 V lithium battery with the charger on the board [XIAO] | Wi-Fi client of the access point | 21 dBm (802.11b, 1 Mbps) [C3] | −98.4 dBm (802.11b, 1 Mbps) [C3] | 335 mA peak (802.11b, 1 Mbps, 21 dBm) [C3] | 84 mA [C3] | 5 µA chip [C3], 44 µA board [XIAO] |
| ESP32 DevKit V1, ESP32-WROOM-32 (relay) | A, B, C | Wi-Fi 802.11b/g/n, 2.4 GHz [WROOM] | USB 5 V | Wi-Fi client of the access point | 19.5 dBm (802.11b, 1 Mbps) [WROOM] | −97 dBm (802.11b, 1 Mbps) [WROOM] | 240 mA (802.11b, 1 Mbps, 19.5 dBm) [ESP32] | 95 to 100 mA [ESP32] | 10 µA deep sleep [ESP32] |

Range: only IKEA gives a value, 10 m in open air for the plug [IKEA]. Espressif and TI give the TX power and the RX sensitivity, not a range. Zigbee2MQTT says that the CC2531 "has bad range" and "might not be powerful enough to handle networks of 20+ devices" [Z2M-cc].

## Hub

| Approach | Equipment and software that the device needs, in addition to the platform |
|---|---|
| Z | Zigbee coordinator (CC2531 on USB) and Zigbee2MQTT, MQTT broker |
| A, B | Wi-Fi access point (the home router), MQTT broker |
| C | Wi-Fi access point, MQTT broker, TD gateway |

Zigbee needs a coordinator, because "a Zigbee network always has one (and no more) coordinator" [Z2M-net]. Wi-Fi uses the access point that the home already has.

## Energy

The Zigbee sensor runs on a battery. Zigbee2MQTT says that end devices "may also sleep, which makes end devices a suitable choice for battery operated devices" [Z2M-net]. The Wi-Fi radios draw about 3 to 4 times the RX current of the CC2531. At the maximum power of each chip, they draw 7 to 10 times its TX current (table above). Our ESP32 firmware does not use a sleep mode, and both boards are on USB power. We did not measure the current of any device.

## Resources on the Pi

We measured two runs, each with five samples 1 minute apart. The platforms were idle. The containers of the platforms, Mosquitto and the gateway ran since the C runs, and we did not reset the stand. Both ESP32 boards were on in both runs.

- Run 1, 2026-11-29, 19:15 to 19:19: no Zigbee2MQTT, and the CC2531 was not connected.
- Run 2, 2026-11-30, 13:09 to 13:13: the CC2531 on USB and Zigbee2MQTT 2.14.2, started about 6 minutes before the first sample. Zigbee2MQTT kept its network from the Zigbee evening, with both Zigbee devices paired.

| Container | CPU, run 1 | Memory (RSS), run 1 | CPU, run 2 | Memory (RSS), run 2 |
|---|---|---|---|---|
| openHAB | 0.07 to 0.15 % | 635 MiB | 0.07 to 0.30 % | 635 MiB |
| Home Assistant | 0.02 to 0.21 % | 418 MiB | 0.02 to 0.29 % | 417 MiB |
| Zigbee2MQTT (approach Z) | | | 0.00 to 0.02 % | 127 to 128 MiB |
| Node-RED | 0.00 to 0.01 % | 122 MiB | 0.00 to 0.01 % | 123 MiB |
| Gateway (approach C) | 0.02 to 0.04 % | 25 MiB | 0.02 to 0.03 % | 25 MiB |
| Mosquitto | 0.02 to 0.07 % | 6 MiB | 0.02 % | 6 MiB |
| Sum | | 1206 MiB | | 1333 MiB |

The Pi has 3789 MB of RAM. At the end of run 1, `free -m` gave 1411 MB used and 2378 MB available. At the end of run 2, it gave 1500 MB used and 2289 MB available. No swap was in use.

The memory cgroup of the Pi kernel is off, so `docker stats` shows 0 B for memory. The memory column is the sum of the RSS of the processes in the container (`docker top <container> -o pid,rss`). RSS counts shared pages in each process, so the values are upper limits.

Each approach needs software on the Pi in addition to the platform and the broker. Z needs Zigbee2MQTT, 127 to 128 MiB. C needs the gateway, 25 MiB. A and B need nothing more. In both runs, the CPU of each container stayed at 0.30 % or less.

## Sources

- [C3] Espressif. ESP32-C3 Series Datasheet, v2.5. Tables 5-7, 5-9, 6-4. <https://documentation.espressif.com/esp32-c3_datasheet_en.pdf>
- [ESP32] Espressif. ESP32 Series Datasheet, v5.3. Table 5-4 and the power mode table. <https://documentation.espressif.com/esp32_datasheet_en.pdf>
- [WROOM] Espressif. ESP32-WROOM-32 Datasheet, v3.8. Tables 17 and 19. The module datasheet gives the currents in [ESP32]. <https://documentation.espressif.com/esp32-wroom-32_datasheet_en.pdf>
- [XIAO] Seeed Studio. Getting Started with Seeed Studio XIAO ESP32C3, specifications table (page updated 2024-08-14). <https://wiki.seeedstudio.com/XIAO_ESP32C3_Getting_Started/>
- [TI] Texas Instruments. CC2531F128, CC2531F256 datasheet, SWRS086A (2010-06). <https://www.ti.com/lit/gpn/cc2531>
- [IKEA] IKEA. TRETAKT plug smart, manual AA-2396101-2. <https://www.ikea.com/at/en/manuals/tretakt-plug-smart__AA-2396101-2-100.pdf>
- [CSA] Connectivity Standards Alliance. TRETAKT Smart Plug, certificate ZIG23031ZB331499-24. <https://csa-iot.org/csa_product/tretakt-smart-plug-2/>
- [Z2M-net] Zigbee2MQTT. Zigbee network. <https://www.zigbee2mqtt.io/advanced/zigbee/01_zigbee_network.html>
- [Z2M-cc] Zigbee2MQTT. Z-Stack adapters, CC2531. <https://www.zigbee2mqtt.io/guide/adapters/zstack.html>
- Zigbee2MQTT. HOBEIAN ZG-227Z and IKEA E22x4 device pages. <https://www.zigbee2mqtt.io/devices/ZG-227Z.html>, <https://www.zigbee2mqtt.io/devices/E22x4.html>
