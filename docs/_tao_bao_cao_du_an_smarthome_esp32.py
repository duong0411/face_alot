# -*- coding: utf-8 -*-
"""Báo cáo Phụ lục III (~10–15 trang) — Face AIoT / SmartHome_ESP32.

Bố cục theo mẫu mục lục Phụ lục III (1–4 + Tài liệu tham khảo).
Tóm tắt ≤ 300 từ. Times New Roman 13; giãn dòng 1.5; lề trái 3 cm.
"""
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(r"D:\duongpv\face_alot")
DOCS = ROOT / "docs"
IMG = DOCS / "images"
OUT_HOSO = ROOT / "HO_SO_GUI_KHACH_FaceAIoT_Xiaozhi"
OUT_NAME = "12_BAO_CAO_DU_AN_Nha_Thong_Minh_SmartHome_ESP32.docx"

TEN_DU_AN = (
    "Nhà thông minh tích hợp nhận diện khuôn mặt và "
    "điều khiển IoT qua ứng dụng di động (Face AIoT)"
)
LINH_VUC = "Hệ thống nhúng và Phần mềm hệ thống / Khoa học máy tính – IoT – Trí tuệ nhân tạo"
NAVY = RGBColor(0x1F, 0x4E, 0x79)
GRAY = RGBColor(0x55, 0x55, 0x55)

TOM_TAT = (
    "Dự án Face AIoT xây dựng và kiểm chứng mô hình nhà thông minh kết hợp ba kênh "
    "điều khiển: nhận diện khuôn mặt trên điện thoại để mở cửa qua MQTT; điều khiển "
    "thủ công hoặc tự động trên ứng dụng theo cảm biến; và trợ lý giọng nói tiếng Việt "
    "Xiaozhi (ESP32-S3) gọi công cụ MCP tới cùng node chấp hành. "
    "Node chạy firmware SmartHome_ESP32 (Chip ID MQTT esp32) với OLED, DHT11, quang, "
    "MQ gas, HC-SR04 lọc Kalman, mưa–đất, còi, rơ-le đèn–bơm–quạt và servo cửa; "
    "hỗ trợ AUTO/MANUAL và Wi-Fi portal. Broker MQTT WSS nối app, bridge Xiaozhi và board. "
    "Nghiên cứu nhằm trả lời câu hỏi về tính khả thi kỹ thuật, độ trễ và tỷ lệ thực thi "
    "đúng trong điều kiện bàn thí nghiệm, phục vụ STEM và thuyết minh Phụ lục III."
)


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
        r = p.add_run("Phụ lục III — Báo cáo kết quả dự án Face AIoT    ·    Trang ")
        set_run_font(r, size=10, italic=True, color=NAVY)
        run = p.add_run()
        set_run_font(run, size=10, italic=True, color=NAVY)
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

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(13)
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


def add_p(doc, text="", *, align="justify", bold=False, italic=False, size=13,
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
    p.paragraph_format.space_before = Pt(12 if level == 1 else 8)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.first_line_indent = Cm(0)
    size = 14 if level == 1 else (13 if level == 2 else 12)
    run = p.add_run(text)
    set_run_font(run, size=size, bold=True, color=NAVY)
    return p


def add_fig(doc, path: Path, caption: str, width_cm=13.5):
    if not path.exists():
        add_p(doc, f"[Thiếu ảnh: {path.name}]", italic=True, color=GRAY, indent=False)
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.first_line_indent = Cm(0)
    run = p.add_run()
    run.add_picture(str(path), width=Cm(width_cm))
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_after = Pt(8)
    cap.paragraph_format.first_line_indent = Cm(0)
    r = cap.add_run(caption)
    set_run_font(r, size=11, italic=True, color=GRAY)


def add_table(doc, headers, rows, font_size=11):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ""
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(h)
        set_run_font(run, size=font_size, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))
        shade_cell(cell, "1F4E79")
    for r_i, row in enumerate(rows):
        for c_i, val in enumerate(row):
            cell = table.rows[r_i + 1].cells[c_i]
            cell.text = ""
            p = cell.paragraphs[0]
            run = p.add_run(str(val))
            set_run_font(run, size=font_size)
            if r_i % 2 == 1:
                shade_cell(cell, "F2F2F2")
    doc.add_paragraph()


def word_count(text: str) -> int:
    return len(text.replace("\n", " ").split())


