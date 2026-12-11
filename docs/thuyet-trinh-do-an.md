# Thuyết trình đồ án — Face AIoT (`face_alot`)

**Tên dự án:** Nhà thông minh tích hợp nhận diện khuôn mặt và điều khiển IoT qua ứng dụng di động (Face AIoT), kết hợp trợ lý giọng nói tiếng Việt Xiaozhi.

**Repo / sản phẩm:** `D:\duongpv\face_alot` · App Flutter `face_alot` (v1.1.7) · Firmware `SmartHome_ESP32` · Bridge MCP Xiaozhi · Broker MQTT.

**Đối tượng dùng tài liệu này:** thuyết trình đồ án / STEM / demo hội đồng — đọc tuần tự hoặc dùng kèm outline slide `docs/thuyet-trinh-do-an-slides.md`.

---

## 0. Mở đầu (30–45 giây)

Kính chào hội đồng / thầy cô / các bạn.

Nhóm trình bày nguyên mẫu **Face AIoT**: nhà thông minh chi phí phù hợp môi trường học tập, kết hợp **ba kênh điều khiển** trên cùng một broker MQTT:

1. **Khuôn mặt trên điện thoại** → mở cửa  
2. **App thủ công / tự động (MANUAL / AUTO)** theo cảm biến  
3. **Giọng nói tiếng Việt** qua Xiaozhi (ESP32-S3) + MCP bridge  

Điểm khác biệt: nhận diện chạy **on-device (NCNN)**, không phụ thuộc camera cố định; node chấp hành là **ESP32** với rule an toàn (gas, hết nước, mưa); ý định người dùng (mặt / tay / nói) đều ánh xạ về **cùng topic MQTT**.

---

## 1. Vấn đề và lý do chọn đề tài

### 1.1. Thực trạng

| Nhu cầu thực tế | Hạn chế giải pháp phổ biến |
|-----------------|----------------------------|
| Mở cửa không chìa, tiện nhưng vẫn kiểm soát người | Camera cố định / khóa hệ sinh thái đắt |
| Điều khiển nhà bằng tiếng Việt | Nhiều trợ lý kém hỗ trợ tiếng Việt hoặc khóa cloud |
| Cảnh báo gas / hết nước trên mô hình học cụ | Demo rời: chỉ app, chỉ relay, chỉ chatbot |
| Ngân sách STEM / học sinh–sinh viên | Giải pháp thương mại khó tái tạo và giải thích |

### 1.2. Bài toán then chốt

Không chỉ «có AI», mà là **tích hợp ba kênh** trên một kiến trúc thống nhất, **đo được** (đúng / sai / độ trễ) và **giải thích được khi sai** (ánh sáng, ngưỡng cosine, Chip ID, khoảng cách nói, tạp âm).

### 1.3. Câu hỏi nghiên cứu (tóm tắt)

> Làm thế nào thiết kế và kiểm chứng mô hình nhà thông minh chi phí phù hợp STEM, kết hợp nhận diện khuôn mặt trên di động, điều khiển AUTO/MANUAL trên ESP32 và trợ lý giọng nói tiếng Việt Xiaozhi trên cùng MQTT, đủ ổn định để trình diễn và giải thích hạn chế?

---

## 2. Mục tiêu

### 2.1. Mục tiêu chung

Thiết kế, chế tạo và kiểm chứng nguyên mẫu **Face AIoT + SmartHome_ESP32 + Xiaozhi MCP**, hướng tới:

- Mở cửa khi nhận diện đạt **ngưỡng tin cậy** (cosine ≥ 0.45)  
- Phản hồi giọng nói ở điều kiện chuẩn (≈ 1 m, tạp âm thấp) trong khoảng thời gian trình diễn được (mục tiêu kỹ thuật báo cáo: dưới ~2 giây)  
- Rule AUTO an toàn: gas → còi; mưa → dừng bơm; mực nước / đất khô → bơm theo cấu hình  

