#include <Arduino.h>
#include <PubSubClient.h>
#include <WiFi.h>
#ifdef WOT_TD
#include <HTTPClient.h>
#endif
#include <Wire.h>

#include "config.h"
#include "schema.h"
#ifdef HA_DISCOVERY
#include "discovery.h"
#endif
#ifdef WOT_TD
#include "td.h"
#endif

const uint8_t SHT31_ADDR = 0x44;

WiFiClient wifi;
PubSubClient mqtt(wifi);
unsigned long lastPublish = 0;

bool readSht31(float &temp, float &hum) {
  Wire.beginTransmission(SHT31_ADDR);
  Wire.write(0x24);
  Wire.write(0x00);
  if (Wire.endTransmission() != 0) {
    return false;
  }
  delay(20);
  if (Wire.requestFrom(SHT31_ADDR, (uint8_t)6) != 6) {
    return false;
  }
  uint8_t b[6];
  for (int i = 0; i < 6; i++) {
    b[i] = Wire.read();
  }
  temp = -45.0f + 175.0f * ((b[0] << 8) | b[1]) / 65535.0f;
  hum = 100.0f * ((b[3] << 8) | b[4]) / 65535.0f;
  return true;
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
#ifdef HA_DISCOVERY
    for (const Discovery &d : DISCOVERY) {
      mqtt.publish(d.topic, d.payload, true);
    }
#endif
  }
}

void setup() {
  Serial.begin(115200);
  Wire.begin();
  mqtt.setServer(MQTT_HOST, MQTT_PORT);
  mqtt.setBufferSize(1024);
}

void loop() {
  connectWifi();
  connectMqtt();
#ifdef WOT_TD
  registerTd();
#endif
  mqtt.loop();

  if (lastPublish != 0 && millis() - lastPublish < PUBLISH_INTERVAL_MS) {
    return;
  }
  lastPublish = millis();

  float temp, hum;
  if (!readSht31(temp, hum)) {
    Serial.println("SHT31 read failed");
    return;
  }
  char payload[64];
  snprintf(payload, sizeof(payload), STATE_FORMAT, temp, hum);
  mqtt.publish(STATE_TOPIC, payload);
  Serial.println(payload);
}
