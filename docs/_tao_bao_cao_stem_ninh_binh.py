# -*- coding: utf-8 -*-
"""Báo cáo STEM Ninh Bình — Face AIoT nhà thông minh + nhận diện khuôn mặt."""
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor, Inches

ROOT = Path(__file__).resolve().parent
IMG = ROOT / "images"
OUT = ROOT / "BAO_CAO_STEM_NinhBinh_Face_AIoT_Nha_Thong_Minh.docx"

NAVY = RGBColor(0x1F, 0x4E, 0x79)
DARK = RGBColor(0x00, 0x00, 0x00)
GRAY = RGBColor(0x55, 0x55, 0x55)


def set_run_font(run, size=13, bold=False, italic=False, color=None, name="Times New Roman"):
    run.font.name = name
    run.bold = bold
    run.italic = italic
    run.font.size = Pt(size)
    if color is not None:
        run.font.color.rgb = color
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rFonts.set(qn(attr), name)


def shade_cell(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def add_page_number(paragraph):
    run1 = paragraph.add_run("Trang ")
    set_run_font(run1, size=11, italic=True, color=NAVY)
    run = paragraph.add_run()
    set_run_font(run, size=11, italic=True, color=NAVY)
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_end)


def setup_doc():
    doc = Document()
    for section in doc.sections:
        section.page_width = Cm(21.0)
        section.page_height = Cm(29.7)
        section.top_margin = Cm(2.0)
        section.bottom_margin = Cm(2.0)
        section.left_margin = Cm(3.0)
        section.right_margin = Cm(2.0)
        footer = section.footer
        footer.is_linked_to_previous = False
        p = footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        left = p.add_run("STEM Ninh Bình — Face AIoT Nhà thông minh    ·    ")
        set_run_font(left, size=10, italic=True, color=NAVY)
        add_page_number(p)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(13)
    normal.font.color.rgb = DARK
    rPr = normal.element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rFonts.set(qn(attr), "Times New Roman")
    pf = normal.paragraph_format
    pf.line_spacing = 1.5
    pf.space_after = Pt(6)
    return doc


def add_p(doc, text="", align="justify", bold=False, italic=False, size=13,
          before=0, after=6, indent=True, color=None, center=False):
    p = doc.add_paragraph()
    if center or align == "center":
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif align == "left":
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    else:
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = 1.5
    if indent and align == "justify" and text:
        p.paragraph_format.first_line_indent = Cm(1.0)
    run = p.add_run(text)
    set_run_font(run, size=size, bold=bold, italic=italic, color=color)
    return p


def add_h(doc, text, level=1):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(14 if level == 1 else 10)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.first_line_indent = Cm(0)
    run = p.add_run(text)
    set_run_font(run, size=14 if level == 1 else 13, bold=True, color=NAVY)
    return p


def add_fig(doc, path: Path, caption: str, width_cm=14.0):
    if not path.exists():
        add_p(doc, f"[Thiếu ảnh: {path.name}]", italic=True, color=GRAY, indent=False)
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.first_line_indent = Cm(0)
    run = p.add_run()
    run.add_picture(str(path), width=Cm(width_cm))
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_after = Pt(10)
    cap.paragraph_format.first_line_indent = Cm(0)
    r = cap.add_run(caption)
    set_run_font(r, size=11, italic=True, color=GRAY)


def add_table(doc, headers, rows):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ""
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(h)
        set_run_font(run, size=12, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))
        shade_cell(cell, "1F4E79")
    for r_i, row in enumerate(rows):
        for c_i, val in enumerate(row):
            cell = table.rows[r_i + 1].cells[c_i]
            cell.text = ""
            p = cell.paragraphs[0]
            run = p.add_run(str(val))
            set_run_font(run, size=12)
            if r_i % 2 == 1:
                shade_cell(cell, "F2F2F2")
    doc.add_paragraph()


