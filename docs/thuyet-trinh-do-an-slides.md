# Outline slide — Face AIoT

Dùng kèm `docs/thuyet-trinh-do-an.md`. Mỗi mục = một slide (hoặc hai nếu cần ảnh).

---

## Slide 1 — Trang bìa

- **Face AIoT** — Nhà thông minh tích hợp nhận diện khuôn mặt & IoT
- Phụ đề: App Flutter + ESP32 + Xiaozhi (giọng nói tiếng Việt)
- Repo: `face_alot` · phiên bản app gợi ý: v1.1.7

## Slide 2 — Nội dung trình bày

1. Vấn đề & lý do chọn đề tài  
2. Mục tiêu & phạm vi  
3. Kiến trúc hệ thống  
4. Công nghệ & chức năng  
5. Demo  
6. Kết quả, hạn chế, hướng phát triển  

## Slide 3 — Vấn đề

- Muốn mở cửa không chìa nhưng e ngại camera cố định  
- Muốn điều khiển tiếng Việt, chi phí STEM  
- Demo thương mại thường rời rạc hoặc khóa hệ sinh thái  
→ Cần **một kiến trúc tích hợp, đo được, giải thích được**

## Slide 4 — Câu hỏi nghiên cứu

Làm sao thiết kế nhà thông minh STEM kết hợp:

- Nhận diện khuôn mặt trên **di động**  
- **AUTO/MANUAL** trên ESP32  
- Giọng nói **Xiaozhi**  
trên **cùng MQTT**, đủ ổn định để trình diễn?

## Slide 5 — Mục tiêu

- Nguyên mẫu end-to-end ba kênh điều khiển  
- Mở cửa khi cosine ≥ **0.45**  
- Rule AUTO an toàn (gas, mưa, mực nước)  
- Bridge giọng nói → MQTT chip **`esp32`**

## Slide 6 — Phạm vi

**Trong:** mô hình bàn thí nghiệm; đèn/bơm/quạt/cửa; face + app + Xiaozhi; FCM gas (Android)  
**Ngoài:** sản xuất hàng loạt; iOS push chính thức; khóa cửa thương mại

## Slide 7 — Kiến trúc tổng thể

Sơ đồ: App (NCNN) · Xiaozhi (MCP) · Broker MQTT · SmartHome_ESP32 · (FCM bridge)

Một câu: *Mọi ý định hội tụ MQTT; ESP32 là node chấp hành.*

## Slide 8 — Luồng mở cửa bằng mặt

Camera → YuNet → MobileFaceNet → identify 1:N → MQTT cửa → servo

## Slide 9 — Luồng MANUAL / AUTO

App Chip ID `esp32` → lệnh thiết bị **hoặc** mode + rules → cảm biến điều khiển

## Slide 10 — Luồng Xiaozhi

Nói tiếng Việt → STT/LLM → MCP tools → bridge → MQTT → TTS phản hồi

## Slide 11 — Công nghệ

| Lớp | Stack |
|-----|--------|
| App | Flutter, FFI, NCNN |
| Face | YuNet + MobileFaceNet, cosine 0.45 |
| IoT | ESP32, MQTT WSS |
| Voice | Xiaozhi + MCP Docker |
| Push | FCM Android |

## Slide 12 — Phần cứng SmartHome

OLED, DHT11, quang, gas, đất, mưa, HC-SR04, relay, servo, buzzer  
Portal Wi-Fi: double-reset → `SmartHome` → `192.168.4.1`

## Slide 13 — Chức năng app

Auth · Đăng ký mặt · Unlock realtime · Smart Control · Rule AUTO · Cảnh báo gas

## Slide 14 — Kịch bản demo (checklist)

1. Kết nối nhà `esp32`  
2. MANUAL đèn/bơm  
3. Face mở cửa  
4. AUTO / gas (tuỳ chọn)  
5. Xiaozhi lệnh tiếng Việt  

## Slide 15 — Kết quả đạt được

- Ba kênh trên một broker  
- APK/IPA phát hành · firmware + bridge hoàn chỉnh  
- Đủ sáng → mở cửa khi đạt ngưỡng; điều kiện xấu → giải thích được  

## Slide 16 — Hạn chế

Ánh sáng/góc mặt · threshold cố định · Chip ID sai · độ trễ STT/LLM · iOS không FCM · mô hình lab

## Slide 17 — Hướng phát triển

Adaptive threshold · đa nhà · riêng tư gallery · iOS push · STEM kit · đo latency từng khâu

## Slide 18 — Kết luận

Face AIoT = **Flutter+NCNN** + **ESP32 AUTO** + **Xiaozhi tiếng Việt** trên MQTT — nguyên mẫu STEM trình diễn được và giải thích được hạn chế.

**Cảm ơn — Q&A / Demo**

---

## Gợi ý thiết kế slide

- Mỗi slide 1 ý; tối đa 5–6 gạch đầu dòng  
- Chèn ảnh: OLED, app Smart Control, sơ đồ khối, cửa servo  
- Font rõ; tránh đoạn văn dài (phần dài để trong `thuyet-trinh-do-an.md`)  
