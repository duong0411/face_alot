# -*- coding: utf-8 -*-
"""Tạo 4 báo cáo tiến độ tuần — phong cách đồ án (Face AIoT Nhà thông minh)."""
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

OUT_DIR = Path(__file__).resolve().parent
DARK = RGBColor(0x00, 0x00, 0x00)
GRAY = RGBColor(0x44, 0x44, 0x44)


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
    set_run_font(run1, size=11, italic=True, color=GRAY)
    run = paragraph.add_run()
    set_run_font(run, size=11, italic=True, color=GRAY)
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
        section.top_margin = Cm(2.5)
        section.bottom_margin = Cm(2.5)
        section.left_margin = Cm(3.0)
        section.right_margin = Cm(2.0)
        footer = section.footer
        footer.is_linked_to_previous = False
        p = footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        left = p.add_run("Báo cáo tiến độ đồ án — Face AIoT    ·    ")
        set_run_font(left, size=10, italic=True, color=GRAY)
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
    elif align == "right":
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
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
    run = p.add_run(text.upper() if level == 1 else text)
    set_run_font(run, size=13, bold=True)
    return p


def add_bullet(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Cm(0.75)
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.5
    run = p.add_run(f"– {text}")
    set_run_font(run)
    return p


def add_table(doc, headers, rows, caption):
    add_p(doc, caption, align="center", italic=True, size=12, indent=False, before=8, after=6)
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ""
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(h)
        set_run_font(run, size=12, bold=True)
        shade_cell(cell, "D9D9D9")
    for r_idx, row in enumerate(rows):
        for c_idx, val in enumerate(row):
            cell = table.rows[r_idx + 1].cells[c_idx]
            cell.text = ""
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx == 0 else WD_ALIGN_PARAGRAPH.LEFT
            run = p.add_run(str(val))
            set_run_font(run, size=12)
    doc.add_paragraph()
    return table


WEEKS = [
    {
        "week_no": 1,
        "week_range": "..... / ..... / 2026 – ..... / ..... / 2026",
        "progress_pct": "khoảng 25%",
        "tom_tat": (
            "Tuần 1 tập trung khảo sát giải pháp, thiết kế sơ đồ khối hệ thống nhà thông minh tích hợp "
            "nhận diện khuôn mặt (Face AIoT), lắp ráp nguyên mẫu phần cứng ESP8266 và khởi tạo ứng dụng "
            "Flutter với xác thực tài khoản cùng kết nối MQTT cơ bản."
        ),
        "muc_tieu": [
            "Xác định lý do chọn đề tài, phạm vi nghiên cứu và phương án kỹ thuật khả thi.",
            "Thiết kế sơ đồ khối: thiết bị biên – broker MQTT – API backend – ứng dụng di động.",
            "Chế tạo nguyên mẫu phần cứng: ESP8266, OLED, relay, servo cửa, DHT11, MQ gas, LDR.",
            "Khởi tạo dự án phần mềm Flutter; hoàn thành luồng đăng nhập / đăng ký gọi API Docker.",
        ],
        "noi_dung": [
            (
                "Khảo sát và lựa chọn giải pháp",
                "Nhóm đối chiếu các hướng nhà thông minh phổ biến (chỉ dùng app điều khiển; máy tính nhúng kèm "
                "camera cố định; nhận diện trên điện thoại + node IoT giá rẻ). Phương án Face AIoT được chọn vì "
                "cân bằng chi phí, khả năng tùy biến và tận dụng camera sẵn có trên điện thoại người dùng, "
                "đồng thời vẫn bảo đảm điều khiển thiết bị qua MQTT.",
            ),
            (
                "Thiết kế sơ đồ khối hệ thống",
                "Hệ thống gồm bốn tầng: (1) node ESP8266 đọc cảm biến và chấp hành đèn, quạt, cửa; "
                "(2) broker MQTT WSS làm cầu nối realtime; (3) backend API và MongoDB lưu tài khoản, gallery "
                "khuôn mặt; (4) ứng dụng Flutter vừa chạy AI on-device vừa phát lệnh cmnd/*.",
            ),
            (
                "Chế tạo nguyên mẫu phần cứng",
                "Lắp mô hình trong hộp gỗ mở mặt trước. Kiểm tra nguồn 5V, nối OLED trạng thái, quạt mini, "
                "servo cửa, module gas MQ, LDR và relay. Nạp firmware SmartHome_ESP8266 với WiFi portal "
                "(SSID SmartHome) và kết nối MQTT cơ bản.",
            ),
            (
                "Khởi tạo phần mềm và xác thực",
                "Tạo dự án Flutter Face AIoT; xây màn splash, đăng nhập, đăng ký, quên mật khẩu gọi các "
                "endpoint /api/auth/*. Thử publish lệnh MQTT đơn giản (mở cửa / bật đèn) và quan sát phản hồi "
                "trên board.",
            ),
        ],
        "ket_qua": [
            "Hoàn thành sơ đồ khối và danh mục linh kiện nguyên mẫu.",
            "ESP8266 online MQTT; OLED hiển thị trạng thái cơ bản.",
            "Ứng dụng đăng nhập / đăng ký tài khoản qua API thành công.",
            "Điều khiển thử đèn và cửa từ app xuống board ổn định trong điều kiện phòng thí nghiệm.",
        ],
        "kho_khan": [
            "Cấu hình WiFi lần đầu qua portal cần hướng dẫn rõ cho người dùng mới.",
            "Cần thống nhất tên topic MQTT với sơ đồ chân thực tế trên board để tránh đảo đèn/quạt.",
            "Buffer MQTT mặc định còn hạn chế đối với JSON rule (sẽ xử lý ở tuần sau).",
        ],
        "ke_hoach": [
            "Tích hợp engine nhận diện khuôn mặt NCNN (detect + embedding) qua Dart FFI.",
            "Xây dựng màn đăng ký khuôn mặt và luồng so khớp 1:N.",
            "Hoàn thiện chuỗi nhận diện đạt ngưỡng → MQTT mở cửa.",
        ],
        "bang": [
            ["1", "Khảo sát và sơ đồ khối", "100%", "Hoàn thành"],
            ["2", "Chế tạo nguyên mẫu phần cứng", "90%", "Ổn định, tinh chỉnh dây"],
            ["3", "Firmware ESP8266 nền", "70%", "MQTT + OLED cơ bản"],
            ["4", "Ứng dụng Flutter và xác thực", "60%", "Login/Register hoàn tất"],
            ["5", "Nhận diện khuôn mặt", "10%", "Chuẩn bị model"],
        ],
        "nhan_xet": (
            "Tuần 1 đặt nền tảng phương pháp luận đồ án: đã nối được vòng kín phần cứng – mạng – ứng dụng "
            "trước khi đưa thành phần AI nhận diện. Kết quả đáp ứng mục tiêu khởi động nghiên cứu và chế tạo nguyên mẫu."
        ),
    },
    {
        "week_no": 2,
        "week_range": "..... / ..... / 2026 – ..... / ..... / 2026",
        "progress_pct": "khoảng 55%",
        "tom_tat": (
            "Tuần 2 tập trung chuyển model nhận diện sang NCNN, tích hợp native C++ qua Dart FFI, xây dựng "
            "đăng ký khuôn mặt và luồng nhận diện 1:N mở cửa qua MQTT trên nguyên mẫu."
        ),
        "muc_tieu": [
            "Chuyển đổi và đóng gói model detect/recognize dạng NCNN.",
            "Xây dựng engine C++ và lớp FFI gọi từ Flutter.",
            "Hoàn thành đăng ký nhiều thành viên / nhiều mẫu và so khớp cosine.",
            "Kiểm chứng luồng nhận diện đạt ngưỡng → mở cửa trên mô hình.",
        ],
        "noi_dung": [
            (
                "Chuẩn bị và chuyển đổi model",
                "Sử dụng MobileFaceNet_128 (ONNX → NCNN) cho embedding; detect nhẹ bằng YuNet/SCRFD. "
                "Đóng gói face_detect và mobilefacenet (.param/.bin) trong assets/models.",
            ),
            (
                "Xây dựng engine nhận diện on-device",
                "Viết face_engine C++ với NCNN: phát hiện khung mặt, cắt chuẩn hóa, trích vector embedding. "
                "Expose API qua Dart FFI (face_ncnn) để UI gọi infer trực tiếp trên thiết bị.",
            ),
            (
                "Đăng ký và nhận diện 1:N",
                "Màn đăng ký hỗ trợ chụp camera hoặc tải ảnh; kiểm tra có mặt trước khi lưu. So khớp gallery "
                "theo cosine (ngưỡng khoảng 0.45), kết hợp top-K và margin nhằm giảm nhầm lẫn giữa các thành viên.",
            ),
            (
                "Liên kết mở cửa MQTT và đóng gói Android",
                "Khi identify được chấp nhận, app publish lệnh mở cửa; ESP8266 quay servo rồi tự đóng. "
                "Cấu hình CMake FetchContent NCNN cho build APK; xử lý lỗi Kotlin incremental trên môi trường Windows đa ổ đĩa.",
            ),
        ],
        "ket_qua": [
            "Engine NCNN chạy ổn trên thiết bị: detect + embedding không phụ thuộc cloud cho bước AI cục bộ.",
            "Đăng ký được nhiều người; mỗi người có thể gắn nhiều ảnh mẫu.",
            "Chuỗi unlock → MQTT → servo cửa kiểm chứng thành công trên nguyên mẫu.",
            "Xuất được APK thử nghiệm để kiểm thử trên điện thoại thật.",
        ],
        "kho_khan": [
            "Decode detector cần căn chỉnh theo đặc tả NCNN; một số ảnh trống mặt do phản hồi UI chưa rõ.",
            "Build native lần đầu mất nhiều thời gian do tải và biên dịch NCNN.",
            "Nhận diện theo từng khung ảnh chụp còn hạn chế về độ trễ cảm nhận — sẽ chuyển image stream ở tuần 3.",
        ],
        "ke_hoach": [
            "Bổ sung màn điều khiển nhà chế độ Thủ công / Tự động và rule cảm biến.",
            "Đồng bộ gallery lên MongoDB qua API công khai.",
            "Cải thiện giao diện và chuyển unlock sang realtime.",
        ],
        "bang": [
            ["1", "Model NCNN và FFI", "100%", "Hoàn thành"],
            ["2", "Đăng ký khuôn mặt", "90%", "Camera và gallery"],
            ["3", "Identify 1:N và mở cửa", "85%", "Ngưỡng cosine ổn định"],
            ["4", "Điều khiển AUTO/MANUAL", "20%", "Lên kế hoạch giao diện"],
            ["5", "Gallery cloud MongoDB", "15%", "Thiết kế API"],
        ],
        "nhan_xet": (
            "Tuần 2 khẳng định điểm mới của đề tài: nhận diện khuôn mặt chạy trên điện thoại và gắn trực tiếp "
            "vào lớp chấp hành IoT. Đây là cơ sở khoa học – kỹ thuật để đánh giá độ tin cậy mở cửa trong phần kết quả đồ án."
        ),
    },
    {
        "week_no": 3,
        "week_range": "..... / ..... / 2026 – ..... / ..... / 2026",
        "progress_pct": "khoảng 80%",
        "tom_tat": (
            "Tuần 3 hoàn thiện lớp điều khiển nhà thông minh MANUAL/AUTO theo rule cảm biến, đồng bộ gallery "
            "khuôn mặt lên MongoDB, chuyển nhận diện mở cửa sang realtime và chỉnh sửa giao diện toàn ứng dụng."
        ),
        "muc_tieu": [
            "Hoàn thiện màn điều khiển: vitals cảm biến, MANUAL/AUTO, rule nhiệt – gas – LDR.",
            "Lưu và đồng bộ gallery 1:N trên MongoDB qua API.",
            "Triển khai mở cửa realtime bằng camera image stream.",
            "Làm rõ trải nghiệm người dùng giữa chế độ Thủ công và Tự động.",
        ],
        "noi_dung": [
            (
                "Thiết kế và lập trình lớp điều khiển nhà",
                "Xây SmartControlScreen hiển thị nhiệt độ, độ ẩm, khí gas, trạng thái sáng/tối; cho phép bật/tắt "
                "đèn – quạt, mở/đóng cửa; chỉnh rule và đồng bộ qua MQTT. Phân biệt rõ MANUAL (điều khiển tay) "
                "và AUTO (áp dụng rule).",
            ),
            (
                "Rule tự động và hiệu chỉnh firmware",
                "Rule chính: nhiệt cao → quạt; tối (LDR) → đèn; gas vượt ngưỡng → cảnh báo / mở cửa; "
                "thời gian giữ cửa (doorHoldSec); buzzer điều khiển từ app. Tăng buffer MQTT nhận JSON rule, "
                "lưu EEPROM, sửa đảo mapping đèn/quạt và đồng bộ trạng thái cửa trên OLED.",
            ),
            (
                "Gallery cloud và nhận diện realtime",
                "Triển khai API faces/* với MongoDB; app đồng bộ mẫu theo tài khoản. Chuyển unlock sang image "
                "stream liên tục (RGBA → FaceNcnn.infer → identify) kèm cooldown tránh mở cửa lặp.",
            ),
            (
                "Hoàn thiện giao diện và ổn định đa nền tảng",
                "Làm mới UI auth, hub, face register/unlock. Xử lý liên kết NCNN trên iOS (CocoaPods, deployment "
                "target, tránh trùng symbol linker) để bảo đảm FFI khởi tạo đúng.",
            ),
        ],
        "ket_qua": [
            "Điều khiển MANUAL/AUTO phản hồi đúng trên mô hình và OLED.",
            "Gallery 1:N lưu server; nhiều thiết bị dùng chung danh sách thành viên đã đăng ký.",
            "Mở cửa realtime giảm độ trễ cảm nhận so với chụp từng tấm.",
            "Detector và thông báo lỗi khi không thấy mặt / đăng ký thất bại rõ ràng hơn.",
        ],
        "kho_khan": [
            "JSON rule bị cắt khi buffer MQTT nhỏ — đã tăng buffer và kiểm thử lại.",
            "Liên kết native iOS phát sinh trùng symbol; đã tinh chỉnh cấu hình force_load.",
            "Cần làm rõ trong tài liệu: rule vẫn chỉnh được khi MANUAL nhưng chỉ áp dụng khi AUTO.",
        ],
        "ke_hoach": [
            "Bổ sung cảnh báo khí gas đẩy về điện thoại khi ứng dụng tắt (FCM Android).",
            "Gắn Chip ID theo từng nhà; hoàn thiện quy trình phát hành APK.",
            "Kiểm thử tổng hợp end-to-end và hoàn thiện phần viết báo cáo đồ án.",
        ],
        "bang": [
            ["1", "Điều khiển MANUAL/AUTO", "100%", "Hoàn thành"],
            ["2", "Rule cảm biến và firmware", "95%", "Ổn định"],
            ["3", "Gallery MongoDB 1:N", "100%", "API công khai"],
            ["4", "Unlock realtime", "100%", "Có cooldown"],
            ["5", "Cảnh báo gas FCM", "0%", "Thực hiện tuần 4"],
        ],
        "nhan_xet": (
            "Tuần 3 hoàn thiện phần kết quả thiết kế – chế tạo nguyên mẫu theo hướng nhà thông minh đầy đủ: "
            "vừa an ninh khuôn mặt, vừa tự động hóa theo cảm biến. Hệ thống đủ điều kiện để đo đạc và thảo luận "
            "trong phần kết quả đồ án."
        ),
    },
    {
        "week_no": 4,
        "week_range": "..... / ..... / 2026 – ..... / ..... / 2026",
        "progress_pct": "khoảng 100%",
        "tom_tat": (
            "Tuần 4 tập trung lớp an toàn (cảnh báo gas FCM), phát hành phiên bản ứng dụng, kiểm thử vòng kín "
            "toàn hệ thống và hoàn thiện tài liệu phục vụ báo cáo đồ án."
        ),
        "muc_tieu": [
            "Triển khai cảnh báo khí gas tới điện thoại khi app tắt (Android FCM).",
            "Gắn Chip ID theo nhà; ổn định quy trình CI/CD và phát hành APK có phiên bản.",
            "Kiểm thử end-to-end; xử lý lỗi phiên đăng nhập và khởi động nền tảng.",
            "Hoàn thiện tài liệu kỹ thuật và bộ báo cáo tiến độ bốn tuần.",
        ],
        "noi_dung": [
            (
                "Cảnh báo an toàn khí gas",
                "Tích hợp Firebase Cloud Messaging trên Android; xây cầu MQTT → FCM (server/gas_fcm_bridge) "
                "để đẩy thông báo khi gas vượt ngưỡng dù ứng dụng đã đóng. Ghi rõ giới hạn trên iOS trong tài liệu.",
            ),
            (
                "Chip ID và phát hành phiên bản",
                "Lưu Chip ID theo tài khoản để tách topic lệnh/telemetry theo từng nhà. Cấu hình GitHub Actions "
                "(pin Flutter, Google Services) và phát hành APK theo tag phiên bản.",
            ),
            (
                "Kiểm thử và ổn định hệ thống",
                "Chạy kịch bản: xác thực → đăng ký mặt → unlock → MANUAL/AUTO → rule LDR/nhiệt/gas → push cảnh báo. "
                "Sửa Face Unlock khi JWT hết hạn (yêu cầu đăng nhập lại thay vì báo lỗi camera); xử lý treo splash "
                "liên quan khởi tạo FCM trên iOS.",
            ),
            (
                "Hoàn thiện tài liệu đồ án",
                "Cập nhật README, hướng dẫn FCM, và bộ bốn báo cáo tiến độ tuần theo bố cục đồ án phục vụ nộp "
                "và bảo vệ. Chuẩn bị số liệu và hình minh họa cho phần kết quả – thảo luận.",
            ),
        ],
        "ket_qua": [
            "Cảnh báo gas tới Android khi app tắt — bổ sung ý nghĩa an toàn thực tiễn của đề tài.",
            "APK phát hành có số phiên bản; quy trình build CI ổn định hơn.",
            "Luồng unlock xử lý hết hạn phiên rõ ràng; giảm lỗi gây hiểu nhầm khi demo.",
            "Hệ thống sẵn sàng cho đo đạc, viết kết luận khoa học và bảo vệ đồ án.",
        ],
        "kho_khan": [
            "FCM trên iOS bị hạn chế so với Android — đã ghi chú phạm vi trong tài liệu.",
            "CI Android phụ thuộc cấu hình google-services và tương thích phiên bản thư viện thông báo.",
            "Demo bảo vệ cần môi trường WiFi và broker ổn định để bảo đảm độ trễ chấp nhận được.",
        ],
        "ke_hoach": [
            "Hướng phát triển sau đồ án: khóa điện tử công nghiệp, camera cố định, mở rộng đa phòng.",
            "Tối ưu ngưỡng cosine và nghiên cứu chống giả mạo khuôn mặt cơ bản nếu tiếp tục đề tài.",
            "Hoàn thiện slide / poster trình bày kết quả theo đề cương đồ án.",
        ],
        "bang": [
            ["1", "FCM cảnh báo gas (Android)", "100%", "Hoàn thành"],
            ["2", "Chip ID theo nhà", "100%", "Hoàn thành"],
            ["3", "CI/CD và phát hành APK", "100%", "Có phiên bản"],
            ["4", "Kiểm thử end-to-end", "100%", "Đạt yêu cầu demo"],
            ["5", "Tài liệu và báo cáo tiến độ", "100%", "Hoàn thành 4 tuần"],
        ],
        "nhan_xet": (
            "Tuần 4 khép lại chu trình nghiên cứu – chế tạo – kiểm chứng của đồ án Face AIoT. "
            "Các mục tiêu cụ thể về nhận diện khuôn mặt, điều khiển IoT và an toàn cảm biến đã được hiện thực "
            "trên nguyên mẫu, đủ điều kiện chuyển sang phần tổng hợp kết quả và kết luận khoa học."
        ),
    },
]


def cover(doc, data):
    add_p(doc, "BỘ GIÁO DỤC VÀ ĐÀO TẠO", center=True, bold=True, size=13, indent=False, after=2)
    add_p(doc, "TRƯỜNG ............................................................", center=True, bold=True, size=13, indent=False, after=18)
    add_p(doc, "BÁO CÁO TIẾN ĐỘ ĐỒ ÁN", center=True, bold=True, size=16, indent=False, before=8)
    add_p(doc, f"TUẦN {data['week_no']}", center=True, bold=True, size=16, indent=False, after=10)
    add_p(doc, "ĐỀ TÀI", center=True, bold=True, size=13, indent=False, after=4)
    add_p(
        doc,
        "NHÀ THÔNG MINH TÍCH HỢP NHẬN DIỆN KHUÔN MẶT\nVÀ ĐIỀU KHIỂN IoT QUA ỨNG DỤNG DI ĐỘNG\n(Face AIoT)",
        center=True,
        bold=True,
        size=13,
        indent=False,
        after=14,
    )

    info = [
        ("Thời gian thực hiện tuần", data["week_range"]),
        ("Tiến độ tổng thể ước tính", data["progress_pct"]),
        ("Sinh viên thực hiện", "................................................"),
        ("Lớp / Khoa", "................................................"),
        ("Giảng viên hướng dẫn", "................................................"),
    ]
    for label, val in info:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.5
        r1 = p.add_run(f"{label}: ")
        set_run_font(r1, bold=True, size=13)
        r2 = p.add_run(val)
        set_run_font(r2, size=13)

    add_p(
        doc,
        "Báo cáo tiến độ được trình bày theo tinh thần đề cương đồ án: nêu mục tiêu tuần, nội dung nghiên cứu "
        "và chế tạo đã thực hiện, kết quả đạt được, khó khăn – hướng xử lý, kế hoạch tuần tiếp theo và nhận xét.",
        italic=True,
        size=12,
        indent=True,
        before=12,
        after=12,
    )


def build_week(data):
    week_no = data["week_no"]
    doc = setup_doc()
    cover(doc, data)

    add_h(doc, f"1. Tóm tắt tiến độ tuần {week_no}")
    add_p(doc, data["tom_tat"])

    add_h(doc, "2. Mục tiêu nghiên cứu của tuần")
    for t in data["muc_tieu"]:
        add_bullet(doc, t)

    add_h(doc, "3. Nội dung nghiên cứu và chế tạo đã thực hiện")
    for i, (title, body) in enumerate(data["noi_dung"], 1):
        add_p(doc, f"3.{i}. {title}", bold=True, align="left", indent=False, before=8, after=2)
        add_p(doc, body)

    add_h(doc, "4. Kết quả đạt được")
    for t in data["ket_qua"]:
        add_bullet(doc, t)

    add_h(doc, "5. Bảng theo dõi tiến độ các hạng mục")
    add_table(
        doc,
        ["STT", "Hạng mục", "Mức hoàn thành", "Ghi chú"],
        data["bang"],
        f"Bảng {week_no}.1. Tiến độ các hạng mục trong tuần {week_no}",
    )

    add_h(doc, "6. Khó khăn và biện pháp xử lý")
    for t in data["kho_khan"]:
        add_bullet(doc, t)

    add_h(doc, "7. Kế hoạch tuần tiếp theo")
    for t in data["ke_hoach"]:
        add_bullet(doc, t)

    add_h(doc, "8. Nhận xét và đề xuất")
    add_p(doc, data["nhan_xet"])
    add_p(
        doc,
        "Đề nghị giảng viên hướng dẫn góp ý để sinh viên điều chỉnh nội dung nghiên cứu, phạm vi thử nghiệm "
        "và cách trình bày kết quả trong báo cáo đồ án tổng hợp.",
    )

    add_h(doc, "9. Xác nhận")
    add_p(
        doc,
        "Chúng tôi cam kết nội dung báo cáo tiến độ tuần này phản ánh đúng công việc đã thực hiện trong khuôn khổ đồ án.",
    )
    add_p(doc, "Ngày ..... tháng ..... năm 2026", align="right", indent=False, before=10)

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(20)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r1 = p.add_run("Sinh viên thực hiện")
    set_run_font(r1, bold=True, size=12)
    r2 = p.add_run("                         ")
    set_run_font(r2, size=12)
    r3 = p.add_run("Giảng viên hướng dẫn")
    set_run_font(r3, bold=True, size=12)

    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p2.add_run("(Ký và ghi rõ họ tên)")
    set_run_font(r, italic=True, size=11, color=GRAY)
    r2 = p2.add_run("                    ")
    set_run_font(r2, size=11)
    r3 = p2.add_run("(Ký và ghi rõ họ tên)")
    set_run_font(r3, italic=True, size=11, color=GRAY)

    out = OUT_DIR / f"Bao_cao_tien_do_Tuan_{week_no}_Face_AIoT.docx"
    doc.save(out)
    return out


def main():
    paths = []
    for week in WEEKS:
        path = build_week(week)
        paths.append(path)
        print("Wrote", path)

    idx = OUT_DIR / "README_bao_cao_tuan.md"
    idx.write_text(
        "\n".join(
            [
                "# Báo cáo tiến độ đồ án theo tuần — Face AIoT",
                "",
                "Phong cách: báo cáo tiến độ đồ án (không phải STEM).",
                "",
                "| Tuần | File | Trọng tâm | Tiến độ |",
                "|------|------|-----------|---------|",
                "| 1 | [Bao_cao_tien_do_Tuan_1_Face_AIoT.docx](Bao_cao_tien_do_Tuan_1_Face_AIoT.docx) | Khảo sát, nguyên mẫu, Auth + MQTT | ~25% |",
                "| 2 | [Bao_cao_tien_do_Tuan_2_Face_AIoT.docx](Bao_cao_tien_do_Tuan_2_Face_AIoT.docx) | NCNN FFI, đăng ký mặt, mở cửa | ~55% |",
                "| 3 | [Bao_cao_tien_do_Tuan_3_Face_AIoT.docx](Bao_cao_tien_do_Tuan_3_Face_AIoT.docx) | AUTO/MANUAL, gallery, realtime | ~80% |",
                "| 4 | [Bao_cao_tien_do_Tuan_4_Face_AIoT.docx](Bao_cao_tien_do_Tuan_4_Face_AIoT.docx) | FCM gas, phát hành, kiểm thử | ~100% |",
                "",
                "Tạo lại: `python report/_tao_bao_cao_tuan.py`",
                "",
            ]
        ),
        encoding="utf-8",
    )
    print("Wrote", idx)


if __name__ == "__main__":
    main()
