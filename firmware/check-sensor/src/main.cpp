#include <Arduino.h>
#include <Wire.h>

const uint8_t SHT31_ADDR = 0x44;

void scan() {
  Serial.println("I2C scan:");
  for (uint8_t addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.printf("  found 0x%02X\n", addr);
    }
  }
}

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

void setup() {
  Serial.begin(115200);
  delay(2000);
  Wire.begin();
  scan();
}

void loop() {
  float temp, hum;
  if (readSht31(temp, hum)) {
    Serial.printf("T = %.2f C, RH = %.2f %%\n", temp, hum);
  } else {
    Serial.println("SHT31 read failed");
  }
  delay(2000);
}
