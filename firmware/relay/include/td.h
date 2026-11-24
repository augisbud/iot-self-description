#pragma once

#define XSTR(x) STR(x)
#define STR(x) #x
#define BROKER "mqtt://" MQTT_HOST ":" XSTR(MQTT_PORT) "/"

const char TD_ID[] = "urn:dev:esp32_relay";

const char TD[] = R"({
  "@context": [
    "https://www.w3.org/2022/wot/td/v1.1",
    {"saref": "https://w3id.org/saref#"}
  ],
  "id": "urn:dev:esp32_relay",
  "title": "esp32_relay",
  "securityDefinitions": {"nosec_sc": {"scheme": "nosec"}},
  "security": "nosec_sc",
  "properties": {
    "relay": {
      "type": "object",
      "observable": true,
      "properties": {
        "state": {
          "@type": "saref:OnOffState",
          "title": "Relay",
          "type": "string",
          "enum": ["ON", "OFF"]
        }
      },
      "forms": [
        {
          "href": ")" BROKER STATE_TOPIC R"(",
          "op": "observeproperty",
          "mqv:filter": ")" STATE_TOPIC R"("
        },
        {
          "href": ")" BROKER COMMAND_TOPIC R"(",
          "op": "writeproperty",
          "mqv:topic": ")" COMMAND_TOPIC R"("
        }
      ]
    }
  }
})";
