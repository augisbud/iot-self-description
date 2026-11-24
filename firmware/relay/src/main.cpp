#include <Arduino.h>
#include <ArduinoJson.h>
#include <PubSubClient.h>
#include <WiFi.h>
#ifdef WOT_TD
#include <HTTPClient.h>
#endif

#include "config.h"
#include "schema.h"
#ifdef HA_DISCOVERY
#include "discovery.h"
#endif
#ifdef WOT_TD
#include "td.h"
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

#ifdef WOT_TD
const unsigned long REGISTER_RETRY_MS = 10000;
bool tdRegistered = false;
unsigned long lastRegister = 0;

void registerTd() {
  if (tdRegistered || (lastRegister != 0 && millis() - lastRegister < REGISTER_RETRY_MS)) {
    return;
  }
  lastRegister = millis();
  HTTPClient http;
  http.begin(String(GATEWAY_URL) + "/things/" + TD_ID);
  http.addHeader("Content-Type", "application/td+json");
  int code = http.PUT(TD);
  http.end();
  Serial.printf("td put %d\n", code);
  tdRegistered = code == 201 || code == 204;
}
#endif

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
#ifdef WOT_TD
  registerTd();
#endif
  mqtt.loop();
}
