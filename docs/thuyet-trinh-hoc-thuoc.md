# Học thuộc thuyết trình — Face AIoT

**Cách dùng:** học từng mục theo thứ tự. Mỗi mục có **1 câu lõi** → **bullet nhớ** → **nói miệng**. Phần Q&A học riêng trước ngày bảo vệ.

**Tài liệu gốc (không thay thế):** `thuyet-trinh-do-an.md` · `thuyet-trinh-do-an-slides.md`

---

## A. Bản đồ 1 phút (học thuộc trước)

> **Face AIoT = 3 kênh điều khiển → cùng MQTT → ESP32 chấp hành.**

| Kênh | Người dùng làm gì | Công nghệ |
|------|-------------------|-----------|
| 1. Mặt | Nhìn camera app | Flutter + NCNN (YuNet + MobileFaceNet) |
| 2. Tay / AUTO | Chạm app hoặc rule cảm biến | Smart Control + firmware |
| 3. Giọng | Nói tiếng Việt | Xiaozhi + MCP bridge |

**Số cần nhớ:** Chip ID `esp32` · cosine ≥ **0.45** · portal `192.168.4.1` · AP `SmartHome`

---

## B. Mở đầu (học thuộc nguyên văn ~40 giây)

**Nói miệng:**

> Kính chào hội đồng. Nhóm trình bày nguyên mẫu **Face AIoT**: nhà thông minh chi phí phù hợp học tập, kết hợp **ba kênh** trên cùng broker MQTT: mở cửa bằng **khuôn mặt** trên điện thoại, điều khiển **app MANUAL/AUTO**, và **giọng nói tiếng Việt** qua Xiaozhi. Điểm khác biệt: nhận diện chạy **trên máy** bằng NCNN, không cần camera cố định; mọi lệnh đều về **MQTT**, ESP32 là node chấp hành.

**Bullet nhớ:** chào → Face AIoT → 3 kênh → MQTT → on-device → ESP32

---

## C. Vấn đề & lý do chọn đề tài (~1 phút)

**1 câu lõi:** Demo thương mại thường đắt, khóa hệ sinh thái, hoặc rời rạc — thiếu kiến trúc tích hợp vừa làm được vừa giải thích được.

**Bullet nhớ:**
- Muốn mở cửa không chìa nhưng e camera cố định
- Muốn điều khiển tiếng Việt, ngân sách STEM
- Cần **đo được / giải thích được khi sai** (ánh sáng, ngưỡng, Chip ID, tạp âm)

**Nói miệng:**

> Thực tế học sinh–sinh viên cần mô hình nhà thông minh vừa lắp được vừa giải thích được. Giải pháp thương mại thường đắt hoặc khóa cloud. Bài toán của nhóm không chỉ «có AI», mà là **tích hợp ba kênh** trên một kiến trúc thống nhất.

**Câu hỏi nghiên cứu (học 1 câu):**

> Làm sao thiết kế nhà thông minh STEM: nhận diện trên di động + AUTO/MANUAL ESP32 + Xiaozhi tiếng Việt, trên **cùng MQTT**, đủ ổn định để trình diễn và giải thích hạn chế?

---

## D. Mục tiêu & phạm vi (~1 phút)

**Mục tiêu — bullet nhớ:**
1. Nguyên mẫu end-to-end **3 kênh**
2. Mở cửa khi cosine ≥ **0.45**
3. AUTO an toàn: gas → còi; mưa → dừng bơm; mực nước / đất khô → bơm
4. Xiaozhi → MCP → MQTT chip **`esp32`**

**Trong phạm vi:** mô hình bàn thí nghiệm · đèn/bơm/quạt/cửa · face + app + Xiaozhi · FCM gas (Android)

**Ngoài phạm vi:** sản xuất hàng loạt · iOS push chính thức · khóa cửa thương mại

**Nói miệng:**

> Mục tiêu là nguyên mẫu đủ demo: mở cửa đạt ngưỡng tin cậy, rule AUTO an toàn, và giọng nói tiếng Việt về cùng ESP32. Phạm vi là mô hình học cụ — không cam kết khóa thương mại hay chứng nhận điện dân dụng.

---

## E. Kiến trúc (học thuộc sơ đồ bằng lời)

**1 câu lõi:** App và Xiaozhi là hai mặt điều khiển; ESP32 là **node chấp hành duy nhất**; mọi thứ hội tụ **MQTT WSS**.

