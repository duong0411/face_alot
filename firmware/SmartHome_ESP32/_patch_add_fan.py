# -*- coding: utf-8 -*-
from pathlib import Path

p = Path(__file__).with_name("SmartHome_ESP32.ino")
t = p.read_text(encoding="utf-8")

# Pins
t = t.replace(
    "#define PIN_RELAY2     33   // IN2 — Bơm  (topic fan)\n",
    "#define PIN_RELAY2     33   // Relay2ch IN2 — Bom (pump)\n"
    "#define PIN_FAN        19   // Relay quat IN — Quat (fan) them sau\n",
)
if "PIN_RELAY2     33   // Relay2ch IN2" not in t and "PIN_FAN" not in t:
    t = t.replace(
        "#define PIN_RELAY2     33   // Relay2ch IN2 — Bơm  (pump)\n",
        "#define PIN_RELAY2     33   // Relay2ch IN2 — Bom (pump)\n"
        "#define PIN_FAN        19   // Relay quat IN — Quat (fan) them sau\n",
    )

# MQTT devices
t = t.replace(
    '#define DEV_PUMP       "esp32_fan_livingroom"   // topic cũ quạt → bơm\n',
    '#define DEV_PUMP       "esp32_pump"\n'
    '#define DEV_FAN        "esp32_fan_livingroom"\n',
)
if 'DEV_PUMP       "esp32_pump"' not in t:
    t = t.replace(
        '#define DEV_PUMP       "esp32_fan_livingroom"',
        '#define DEV_PUMP       "esp32_pump"\n#define DEV_FAN        "esp32_fan_livingroom"',
    )

t = t.replace("#define RULES_MAGIC    0xB2", "#define RULES_MAGIC    0xB3")

# AutoRules fields
if "gasFanOn" not in t or "tempFanOn" not in t.split("struct AutoRules")[1][:800]:
    t = t.replace(
        "  uint8_t  stopPumpRain;    // 1: mưa → không bơm\n};",
        "  uint8_t  stopPumpRain;    // 1: mua -> khong bom\n"
        "  uint8_t  gasFanOn;        // 1: gas -> bat quat\n"
        "  float    tempFanOn;       // >= bat quat\n"
        "  float    tempFanOff;      // <= tat quat\n};",
    )

if "String fanState" not in t:
    t = t.replace(
        'String pumpState  = "OFF";',
        'String pumpState  = "OFF";\nString fanState   = "OFF";',
    )

if "void pubFan();" not in t:
    t = t.replace("void pubPump();\n", "void pubPump();\nvoid pubFan();\n")

if "void setFan(bool on)" not in t:
    t = t.replace(
        "void setPump(bool on) {\n"
        "  digitalWrite(PIN_RELAY2, on ? RELAY_ON : RELAY_OFF);\n"
        '  pumpState = on ? "ON" : "OFF";\n'
        "}\n",
        "void setPump(bool on) {\n"
        "  digitalWrite(PIN_RELAY2, on ? RELAY_ON : RELAY_OFF);\n"
        '  pumpState = on ? "ON" : "OFF";\n'
        "}\n\n"
        "void setFan(bool on) {\n"
        "  digitalWrite(PIN_FAN, on ? RELAY_ON : RELAY_OFF);\n"
        '  fanState = on ? "ON" : "OFF";\n'
        "}\n",
    )

if "rules.gasFanOn = 1" not in t:
    t = t.replace(
        "  rules.stopPumpRain = 1;\n}",
        "  rules.stopPumpRain = 1;\n"
        "  rules.gasFanOn = 1;\n"
        "  rules.tempFanOn = 30.0f;\n"
        "  rules.tempFanOff = 28.0f;\n}",
    )

if "rules.tempFanOff >= rules.tempFanOn" not in t:
    t = t.replace(
        "  if (rules.doorHoldSec < 1 || rules.doorHoldSec > 60) rules.doorHoldSec = 5;\n}",
        "  if (rules.doorHoldSec < 1 || rules.doorHoldSec > 60) rules.doorHoldSec = 5;\n"
        "  if (rules.tempFanOff >= rules.tempFanOn) rules.tempFanOff = rules.tempFanOn - 2.0f;\n}",
    )

