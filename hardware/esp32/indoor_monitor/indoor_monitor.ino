// Provisional generic classic ESP32 pins; verify actual board and modules before wiring.
// Select enabled sensors for staged bench tests. No networking or generated readings.
#include <Arduino.h>
#include <Wire.h>
#include <DHT.h>
#include <BH1750.h>
#include <math.h>

constexpr bool ENABLE_DHT = true;
constexpr bool ENABLE_LIGHT = true;
constexpr int DHT_PIN = 4, SDA_PIN = 21, SCL_PIN = 22;
constexpr uint8_t LIGHT_ADDRESS = 0x23;
DHT dht(DHT_PIN, DHT22);
BH1750 light;
bool lightReady = false;
uint32_t sequence = 0;

void field(float value, bool valid) {
  if (valid && isfinite(value)) Serial.print(value, 2);
  else Serial.print("null");
}

void setup() {
  Serial.begin(115200);
  if (ENABLE_DHT) dht.begin();
  if (ENABLE_LIGHT && Wire.begin(SDA_PIN, SCL_PIN, 100000)) {
    lightReady = light.begin(BH1750::CONTINUOUS_HIGH_RES_MODE, LIGHT_ADDRESS, &Wire);
  }
  delay(2500);
}

void loop() {
  float t = NAN, h = NAN, lux = NAN;
  if (ENABLE_DHT) {
    h = dht.readHumidity();
    t = dht.readTemperature();
  }
  if (lightReady && light.measurementReady(true)) lux = light.readLightLevel();
  Serial.print("{\"schema\":1,\"seq\":");
  Serial.print(sequence++);
  Serial.print(",\"uptime_ms\":");
  Serial.print(millis());
  Serial.print(",\"temperature\":");
  field(t, t >= -40 && t <= 80);
  Serial.print(",\"humidity\":");
  field(h, h >= 0 && h <= 100);
  Serial.print(",\"illuminance\":");
  field(lux, lux >= 0 && lux <= 54612.5);
  Serial.println("}");
  delay(5000);
}