**Sơ đồ nhớ nhanh:**

```text
App Face AIoT (NCNN) ──┐
Xiaozhi (MCP bridge) ──┼──► MQTT Broker ──► SmartHome_ESP32
Cảm biến (GPIO) ───────┘         │
                           gas_fcm_bridge (Android)
```

**3 luồng — học theo chuỗi từ trái sang phải:**

| Luồng | Chuỗi nhớ |
|-------|-----------|
| Mặt | Camera → YuNet → MobileFaceNet → cosine 1:N → MQTT cửa → servo |
| MANUAL/AUTO | Chip `esp32` → lệnh POWER **hoặc** mode + rules JSON → cảm biến |
| Giọng | Nói → STT → LLM → MCP tool → bridge → MQTT → TTS |

**Nói miệng (kiến trúc):**

> Hệ thống có app Flutter nhận diện on-device, bo Xiaozhi xử lý giọng nói, và ESP32 điều khiển thiết bị. Cả hai kênh điều khiển đều publish MQTT; ESP32 subscribe và chấp hành. Cảnh báo gas khi tắt app dùng bridge FCM trên Android.

**Nói miệng (mở cửa):**

> Người dùng mở màn nhận diện, camera lấy khung hình, YuNet phát hiện mặt, MobileFaceNet tạo embedding, so khớp gallery theo cosine. Đạt ngưỡng 0.45 thì publish lệnh mở cửa; servo quay, giữ theo doorHoldSec rồi tự đóng.

---

## F. Công nghệ & phần cứng (số + tên)

**Stack nhớ:**
- App: **Flutter** + Dart **FFI** → **NCNN** C++
- Face: **YuNet** detect + **MobileFaceNet** embed · cosine **0.45**
- IoT: **ESP32** · MQTT **WSS** · Chip **`esp32`**
- Voice: **Xiaozhi ESP32-S3** + **MCP** Docker
- Push: **FCM** (Android); iOS chỉ khi app mở

**Phần cứng nhớ nhóm:**
- Cảm biến: DHT11, quang, gas, đất, mưa, HC-SR04 (mực nước)
- Chấp hành: relay đèn/bơm/quạt, servo SG90, buzzer
- Hiển thị: OLED 0.96" I2C
- Wi-Fi: double-reset → AP `SmartHome` → `192.168.4.1`

**Topic nhớ vài cái (đủ trả lời):**
- Đèn: `cmnd/esp32_led1/POWER`
- Cửa: `cmnd/esp32_door_livingroom1/POWER`
- Mode: `cmnd/esp32_mode/POWER` = AUTO | MANUAL
- Tele: `tele/esp32_vitals/status`

**Nói miệng:**

> Phần mềm chính là Flutter với engine NCNN on-device. Phần cứng SmartHome ESP32 gồm cảm biến môi trường, relay, servo cửa và OLED. Đổi Wi-Fi bằng portal SoftAP sau double-reset.

---

## G. Chức năng sản phẩm (3 khối)

**App:** Auth · đăng ký mặt · unlock realtime · Smart Control · rule AUTO · cảnh báo gas

**Firmware:** MANUAL/AUTO · portal Wi-Fi · OLED · an toàn gas/mưa/mực nước

**Xiaozhi MCP:** bật tắt đèn/bơm/quạt/cửa · đọc nhiệt độ/độ ẩm/mực nước · set mode/rules

**Nói miệng:**

> App quản lý tài khoản và khuôn mặt, điều khiển nhà và cảnh báo. Firmware chạy rule AUTO và an toàn. Bridge Xiaozhi ánh xạ lệnh tiếng Việt sang MQTT cùng chip.

---

## H. Demo — checklist nói khi trình diễn

Học thứ tự, đừng học dài:

1. Chỉ phần cứng (ESP32, OLED, cửa, relay)
2. Login app → Chip ID **`esp32`** → «Đã kết nối»
3. MANUAL: đèn / bơm / quạt
4. Face unlock (đủ sáng) → cửa mở rồi tự đóng
5. (Tuỳ chọn) người lạ / che mặt → không mở
6. (Tuỳ chọn) AUTO / gas → còi
7. Xiaozhi: «Bật đèn» / «Nhiệt độ bao nhiêu?»
8. Đóng: tóm tắt 3 kênh + hạn chế → Q&A

