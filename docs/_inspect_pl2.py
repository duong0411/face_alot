# -*- coding: utf-8 -*-
from docx import Document
from pathlib import Path


def dump(path: Path):
    print("=" * 80)
    print(path)
    print("=" * 80)
    doc = Document(path)
    for i, p in enumerate(doc.paragraphs):
        t = p.text.strip()
        if t:
            print(f"P{i}: {t}")
    print("--- TABLES ---")
    for ti, table in enumerate(doc.tables):
        print(f"\n[TABLE {ti}] rows={len(table.rows)} cols={len(table.columns)}")
        for ri, row in enumerate(table.rows):
            cells = [c.text.strip().replace("\n", " | ") for c in row.cells]
            print(f"  R{ri}: {cells}")


base = Path(r"D:\duongpv\BAO_CAO_DA_DIEN_NGU_VAN")
dump(base / "PL II-Mẫu phiếu KHKT.docx")
print("\n\n")
dump(base / "BAO_CAO_DA_DIEN_NGU_VAN" / "2_Phieu_dang_ky_EduSelf_NguVan_AI.docx")
