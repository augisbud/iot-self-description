#include <Arduino.h>
#include <ArduinoJson.h>
#include <PubSubClient.h>
#include <WiFi.h>

#include "config.h"
#include "schema.h"
#ifdef HA_DISCOVERY
#include "discovery.h"
#endif

const int RELAY_PIN = 26;

WiFiClient wifi;
PubSubClient mqtt(wifi);
bool relayOn = false;

void publishState() {
  char payload[32];
  snprintf(payload, sizeof(payload), STATE_FORMAT, relayOn ? STATE_ON : STATE_OFF);
  mqtt.publish(STATE_TOPIC, payload);
  Serial.println(payload);
}

void onMessage(char *topic, byte *data, unsigned int length) {
  JsonDocument doc;
  if (deserializeJson(doc, data, length)) {
    Serial.println("command is not JSON");
    return;
  }
  const char *state = doc[STATE_FIELD] | "";
  if (strcmp(state, STATE_ON) == 0) {
    relayOn = true;
  } else if (strcmp(state, STATE_OFF) == 0) {
    relayOn = false;
  } else {
    Serial.println("command has no valid state");
    return;
  }
  digitalWrite(RELAY_PIN, relayOn ? LOW : HIGH);
  publishState();
}

void connectWifi() {
  if (WiFi.status() == WL_CONNECTED) {
    return;
  }
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
  }
  Serial.printf("wifi %s\n", WiFi.localIP().toString().c_str());
}

void connectMqtt() {
  while (!mqtt.connected()) {
    if (!mqtt.connect(CLIENT_ID)) {
      Serial.printf("mqtt failed, state %d\n", mqtt.state());
      delay(2000);
      continue;
    }
    Serial.println("mqtt connected");
    mqtt.subscribe(COMMAND_TOPIC);
#ifdef HA_DISCOVERY
    for (const Discovery &d : DISCOVERY) {
      mqtt.publish(d.topic, d.payload, true);
    }
#endif
    publishState();
  }
}

void setup() {
  Serial.begin(115200);
  digitalWrite(RELAY_PIN, HIGH);
  pinMode(RELAY_PIN, OUTPUT);
  mqtt.setServer(MQTT_HOST, MQTT_PORT);
  mqtt.setBufferSize(1024);
  mqtt.setCallback(onMessage);
}

void loop() {
  connectWifi();
  connectMqtt();
  mqtt.loop();
}
