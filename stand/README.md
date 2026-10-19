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

The file `docker-compose.yml` will set the version of each container image. We will add it in a later step.
