"""Generate docs/thuyet-trinh-do-an.pptx — run once, keep or delete helper."""
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Inches, Pt

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

TEAL = RGBColor(0x0B, 0x3D, 0x4A)
ACCENT = RGBColor(0xE8, 0x7A, 0x2E)
LIGHT = RGBColor(0xF7, 0xF4, 0xEF)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
MUTED = RGBColor(0x4A, 0x5C, 0x63)
DARK = RGBColor(0x1A, 0x1A, 0x1A)
TEAL_DEEP = RGBColor(0x08, 0x2F, 0x3A)
TEAL_SOFT = RGBColor(0xC8, 0xD8, 0xDE)


def send_to_back(slide, shape):
    sp_tree = slide.shapes._spTree
    sp = shape._element
    sp_tree.remove(sp)
    sp_tree.insert(2, sp)


def add_bg(slide, color=TEAL):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    send_to_back(slide, shape)


def add_accent_bar(slide):
    bar = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, 0, Inches(0.18), prs.slide_height
    )
    bar.fill.solid()
    bar.fill.fore_color.rgb = ACCENT
    bar.line.fill.background()


def set_run(run, size=28, bold=False, color=DARK, font="Calibri"):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = font


def add_title(slide, text, top=0.35, left=0.55, width=12.2, size=36, color=TEAL):
    box = slide.shapes.add_textbox(
        Inches(left), Inches(top), Inches(width), Inches(1.0)
    )
    tf = box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    run = p.add_run()
    run.text = text
    set_run(run, size=size, bold=True, color=color)
    return box


def add_bullets(slide, items, top=1.4, left=0.7, width=11.8, size=22, color=DARK):
    box = slide.shapes.add_textbox(
        Inches(left), Inches(top), Inches(width), Inches(5.5)
    )
    tf = box.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.level = 0
        p.space_after = Pt(10)
        run = p.add_run()
        run.text = "•  " + item
        set_run(run, size=size, color=color)
    return box


def content_slide(title, bullets):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height
    )
    bg.fill.solid()
    bg.fill.fore_color.rgb = LIGHT
    bg.line.fill.background()
    send_to_back(slide, bg)
    add_accent_bar(slide)
    strip = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(0.12)
    )
    strip.fill.solid()
    strip.fill.fore_color.rgb = TEAL
    strip.line.fill.background()
    add_title(slide, title)
    add_bullets(slide, bullets)
    foot = slide.shapes.add_textbox(
        Inches(0.55), Inches(7.05), Inches(12), Inches(0.35)
    )
    p = foot.text_frame.paragraphs[0]
    r = p.add_run()
    r.text = "Face AIoT  ·  face_alot"
    set_run(r, size=12, color=MUTED)
    return slide


# Cover
s = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(s, TEAL)
acc = s.shapes.add_shape(
    MSO_SHAPE.RECTANGLE, Inches(0), Inches(5.8), prs.slide_width, Inches(1.7)
)
acc.fill.solid()
acc.fill.fore_color.rgb = TEAL_DEEP
acc.line.fill.background()
orange = s.shapes.add_shape(
    MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(2.15), Inches(1.6), Inches(0.12)
)
orange.fill.solid()
orange.fill.fore_color.rgb = ACCENT
orange.line.fill.background()

box = s.shapes.add_textbox(Inches(0.8), Inches(2.4), Inches(11.5), Inches(1.2))
r = box.text_frame.paragraphs[0].add_run()
r.text = "Face AIoT"
set_run(r, size=54, bold=True, color=WHITE)

box2 = s.shapes.add_textbox(Inches(0.8), Inches(3.5), Inches(11.5), Inches(1.2))
r = box2.text_frame.paragraphs[0].add_run()
r.text = "Nhà thông minh tích hợp nhận diện khuôn mặt & điều khiển IoT"
set_run(r, size=26, color=WHITE)

box3 = s.shapes.add_textbox(Inches(0.8), Inches(6.15), Inches(11.5), Inches(1.0))
tf = box3.text_frame
r = tf.paragraphs[0].add_run()
r.text = "Flutter + NCNN  ·  SmartHome ESP32  ·  Xiaozhi (giọng nói tiếng Việt)"
set_run(r, size=18, color=TEAL_SOFT)
p = tf.add_paragraph()
r = p.add_run()
r.text = "Thuyết trình đồ án  ·  Repo face_alot  ·  App v1.1.7"
set_run(r, size=16, color=MUTED)

