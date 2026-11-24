#pragma once

#define XSTR(x) STR(x)
#define STR(x) #x
#define BROKER "mqtt://" MQTT_HOST ":" XSTR(MQTT_PORT) "/"

const char TD_ID[] = "urn:dev:esp32_sensor";

const char TD[] = R"({
  "@context": [
    "https://www.w3.org/2022/wot/td/v1.1",
    {
      "saref": "https://w3id.org/saref#",
      "om": "http://www.ontology-of-units-of-measure.org/resource/om-2/"
    }
  ],
  "id": "urn:dev:esp32_sensor",
  "title": "esp32_sensor",
  "securityDefinitions": {"nosec_sc": {"scheme": "nosec"}},
  "security": "nosec_sc",
  "properties": {
    "sensor": {
      "type": "object",
      "readOnly": true,
      "observable": true,
      "properties": {
        "temperature": {
          "@type": "saref:Temperature",
          "title": "Temperature",
          "type": "number",
          "unit": "om:degreeCelsius"
        },
        "humidity": {
          "@type": "saref:Humidity",
          "title": "Humidity",
          "type": "number",
          "unit": "om:percent"
        }
      },
      "forms": [
        {
          "href": ")" BROKER STATE_TOPIC R"(",
          "op": "observeproperty",
          "mqv:filter": ")" STATE_TOPIC R"("
        }
      ]
    }
  }
})";
