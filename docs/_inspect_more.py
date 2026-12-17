# -*- coding: utf-8 -*-
from pathlib import Path
from docx import Document
from docx.oxml.ns import qn

BASE = Path(
    r"D:\duongpv\face_alot\PHU LUC CAP NHAT CỦA BO GDDT THEO CV7292 (2)"
    r"\PHU LUC CAP NHAT CỦA BO GDDT THEO CV7292"
)


def dump_poster():
    p = BASE / "3.PHU LUC III_ MAU POSTER.docx"
    doc = Document(str(p))
    print("POSTER paragraphs:", len(doc.paragraphs))
    print("POSTER tables:", len(doc.tables))
    for ti, table in enumerate(doc.tables):
        print(f"Table {ti}: {len(table.rows)}x{len(table.columns)}")
        for ri, row in enumerate(table.rows):
            for ci, cell in enumerate(row.cells):
                t = cell.text.strip().replace("\n", " / ")
                if t:
                    print(f"  [{ri},{ci}] {t[:300]}")
    # shapes / textboxes via XML
    body = doc.element.body
    texts = body.xpath(".//w:t")
    print("All w:t count", len(texts))
    joined = []
    for t in texts:
        if t.text and t.text.strip():
            joined.append(t.text.strip())
    print("--- unique-ish text runs ---")
    for s in joined[:80]:
        print(" ", s[:120])


def dump_pl5():
    p = BASE / "CẬP NHẬT PHỤ LỤC CỦA BỘ" / "2027 Phu luc V.docx"
    doc = Document(str(p))
    print("\n===== PL V FULL =====")
    for i, para in enumerate(doc.paragraphs):
        t = para.text.strip()
        if t:
            print(f"P{i:03d}| {t}")


if __name__ == "__main__":
    dump_poster()
    dump_pl5()
