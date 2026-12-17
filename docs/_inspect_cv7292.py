# -*- coding: utf-8 -*-
from pathlib import Path
from docx import Document

BASE = Path(
    r"D:\duongpv\face_alot\PHU LUC CAP NHAT CỦA BO GDDT THEO CV7292 (2)"
    r"\PHU LUC CAP NHAT CỦA BO GDDT THEO CV7292"
)


def dump(path: Path):
    print("=" * 80)
    print(path.name)
    print("=" * 80)
    doc = Document(str(path))
    for i, para in enumerate(doc.paragraphs):
        t = para.text.strip()
        if t:
            print(f"P{i:03d}| {t}")
    print("--- TABLES ---")
    for ti, table in enumerate(doc.tables):
        print(f"\n[TABLE {ti}] {len(table.rows)}x{len(table.columns)}")
        for ri, row in enumerate(table.rows):
            cells = [c.text.strip().replace("\n", " / ") for c in row.cells]
            print(f"  R{ri}: {cells}")
    print()


def main():
    for p in sorted(BASE.glob("*.docx")) + sorted(BASE.glob("*.doc")):
        if p.suffix.lower() == ".doc":
            print(f"SKIP binary .doc (need convert): {p.name}")
            continue
        dump(p)
    upd = BASE / "CẬP NHẬT PHỤ LỤC CỦA BỘ"
    if upd.exists():
        for p in sorted(upd.glob("*.docx")):
            dump(p)


if __name__ == "__main__":
    main()
