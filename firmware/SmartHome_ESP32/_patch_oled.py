from pathlib import Path

p = Path(__file__).with_name("SmartHome_ESP32.ino")
t = p.read_text(encoding="utf-8")
t = t.replace("#include <Adafruit_SH110X.h>", "#include <Adafruit_SSD1306.h>")
t = t.replace(
    "Adafruit_SH1106G display(SCREEN_W, SCREEN_H, &Wire, -1);",
    "Adafruit_SSD1306 display(SCREEN_W, SCREEN_H, &Wire, -1);",
)
t = t.replace("SH110X_WHITE", "SSD1306_WHITE")
t = t.replace("SH110X_BLACK", "SSD1306_BLACK")

old = """void oledInit() {
  Serial.println(F("OLED I2C init..."));
  Wire.begin(PIN_OLED_SDA, PIN_OLED_SCL);
  Wire.setClock(100000);
  Wire.setTimeOut(50);  // tránh treo nếu OLED chưa nối / bus kẹt
  oledOk = display.begin(OLED_ADDR, true);
  if (!oledOk) {
    Serial.println(F("OLED SH1106 not found — tiep tuc khong man hinh"));
    return;
  }
  display.setRotation(OLED_ROTATION);
  display.clearDisplay();
  display.setTextSize(1);
  display.setTextColor(SSD1306_WHITE);
  display.setCursor(18, 18);
  display.println(F("SmartHome ESP32"));
  display.setCursor(10, 34);
  display.println(F("Dang khoi dong..."));
  display.drawRoundRect(4, 8, 120, 48, 6, SSD1306_WHITE);
  display.display();
  Serial.println(F("OLED OK"));
}"""

new = """void i2cScan() {
  Serial.println(F("I2C scan..."));
  byte found = 0;
  for (byte a = 1; a < 127; a++) {
    Wire.beginTransmission(a);
    if (Wire.endTransmission() == 0) {
      Serial.printf("  found 0x%02X\\n", a);
      found++;
    }
  }
  if (!found) Serial.println(F("  (khong thay thiet bi I2C)"));
}

void oledInit() {
  Serial.println(F("OLED SSD1306 init (0.96 inch)..."));
  Wire.begin(PIN_OLED_SDA, PIN_OLED_SCL);
  Wire.setClock(100000);
  Wire.setTimeOut(50);
  i2cScan();
  oledOk = display.begin(SSD1306_SWITCHCAPVCC, OLED_ADDR);
  if (!oledOk) {
    Serial.println(F("OLED 0x3C fail — thu 0x3D..."));
    oledOk = display.begin(SSD1306_SWITCHCAPVCC, 0x3D);
  }
  if (!oledOk) {
    Serial.println(F("OLED not found — tiep tuc khong man hinh"));
    return;
  }
  display.setRotation(OLED_ROTATION);
  display.clearDisplay();
  display.setTextSize(1);
  display.setTextColor(SSD1306_WHITE);
  display.setCursor(18, 18);
  display.println(F("SmartHome ESP32"));
  display.setCursor(10, 34);
  display.println(F("Dang khoi dong..."));
  display.drawRoundRect(4, 8, 120, 48, 6, SSD1306_WHITE);
  display.display();
  display.invertDisplay(false);
  display.dim(false);
  Serial.println(F("OLED SSD1306 OK"));
}"""

if old not in t:
    raise SystemExit("oledInit block not found")
p.write_text(t.replace(old, new), encoding="utf-8")
print("patched OK")