### 2.2. Mục tiêu cụ thể

1. Hoàn thiện firmware **SmartHome_ESP32** (cảm biến, actuator, OLED, portal Wi-Fi, MQTT chip `esp32`).  
2. Xây dựng app **Face AIoT** (auth, đăng ký / nhận diện khuôn mặt, smart control, rule AUTO).  
3. Kết nối **Xiaozhi** (STT / LLM / TTS) qua **MCP bridge** tới topic `cmnd/esp32_*`.  
4. Tích hợp end-to-end MQTT + checklist thử nghiệm / phát hành APK–IPA.

### 2.3. Giả thuyết kỹ thuật

Nếu thống nhất **Chip ID / topic MQTT** và tối ưu ngưỡng (cosine, gas, mực nước), thì ba kênh điều khiển thực thi đúng phần lớn lệnh ở điều kiện chuẩn; khi ánh sáng kém / góc nghiêng / khoảng cách nói tăng / tạp âm cao, tỷ lệ đúng giảm — và có thể giải thích bằng chuỗi xử lý tương ứng.

---

## 3. Phạm vi

### 3.1. Trong phạm vi

- Mô hình bàn thí nghiệm / học cụ nhà thông minh  
- Mở cửa bằng nhận diện trên **app điện thoại** (không bắt buộc camera cố định)  
- Điều khiển đèn, bơm, quạt, cửa (servo)  
- Cảm biến: DHT11, quang, gas, đất, mưa, HC-SR04 (mực nước), OLED  
- Chế độ **MANUAL / AUTO** + rule cấu hình từ app  
- Giọng nói tiếng Việt qua bo **Xiaozhi ESP32-S3** + bridge Docker  
- Cảnh báo gas trên app (MQTT khi mở app; **FCM Android** khi tắt app)  

### 3.2. Ngoài phạm vi (không cam kết trong đồ án)

- Sản xuất hàng loạt / chứng nhận an toàn điện dân dụng đầy đủ  
- Push iOS khi không có Apple Developer (IPA unsigned)  
- Thay thế hoàn toàn khóa cửa thương mại / hệ thống bảo mật cấp doanh nghiệp  
- Camera giám sát 24/7 cố định tại cửa  

### 3.3. Ranh giới kỹ thuật chính

| Thành phần | Lựa chọn trong dự án |
|------------|----------------------|
| Chip MQTT SmartHome | `esp32` (khác ESP8266 legacy `123`) |
| App | Flutter + Dart FFI → NCNN C/C++ |
| Nhận diện | On-device detect + embed; identify 1:N qua API / gallery |
| Broker | `wss://mqtt.duynguyen.io.vn/mqtt` |
| Auth / face API | `https://duynguyen.io.vn` (Docker / Cloudflare) |

---

## 4. Kiến trúc hệ thống

### 4.1. Sơ đồ khối (mô tả thuyết trình)

```text
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────────┐
│  App Face AIoT  │     │  Xiaozhi ESP32-S3│     │  Cảm biến / người   │
│  Flutter+NCNN   │     │  STT / LLM / TTS │     │  (ánh sáng, gas…)   │
└────────┬────────┘     └────────┬─────────┘     └──────────┬──────────┘
         │ MQTT WSS              │ MCP tools                 │ GPIO
         │ Auth/Face API         ▼                           ▼
         │              ┌──────────────────┐        ┌──────────────────┐
         └─────────────►│  MQTT Broker WSS │◄───────│ SmartHome_ESP32  │
                        │  duynguyen.io.vn │        │  đèn/bơm/quạt/cửa│
                        └────────┬─────────┘        │  OLED + AUTO     │
                                 │                  └──────────────────┘
                    ┌────────────┴────────────┐
                    │ gas_fcm_bridge (FCM)    │
                    │ xiaozhi_mcp_bridge      │
                    └─────────────────────────┘
```

