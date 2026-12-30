/*
 * ============================================================================
 * 1. ESP32-S3 SENSOR READING + MQTT PUBLISHER & CONFIG SUBSCRIBER (SIMPLE)
 * ============================================================================
 * Board: ESP32-S3 N8R2 V1.3 (2.4 GHz Wi-Fi)
 * Real file in project: firmware/safeguard_sentinel_x_arduino/safeguard_sentinel_x_arduino.ino
 */

#include <WiFi.h>
#include <PubSubClient.h>
#include <DHT.h>

// --- Wi-Fi & MQTT Broker (Laptop LAN IP on 2.4 GHz hotspot) ---
const char* WIFI_SSID   = "Zayn galaxy a52";
const char* WIFI_PASS   = "rehman99";
const char* MQTT_BROKER = "192.168.103.238"; // Forwarded to WSL2 Mosquitto (127.0.0.1:1883)
const int   MQTT_PORT   = 1883;

// --- Hardware GPIO Pins (from config.h) ---
#define PIN_MQ2_AO    1   // Analog 12-bit ADC (0..4095)
#define PIN_FLAME_DO  4   // Digital Input (LOW = Flame detected)
#define PIN_DHT_DATA  5   // DHT11 1-Wire Digital
#define PIN_GREEN_LED 6   // Safe LED
#define PIN_RED_LED   7   // Hazard LED
#define PIN_BUZZER    8   // HW-508 Buzzer (PWM tone)

DHT dht(PIN_DHT_DATA, DHT11);
WiFiClient wifiClient;
PubSubClient mqtt(wifiClient);

// Called when Backend publishes new thresholds to "safeguard/device01/config"
void onConfigMessage(char* topic, byte* payload, unsigned int length) {
  Serial.println("Received config update from Backend via MQTT!");
}

void setup() {
  Serial.begin(115200);
  pinMode(PIN_FLAME_DO, INPUT);
  pinMode(PIN_GREEN_LED, OUTPUT);
  pinMode(PIN_RED_LED, OUTPUT);
  dht.begin();

  // 1. Connect to 2.4 GHz Wi-Fi
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  while (WiFi.status() != WL_CONNECTED) delay(500);

  // 2. Connect to Mosquitto MQTT Broker
  mqtt.setServer(MQTT_BROKER, MQTT_PORT);
  mqtt.setCallback(onConfigMessage);
  if (mqtt.connect("sentinel-device01", "device01", "change_this_mqtt_password")) {
    mqtt.publish("safeguard/device01/availability", "online", true); // Retained status
    mqtt.subscribe("safeguard/device01/config", 1);                  // Listen for settings
  }
}

void loop() {
  mqtt.loop(); // Keep MQTT connection alive

  // 3. Read all 3 sensors
  int   gasRaw = analogRead(PIN_MQ2_AO);
  bool  flame  = (digitalRead(PIN_FLAME_DO) == LOW);
  float temp   = dht.readTemperature();
  float hum    = dht.readHumidity();

  // 4. Local safety check (works even if Wi-Fi is off!)
  bool hazard = (flame || gasRaw > 1800 || temp > 45.0);
  digitalWrite(PIN_GREEN_LED, hazard ? LOW : HIGH);
  digitalWrite(PIN_RED_LED,   hazard ? HIGH : LOW);
  if (hazard) tone(PIN_BUZZER, flame ? 3100 : 2200);
  else        noTone(PIN_BUZZER);

  // 5. Publish JSON to Mosquitto topic: safeguard/device01/telemetry
  String json = "{";
  json += "\"device_id\":\"device01\",";
  json += "\"gas_raw\":" + String(gasRaw) + ",";
  json += "\"flame_detected\":" + String(flame ? "true" : "false") + ",";
  json += "\"temperature\":" + String(temp, 1) + ",";
  json += "\"humidity\":" + String(hum, 1);
  json += "}";

  mqtt.publish("safeguard/device01/telemetry", json.c_str());
  delay(2000); // Send every 2 seconds
}