fan_auto = """
  // Quat theo nhiet + gas
  bool wantFan = false;
  if (!isnan(lastTemp)) {
    if (fanState == "ON") wantFan = (lastTemp > rules.tempFanOff);
    else wantFan = (lastTemp >= rules.tempFanOn);
  }
  if (rules.gasFanOn && isGasAlert) wantFan = true;
  if ((fanState == "ON") != wantFan) {
    setFan(wantFan);
    pubFan();
  }

"""

if "wantFan" not in t:
    t = t.replace(
        '  if (rules.gasOpenDoor && isGasAlert && doorAngle < 45) {\n',
        fan_auto + '  if (rules.gasOpenDoor && isGasAlert && doorAngle < 45) {\n',
    )

if "void pubFan()" not in t:
    t = t.replace(
        "void pubPump() {\n"
        "  pumpState = relayRead(PIN_RELAY2);\n"
        '  mqttPub(DEV_PUMP, "{\\"value\\":\\"" + pumpState + "\\"}");\n'
        "}\n",
        "void pubPump() {\n"
        "  pumpState = relayRead(PIN_RELAY2);\n"
        '  mqttPub(DEV_PUMP, "{\\"value\\":\\"" + pumpState + "\\"}");\n'
        "}\n"
        "void pubFan() {\n"
        "  fanState = relayRead(PIN_FAN);\n"
        '  mqttPub(DEV_FAN, "{\\"value\\":\\"" + fanState + "\\"}");\n'
        "}\n",
    )

if '"tempFanOn"' not in t.split("void pubRules")[1][:1200]:
    t = t.replace(
        '  j += "\\"stopPumpRain\\":" + String(rules.stopPumpRain ? 1 : 0);\n  j += "}";',
        '  j += "\\"stopPumpRain\\":" + String(rules.stopPumpRain ? 1 : 0) + ",";\n'
        '  j += "\\"gasFanOn\\":" + String(rules.gasFanOn ? 1 : 0) + ",";\n'
        '  j += "\\"tempFanOn\\":" + String(rules.tempFanOn, 1) + ",";\n'
        '  j += "\\"tempFanOff\\":" + String(rules.tempFanOff, 1);\n'
        '  j += "}";',
    )

t = t.replace(
    '  j += "\\"fan\\":\\"" + pumpState + "\\",";   // alias app cũ\n  j += "\\"pump\\":\\"" + pumpState + "\\",";',
    '  j += "\\"fan\\":\\"" + fanState + "\\",";\n  j += "\\"pump\\":\\"" + pumpState + "\\",";',
)

# rules parse
if 'rules.tempFanOn = jsonFloat' not in t:
    t = t.replace(
        'if (jsonHasKey(cmd, "gasPumpOn")) rules.gasPumpOn = jsonInt(cmd, "gasPumpOn", rules.gasPumpOn) ? 1 : 0;',
        'if (jsonHasKey(cmd, "gasPumpOn")) rules.gasPumpOn = jsonInt(cmd, "gasPumpOn", rules.gasPumpOn) ? 1 : 0;\n'
        '    if (jsonHasKey(cmd, "gasFanOn")) rules.gasFanOn = jsonInt(cmd, "gasFanOn", rules.gasFanOn) ? 1 : 0;\n'
        '    if (jsonHasKey(cmd, "tempFanOn")) rules.tempFanOn = jsonFloat(cmd, "tempFanOn", rules.tempFanOn);\n'
        '    if (jsonHasKey(cmd, "tempFanOff")) rules.tempFanOff = jsonFloat(cmd, "tempFanOff", rules.tempFanOff);',
    )
# remove old else-if that mapped gasFanOn -> gasPumpOn
t = t.replace(
    '    else if (jsonHasKey(cmd, "gasFanOn")) rules.gasPumpOn = jsonInt(cmd, "gasFanOn", rules.gasPumpOn) ? 1 : 0;\n',
    "",
)

if 'topic.indexOf(DEV_FAN)' not in t:
    t = t.replace(
        '      Serial.println(F("Bo qua bom: dang AUTO"));\n'
        "    }\n"
        "  }\n"
        "}\n\n"
        "void reconnectMQTT()",
        '      Serial.println(F("Bo qua bom: dang AUTO"));\n'
        "    }\n"
        "  } else if (topic.indexOf(DEV_FAN) >= 0) {\n"
        "    if (rules.mode == MODE_MANUAL) {\n"
        '      setFan(cmd == "ON");\n'
        "      pubFan();\n"
        "      pubVitals();\n"
        "    } else {\n"
        '      Serial.println(F("Bo qua quat: dang AUTO"));\n'
        "    }\n"
        "  }\n"
        "}\n\n"
        "void reconnectMQTT()",
    )