**Ý chính khi thuyết trình:** mọi kênh đều hội tụ về MQTT; ESP32 là **node chấp hành duy nhất** cho mô hình; app và Xiaozhi là **hai mặt điều khiển** + kênh nhận diện mặt.

### 4.2. Luồng mở cửa bằng khuôn mặt

1. Người dùng đăng nhập app → vào **Nhận diện / Mở cửa**.  
2. Camera lấy khung hình → **YuNet** detect → **MobileFaceNet** embedding (NCNN qua FFI).  
3. Probe so khớp gallery **1:N** (cosine, ngưỡng 0.45, top-K + margin).  
4. Nếu **accepted** → publish MQTT `cmnd/{chipId}_door_livingroom1/POWER` = `ON` (và/hoặc topic face).  
5. ESP32 quay **servo**, giữ cửa theo `doorHoldSec`, tự đóng; OLED / tele phản hồi trạng thái.  
6. Cooldown ~5 giây giữa hai lần mở để tránh spam.

### 4.3. Luồng MANUAL / AUTO trên app

1. App kết nối MQTT với **Chip ID** (mặc định `esp32`).  
2. **MANUAL:** chạm đèn / bơm / quạt / cửa → `cmnd/esp32_*/POWER`.  
3. **AUTO:** app gửi mode + JSON rules → firmware áp dụng:  
   - Tối → đèn  
   - Hết nước / đất khô → bơm (đang mưa → dừng bơm)  
   - Nhiệt cao / gas → quạt  
   - Gas → còi (+ mở cửa / bơm nếu bật rule)  
4. Telemetry `tele/esp32_vitals/status` cập nhật UI và OLED.

### 4.4. Luồng giọng nói Xiaozhi

1. Người nói tiếng Việt vào Xiaozhi → STT → LLM.  
2. LLM gọi tool MCP (`control_light`, `control_door`, `read_temperature`, …).  
3. Bridge Docker ánh xạ tool → MQTT chip `esp32`.  
4. ESP32 thực thi; bridge đọc cache telemetry → TTS trả lời (ví dụ nhiệt độ).

### 4.5. Luồng cảnh báo gas khi tắt app (Android)

```text
ESP gasAlert=1 → MQTT vitals → gas_fcm_bridge → Firebase FCM → thông báo Android
```

iOS (IPA unsigned): cảnh báo khi **app đang mở** (MQTT + local notification).

---

## 5. Công nghệ sử dụng

### 5.1. Phần mềm

| Lớp | Công nghệ |
|-----|-----------|
| Mobile UI | Flutter / Dart, Provider, Camera |
| Face AI on-device | NCNN (C/C++), Dart **FFI**, YuNet detect, MobileFaceNet embed |
| Matching | Cosine similarity, ngưỡng 0.45 |
| IoT messaging | MQTT over **WSS** |
| Backend | Auth + Face API (Docker), gallery MongoDB |
| Push | Firebase Cloud Messaging (Android) |
| Voice bridge | Node.js MCP server, Docker Compose |
| CI / Release | GitHub Actions → APK + IPA unsigned, tag `v*` |

### 5.2. Phần cứng (SmartHome ESP32 — tóm tắt)

| Nhóm | Linh kiện chính |
|------|-----------------|
| MCU | ESP32 |
| Hiển thị | OLED 0.96" SSD1306 (I2C GPIO21/22) |
| Cảm biến | DHT11, quang, gas, đất, mưa, HC-SR04 |
| Chấp hành | Relay đèn / bơm / quạt, servo cửa SG90, buzzer |
| Cấu hình mạng | SoftAP portal `SmartHome` → `192.168.4.1` (double-reset) |
| Voice (tách bo) | Xiaozhi ESP32-S3 |

Chi tiết chân: xem `firmware/SmartHome_ESP32/README.md`.

### 5.3. Topic MQTT chính (chip `esp32`)

