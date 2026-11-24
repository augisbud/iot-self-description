# Stand: Raspberry Pi setup

## Hardware

| Component | Value |
|---|---|
| Computer | Raspberry Pi 4B, 4 GB RAM (JustPi kit) |
| Storage | 32 GB microSD card (from the kit) |
| Power | power supply from the kit |
| Network | Wi-Fi (`wlan0`) |
| Zigbee adapter | Texas Instruments CC2531 with Zigbee2MQTT coordinator firmware |

## Operating system

We wrote the image to the microSD card with Raspberry Pi Imager, as the [Raspberry Pi getting started guide](https://www.raspberrypi.com/documentation/computers/getting-started.html#raspberry-pi-imager) describes.

- **Image:** Raspberry Pi OS Lite (64-bit), release 2026-10-06 (pi-gen commit `b2cd98a9ee08a31ef7d0110ed09f2492bbd972ec`, from `/boot/firmware/issue.txt`)
- **OS customisation in the Imager:**
  - hostname `kursinis-pi`
  - user `pi`
  - SSH on, with public-key login only
  - Wi-Fi network
  - locale `en_GB.UTF-8`, time zone `Europe/Vilnius`, keyboard layout `us`

Baseline before we installed software (2026-10-19):

```text
$ cat /etc/os-release
PRETTY_NAME="Debian GNU/Linux 13 (trixie)"
VERSION_ID="13"
DEBIAN_VERSION_FULL=13.7

$ uname -a
Linux kursinis-pi 6.18.50+rpt-rpi-v8 #1 SMP PREEMPT Debian 1:6.18.50-1+rpt1 (2026-09-11) aarch64 GNU/Linux

$ vcgencmd get_throttled
throttled=0x0
```

`throttled=0x0` means that the Pi had no under-voltage and no thermal throttling. The [`vcgencmd` documentation](https://www.raspberrypi.com/documentation/computers/os.html#get_throttled) gives the meaning of each bit.

## System update

Update the system as the [Raspberry Pi OS documentation](https://www.raspberrypi.com/documentation/computers/os.html#update-software) describes:

```sh
sudo apt update && sudo apt full-upgrade -y && sudo reboot
```

## Docker

Install Docker from the official Docker apt repository, as [Install Docker Engine on Debian](https://docs.docker.com/engine/install/debian/) describes. Do not use the Debian package `docker.io`. The commands below are the commands that we ran:

```sh
sudo apt install -y ca-certificates curl
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/debian/gpg -o /etc/apt/keyrings/docker.asc
echo "deb [arch=arm64 signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/debian trixie stable" \
  | sudo tee /etc/apt/sources.list.d/docker.list
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
```

To use Docker without `sudo`, add the user to the `docker` group, as the [Linux post-installation steps](https://docs.docker.com/engine/install/linux-postinstall/) describe. The change starts to apply after the next login.

```sh
sudo usermod -aG docker pi
```

Check the installation:

```sh
docker run --rm hello-world
docker version --format '{{.Server.Version}}'
docker compose version
```

| Component | Version |
|---|---|
| Docker Engine | 29.9.1 |
| Docker Compose | v5.6.0 |

## Containers

The file `docker-compose.yml` starts the platforms. Each image has an exact version. All images have arm64 builds.

| Service | Image | Port on the Pi |
|---|---|---|
| Mosquitto (MQTT broker) | `eclipse-mosquitto:2.1.2-alpine` | 1883 |
| Home Assistant Container | `ghcr.io/home-assistant/home-assistant:2026.10.2` | 8123 |
| openHAB | `openhab/openhab:5.2.3` | 8080, 8443 |
| Node-RED | `nodered/node-red:5.0.8` | 1880 |
| Zigbee2MQTT (profile `zigbee`) | `koenkk/zigbee2mqtt:2.14.2` | 8099 |

Source documentation:

- [Home Assistant Container installation](https://www.home-assistant.io/installation/linux) (section "Docker Compose")
- [openHAB in Docker](https://www.openhab.org/docs/installation/docker.html)
- [Node-RED in Docker](https://nodered.org/docs/getting-started/docker)
- [Mosquitto Docker image](https://hub.docker.com/_/eclipse-mosquitto)
- [Zigbee2MQTT in Docker](https://www.zigbee2mqtt.io/guide/installation/02_docker.html)

### Differences from the source documentation

- The containers use the default Compose network, not `network_mode: host`. Each platform reaches the broker at the host name `mosquitto`, port 1883. The ESP32 devices reach the broker at the IP address of the Pi, port 1883. Home Assistant does not see mDNS or SSDP devices on the local network. The stand does not need them.
- Mosquitto accepts clients without a user name and password (`mosquitto/config/mosquitto.conf`). Thus the broker adds no credential parameters to the measurements.
- Zigbee2MQTT is in the profile `zigbee`, so it is off by default. It starts only on the Zigbee evening. Its web interface uses port 8099, because openHAB uses port 8080.

### Start the stand

On the Pi:

```sh
git clone <repository URL> ~/iot-self-description
cd ~/iot-self-description/stand
docker compose pull
docker compose up -d
docker compose ps
```

All four services must show the state `Up`. The first start of openHAB takes some minutes.

The web interfaces are at `http://kursinis-pi.local:<port>`. Do not complete the onboarding of a platform and do not connect a device before we fix the protocol. The onboarding is part of the measurement.

### Check the stand

We did these checks on 2026-10-25.

1. Run `docker compose ps`. All four services showed `Up`. Node-RED and openHAB also showed `(healthy)`.
2. Open each web interface in a browser. Do not click on the pages.

   | Platform | URL | Start state |
   |---|---|---|
   | Home Assistant | `http://kursinis-pi.local:8123` | onboarding page |
   | openHAB | `http://kursinis-pi.local:8080` | page to create the administrator |
   | Node-RED | `http://kursinis-pi.local:1880` | editor with an empty flow |

   Node-RED has no onboarding. Its start state is the editor with an empty flow.

3. Check the MQTT path inside Docker. In terminal 1 on the Pi, start a subscriber:

   ```sh
   docker compose exec mosquitto mosquitto_sub -h localhost -t test/# -v
   ```

   In terminal 2 on the Pi, send a message:

   ```sh
   docker compose exec mosquitto mosquitto_pub -h localhost -t test/ping -m hello
   ```

4. Check the MQTT path through the local network. The ESP32 devices use this path. On a different computer with Docker, send a message to the IP address of the Pi:

   ```sh
   docker run --rm eclipse-mosquitto:2.1.2-alpine mosquitto_pub -h <Pi IP address> -t test/ping -m from-mac
   ```

The subscriber in terminal 1 showed the two messages:

```text
test/ping hello
test/ping from-mac
```

### Reset the stand

Each measurement starts from a reset stand. The reset deletes the data of all platforms and of the broker. On the Pi:

```sh
cd ~/iot-self-description/stand
docker compose down
sudo rm -rf homeassistant/config openhab mosquitto/data
find nodered/data -mindepth 1 -maxdepth 1 ! -name .gitkeep -exec sudo rm -rf {} +
docker compose up -d
```

After the reset, all three platforms showed their start state again (2026-10-25).

When Zigbee2MQTT runs, use `docker compose --profile zigbee down` and `docker compose --profile zigbee up -d` in the reset. Zigbee2MQTT must start again after the reset, because at start it sends its HA MQTT Discovery messages to the empty broker. Before the next run, make sure that the broker has these messages:

```sh
docker compose exec mosquitto mosquitto_sub -h localhost -t 'homeassistant/#' -v -W 5
```

- The reset deletes the retained messages in `mosquitto/data/`. A retained HA Discovery message from an earlier run can add a device to Home Assistant with no user action.
- The reset does not delete `zigbee2mqtt/data/`. This folder contains the Zigbee network key and the paired devices. Do not use `git clean -X` for the reset, because it also deletes this folder and the file `.env`.

For the C runs, use `--profile gateway` in the same way, and add `stand/gateway/data` to the `rm -rf` line. The gateway keeps the registered TDs in this folder. After the reset, each device registers its TD again when it starts.

### Start Zigbee2MQTT

On the Zigbee evening only:

1. Connect the CC2531 through a USB extension cable.
2. Find the adapter path with `ls /dev/serial/by-id/`.
3. Optional: write the path to the file `stand/.env`. If the file is not there, Compose uses `/dev/ttyACM0`. Example: `ZIGBEE_ADAPTER=/dev/serial/by-id/usb-Texas_Instruments_TI_CC2531_USB_CDC___0X00124B0018E2B7B1-if00`.
4. Start the service with `docker compose --profile zigbee up -d`.

The folder `zigbee2mqtt/data/` contains the Zigbee network key. Git ignores this folder.

### Start the gateway

For the C runs only. The service builds from `../gateway` (see `gateway/README.md`):

```sh
docker compose --profile gateway up -d --build gateway
```