if 'DEV_FAN + "/POWER"' not in t:
    t = t.replace(
        'sub(String("cmnd/") + DEV_PUMP + "/POWER");',
        'sub(String("cmnd/") + DEV_PUMP + "/POWER");\n'
        '  sub(String("cmnd/") + DEV_FAN + "/POWER");',
    )

if "pubFan();" not in t.split("reconnectMQTT")[1][:1500]:
    t = t.replace("  pubPump();\n  pubDoor();", "  pubPump();\n  pubFan();\n  pubDoor();")

# setup
if "pinMode(PIN_FAN" not in t:
    t = t.replace(
        "  pinMode(PIN_RELAY1, OUTPUT);\n"
        "  pinMode(PIN_RELAY2, OUTPUT);\n"
        "  digitalWrite(PIN_RELAY1, RELAY_OFF);\n"
        "  digitalWrite(PIN_RELAY2, RELAY_OFF);\n"
        '  lightState = "OFF";\n'
        '  pumpState = "OFF";\n',
        "  pinMode(PIN_RELAY1, OUTPUT);\n"
        "  pinMode(PIN_RELAY2, OUTPUT);\n"
        "  pinMode(PIN_FAN, OUTPUT);\n"
        "  digitalWrite(PIN_RELAY1, RELAY_OFF);\n"
        "  digitalWrite(PIN_RELAY2, RELAY_OFF);\n"
        "  digitalWrite(PIN_FAN, RELAY_OFF);\n"
        '  lightState = "OFF";\n'
        '  pumpState = "OFF";\n'
        '  fanState = "OFF";\n',
    )

t = t.replace(
    'Serial.println(F("IN1=Den GPIO32 | IN2=Bom GPIO33 | Buzzer GPIO25"));',
    'Serial.println(F("IN1=Den32 IN2=Bom33 FAN=GPIO19 ChipID=esp32"));',
)

# header comment pin fan
if "GPIO19" not in t[:800]:
    t = t.replace(
        " *  Relay IN1/IN2→ GPIO32 / GPIO33  (VCC relay = 5V, ACTIVE HIGH)\n",
        " *  Relay IN1/IN2→ GPIO32 / GPIO33  (VCC relay = 5V, ACTIVE HIGH)\n"
        " *  Relay quat IN → GPIO19 (them relay 1 kenh khi mua quat)\n",
    )

# OLED badges
old_badge = (
    '  drawRoundBadge(4, 40, 36, 12, lightState == "ON" ? "DEN*" : "DEN", lightState == "ON");\n'
    '  drawRoundBadge(44, 40, 36, 12, pumpState == "ON" ? "BOM*" : "BOM", pumpState == "ON");\n'
    "  drawRoundBadge(84, 40, 40, 12,\n"
    '                 isGasAlert ? "GAS!" : (isWaterEmpty ? "HET!" : "OK"),\n'
    "                 isGasAlert || isWaterEmpty);"
)
new_badge = (
    '  drawRoundBadge(2, 40, 30, 12, lightState == "ON" ? "DEN*" : "DEN", lightState == "ON");\n'
    '  drawRoundBadge(34, 40, 30, 12, pumpState == "ON" ? "BOM*" : "BOM", pumpState == "ON");\n'
    '  drawRoundBadge(66, 40, 30, 12, fanState == "ON" ? "QUAT*" : "QUAT", fanState == "ON");\n'
    "  drawRoundBadge(98, 40, 28, 12,\n"
    '                 isGasAlert ? "GAS" : (isWaterEmpty ? "HET" : "OK"),\n'
    "                 isGasAlert || isWaterEmpty);"
)
if old_badge in t:
    t = t.replace(old_badge, new_badge)

p.write_text(t, encoding="utf-8")
assert "PIN_FAN" in t and "DEV_FAN" in t and "void setFan" in t and "void pubFan" in t
print("OK fan patch")
print("PIN_FAN", "PIN_FAN" in t)
print("DEV_PUMP", [l.strip() for l in t.splitlines() if "DEV_PUMP" in l or "DEV_FAN" in l][:4])