| Việc | Topic (ví dụ) |
|------|----------------|
| Đèn | `cmnd/esp32_led1/POWER` |
| Bơm | `cmnd/esp32_pump/POWER` |
| Quạt | `cmnd/esp32_fan…` / map bridge |
| Cửa | `cmnd/esp32_door_livingroom1/POWER` |
| Mode | `cmnd/esp32_mode/POWER` = `AUTO` \| `MANUAL` |
| Rules | `cmnd/esp32_rules/SET` (JSON) |
| Telemetry | `tele/esp32_vitals/status` |

---

## 6. Các chức năng chính của sản phẩm

### 6.1. Ứng dụng Face AIoT

- Đăng ký / đăng nhập / quên mật khẩu (API)  
- Đăng ký khuôn mặt nhiều người / nhiều mẫu  
- Nhận diện realtime → mở cửa MQTT  
- Smart Control: Chip ID, trạng thái nhà, thiết bị, rule AUTO  
- Cảnh báo gas trên UI; FCM Android khi tắt app  
- Phát hành: APK Android, IPA iOS (sideload)  

### 6.2. Firmware SmartHome_ESP32

- MANUAL / AUTO  
- Portal Wi-Fi khi đổi mạng  
- OLED trạng thái / rules  
- An toàn: còi gas, dừng bơm khi mưa, ngưỡng mực nước  

### 6.3. Xiaozhi MCP bridge

Tool tiêu biểu: `control_light`, `control_pump`, `control_fan`, `control_door`, `set_control_mode`, `set_auto_rules`, `read_home_status`, `read_temperature`, `read_humidity`, `read_water_level`.

### 6.4. Cấu trúc mã nguồn (để hội đồng hỏi sâu)

```text
lib/                      Flutter UI + FFI
native/face_ncnn/         Engine NCNN C++
assets/models/            face_detect + mobilefacenet (.param/.bin)
firmware/SmartHome_ESP32/ Firmware Arduino
firmware/SmartHome_ESP8266/ Bản legacy chip 123
server/gas_fcm_bridge/    MQTT → FCM
server/xiaozhi_mcp_bridge/ Xiaozhi MCP → MQTT
docs/                     Hướng dẫn cài app, FCM, thuyết trình
```

---

## 7. Kịch bản demo đề xuất (5–8 phút)

Dùng checklist này khi trình diễn sống. Chuẩn bị trước: ESP32 đã Wi-Fi + MQTT, Chip ID `esp32`, gallery đã có ≥ 1 khuôn mặt hợp lệ, Xiaozhi đã gắn MCP (nếu demo giọng nói).

| # | Bước | Việc làm | Kết quả mong đợi |
|---|------|----------|------------------|
| 1 | Giới thiệu mô hình | Chỉ ESP32, OLED, cửa servo, relay | Hội đồng thấy phần cứng thật |
| 2 | App login | Đăng nhập Face AIoT | Vào Home / Smart Control |
| 3 | Kết nối nhà | Chip ID = `esp32` | «Đã kết nối · esp32» |
| 4 | MANUAL | Bật/tắt đèn, bơm hoặc quạt | Thiết bị phản hồi; OLED/tele cập nhật |
| 5 | Face unlock | Màn nhận diện → nhìn camera (đủ sáng) | Cửa mở rồi tự đóng |
| 6 | Face reject (tuỳ chọn) | Người chưa đăng ký / che mặt | Không mở cửa |
| 7 | AUTO | Bật AUTO + giải thích rule | Tối/đất khô/gas theo kịch bản đã chuẩn bị |
| 8 | Gas (tuỳ chọn) | Kích hoạt cảm biến / mô phỏng alert | Còi + dialog app; Android FCM nếu tắt app |
| 9 | Xiaozhi | «Bật đèn» / «Nhiệt độ bao nhiêu?» | Thiết bị đổi + TTS trả lời |
| 10 | Đóng | Tóm tắt 3 kênh + hạn chế | Chuyển Q&A |

