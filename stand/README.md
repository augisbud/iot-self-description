# Stand: Raspberry Pi setup

This file records how we set up the Raspberry Pi for all measurements. It gives the versions, the commands and the source documentation, so that another person can build the same stand.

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

- **One bridge network.** The containers use the default Compose network, not `network_mode: host`. Each platform reaches the broker at the host name `mosquitto`, port 1883. The ESP32 devices reach the broker at the IP address of the Pi, port 1883. Home Assistant does not see mDNS or SSDP devices on the local network. The stand does not need them.
- **Anonymous broker.** Mosquitto accepts clients without a user name and password (`mosquitto/config/mosquitto.conf`). Thus the broker adds no credential parameters to the measurements.
- **Zigbee2MQTT is off by default.** It is in the profile `zigbee`, and it starts only on the Zigbee evening. Its web interface uses port 8099, because openHAB uses port 8080.

### Start the stand

On the Pi:

```sh
git clone <repository URL> ~/iot-self-description
cd ~/iot-self-description/stand
docker compose up -d
docker compose ps
```

All four services must show the state `running`. The first start of openHAB takes some minutes.

The web interfaces are at `http://kursinis-pi.local:<port>`. Do not complete the onboarding of a platform and do not connect a device before we fix the protocol. The onboarding is part of the measurement.

### Start Zigbee2MQTT

On the Zigbee evening only:

1. Connect the CC2531 through a USB extension cable.
2. Find the adapter path with `ls /dev/serial/by-id/`.
3. Write the path to the file `stand/.env`, for example `ZIGBEE_ADAPTER=/dev/serial/by-id/usb-Texas_Instruments_TI_CC2531_USB_CDC___0X00124B0018E2B7B1-if00`.
4. Start the service with `docker compose --profile zigbee up -d`.

The folder `zigbee2mqtt/data/` contains the Zigbee network key. Git ignores this folder.
