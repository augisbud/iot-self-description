#pragma once

struct Discovery {
  const char *topic;
  const char *payload;
};

const Discovery DISCOVERY[] = {
    {"homeassistant/switch/esp32_relay/switch/config",
     R"({
  "command_topic": "esp32/relay/set",
  "default_entity_id": "switch.esp32_relay",
  "device": {
    "identifiers": ["esp32_relay"],
    "manufacturer": "DIY",
    "model": "ESP32 DevKit V1 + relay",
    "name": "esp32_relay"
  },
  "name": null,
  "object_id": "esp32_relay",
  "origin": {"name": "iot-self-description"},
  "payload_off": "{\"state\": \"OFF\"}",
  "payload_on": "{\"state\": \"ON\"}",
  "state_off": "OFF",
  "state_on": "ON",
  "state_topic": "esp32/relay",
  "unique_id": "esp32_relay_switch",
  "value_template": "{{ value_json[\"state\"] }}"
})"},
};
