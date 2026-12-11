# Tóm tắt siêu ngắn — Face AIoT (1–2 trang)

Dùng trước giờ bảo vệ hoặc khi chỉ có 2–3 phút ôn. Chi tiết học thuộc: `thuyet-trinh-hoc-thuoc.md`.

---

## 1. Dự án là gì?

**Face AIoT** — nhà thông minh STEM: mở cửa bằng khuôn mặt trên điện thoại, điều khiển app MANUAL/AUTO, và giọng nói tiếng Việt Xiaozhi. **Cả ba kênh về cùng MQTT; ESP32 chấp hành.**

---

## 2. Vì sao làm?

Cần mô hình vừa lắp được vừa giải thích được; giải pháp thương mại thường đắt / khóa cloud / demo rời. Bài toán: **tích hợp 3 kênh, đo được, giải thích được khi sai.**

---

## 3. Mục tiêu & phạm vi

- End-to-end 3 kênh · cosine ≥ **0.45** · AUTO an toàn · Xiaozhi → chip **`esp32`**
- **Trong:** mô hình bàn · đèn/bơm/quạt/cửa · face + app + Xiaozhi · FCM gas (Android)
- **Ngoài:** hàng loạt · iOS push chính thức · khóa thương mại

---

## 4. Kiến trúc (1 câu + 3 chuỗi)

*Mọi ý định hội tụ MQTT; ESP32 là node chấp hành duy nhất.*

| Kênh | Chuỗi |
|------|--------|
| Mặt | Camera → YuNet → MobileFaceNet → cosine 1:N → MQTT cửa → servo |
| App | Chip `esp32` → POWER hoặc AUTO + rules |
| Giọng | Nói → STT → LLM → MCP → MQTT → TTS |

---

## 5. Công nghệ nhớ nhanh

Flutter + FFI + **NCNN** · MQTT WSS · ESP32 · Xiaozhi MCP · FCM Android  
HW: DHT11, quang, gas, đất, mưa, HC-SR04, relay, servo, OLED, buzzer  
Wi-Fi: double-reset → AP **SmartHome** → **192.168.4.1** (2.4 GHz)

---

## 6. Demo (thứ tự)

Phần cứng → login → Chip `esp32` → MANUAL → Face mở cửa → (AUTO/gas) → Xiaozhi → kết luận 3 kênh

---

## 7. Kết quả · hạn chế · hướng đi

**Đạt:** nguyên mẫu 3 kênh · APK/IPA · firmware + bridge · demo + giải thích hạn chế được  

**Hạn chế:** ánh sáng/góc · threshold cố định · sai Chip ID · latency STT/LLM · iOS không FCM · mô hình lab  

**Tiếp:** adaptive threshold · đa nhà · riêng tư gallery · STEM kit · đo latency Xiaozhi  

---

## 8. Kết luận nói miệng (~20 giây)

> Face AIoT = Flutter+NCNN + ESP32 AUTO + Xiaozhi tiếng Việt trên MQTT — nguyên mẫu STEM trình diễn được và giải thích được hạn chế. Xin cảm ơn hội đồng.

---

## 9. 5 câu hỏi hay gặp (A siêu ngắn)

1. **Sao không camera cố định?** — Rẻ hơn, riêng tư hơn, người chủ động bật nhận diện.  
2. **0.45 là gì?** — Ngưỡng cosine; ≥ thì mở cửa; chọn thực nghiệm.  
3. **`123` vs `esp32`?** — Legacy ESP8266 vs SmartHome ESP32 hiện tại.  
4. **Xiaozhi điều khiển sao?** — STT→LLM→MCP→MQTT→ESP32.  
5. **Phải khóa thương mại?** — Không; nguyên mẫu STEM / lab.

---

*In 1–2 trang A4. Học sâu: `docs/thuyet-trinh-hoc-thuoc.md`.*