**Nếu Wi-Fi lỗi:** double-reset → `SmartHome` → `192.168.4.1` → chọn Wi-Fi **2.4 GHz**

---

## I. Kết quả · hạn chế · hướng phát triển (~1.5 phút)

### Kết quả — 4 ý

1. Nguyên mẫu **end-to-end** 3 kênh trên một broker  
2. App phát hành (APK + IPA), firmware + bridge hoàn chỉnh  
3. Đủ sáng → mở cửa đạt ngưỡng; điều kiện xấu → **giải thích được**  
4. Điểm mới: tích hợp thống nhất + on-device + AUTO minh bạch + tiếng Việt Xiaozhi  

**Nói miệng:**

> Nhóm đạt nguyên mẫu ba kênh trên cùng MQTT, có app phát hành và firmware đủ portal, AUTO, OLED. Kết quả đúng giả thuyết: điều kiện chuẩn ổn định hơn; thiếu sáng, góc nghiêng, tạp âm làm tỷ lệ đúng giảm và giải thích được theo từng khâu.

### Hạn chế — học 6 ý ngắn

| Hạn chế | Nói nhanh |
|---------|-----------|
| Ánh sáng / góc mặt | False reject tăng |
| Threshold cố định 0.45 | Cần tinh chỉnh theo mẫu thật |
| Sai Chip ID | App «kết nối» nhưng thiết bị không chạy |
| Độ trễ giọng nói | Phụ thuộc mạng + STT/LLM |
| iOS | Không FCM với IPA unsigned |
| Mô hình lab | Chưa phải khóa thương mại |

### Hướng phát triển — học 4 ý ưu tiên

1. Adaptive threshold + mẫu đa góc + chống spoof cơ bản  
2. Đa nhà / nhiều Chip ID  
3. Riêng tư gallery (mã hóa, TTL xóa)  
4. STEM kit + đo latency từng khâu Xiaozhi  

---

## J. Kết luận (học thuộc nguyên văn ~25 giây)

**Nói miệng:**

> Face AIoT chứng minh kiến trúc nhà thông minh STEM khả thi: **Flutter cộng NCNN** cho nhận diện mở cửa, **ESP32** cho chấp hành và AUTO an toàn, **Xiaozhi MCP** cho tiếng Việt — cả ba hội tụ MQTT. Hệ thống đủ trình diễn và giải thích hạn chế. Xin cảm ơn hội đồng. Nhóm sẵn sàng demo và trả lời câu hỏi.

**Bullet nhớ:** Flutter+NCNN · ESP32 AUTO · Xiaozhi · MQTT · cảm ơn · Q&A

---

## K. Q&A — câu hay bị hỏi (học thuộc A ngắn)

### K1. Kiến trúc / chọn công nghệ

**Q. Vì sao không dùng camera cố định / Raspberry Pi?**  
A. Giảm chi phí và tránh camera «luôn nhìn»; người dùng chủ động bật nhận diện trên điện thoại; phù hợp STEM và riêng tư hơn.

**Q. NCNN khác TFLite/MediaPipe chỗ nào?**  
A. Detect dùng YuNet NCNN (~213 KB) thay BlazeFace TFLite để runtime thống nhất với MobileFaceNet đã convert `onnx2ncnn`.

**Q. Vì sao MQTT, không HTTP trực tiếp?**  
A. MQTT nhẹ, publish/subscribe phù hợp IoT nhiều thiết bị; app, Xiaozhi và ESP32 cùng broker — dễ mở rộng và thống nhất lệnh.

**Q. App và ESP32 có bắt buộc cùng Wi-Fi không?**  
A. Không, nếu cả hai ra Internet (MQTT WSS). Cùng Wi-Fi nhà thường ổn định hơn khi demo tại chỗ.

### K2. Nhận diện khuôn mặt

**Q. Cosine 0.45 nghĩa là gì? Vì sao chọn số này?**  
A. Độ tương đồng embedding; ≥ 0.45 thì accepted. Là ngưỡng thực nghiệm cân bằng false accept / false reject trên tập mẫu dự án — có thể tinh chỉnh.

**Q. Nhận diện chạy ở đâu? Server có thấy ảnh không?**  
A. Detect + embed **on-device** (NCNN). So khớp 1:N qua API/gallery; không phụ thuộc camera cố định gửi stream liên tục.

