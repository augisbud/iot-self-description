#include <Arduino.h>

const int RELAY_PIN = 26;

void setup() {
  Serial.begin(115200);
  digitalWrite(RELAY_PIN, HIGH);
  pinMode(RELAY_PIN, OUTPUT);
  Serial.println("relay off");
  delay(3000);
}

void loop() {
  digitalWrite(RELAY_PIN, LOW);
  Serial.println("relay on");
  delay(2000);
  digitalWrite(RELAY_PIN, HIGH);
  Serial.println("relay off");
  delay(2000);
}
