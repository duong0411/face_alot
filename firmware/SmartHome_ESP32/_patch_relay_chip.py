from pathlib import Path

p = Path(__file__).with_name("SmartHome_ESP32.ino")
t = p.read_text(encoding="utf-8")

# Relay polarity flip: ACTIVE HIGH
t = t.replace(
    " *  Relay IN1/IN2→ GPIO32 / GPIO33  (VCC relay = 5V, ACTIVE LOW)",
    " *  Relay IN1/IN2→ GPIO32 / GPIO33  (VCC relay = 5V, ACTIVE HIGH)",
)
t = t.replace(
    "// Module relay 2 kênh thường ACTIVE LOW\n#define RELAY_ON       LOW\n#define RELAY_OFF      HIGH",
    "// Module relay 2 kênh ACTIVE HIGH (đảo lại theo phần cứng thực tế)\n#define RELAY_ON       HIGH\n#define RELAY_OFF      LOW",
)
t = t.replace(
    "  // Relay ACTIVE LOW → ghi HIGH ngay để tắt",
    "  // Relay ACTIVE HIGH → ghi LOW ngay để tắt",
)
t = t.replace(
    'Serial.println(F("Relay ACTIVE LOW | Gas D0 GPIO26 | Water HC-SR04 Kalman"));',
    'Serial.println(F("Relay ACTIVE HIGH | Gas D0 GPIO26 | Water HC-SR04 Kalman"));',
)

# Chip ID esp32 (khác ESP8266 123)
t = t.replace("cmnd/123_", "cmnd/esp32_")
t = t.replace("123_face_livingroom", "esp32_face_livingroom")
t = t.replace('#define CHIP_ID        "123"', '#define CHIP_ID        "esp32"')
for name in [
    "temp_livingroom",
    "humi_living_room",
    "led1",
    "fan_livingroom",
    "door_livingroom1",
    "face_livingroom",
    "gas_livingroom",
    "ldr_livingroom",
    "soil",
    "rain",
    "water",
    "mode",
    "rules",
    "vitals",
]:
    t = t.replace(f'"123_{name}"', f'"esp32_{name}"')

p.write_text(t, encoding="utf-8")
assert "#define RELAY_ON       HIGH" in t
assert '#define CHIP_ID        "esp32"' in t
print("OK: relay ACTIVE HIGH + chipId esp32")