**Nếu Wi-Fi demo đổi mạng:** double-reset ESP32 → nối AP `SmartHome` → `http://192.168.4.1` → chọn Wi-Fi nhà (xem `docs/HUONG_DAN_CAI_APP_VA_SETUP_WIFI.md`).

---

## 8. Kết quả đạt được

### 8.1. Sản phẩm hoàn chỉnh

- Nguyên mẫu **end-to-end** ba kênh điều khiển trên một broker  
- App phát hành (ví dụ **v1.1.7** trên GitHub Releases: APK + IPA)  
- Firmware SmartHome_ESP32 có pinout, portal, AUTO/MANUAL, OLED  
- Bridge Xiaozhi MCP (Docker image / compose) và gas FCM bridge  
- Bộ tài liệu: README, hướng dẫn cài app/Wi-Fi, FCM, báo cáo tiến độ tuần, hồ sơ STEM  

### 8.2. Kết quả chức năng (diễn đạt thuyết trình)

- **MQTT / MANUAL / AUTO:** lệnh app tới đúng topic khi Chip ID khớp; AUTO áp dụng rule cảm biến đã cấu hình.  
- **Khuôn mặt:** sau đăng ký gallery, điều kiện đủ sáng → mở cửa khi đạt ngưỡng; thiếu sáng / góc nghiêng → tỷ lệ accepted giảm (đúng giả thuyết điều kiện ảnh hưởng).  
- **Giọng nói:** ở khoảng cách gần, tạp âm thấp, lệnh đơn giản thực thi ổn định hơn; khoảng cách xa / ồn → STT dễ lệch → tỷ lệ đúng giảm có thể giải thích theo chuỗi STT–LLM–mạng.  
- **An toàn mô hình:** gas kích hoạt còi; mưa chặn bơm; tải 220 V qua rơ-le cách ly; nguồn điều khiển thấp áp.  

### 8.3. Điểm mới / đóng góp

1. **Tích hợp thống nhất** mặt + tay (app) + giọng nói trên MQTT thay vì các demo rời.  
2. **Nhận diện on-device NCNN** trên điện thoại → giảm phụ thuộc máy chủ ở bước trích đặc trưng; chỉ dùng camera khi người chủ động mở tính năng.  
3. **Rule AUTO + telemetry** minh bạch trên OLED và app — phù hợp giảng dạy STEM (nhìn được trạng thái).  
4. **Tiếng Việt** qua Xiaozhi MCP tới cùng node chấp hành.  

---

## 9. Hạn chế

| Hạn chế | Hệ quả khi demo / triển khai |
|---------|------------------------------|
| Ánh sáng / góc mặt | False reject tăng |
| Cosine threshold cố định 0.45 | Cần tinh chỉnh theo tập mẫu thực tế |
| Sai Chip ID / topic | App «đã kết nối» nhưng thiết bị không phản hồi |
| Độ trễ giọng nói phụ thuộc mạng + STT/LLM | Không đảm bảo < 2 s mọi điều kiện |
| iOS push | Không FCM với IPA unsigned |
| Mô hình bàn thí nghiệm | Chưa phải sản phẩm khóa cửa thương mại |
| Wi-Fi 5 GHz-only / mật khẩu sai | Portal cấu hình thất bại (ưu tiên 2.4 GHz) |
| Dữ liệu khuôn mặt | Chỉ dùng thử nghiệm có đồng ý; cần quy trình bảo mật/xóa mẫu rõ ràng hơn nếu mở rộng |

---

## 10. Hướng phát triển