slides_data = [
    (
        "Nội dung trình bày",
        [
            "Vấn đề và lý do chọn đề tài",
            "Mục tiêu và phạm vi",
            "Kiến trúc hệ thống (ba kênh → MQTT)",
            "Công nghệ và chức năng chính",
            "Kịch bản demo",
            "Kết quả, hạn chế và hướng phát triển",
        ],
    ),
    (
        "Vấn đề thực tiễn",
        [
            "Muốn mở cửa không chìa nhưng e ngại camera cố định luôn bật",
            "Muốn điều khiển nhà bằng tiếng Việt với chi phí STEM",
            "Nhiều giải pháp thương mại đắt, khóa hệ sinh thái hoặc demo rời rạc",
            "Bài toán then chốt: tích hợp được, đo được, giải thích được khi sai",
        ],
    ),
    (
        "Câu hỏi nghiên cứu",
        [
            "Làm sao thiết kế nhà thông minh STEM kết hợp:",
            "Nhận diện khuôn mặt trên điện thoại (on-device)",
            "Điều khiển MANUAL / AUTO theo cảm biến trên ESP32",
            "Trợ lý giọng nói tiếng Việt Xiaozhi",
            "…trên cùng broker MQTT, đủ ổn định để trình diễn?",
        ],
    ),
    (
        "Mục tiêu",
        [
            "Nguyên mẫu end-to-end: Face AIoT + SmartHome_ESP32 + Xiaozhi MCP",
            "Mở cửa khi nhận diện đạt ngưỡng cosine ≥ 0.45",
            "Rule AUTO an toàn: gas → còi; mưa → dừng bơm; mực nước / đất khô → bơm",
            "Ánh xạ lệnh giọng nói MCP → topic MQTT chip esp32",
        ],
    ),
    (
        "Phạm vi",
        [
            "Trong: mô hình bàn thí nghiệm; đèn–bơm–quạt–cửa; face + app + Xiaozhi; cảnh báo gas",
            "Ngoài: sản xuất hàng loạt; iOS push chính thức (IPA unsigned); khóa cửa thương mại",
            "Ranh giới: Chip ID MQTT = esp32; Flutter + NCNN; broker MQTT WSS",
        ],
    ),
    (
        "Kiến trúc tổng thể",
        [
            "App Face AIoT (Flutter + NCNN) ↔ MQTT WSS ↔ SmartHome_ESP32",
            "Xiaozhi (STT/LLM/TTS) → MCP bridge → cùng MQTT → cùng ESP32",
            "gas_fcm_bridge: MQTT gasAlert → FCM Android khi tắt app",
            "Một ý chính: mọi kênh hội tụ MQTT; ESP32 là node chấp hành duy nhất",
        ],
    ),
    (
        "Luồng mở cửa bằng khuôn mặt",
        [
            "Camera → YuNet detect → MobileFaceNet embedding (NCNN / FFI)",
            "Identify 1:N (cosine, ngưỡng 0.45, top-K + margin)",
            "Accepted → MQTT cmnd/{chip}_door_livingroom1/POWER = ON",
            "ESP32 quay servo, giữ theo doorHoldSec, tự đóng · cooldown ~5 s",
        ],
    ),
    (
        "Luồng MANUAL / AUTO",
        [
            "App kết nối nhà với Chip ID esp32",
            "MANUAL: chạm đèn / bơm / quạt / cửa → cmnd/esp32_*/POWER",
            "AUTO: tối→đèn; hết nước/đất khô→bơm (mưa→dừng); nhiệt/gas→quạt; gas→còi",
            "Telemetry tele/esp32_vitals/status cập nhật UI và OLED",
        ],
    ),
    (
        "Luồng giọng nói Xiaozhi",
        [
            "Nói tiếng Việt → STT → LLM gọi tool MCP",
            "control_light / control_door / read_temperature / read_home_status…",
            "Bridge Docker ánh xạ tool → MQTT chip esp32",
            "ESP32 thực thi; TTS trả lời số đo / xác nhận",
        ],
    ),
    (
        "Công nghệ chính",
        [
            "Mobile: Flutter, Provider, Camera, Dart FFI",
            "AI mặt: NCNN — YuNet (~213 KB) + MobileFaceNet; cosine 0.45",
            "IoT: ESP32 Arduino, OLED, relay, servo, SoftAP portal SmartHome",
            "Backend: Auth/Face API Docker; MQTT WSS; FCM; Xiaozhi MCP Docker",
        ],
    ),
    (
        "Chức năng sản phẩm",
        [
            "App: auth, đăng ký mặt, unlock realtime, Smart Control, rule AUTO",
            "Firmware: MANUAL/AUTO, portal Wi-Fi, OLED, an toàn gas/mưa/nước",
            "Xiaozhi MCP: điều khiển thiết bị + đọc cảm biến bằng tiếng Việt",
            "Phát hành: APK Android + IPA iOS (sideload) — ví dụ v1.1.7",
        ],
    ),
    (
        "Kịch bản demo (5–8 phút)",
        [
            "1. Chỉ mô hình + OLED  ·  2. Login app, Chip ID = esp32",
            "3. MANUAL bật/tắt đèn hoặc bơm",
            "4. Nhận diện khuôn mặt → mở cửa (và thử reject nếu cần)",
            "5. AUTO / cảnh báo gas (tuỳ chọn)  ·  6. Xiaozhi: lệnh tiếng Việt",
        ],
    ),
    (
        "Kết quả đạt được",
        [
            "Nguyên mẫu ba kênh điều khiển trên một broker MQTT",
            "App phát hành + firmware SmartHome_ESP32 + bridge MCP/FCM",
            "Đủ sáng: mở cửa khi đạt ngưỡng; thiếu sáng/góc nghiêng: tỷ lệ giảm có giải thích",
            "Giọng nói ổn định hơn ở ≈1 m, tạp âm thấp — đúng giả thuyết điều kiện ảnh hưởng",
        ],
    ),
    (
        "Hạn chế",
        [
            "Ánh sáng / góc mặt làm tăng false reject",
            "Ngưỡng cosine cố định; sai Chip ID → thiết bị không phản hồi",
            "Độ trễ giọng nói phụ thuộc mạng + STT/LLM",
            "iOS không FCM với IPA unsigned; vẫn là mô hình lab, chưa phải khóa thương mại",
        ],
    ),
    (
        "Hướng phát triển",
        [
            "Adaptive threshold, thêm mẫu đa góc, chống spoof cơ bản",
            "Đa nhà / đa Chip ID; audit log mở cửa; TTL xóa embedding",
            "iOS push chính thức; STEM kit + Lab checklist",
            "Đo latency từng khâu Xiaozhi (STT / LLM / MQTT / actuator)",
        ],
    ),
]