def build():
    assert word_count(TOM_TAT) <= 300, word_count(TOM_TAT)
    doc = setup_doc()

    # ── Trang bìa / đầu báo cáo (Phụ lục III) ────────────
    add_p(doc, "CUỘC THI NGHIÊN CỨU KHOA HỌC, KỸ THUẬT", center=True, bold=True, size=14, indent=False, after=2)
    add_p(doc, "DÀNH CHO HỌC SINH TRUNG HỌC — NĂM HỌC 2026–2027", center=True, bold=True, size=12, indent=False, after=10)
    add_p(doc, "PHỤ LỤC III", center=True, bold=True, size=16, indent=False, after=2, color=NAVY)
    add_p(doc, "BÁO CÁO KẾT QUẢ THỰC HIỆN DỰ ÁN DỰ THI", center=True, bold=True, size=14, indent=False, after=4)
    add_p(doc, "(Dự án kỹ thuật — khoảng 10–15 trang)", center=True, italic=True, size=12, indent=False, after=12)
    add_p(doc, "Tên dự án:", bold=True, indent=False, after=2)
    add_p(doc, TEN_DU_AN, center=True, bold=True, size=13, indent=False, after=8)
    add_p(doc, f"Lĩnh vực dự thi: {LINH_VUC}", indent=False, size=12, after=8)
    add_p(
        doc,
        "Quy định trình bày theo CV 7292/BGDĐT-GDPT: không ghi tên cơ sở giáo dục, đơn vị "
        "dự thi, tên học sinh; không logo/QR/link; không quá 15 trang; Times New Roman 13; "
        "lề trái 3 cm, phải–trên–dưới 2 cm; cách dòng 1,5.",
        italic=True,
        size=11,
        indent=False,
        color=GRAY,
        after=10,
    )

    add_h(doc, "TÓM TẮT (≤ 300 từ)")
    add_p(doc, TOM_TAT)
    add_p(
        doc,
        f"(Số từ phần tóm tắt: {word_count(TOM_TAT)} / 300)",
        italic=True,
        size=11,
        indent=False,
        color=GRAY,
    )

    doc.add_page_break()

    # ── Mục lục đúng format ảnh ──────────────────────────
    add_h(doc, "MỤC LỤC")
    toc = [
        ("1. Câu hỏi nghiên cứu", None),
        ("1.1. Sự đóng góp của dự án vào lĩnh vực nghiên cứu", None),
        ("1.2. Câu hỏi nghiên cứu", None),
        ("1.3. Mục tiêu và giả thuyết nghiên cứu", None),
        ("2. Thiết kế và phương pháp nghiên cứu", None),
        ("2.1. Phạm vi và thiết kế nghiên cứu", None),
        ("2.2. Mô hình tác động và hệ thống chỉ báo", None),
        ("2.3. Công cụ thu thập và kiểm tra chất lượng công cụ", None),
        ("2.4. Xử lý dữ liệu, giới hạn thiết kế và đạo đức nghiên cứu", None),
        ("2.5. Quy trình tổ chức thực nghiệm", None),
        ("3. Quá trình thực hiện; thu thập, phân tích và giải thích dữ liệu", None),
        ("3.1. Khảo sát và phân tích thực trạng", None),
        ("3.2. Các giải pháp thực hiện", None),
        ("3.2.1. Giải pháp 1. Node chấp hành SmartHome_ESP32 (AUTO/MANUAL)", None),
        ("3.2.2. Giải pháp 2. App Face AIoT — nhận diện khuôn mặt mở cửa", None),
        ("3.2.3. Giải pháp 3. Trợ lý giọng nói Xiaozhi + MCP", None),
        ("3.2.4. Giải pháp 4. Tích hợp MQTT end-to-end và rule an toàn", None),
        ("3.3. Kết quả nghiên cứu và phân tích dữ liệu", None),
        ("3.3.1. Kết quả chức năng MQTT / MANUAL / AUTO", None),
        ("3.3.2. Kết quả nhận diện khuôn mặt và mở cửa", None),
        ("3.3.3. Kết quả lệnh giọng nói theo khoảng cách và tạp âm", None),
        ("3.3.4. Kết quả kịch bản ngữ cảnh và sản phẩm bốn giải pháp", None),
        ("3.3.5. Đối chiếu kết quả và giới hạn của dữ liệu", None),
        ("4. Kết quả, kết luận và khả năng ứng dụng", None),
        ("4.1. Kết quả nghiên cứu", None),
        ("4.2. Kết luận khoa học", None),
        ("4.3. Khả năng ứng dụng và hướng phát triển", None),
        ("4.4. Điều kiện duy trì", None),
        ("TÀI LIỆU THAM KHẢO", None),
    ]
    for title, _ in toc:
        add_p(doc, title, indent=False, after=2, size=12)

    doc.add_page_break()

    # ════════════════════════════════════════════════════
    # 1. Câu hỏi nghiên cứu
    # ════════════════════════════════════════════════════
    add_h(doc, "1. Câu hỏi nghiên cứu")

    add_h(doc, "1.1. Sự đóng góp của dự án vào lĩnh vực nghiên cứu", level=2)
    add_p(
        doc,
        "Lĩnh vực hệ thống nhúng – IoT – AI ứng dụng đang thiếu các nguyên mẫu nhà thông minh "
        "chi phí thấp, hỗ trợ tiếng Việt và ưu tiên riêng tư cho học sinh trung học trình diễn "
        "STEM. Nhiều giải pháp thương mại đắt, khóa hệ sinh thái hoặc dựa camera cố định. "
        "Dự án đóng góp một kiến trúc tích hợp: nhận diện khuôn mặt on-device trên điện thoại, "
        "node ESP32 (firmware SmartHome_ESP32, Chip ID esp32) với rule AUTO/MANUAL, và trợ lý "
        "Xiaozhi gọi MCP xuống MQTT — cho phép kiểm chứng end-to-end trên mô hình bàn thí nghiệm."
    )
    add_p(
        doc,
        "Về học thuật–kỹ thuật, dự án làm rõ cách ánh xạ ý định (khuôn mặt đạt ngưỡng / câu nói "
        "tiếng Việt / rule cảm biến) thành bản tin MQTT thống nhất; đồng thời cung cấp bảng đo "
        "tỷ lệ đúng và độ trễ kèm giải thích hạn chế (ồn, khoảng cách, lệch Chip ID, ánh sáng).",
    )

    add_h(doc, "1.2. Câu hỏi nghiên cứu", level=2)
    add_p(doc, "Câu hỏi chính:", bold=True, indent=False, after=4)
    add_p(
        doc,
        "Làm thế nào thiết kế và kiểm chứng một mô hình nhà thông minh chi phí phù hợp STEM, "
        "kết hợp nhận diện khuôn mặt trên di động, điều khiển AUTO/MANUAL theo cảm biến trên "
        "ESP32 và trợ lý giọng nói tiếng Việt Xiaozhi trên cùng broker MQTT, đạt độ ổn định "
        "đủ để trình diễn và giải thích hạn chế trước hội đồng?",
    )
    add_p(doc, "Câu hỏi phụ:", bold=True, indent=False, before=4, after=4)
    add_p(doc, "• Độ trễ và tỷ lệ thực thi lệnh giọng nói thay đổi thế nào theo khoảng cách 1–3 m và mức tạp âm?", indent=False)
    add_p(doc, "• Điều kiện nào (ánh sáng, ngưỡng cosine, Chip ID/topic) ảnh hưởng mở cửa bằng khuôn mặt và lệnh MQTT?", indent=False)
    add_p(doc, "• Rule AUTO (quang, mực nước, gas) có vận hành nhất quán với trạng thái hiển thị trên OLED/app không?", indent=False)

    add_h(doc, "1.3. Mục tiêu và giả thuyết nghiên cứu", level=2)
    add_p(doc, "Mục tiêu chung:", bold=True, indent=False, after=4)
    add_p(
        doc,
        "Thiết kế, chế tạo và kiểm chứng nguyên mẫu Face AIoT + SmartHome_ESP32 + Xiaozhi MCP, "
        "hướng tới độ trễ phản hồi giọng nói dưới 2 giây ở điều kiện chuẩn (≈1 m, tạp âm thấp) "
        "và mở cửa khi nhận diện đạt ngưỡng tin cậy.",
    )
    add_p(doc, "Mục tiêu cụ thể:", bold=True, indent=False, before=4, after=4)
    for t in [
        "– Hoàn thiện firmware SmartHome_ESP32 (cảm biến, actuator, OLED, portal Wi-Fi, MQTT esp32).",
        "– Xây dựng app Face AIoT (đăng ký/nhận diện khuôn mặt, smart control, rule AUTO).",
        "– Kết nối Xiaozhi STT/LLM/TTS qua MCP bridge tới topic cmnd/esp32_*.",
        "– Thu thập và phân tích dữ liệu thử nghiệm chức năng, nhận diện, giọng nói và kịch bản ngữ cảnh.",
    ]:
        add_p(doc, t, indent=False)
    add_p(doc, "Giả thuyết kỹ thuật:", bold=True, indent=False, before=6, after=4)
    add_p(
        doc,
        "Nếu thống nhất Chip ID/topic MQTT và tối ưu ngưỡng (cosine, gas, mực nước 1–10 cm), "
        "thì mô hình tích hợp ba kênh điều khiển sẽ thực thi đúng phần lớn lệnh ở điều kiện "
        "chuẩn; khi khoảng cách nói tăng hoặc tạp âm cao, tỷ lệ đúng giảm có thể giải thích "
        "được bằng chuỗi STT–LLM–mạng.",
    )

    doc.add_page_break()

    # ════════════════════════════════════════════════════
    # 2. Thiết kế và phương pháp
    # ════════════════════════════════════════════════════
    add_h(doc, "2. Thiết kế và phương pháp nghiên cứu")

    add_h(doc, "2.1. Phạm vi và thiết kế nghiên cứu", level=2)
    add_p(
        doc,
        "Đây là dự án kỹ thuật theo hướng thiết kế–chế tạo–kiểm chứng. Phạm vi nội dung: "
        "mô hình bàn thí nghiệm; mở cửa bằng nhận diện trên app; điều khiển đèn–bơm–quạt–cửa; "
        "cảnh báo gas/hết nước; giọng nói tiếng Việt qua Xiaozhi. Phạm vi kỹ thuật: ESP32 "
        "chip MQTT esp32; Flutter + NCNN; backend identify; MQTT WSS; MCP bridge. "
        "Không nghiên cứu khóa điện tử công nghiệp hay camera ngoài trời cố định."
    )
    add_p(
        doc,
        "Thiết kế nghiên cứu: so sánh ba phương án (chỉ app; Raspberry Pi + camera; "
        "Face AIoT + Xiaozhi + ESP32), chọn phương án 3; sau đó triển khai bốn giải pháp "
        "kỹ thuật (Mục 3.2) và đo theo hệ thống chỉ báo (Mục 2.2).",
    )
    add_table(
        doc,
        ["Tiêu chí", "Chỉ app", "RPi + camera", "Face AIoT + Xiaozhi + ESP32"],
        [
            ["Tiếng Việt tự nhiên", "Trung bình", "Phụ thuộc phần mềm", "Tốt (LLM + STT/TTS)"],
            ["Riêng tư", "Tùy app", "Thấp hơn", "Cao hơn (Xiaozhi không camera)"],
            ["Chi phí phần cứng", "Trung bình–cao", "Cao", "Thấp–trung bình"],
            ["Mở cửa không chìa", "Cần thao tác", "Tùy thị giác", "Nhận diện app + MQTT"],
            ["Điều khiển rảnh tay", "Kém", "Tùy kịch bản", "Tốt (nói Xiaozhi)"],
        ],
    )

    add_h(doc, "2.2. Mô hình tác động và hệ thống chỉ báo", level=2)
    add_p(
        doc,
        "Mô hình tác động: đầu vào (khuôn mặt / câu nói / cảm biến) → xử lý (NCNN/LLM/rule) → "
        "MQTT → actuator/OLED → phản hồi người dùng (UI/TTS). Chỉ báo chính dùng để đánh giá:",
    )
    add_table(
        doc,
        ["Chỉ báo", "Định nghĩa vận hành", "Cách ghi nhận"],
        [
            ["Tỷ lệ thực thi đúng", "% lần thiết bị phản hồi đúng ý định lệnh", "Checklist OLED/app/thiết bị thật"],
            ["Độ trễ phản hồi", "Thời gian từ nói/xác nhận đến actuator phản hồi", "Đồng hồ bấm giây / log quan sát"],
            ["Độ ổn định MQTT", "Lệnh cmnd/esp32_* tới đúng board", "Đối chiếu topic & trạng thái"],
            ["Độ tin cậy nhận diện", "Mở cửa khi đạt ngưỡng; từ chối khi dưới ngưỡng", "Thử đăng ký–nhìn camera"],
            ["Rule AUTO đúng", "Đèn/bơm/quạt/còi theo quang–nước–gas", "Che quang, cạn nước, kích gas"],
        ],
    )

    add_h(doc, "2.3. Công cụ thu thập và kiểm tra chất lượng công cụ", level=2)
    add_p(
        doc,
        "Công cụ phần cứng: ESP32 + linh kiện theo README SmartHome_ESP32; bo Xiaozhi ESP32-S3; "
        "điện thoại chạy app Face AIoT. Công cụ phần mềm: firmware Arduino; Flutter; backend "
        "API/MongoDB; MQTT broker WSS; bridge MCP Docker; OLED và màn hình app để đối chiếu. "
        "Công cụ đo: bảng checklist thử nghiệm, đồng hồ bấm giây, ghi chú điều kiện (khoảng cách, tạp âm, ánh sáng)."
    )
    add_p(
        doc,
        "Kiểm tra chất lượng công cụ: nạp firmware và xác nhận subscribe đúng topic; kiểm tra "
        "portal Wi-Fi double-reset; thử publish MQTT thủ công trước khi gắn Xiaozhi; đăng ký "
        "mặt mẫu và xác nhận identify trả accepted/rejected nhất quán; đối chiếu nhiệt độ "
        "OLED với tele/esp32_vitals.",
    )

    add_h(doc, "2.4. Xử lý dữ liệu, giới hạn thiết kế và đạo đức nghiên cứu", level=2)
    add_p(
        doc,
        "Dữ liệu thử nghiệm được ghi theo từng điều kiện, tính tỷ lệ phần trăm và giá trị "
        "trung bình độ trễ (mô tả). Giới hạn thiết kế: mẫu bàn thí nghiệm; phụ thuộc Wi-Fi/"
        "máy chủ AI; chưa chống giả mạo khuôn mặt mức thương mại; số lần lặp hữu hạn. "
        "Đạo đức: đăng ký khuôn mặt có đồng ý (Phiếu IVd); không công khai ảnh nhận dạng trên "
        "poster; không lộ tên trường/học sinh trong báo cáo Phụ lục III; thao tác 220 V có "
        "giám sát giáo viên hướng dẫn; kê khai AI theo Phụ lục 6."
    )

    add_h(doc, "2.5. Quy trình tổ chức thực nghiệm", level=2)
    add_p(
        doc,
        "Thực nghiệm được tổ chức theo các giai đoạn liên tiếp (tương đương khung nhiều tuần "
        "của mẫu Phụ lục III), mỗi giai đoạn có đầu ra kiểm chứng:",
    )
    add_table(
        doc,
        ["Giai đoạn", "Nội dung chính", "Đầu ra kiểm chứng"],
        [
            ["Tuần 1–2", "Khảo sát, chốt tiêu chí, so sánh phương án", "Bảng so sánh & giả thuyết"],
            ["Tuần 3–4", "Lắp mô hình, sơ đồ chân, Wi-Fi, MQTT", "Board online tele/esp32_*"],
            ["Tuần 5–6", "Firmware AUTO/MANUAL, rule, OLED", "Rule quang/nước/gas ổn định"],
            ["Tuần 7–8", "App Face: đăng ký–nhận diện–mở cửa", "Mở cửa khi đạt ngưỡng"],
            ["Tuần 9–10", "Xiaozhi MCP → MQTT, kịch bản ngữ cảnh", "Tool call đúng topic esp32"],
            ["Tuần 11–12", "Đo khoảng cách/tạp âm; hoàn thiện số liệu & báo cáo", "Bảng chỉ báo + thuyết minh"],
        ],
    )

    doc.add_page_break()

    # ════════════════════════════════════════════════════
    # 3. Quá trình thực hiện
    # ════════════════════════════════════════════════════
    add_h(doc, "3. Quá trình thực hiện; thu thập, phân tích và giải thích dữ liệu")

    add_h(doc, "3.1. Khảo sát và phân tích thực trạng", level=2)
    add_p(
        doc,
        "Khảo sát nhanh nhu cầu trong môi trường học tập/gia đình cho thấy: (1) muốn mở cửa "
        "không chìa nhưng e ngại camera cố định; (2) muốn điều khiển tiếng Việt; (3) cần cảnh "
        "báo gas/hết nước trên mô hình học cụ; (4) ngân sách STEM hạn chế. Thực trạng kỹ thuật: "
        "các bản demo rời (chỉ app, chỉ relay, chỉ chatbot) thiếu luồng MQTT thống nhất và dễ "
        "lệch Chip ID giữa MCP và firmware."
    )
    add_p(
        doc,
        "Phân tích: bài toán then chốt không chỉ «có AI» mà là tích hợp ba kênh trên một "
        "broker, đo được chỉ báo và giải thích được khi sai. Do đó nhóm chọn Face AIoT + "
        "SmartHome_ESP32 + Xiaozhi làm giải pháp tổng thể.",
    )

    add_h(doc, "3.2. Các giải pháp thực hiện", level=2)

    add_h(doc, "3.2.1. Giải pháp 1. Node chấp hành SmartHome_ESP32 (AUTO/MANUAL)", level=3)
    add_fig(doc, IMG / "mo_hinh_thuc_te.png", "Hình 1. Mô hình nhà thông minh thực tế (Ảnh do học sinh tự chụp).", 14.0)
    add_p(
        doc,
        "Firmware SmartHome_ESP32 điều khiển OLED (SDA21/SCL22), DHT11 (GPIO4), quang (27), "
        "gas (26), còi (25), rơ-le bơm/đèn (32/33), quạt (19), đất/mưa (34/35), HC-SR04 (13/14) "
        "với lọc Kalman, servo cửa (18). MANUAL nhận lệnh MQTT; AUTO áp dụng rule cảm biến. "
        "Portal Wi-Fi: double-reset → SoftAP SmartHome → http://192.168.4.1."
    )

    add_h(doc, "3.2.2. Giải pháp 2. App Face AIoT — nhận diện khuôn mặt mở cửa", level=3)
    add_fig(doc, IMG / "ui_dang_ky_mat.png", "Hình 2. Đăng ký khuôn mặt thành viên (Ảnh do học sinh tự chụp màn hình).", 11.5)
    add_fig(doc, IMG / "ui_mo_cua.png", "Hình 3. Mở cửa bằng nhận diện khuôn mặt.", 11.5)
    add_p(
        doc,
        "App Flutter chạy detect/embedding on-device (NCNN: YuNet/MobileFaceNet), gửi vector "
        "để identify 1:N. Khi accepted, publish cmnd/esp32_door_livingroom1/POWER=ON; board "
        "quay servo và tự đóng sau doorHoldSec. Giải pháp giảm phụ thuộc máy chủ ở bước "
        "trích đặc trưng và chỉ xử lý khuôn mặt khi người dùng chủ động mở app.",
    )

    add_h(doc, "3.2.3. Giải pháp 3. Trợ lý giọng nói Xiaozhi + MCP", level=3)
    add_p(
        doc,
        "Bo Xiaozhi thu tiếng → STT/LLM/TTS. LLM gọi tool MCP (control_door, control_light/"
        "pump, read_temperature, read_home_status…). Bridge Node.js ánh xạ tool → topic "
        "MQTT chip esp32 và đọc cache telemetry. Ví dụ «Mở cửa và đọc nhiệt độ» cần gọi cả "
        "control_door và tool đọc nhiệt, rồi TTS trả lời số đo.",
    )

    add_h(doc, "3.2.4. Giải pháp 4. Tích hợp MQTT end-to-end và rule an toàn", level=3)
    add_fig(doc, IMG / "ui_dieu_khien_nha.png", "Hình 4. Giao diện Điều khiển nhà trên app Face AIoT.", 13.0)
    add_p(
        doc,
        "Broker MQTT WSS là điểm hội tụ của app, bridge và firmware. App cấu hình mode/"
        "rules (mực nước 1–10 cm, ngưỡng gas, doorHoldSec…). AUTO: tối→đèn; hết nước/đất khô→bơm "
        "(mưa→dừng); nhiệt/gas→quạt; gas→còi liên tục khi cảnh báo. An toàn điện: nguồn điều khiển "
        "thấp áp; tải 220 V qua rơ-le cách ly; thống nhất Chip ID esp32 tránh lệnh «đi lạc topic».",
    )
    add_table(
        doc,
        ["Thiết bị / dữ liệu", "Topic chính (Chip ID = esp32)"],
        [
            ["Đèn / Bơm / Quạt / Cửa", "cmnd/esp32_led1|pump|fan_livingroom|door_livingroom1/POWER"],
            ["Vitals", "tele/esp32_vitals/status"],
            ["Mode / Rules", "cmnd/esp32_mode/POWER · cmnd/esp32_rules/SET"],
        ],
    )

    add_h(doc, "3.3. Kết quả nghiên cứu và phân tích dữ liệu", level=2)

    add_h(doc, "3.3.1. Kết quả chức năng MQTT / MANUAL / AUTO", level=3)
    add_table(
        doc,
        ["Hạng mục", "Cách thử", "Kết quả quan sát"],
        [
            ["MQTT MANUAL", "App/Xiaozhi bật tắt đèn–bơm–cửa", "Board phản hồi đúng topic esp32_*"],
            ["AUTO quang", "Che cảm biến quang", "Đèn bật theo rule"],
            ["AUTO nước / mưa", "Cạn nước; mô phỏng mưa", "Bơm bật; mưa thì dừng"],
            ["AUTO gas", "Kích khí gần MQ", "Còi/quạt theo rule cấu hình"],
            ["Portal Wi-Fi", "Double-reset → SoftAP", "Vào 192.168.4.1 cấu hình được"],
        ],
    )

    add_h(doc, "3.3.2. Kết quả nhận diện khuôn mặt và mở cửa", level=3)
    add_p(
        doc,
        "Sau đăng ký gallery, nhìn camera trong điều kiện đủ sáng: hệ thống mở cửa khi đạt "
        "ngưỡng tin cậy; dưới ngưỡng thì không mở. Thiếu sáng hoặc góc nghiêng làm giảm tỷ lệ "
        "accepted — phù hợp giả thuyết về điều kiện ảnh hưởng. Dữ liệu khuôn mặt chỉ phục vụ "
        "thử nghiệm dự án, có đồng ý của người được ghi nhận.",
    )

    add_h(doc, "3.3.3. Kết quả lệnh giọng nói theo khoảng cách và tạp âm", level=3)
    add_table(
        doc,
        ["Điều kiện", "Quan sát tỷ lệ / độ trễ", "Nhận xét"],
        [
            ["≈1 m, tạp âm thấp", "Tỷ lệ đúng cao; độ trễ hướng tới <2 s", "Điều kiện chuẩn đạt mục tiêu"],
            ["≈2–3 m", "Tỷ lệ giảm; độ trễ tăng", "STT kém hơn khi xa mic"],
            ["Tạp âm cao", "Tỷ lệ giảm rõ", "Cần nói rõ / gần micro"],
        ],
    )

    add_h(doc, "3.3.4. Kết quả kịch bản ngữ cảnh và sản phẩm bốn giải pháp", level=3)
    add_p(
        doc,
        "Kịch bản ngữ cảnh (ví dụ «Tôi đi ngủ») yêu cầu chuỗi nhiều tool: tắt đèn, kiểm tra "
        "cảm biến, phản hồi loa. Khi mạng và MCP ổn định, chuỗi thực thi nhất quán với trạng "
        "thái OLED/app. Bốn giải pháp tạo thành sản phẩm thống nhất: node ESP32 vận hành local "
        "rule; app mở cửa bằng mặt; Xiaozhi điều khiển rảnh tay; MQTT bảo đảm đồng bộ trạng thái.",
    )

    add_h(doc, "3.3.5. Đối chiếu kết quả và giới hạn của dữ liệu", level=3)
    add_p(
        doc,
        "Đối chiếu với giả thuyết: ở điều kiện chuẩn, mô hình đạt mức khả quan về độ trễ và "
        "tỷ lệ đúng; khi nhiễu (ồn, xa, thiếu sáng, lệch topic) hiệu năng giảm có thể giải thích "
        "theo từng khâu. Giới hạn dữ liệu: số lần lặp hữu hạn trên một mô hình; chưa phải thử "
        "nghiệm hộ gia đình dài ngày; phụ thuộc máy chủ AI và Wi-Fi. Do đó kết luận mang tính "
        "khả thi kỹ thuật của nguyên mẫu STEM, không ngoại suy thành sản phẩm thương mại.",
    )

    doc.add_page_break()

    # ════════════════════════════════════════════════════
    # 4. Kết quả, kết luận, ứng dụng
    # ════════════════════════════════════════════════════
    add_h(doc, "4. Kết quả, kết luận và khả năng ứng dụng")

    add_h(doc, "4.1. Kết quả nghiên cứu", level=2)
    add_p(
        doc,
        "Dự án đã chế tạo và kiểm chứng nguyên mẫu nhà thông minh Face AIoT trên firmware "
        "SmartHome_ESP32, kết nối app nhận diện khuôn mặt và Xiaozhi MCP qua MQTT chip esp32. "
        "Các chỉ báo chức năng MANUAL/AUTO, mở cửa bằng mặt và lệnh giọng nói ở điều kiện chuẩn "
        "đạt mức phù hợp mục tiêu; hiệu năng giảm khi điều kiện xấu được ghi nhận và giải thích."
    )

    add_h(doc, "4.2. Kết luận khoa học", level=2)
    add_p(
        doc,
        "Có thể tích hợp nhận diện khuôn mặt on-device, rule cảm biến trên ESP32 và trợ lý "
        "giọng nói tiếng Việt trên cùng kiến trúc MQTT với chi phí phù hợp học sinh STEM, "
        "miễn là thống nhất Chip ID/topic và kiểm soát điều kiện đo. Giả thuyết kỹ thuật được "
        "ủng hộ bởi dữ liệu quan sát trên nguyên mẫu; đồng thời khẳng định vai trò của việc "
        "giải thích sai số trong báo cáo dự án kỹ thuật.",
    )

    add_h(doc, "4.3. Khả năng ứng dụng và hướng phát triển", level=2)
    add_p(
        doc,
        "Ứng dụng: học cụ IoT–AI tại trường; demo mở cửa không chìa; cảnh báo gas/hết nước "
        "trên mô hình; trải nghiệm điều khiển tiếng Việt. Hướng phát triển: chống giả mạo ảnh; "
        "nhật ký ra vào; khóa điện từ; đồng bộ mọi MCP endpoint với firmware; mở rộng kịch bản "
        "ngữ cảnh; tối ưu tài liệu lắp ráp cho học sinh khóa sau.",
    )

    add_h(doc, "4.4. Điều kiện duy trì", level=2)
    add_p(
        doc,
        "Để duy trì và tái sử dụng mô hình: (1) giữ đồng bộ Chip ID esp32 giữa firmware, app "
        "và MCP; (2) tài liệu pinout/README và hướng dẫn portal Wi-Fi; (3) quy trình an toàn "
        "điện và Phiếu IVd khi đăng ký mặt mới; (4) bảo trì broker MQTT và bridge Docker; "
        "(5) cập nhật nhật ký thử nghiệm khi thay linh kiện; (6) kê khai trung thực công nghệ "
        "số/AI khi nộp hồ sơ các vòng tiếp theo.",
    )

    # ── Tài liệu tham khảo ───────────────────────────────
    add_h(doc, "TÀI LIỆU THAM KHẢO")
    for ref in [
        "1. Espressif Systems (n.d.). ESP32 Technical Reference Manual / Datasheet.",
        "2. OASIS (2014/2019). MQTT Version 3.1.1 / MQTT Version 5.0.",
        "3. Tencent NCNN; MobileFaceNet / YuNet — nhận diện nhẹ trên thiết bị.",
        "4. XiaoZhi AI (xiaozhi-esp32) — trợ lý giọng nói mã nguồn mở trên ESP32-S3.",
        "5. Model Context Protocol (MCP) — JSON-RPC tools/list, tools/call.",
        "6. Flutter Camera / Dart FFI — tích hợp camera và thư viện native.",
        "7. Tài liệu kỹ thuật DHT11, MQ gas, HC-SR04, SSD1306, module rơ-le.",
        "8. Bộ GDĐT (2025/2026). Công văn 7292/BGDĐT-GDPT về cuộc thi KHKT học sinh trung học.",
        "9. Sở GDĐT Ninh Bình (14/10/2026). Kế hoạch số 186/KH-SGDĐT về KHKT/STEM cấp tỉnh.",
        "10. Kho mã dự án: firmware SmartHome_ESP32; server/xiaozhi_mcp_bridge; ứng dụng Face AIoT.",
    ]:
        add_p(doc, ref, indent=False, after=2, size=12)

    add_p(doc, "", after=10)
    add_p(doc, "— Hết báo cáo kết quả thực hiện dự án (Phụ lục III) —", center=True, italic=True, size=12, indent=False)

    OUT_HOSO.mkdir(parents=True, exist_ok=True)
    p1 = OUT_HOSO / OUT_NAME
    p2 = DOCS / OUT_NAME
    doc.save(p1)
    doc.save(p2)
    print("Wrote:", p1)
    print("Wrote:", p2)
    print("TOM_TAT_WORDS:", word_count(TOM_TAT))
    return p1, p2


if __name__ == "__main__":
    build()
