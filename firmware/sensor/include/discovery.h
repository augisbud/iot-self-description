#pragma once

struct Discovery {
  const char *topic;
  const char *payload;
};

const Discovery DISCOVERY[] = {
    {"homeassistant/sensor/esp32_sensor/temperature/config",
     R"({
  "default_entity_id": "sensor.esp32_sensor_temperature",
  "device": {
    "identifiers": ["esp32_sensor"],
    "manufacturer": "DIY",
    "model": "XIAO ESP32-C3 + SHT31",
    "name": "esp32_sensor"
  },
  "device_class": "temperature",
  "enabled_by_default": true,
  "object_id": "esp32_sensor_temperature",
  "origin": {"name": "iot-self-description"},
  "state_class": "measurement",
  "state_topic": "esp32/sensor",
  "unique_id": "esp32_sensor_temperature",
  "unit_of_measurement": "°C",
  "value_template": "{{ value_json[\"temperature\"] }}"
})"},
    {"homeassistant/sensor/esp32_sensor/humidity/config",
     R"({
  "default_entity_id": "sensor.esp32_sensor_humidity",
  "device": {
    "identifiers": ["esp32_sensor"],
    "manufacturer": "DIY",
    "model": "XIAO ESP32-C3 + SHT31",
    "name": "esp32_sensor"
  },
  "device_class": "humidity",
  "enabled_by_default": true,
  "object_id": "esp32_sensor_humidity",
  "origin": {"name": "iot-self-description"},
  "state_class": "measurement",
  "state_topic": "esp32/sensor",
  "unique_id": "esp32_sensor_humidity",
  "unit_of_measurement": "%",
  "value_template": "{{ value_json[\"humidity\"] }}"
})"},
};