**Q. Làm sao tránh người lạ mở cửa?**  
A. Chưa đăng ký gallery → không đạt ngưỡng → không publish lệnh. Có thể demo che mặt / người khác để chứng minh reject.

**Q. Ánh sáng kém thì sao?**  
A. Detect/embed kém → cosine thấp → false reject tăng. Đúng giả thuyết: điều kiện ảnh hưởng kết quả và giải thích được.

### K3. Firmware / MQTT / Chip ID

**Q. Chip `123` và `esp32` khác gì?**  
A. ESP8266 legacy dùng `123`; SmartHome ESP32 hiện tại dùng `esp32` để tránh trùng topic.

**Q. App báo đã kết nối nhưng đèn không sáng?**  
A. Kiểm tra Chip ID đúng `esp32`, topic khớp, ESP32 online MQTT, cùng broker; sai Chip ID là lỗi thường gặp.

**Q. AUTO xử lý gas / mưa thế nào?**  
A. Gas → còi (+ rule mở cửa/quạt nếu bật). Mưa → dừng bơm. Hết nước / đất khô → bơm theo cấu hình.

**Q. Đổi Wi-Fi nhà thế nào?**  
A. Double-reset → AP `SmartHome` → `192.168.4.1` → chọn SSID (ưu tiên 2.4 GHz).

### K4. Xiaozhi / FCM / phạm vi

**Q. Xiaozhi điều khiển nhà bằng cách nào?**  
A. STT → LLM gọi MCP tool → bridge Docker map sang MQTT chip `esp32` → ESP32 thực thi → TTS trả lời.

**Q. Độ trễ giọng nói dưới 2 giây không?**  
A. Mục tiêu kỹ thuật ở điều kiện chuẩn (gần, ít ồn). Không cam kết mọi điều kiện vì phụ thuộc mạng + STT/LLM.

**Q. Cảnh báo gas khi tắt app?**  
A. Android: `gas_fcm_bridge` → FCM. iOS IPA unsigned: chỉ khi app đang mở (MQTT + local notification).

**Q. Đây có phải sản phẩm khóa cửa thương mại?**  
A. Không — đây là **nguyên mẫu STEM / mô hình bàn thí nghiệm**, đủ demo và giải thích, chưa thay khóa dân dụng.

**Q. Đóng góp / điểm mới của đồ án là gì?**  
A. Tích hợp **ba kênh** trên một MQTT; nhận diện **on-device**; rule AUTO minh bạch trên OLED/app; tiếng Việt Xiaozhi cùng node chấp hành — thay vì các demo rời.

### K5. Khi bị hỏi sâu / không chắc

**Công thức trả lời an toàn:**

> Em/nhóm xin nêu theo đúng phạm vi nguyên mẫu: [ý chính 1 câu]. Chi tiết triển khai nằm ở [firmware README / bridge / lib]. Hạn chế hiện tại là [1 hạn chế]. Hướng tiếp theo nhóm dự kiến [1 hướng].

---

## L. Thời lượng gợi ý (canh giờ)

| Phần | Thời gian | Mục học |
|------|-----------|---------|
| Mở đầu + vấn đề + mục tiêu | 2–3 phút | B–D |
| Kiến trúc + công nghệ | 2–3 phút | E–F |
| Demo sống | 4–6 phút | H |
| Kết quả + hạn chế + kết luận | 1–2 phút | I–J |
| Q&A | linh hoạt | K |

**Trước giờ bảo vệ (15 phút):** đọc A → nói B và J to → lướt K1–K4 → chạy checklist H trong đầu.

---

## M. Cheat card (in 1 mặt giấy)

```
Face AIoT = Mặt + App/AUTO + Giọng → MQTT → ESP32
Chip: esp32 | Cosine: 0.45 | Portal: SmartHome / 192.168.4.1
Mặt: YuNet → MobileFaceNet → 1:N → cửa
Giọng: STT → LLM → MCP → MQTT → TTS
AUTO: tối→đèn | khô/hết nước→bơm | mưa→dừng bơm | gas→còi
Hạn chế: sáng/góc · threshold · Chip ID · latency STT · iOS FCM · lab
Kết: Flutter+NCNN + ESP32 + Xiaozhi trên MQTT — demo được, giải thích được
```

---

*Bản học thuộc — rút từ `thuyet-trinh-do-an.md` / slides. Không sửa firmware. Cập nhật số phiên bản app theo GitHub Releases khi trình bày.*