for title, bullets in slides_data:
    content_slide(title, bullets)

# Closing
s = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(s, TEAL)
orange = s.shapes.add_shape(
    MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(2.0), Inches(1.6), Inches(0.12)
)
orange.fill.solid()
orange.fill.fore_color.rgb = ACCENT
orange.line.fill.background()
box = s.shapes.add_textbox(Inches(0.8), Inches(2.3), Inches(11.5), Inches(2.5))
tf = box.text_frame
tf.word_wrap = True
r = tf.paragraphs[0].add_run()
r.text = "Kết luận"
set_run(r, size=40, bold=True, color=WHITE)
p = tf.add_paragraph()
p.space_before = Pt(16)
r = p.add_run()
r.text = "Face AIoT = Flutter + NCNN  ·  ESP32 AUTO  ·  Xiaozhi tiếng Việt"
set_run(r, size=24, color=WHITE)
p = tf.add_paragraph()
p.space_before = Pt(8)
r = p.add_run()
r.text = (
    "Ba kênh hội tụ MQTT — nguyên mẫu STEM trình diễn được và giải thích được hạn chế."
)
set_run(r, size=20, color=TEAL_SOFT)
box3 = s.shapes.add_textbox(Inches(0.8), Inches(5.8), Inches(11.5), Inches(1.0))
r = box3.text_frame.paragraphs[0].add_run()
r.text = "Xin cảm ơn  ·  Demo & Q&A"
set_run(r, size=28, bold=True, color=ACCENT)

out = Path(__file__).resolve().parent / "thuyet-trinh-do-an.pptx"
prs.save(str(out))
print(f"Wrote {out} ({len(prs.slides)} slides)")
