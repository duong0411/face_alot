"""Convert thuyet-trinh markdown guides to Word (.docx)."""
from pathlib import Path
from docx import Document
from docx.shared import Pt, Cm
from docx.oxml.ns import qn

BASE = Path(__file__).resolve().parent


def set_run_font(run, name="Times New Roman", size=12, bold=False):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.bold = bold


def add_para(doc, text, *, bold=False, size=12, space_after=6, font="Times New Roman"):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.line_spacing = 1.15
    run = p.add_run(text)
    set_run_font(run, name=font, size=size, bold=bold)
    return p


def strip_md(text: str) -> str:
    return text.replace("**", "").replace("`", "")


def md_to_docx(md_path: Path, out_path: Path, title: str) -> None:
    lines = md_path.read_text(encoding="utf-8").splitlines()
    doc = Document()
    for section in doc.sections:
        section.top_margin = Cm(2)
        section.bottom_margin = Cm(2)
        section.left_margin = Cm(2)
        section.right_margin = Cm(2)

    add_para(doc, title, bold=True, size=16, space_after=12)

    in_code = False
    code_buf: list[str] = []
    for raw in lines:
        line = raw.rstrip()
        if line.startswith("```"):
            if not in_code:
                in_code = True
                code_buf = []
            else:
                in_code = False
                block = "\n".join(code_buf)
                add_para(doc, block, size=10, space_after=8, font="Consolas")
                code_buf = []
            continue
        if in_code:
            code_buf.append(line)
            continue
        if not line.strip() or line.startswith("---"):
            continue
        if line.startswith("# "):
            continue
        if line.startswith("## "):
            add_para(doc, strip_md(line[3:].strip()), bold=True, size=14, space_after=8)
            continue
        if line.startswith("### "):
            add_para(doc, strip_md(line[4:].strip()), bold=True, size=12, space_after=6)
            continue
        # markdown table separator
        if line.startswith("|") and all(ch in "|-: " for ch in line):
            continue
        stripped = line.lstrip()
        if stripped.startswith("> "):
            add_para(doc, strip_md(stripped[2:]), size=12, space_after=4)
            continue
        if stripped.startswith("- ") or stripped.startswith("* "):
            add_para(doc, "• " + strip_md(stripped[2:]), size=12, space_after=4)
            continue
        # numbered list like "1. text"
        if len(stripped) > 2 and stripped[0].isdigit() and ". " in stripped[:4]:
            add_para(doc, strip_md(stripped), size=12, space_after=4)
            continue
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            add_para(doc, " | ".join(strip_md(c) for c in cells), size=11, space_after=2)
            continue
        add_para(doc, strip_md(line), size=12, space_after=6)

    doc.save(out_path)
    print(f"wrote {out_path} ({out_path.stat().st_size} bytes)")


def main() -> None:
    jobs = [
        ("thuyet-trinh-hoc-thuoc.md", "thuyet-trinh-hoc-thuoc.docx", "Học thuộc thuyết trình — Face AIoT"),
        ("thuyet-trinh-tom-tat.md", "thuyet-trinh-tom-tat.docx", "Tóm tắt siêu ngắn — Face AIoT"),
        ("thuyet-trinh-do-an.md", "thuyet-trinh-do-an.docx", "Thuyết trình đồ án — Face AIoT"),
    ]
    for src, dst, title in jobs:
        md_to_docx(BASE / src, BASE / dst, title)


if __name__ == "__main__":
    main()