1. **Tăng độ bền nhận diện:** thêm mẫu đa góc/ánh sáng; adaptive threshold; chống spoof cơ bản (ảnh in).  
2. **Đa nhà / đa phòng:** quản lý nhiều Chip ID, nhóm thiết bị, lịch sử lệnh.  
3. **An toàn & riêng tư:** mã hóa gallery, TTL xóa embedding, audit log mở cửa.  
4. **iOS push chính thức** khi có Apple Developer; harden FCM.  
5. **Rule thông minh hơn:** lịch theo giờ, kết hợp thời tiết, cảnh báo hết nước gửi người thân.  
6. **Đóng gói STEM kit:** sơ đồ lắp ráp một trang, checklist bài Lab 45–90 phút.  
7. **Tối ưu Xiaozhi:** giảm tool ảo, prompt ngắn, đo latency từng khâu (STT / LLM / MQTT / actuator).  

---

## 11. Kết luận (slide / lời kết)

Face AIoT chứng minh được một kiến trúc **nhà thông minh STEM** khả thi: **Flutter + NCNN** cho nhận diện mở cửa, **ESP32** cho chấp hành và AUTO an toàn, **Xiaozhi MCP** cho tiếng Việt — cả ba hội tụ MQTT. Hệ thống đủ để **trình diễn và đo–giải thích hạn chế**; hướng tiếp theo tập trung độ bền nhận diện, đa thiết bị và quy trình riêng tư dữ liệu khuôn mặt.

**Xin cảm ơn hội đồng. Nhóm sẵn sàng demo và trả lời câu hỏi.**

---

## 12. Phụ lục thuyết trình

### 12.1. Câu hỏi thường gặp (gợi ý trả lời ngắn)

**Q. Vì sao không dùng camera cố định / Raspberry Pi?**  
A. Giảm chi phí và camera «luôn nhìn»; người dùng chủ động bật nhận diện trên điện thoại; phù hợp STEM và riêng tư hơn.

**Q. NCNN khác TFLite/MediaPipe chỗ nào trong dự án này?**  
A. Detect dùng YuNet NCNN (~213 KB) thay BlazeFace TFLite vì hướng runtime NCNN thống nhất với MobileFaceNet đã convert `onnx2ncnn`.

**Q. App và ESP32 có bắt buộc cùng Wi-Fi không?**  
A. Không bắt buộc nếu cả hai ra Internet (MQTT WSS). Cùng Wi-Fi nhà thường ổn định hơn khi demo tại chỗ.

**Q. Chip `123` và `esp32` khác gì?**  
A. ESP8266 legacy dùng `123`; SmartHome ESP32 hiện tại dùng `esp32` để tránh trùng topic.

**Q. Làm sao đổi Wi-Fi nhà?**  
A. Double-reset → AP `SmartHome` → `192.168.4.1` → chọn SSID mới (tài liệu `HUONG_DAN_CAI_APP_VA_SETUP_WIFI.md`).

### 12.2. Tài liệu liên quan trong repo

| File | Nội dung |
|------|----------|
| `README.md` | Tổng quan app, MQTT, model, CI |
| `firmware/SmartHome_ESP32/README.md` | Pinout, AUTO, Xiaozhi |
| `docs/HUONG_DAN_CAI_APP_VA_SETUP_WIFI.md` | Cài APK/IPA + portal Wi-Fi |
| `docs/FCM_SETUP.md` | Cảnh báo gas khi tắt app |
| `server/xiaozhi_mcp_bridge/README.md` | MCP tools & Docker |
| `docs/thuyet-trinh-do-an-slides.md` | Outline slide từng trang |
| `report/README_bao_cao_tuan.md` | Báo cáo tiến độ tuần 1–4 |

### 12.3. Thời lượng gợi ý

| Phần | Thời gian |
|------|-----------|
| Vấn đề + mục tiêu + phạm vi | 2–3 phút |
| Kiến trúc + công nghệ | 2–3 phút |
| Demo sống | 4–6 phút |
| Kết quả + hạn chế + hướng phát triển | 1–2 phút |
| Q&A | linh hoạt |

---

*Tài liệu thuyết trình đồ án Face AIoT — soạn từ README, firmware, app `lib/`, bridge server và báo cáo dự án trong repo `face_alot`.*
