# Face AIoT (`face_alot`)

App Flutter nhà thông minh: **đăng nhập API Docker**, **đăng ký khuôn mặt**, **nhận diện realtime** → MQTT mở cửa ESP8266.

## Tính năng

- Auth: login / register / quên mật khẩu → `https://duynguyen.io.vn/api/auth/*`
- Face **detect + recognize** chạy **C/C++ NCNN**, gọi qua **Dart FFI**
- Nhận diện **1:N**: probe so khớp toàn gallery (max cosine / người, top-K + ngưỡng + margin)
- Đăng ký nhiều người / nhiều mẫu → realtime identify → MQTT mở cửa
- Smart home **MANUAL / AUTO** (đèn, quạt, rule nhiệt/gas/LDR)
- **Cảnh báo gas khi tắt app** (FCM **Android**; iOS chỉ khi app mở) — [docs/FCM_SETUP.md](docs/FCM_SETUP.md)
- Broker: `wss://mqtt.duynguyen.io.vn/mqtt`
  - `cmnd/123_face_livingroom/POWER` JSON `{"name","action":"OPEN"}`
  - `cmnd/123_door_livingroom1/POWER` = `ON`
  - `cmnd/123_mode/POWER` `AUTO|MANUAL`
  - `cmnd/123_rules/SET` JSON rules

## Model (từ `stem_chamcong_face` → NCNN)

| Vai trò | Nguồn | Runtime |
|--------|--------|---------|
| Detect (nhẹ) | OpenCV **YuNet** ~213KB (thay BlazeFace TFLite — MediaPipe không convert NCNN trực tiếp) | `face_detect.param/.bin` |
| Recognize | **sface_ir50_e256_b160000_int8.onnx** → bỏ QDQ, `onnx2ncnn`, fp16 | `sface_ir50_e256.param/.bin` |
| Match | Cosine, ngưỡng `0.502` | server |

Model nhận diện nhận ảnh 112×112 RGB đã chuẩn hóa `(pixel - 127.5) / 127.5` (làm trong `face_engine.cpp`), đầu ra 256 chiều. Blob vào `input`, blob ra `embedding`.

## Chạy local

```bat
flutter pub get
flutter run
```

Model AI không nằm trong git. Máy mới clone (hoặc mất file sau khi đổi nhánh) lấy lại bằng Git Bash:

```bash
git fetch origin 063a2262b648b8d7ebd5faeef257e6adcc73f9b0
git restore --source=063a2262b648b8d7ebd5faeef257e6adcc73f9b0 -- assets/models
```

Sau khi cấu hình Firebase (xem `docs/FCM_SETUP.md`):

```bat
flutter run --dart-define=FIREBASE_CONFIGURED=true
```

Gas push bridge (MQTT → FCM):

```bat
cd server\gas_fcm_bridge
npm install
npm start
```

Android build kèm NCNN (CMake FetchContent — lần đầu lâu):

```bat
flutter build apk --release
```

## API Docker

Backend AloT đã chạy Docker/Cloudflare. App gọi:

- `POST /api/auth/login`
- `POST /api/auth/register`
- `POST /api/auth/check-phone-exists`
- `POST /api/auth/reset-password`

Đổi host: `--dart-define=API_BASE=https://...`

## CI / Release

GitHub Actions (`.github/workflows/build.yml`):
- Push `main` → build artifact APK + IPA unsigned
- Push tag `v*` → **tạo GitHub Release** kèm APK (+ IPA unsigned)

```bat
git tag v1.0.1
git push origin v1.0.1
```

Face gallery 1:N lưu **MongoDB Docker**, matching từ xa qua `https://duynguyen.io.vn/api/faces/*`.

## Thuyết trình đồ án

- [docs/thuyet-trinh-do-an.md](docs/thuyet-trinh-do-an.md) — nội dung thuyết trình đầy đủ (tiếng Việt)
- [docs/thuyet-trinh-do-an-slides.md](docs/thuyet-trinh-do-an-slides.md) — outline từng slide
- [docs/thuyet-trinh-do-an.pptx](docs/thuyet-trinh-do-an.pptx) — file PowerPoint

## Cấu trúc

```
lib/                 Flutter UI + FFI
native/face_ncnn/    C++ NCNN engine
assets/models/       NCNN weights
android/             CMake → libface_ncnn.so
```