def build():
    doc = setup_doc()

    # ── Bìa ──────────────────────────────────────────────
    add_p(doc, "SỞ GIÁO DỤC VÀ ĐÀO TẠO TỈNH NINH BÌNH", center=True, bold=True, size=14, indent=False, after=2)
    add_p(doc, "CUỘC THI KHOA HỌC KỸ THUẬT / STEM DÀNH CHO HỌC SINH", center=True, bold=True, size=13, indent=False, after=18)
    add_p(doc, "BÁO CÁO DỰ ÁN STEM", center=True, bold=True, size=18, indent=False, after=6, color=NAVY)
    add_p(
        doc,
        "NHÀ THÔNG MINH TÍCH HỢP NHẬN DIỆN KHUÔN MẶT\n"
        "VÀ ĐIỀU KHIỂN IoT QUA ỨNG DỤNG DI ĐỘNG\n"
        "(Face AIoT)",
        center=True,
        bold=True,
        size=15,
        indent=False,
        after=20,
    )
    add_p(doc, "Lĩnh vực: Khoa học máy tính — IoT — Trí tuệ nhân tạo ứng dụng", center=True, italic=True, size=12, indent=False)
    add_p(doc, "Địa điểm: Tỉnh Ninh Bình", center=True, size=12, indent=False, after=4)
    add_p(doc, "Năm học: 2025 – 2026", center=True, size=12, indent=False, after=24)

    add_p(doc, "Thông tin nhóm dự án (điền đầy đủ khi nộp):", bold=True, indent=False, after=4)
    for line in [
        "• Họ và tên học sinh: ................................................................",
        "• Lớp / Trường: ...........................................................................",
        "• Giáo viên hướng dẫn: ...................................................................",
        "• Số điện thoại liên hệ: .................................................................",
    ]:
        add_p(doc, line, indent=False, after=2, size=12)

    doc.add_page_break()

    # ── Mục lục sơ lược ──────────────────────────────────
    add_h(doc, "MỤC LỤC")
    for item in [
        "I. Tóm tắt dự án",
        "II. Lý do chọn đề tài",
        "III. Mục tiêu nghiên cứu",
        "IV. Đối tượng và phạm vi",
        "V. Nội dung và phương pháp",
        "VI. Thiết kế hệ thống",
        "VII. Phần cứng mô hình",
        "VIII. Phần mềm ứng dụng",
        "IX. Kết quả thực nghiệm",
        "X. Ý nghĩa STEM và khả năng ứng dụng tại Ninh Bình",
        "XI. Kết luận và hướng phát triển",
        "XII. Tài liệu tham khảo",
    ]:
        add_p(doc, item, indent=False, after=2)

    doc.add_page_break()

    # ── I ────────────────────────────────────────────────
    add_h(doc, "I. TÓM TẮT DỰ ÁN")
    add_p(
        doc,
        "Dự án Face AIoT xây dựng mô hình nhà thông minh kết hợp nhận diện khuôn mặt "
        "trên điện thoại và điều khiển thiết bị IoT qua giao thức MQTT. Ứng dụng di động "
        "(Flutter) đăng ký / nhận diện khuôn mặt realtime bằng thư viện NCNN chạy trên thiết bị "
        "(detect + embedding), so khớp 1:N với gallery lưu trên server (MongoDB). Khi nhận diện "
        "đạt ngưỡng tin cậy, app gửi lệnh mở cửa xuống board ESP8266. Cùng lúc, người dùng "
        "theo dõi cảm biến (nhiệt độ, độ ẩm, khí gas, ánh sáng) và điều khiển đèn, quạt, cửa "
        "ở chế độ Thủ công hoặc Tự động theo rule cảm biến."
    )
    add_p(
        doc,
        "Sản phẩm gồm: (1) mô hình vật lý nhà thông minh với ESP8266, OLED, DHT11, MQ gas, "
        "LDR, relay đèn/quạt, servo cửa; (2) ứng dụng Android/iOS; (3) backend API + MQTT broker "
        "trên cloud. Dự án phù hợp chủ đề STEM: liên kết Khoa học (cảm biến, AI), Công nghệ "
        "(IoT, MQTT, mobile), Kỹ thuật (mạch, firmware) và Toán (ngưỡng cosine, rule điều khiển)."
    )

    # ── II ───────────────────────────────────────────────
    add_h(doc, "II. LÝ DO CHỌN ĐỀ TÀI")
    add_p(
        doc,
        "An ninh nhà ở và tiết kiệm năng lượng là nhu cầu thiết thực. Nhiều hộ gia đình "
        "ở đô thị và nông thôn Ninh Bình đang tiếp cận nhà thông minh nhưng giải pháp thương mại "
        "thường đắt, khó tùy biến. Việc kết hợp nhận diện khuôn mặt (không cần chìa khóa vật lý) "
        "với điều khiển tự động theo cảm biến giúp tăng tiện nghi, an toàn khí gas và giảm lãng phí điện."
    )
    add_p(
        doc,
        "Đồng thời, đề tài giúp học sinh thực hành liên ngành STEM: lập trình nhúng, mạng IoT, "
        "học máy nhẹ trên di động, thiết kế UI và kiểm thử hệ thống end-to-end — đúng tinh thần "
        "cuộc thi STEM tỉnh Ninh Bình."
    )

    # ── III ──────────────────────────────────────────────
    add_h(doc, "III. MỤC TIÊU NGHIÊN CỨU")
    add_p(doc, "1. Xây dựng mô hình nhà thông minh điều khiển qua MQTT từ app di động.", indent=False)
    add_p(doc, "2. Tích hợp nhận diện khuôn mặt realtime trên điện thoại; mở cửa khi đạt ngưỡng confidence.", indent=False)
    add_p(doc, "3. Hỗ trợ hai chế độ Thủ công / Tự động (rule nhiệt → quạt, tối → đèn, gas → cảnh báo/mở cửa).", indent=False)
    add_p(doc, "4. Hiển thị trạng thái cảm biến và rule trên app + OLED của mô hình.", indent=False)
    add_p(doc, "5. Đánh giá độ ổn định kết nối, độ trễ lệnh và khả năng nhận diện trong điều kiện thực tế.", indent=False)

    # ── IV ───────────────────────────────────────────────
    add_h(doc, "IV. ĐỐI TƯỢNG VÀ PHẠM VI")
    add_p(
        doc,
        "Đối tượng: mô hình nhà thông minh quy mô bàn thí nghiệm; người dùng là thành viên "
        "đã đăng ký khuôn mặt trong gallery. Phạm vi: nhận diện 1:N offline-on-device (NCNN) + "
        "matching qua API; điều khiển đèn, quạt, cửa, buzzer; chưa tích hợp khóa điện tử công nghiệp "
        "hay camera cố định ngoài trời."
    )

    # ── V ────────────────────────────────────────────────
    add_h(doc, "V. NỘI DUNG VÀ PHƯƠNG PHÁP")
    add_h(doc, "5.1. Nội dung chính", level=2)
    add_p(doc, "• Nghiên cứu cảm biến DHT11, MQ gas, LDR và cơ cấu servo cửa.", indent=False)
    add_p(doc, "• Thiết kế firmware ESP8266 (WiFi portal, MQTT WSS, OLED, AUTO/MANUAL).", indent=False)
    add_p(doc, "• Xây dựng app Flutter: auth, đăng ký mặt, unlock realtime, smart control.", indent=False)
    add_p(doc, "• Triển khai AI nhận diện: detect (SCRFD/YuNet NCNN) + MobileFaceNet embedding + cosine.", indent=False)
    add_p(doc, "• Kiểm thử vòng kín: che LDR → đèn; nhiệt cao → quạt; nhận diện → mở cửa.", indent=False)

    add_h(doc, "5.2. Phương pháp", level=2)
    add_p(
        doc,
        "Nhóm áp dụng quy trình thiết kế kỹ thuật: khảo sát nhu cầu → sơ đồ khối → "
        "chế tạo mô hình → lập trình firmware/app → tích hợp MQTT/API → thử nghiệm và hiệu chỉnh "
        "ngưỡng (gas, nhiệt, cosine 0.45). Dữ liệu cảm biến và trạng thái thiết bị được quan sát "
        "trực tiếp trên OLED và trên app để đối chiếu."
    )

    # ── VI ───────────────────────────────────────────────
    add_h(doc, "VI. THIẾT KẾ HỆ THỐNG")
    add_p(
        doc,
        "Kiến trúc tổng thể gồm bốn tầng: (1) Thiết bị biên ESP8266 điều khiển actuator và đọc "
        "cảm biến; (2) Broker MQTT (WSS) làm cầu nối realtime; (3) Backend API + MongoDB lưu tài "
        "khoản và gallery khuôn mặt; (4) Ứng dụng Flutter trên điện thoại vừa chạy AI on-device "
        "vừa gửi lệnh cmnd/* và nhận tele/*."
    )

    add_table(
        doc,
        ["Thành phần", "Công nghệ / thiết bị", "Vai trò"],
        [
            ["Board IoT", "ESP8266 (NodeMCU)", "Firmware, MQTT, OLED, relay, servo"],
            ["Cảm biến", "DHT11, MQ gas (A0), LDR", "Nhiệt/ẩm, khí gas, sáng/tối"],
            ["Actuator", "Relay đèn/quạt, servo SG90, buzzer", "Điều khiển thiết bị nhà"],
            ["App mobile", "Flutter + Dart FFI + NCNN", "UI, nhận diện, điều khiển"],
            ["AI mặt", "SCRFD/MobileFaceNet (NCNN)", "Detect + embedding on-device"],
            ["Backend", "API Docker + MongoDB", "Auth, gallery 1:N identify"],
            ["Kết nối", "MQTT WSS mqtt.duynguyen.io.vn", "Lệnh cmnd / telemetry tele"],
        ],
    )

    add_p(
        doc,
        "Luồng mở cửa bằng khuôn mặt: camera stream → convert RGBA → FaceNcnn.infer → "
        "API identify (ngưỡng cosine) → nếu accepted → publish MQTT mở cửa → ESP8266 quay servo "
        "và tự đóng sau doorHoldSec. Luồng smart home: app đổi mode AUTO/MANUAL và rule; "
        "ESP áp dụng rule theo cảm biến khi AUTO."
    )

    # ── VII ──────────────────────────────────────────────
    add_h(doc, "VII. PHẦN CỨNG MÔ HÌNH")
    add_p(
        doc,
        "Mô hình được lắp trong hộp gỗ mở mặt trước, thuận tiện quan sát linh kiện và trình diễn "
        "trước giám khảo. Bố trí gồm OLED trạng thái, quạt mini, servo cửa, module gas MQ và "
        "các cảm biến/relay liên kết với ESP8266."
    )
    add_fig(
        doc,
        IMG / "mo_hinh_thuc_te.png",
        "Hình 1. Mô hình nhà thông minh thực tế (OLED, quạt, servo cửa, cảm biến gas).",
        width_cm=15.5,
    )

    add_h(doc, "7.1. Sơ đồ chân ESP8266 (tóm tắt)", level=2)
    add_table(
        doc,
        ["Chức năng", "GPIO / chân NodeMCU", "Ghi chú"],
        [
            ["OLED SDA / SCL", "D2 (GPIO4) / D1 (GPIO5)", "SH1106/SSD1306 128×64"],
            ["Relay quạt (topic led1)", "D5 (GPIO14)", "Dây thực tế gắn quạt"],
            ["Relay đèn (topic fan)", "D6 (GPIO12)", "Dây thực tế gắn đèn"],
            ["DHT11", "D7 (GPIO13)", "Nhiệt độ — độ ẩm"],
            ["Gas MQ (AO)", "A0", "Thang ADC ~0–1023"],
            ["LDR", "D3 (GPIO0)", "INPUT_PULLUP, tối/sáng"],
            ["Buzzer", "D8 (GPIO15)", "Cảnh báo gas"],
            ["Servo cửa", "D0 (GPIO16)", "Mở/đóng theo MQTT"],
        ],
    )
    add_p(
        doc,
        "Firmware hỗ trợ phát AP cấu hình WiFi lần đầu (SSID SmartHome), lưu rule EEPROM, "
        "và buffer MQTT đủ lớn để nhận JSON rule từ app mà không bị cắt."
    )

    # ── VIII ─────────────────────────────────────────────
    add_h(doc, "VIII. PHẦN MỀM ỨNG DỤNG")
    add_h(doc, "8.1. Màn hình điều khiển nhà", level=2)
    add_p(
        doc,
        "Giao diện Điều khiển nhà hiển thị nhiệt độ, độ ẩm, gas, trạng thái sáng/tối; "
        "cho phép chuyển Thủ công / Tự động; bật tắt đèn – quạt; mở/đóng cửa; chỉnh rule "
        "(ngưỡng quạt theo nhiệt, bật đèn khi tối, ngưỡng gas, thời gian giữ cửa, còi)."
    )
    add_fig(
        doc,
        IMG / "ui_dieu_khien_nha.png",
        "Hình 2. Giao diện app — Điều khiển nhà (vitals, MANUAL/AUTO, thiết bị, rule).",
        width_cm=7.2,
    )

    add_h(doc, "8.2. Đăng ký khuôn mặt", level=2)
    add_p(
        doc,
        "Người dùng chụp hoặc tải ảnh, hệ thống detect khuôn mặt on-device, trích embedding "
        "và lưu lên server (MongoDB) theo tên thành viên. Có thể thêm nhiều ảnh mẫu cho cùng một người "
        "để tăng độ ổn định nhận diện 1:N."
    )
    add_fig(
        doc,
        IMG / "ui_dang_ky_mat.png",
        "Hình 3. Giao diện đăng ký khuôn mặt thành viên (chụp / tải ảnh, kiểm tra mặt).",
        width_cm=8.5,
    )

    add_h(doc, "8.3. Mở cửa bằng nhận diện realtime", level=2)
    add_p(
        doc,
        "Màn Mở cửa dùng camera image stream liên tục (không chụp từng tấm): mỗi khung hình "
        "được chuyển RGBA, chạy NCNN, gọi identify. Khi điểm cosine ≥ ngưỡng (mặc định 0.45) "
        "và được chấp nhận, app gửi MQTT mở cửa và áp dụng cooldown để tránh mở lặp."
    )
    add_fig(
        doc,
        IMG / "ui_mo_cua.png",
        "Hình 4. Màn mở cửa — yêu cầu đăng ký thành viên trước khi nhận diện.",
        width_cm=7.2,
    )

    add_h(doc, "8.4. Topic MQTT chính (CHIP_ID = 123)", level=2)
    add_table(
        doc,
        ["Topic", "Hướng", "Ý nghĩa"],
        [
            ["cmnd/123_mode/POWER", "App → ESP", "AUTO | MANUAL"],
            ["cmnd/123_rules/SET", "App → ESP", "JSON ngưỡng auto"],
            ["cmnd/123_door_livingroom1/POWER", "App → ESP", "ON/OFF cửa"],
            ["cmnd/123_face_livingroom/POWER", "App → ESP", "Mở cửa theo nhận diện"],
            ["tele/123_vitals/status", "ESP → App", "JSON cảm biến + trạng thái"],
            ["tele/123_mode|/rules|/…/status", "ESP → App", "Đồng bộ mode, rule, relay"],
        ],
    )

    # ── IX ───────────────────────────────────────────────
    add_h(doc, "IX. KẾT QUẢ THỰC NGHIỆM")
    add_p(doc, "Các thử nghiệm chính trên mô hình và app:", indent=False, after=4)
    add_table(
        doc,
        ["Hạng mục", "Cách thử", "Kết quả quan sát"],
        [
            ["Kết nối MQTT", "Mở app, xem trạng thái", "Hiển thị Đã kết nối; vitals cập nhật"],
            ["MANUAL đèn/quạt/cửa", "Bấm trên app", "Thiết bị phản hồi đúng sau swap wiring"],
            ["AUTO theo LDR", "Che LDR khi AUTO", "Đèn tự bật khi báo tối"],
            ["AUTO theo nhiệt", "Rule quạt ≥ ngưỡng", "Quạt bật/tắt theo hysteresis"],
            ["Gas cảnh báo", "Tăng nồng độ / ngưỡng", "OLED + buzzer (nếu bật rule)"],
            ["Nhận diện mở cửa", "Đăng ký mặt → nhìn camera", "Mở cửa khi đạt confidence"],
        ],
    )
    add_p(
        doc,
        "Trong quá trình phát triển, nhóm đã xử lý các vấn đề thực tế: đảo dây relay đèn/quạt "
        "so với tên topic; buffer MQTT nhỏ làm cắt JSON rule; nhận diện chuyển từ chụp ảnh "
        "sang image stream realtime để giảm độ trễ và tăng trải nghiệm."
    )

    # ── X ────────────────────────────────────────────────
    add_h(doc, "X. Ý NGHĨA STEM VÀ KHẢ NĂNG ỨNG DỤNG TẠI NINH BÌNH")
    add_p(
        doc,
        "Dự án thể hiện đủ bốn trụ cột STEM: Khoa học (đặc tính cảm biến, thị giác máy tính), "
        "Công nghệ (cloud MQTT/API, mobile AI), Kỹ thuật (thiết kế mạch – firmware – cơ cấu cửa), "
        "Toán (ngưỡng, cosine similarity, rule điều khiển)."
    )
    add_p(
        doc,
        "Tại Ninh Bình, mô hình có thể dùng làm học cụ STEM trong nhà trường, demo an ninh "
        "nhà ở / phòng lab, hoặc mở rộng cho cửa lớp học, tủ thiết bị; kết hợp cảnh báo gas "
        "phù hợp hộ dùng bếp gas tại khu dân cư."
    )

    # ── XI ───────────────────────────────────────────────
    add_h(doc, "XI. KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN")
    add_p(
        doc,
        "Nhóm đã hoàn thành mô hình nhà thông minh tích hợp nhận diện khuôn mặt và điều khiển "
        "IoT qua app, vận hành được ở cả chế độ Thủ công và Tự động. Hệ thống chứng minh tính "
        "khả thi của giải pháp AIoT chi phí hợp lý cho học sinh STEM."
    )
    add_p(doc, "Hướng phát triển tiếp theo:", bold=True, indent=False)
    add_p(doc, "• Thêm camera cố định / chuông cửa; nhật ký ra vào theo từng thành viên.", indent=False)
    add_p(doc, "• Cải thiện độ bền nhận diện (nhiều góc, ánh sáng yếu) và chống giả mạo ảnh.", indent=False)
    add_p(doc, "• Tích hợp khóa điện từ, cảm biến cửa từ, thông báo đẩy khi có sự kiện gas.", indent=False)
    add_p(doc, "• Đóng gói bộ kit STEM cho trường học Ninh Bình kèm giáo án thực hành.", indent=False)

    # ── XII ──────────────────────────────────────────────
    add_h(doc, "XII. TÀI LIỆU THAM KHẢO")
    refs = [
        "1. Tài liệu ESP8266 Arduino Core — https://arduino-esp8266.readthedocs.io/",
        "2. MQTT protocol — OASIS MQTT Version 3.1.1 / 5.0.",
        "3. Tencent NCNN — https://github.com/Tencent/ncnn",
        "4. Flutter Camera / FFI documentation — https://docs.flutter.dev/",
        "5. MobileFaceNet / face embedding cosine matching (các công trình nhận diện khuôn mặt nhẹ).",
        "6. Mã nguồn dự án Face AIoT — repository face_alot (firmware ESP8266 + app Flutter).",
    ]
    for r in refs:
        add_p(doc, r, indent=False, after=3, size=12)

    add_p(doc, "", indent=False, after=12)
    add_p(doc, "Xin trân trọng cảm ơn Hội đồng giám khảo!", center=True, italic=True, indent=False)
    add_p(doc, "Ninh Bình, năm 2026", center=True, indent=False, after=16)
    add_p(doc, "Nhóm thực hiện", center=True, bold=True, indent=False)
    add_p(doc, "(Ký và ghi rõ họ tên)", center=True, italic=True, size=12, indent=False)

    doc.save(OUT)
    print(f"Wrote: {OUT}")


if __name__ == "__main__":
    build()
