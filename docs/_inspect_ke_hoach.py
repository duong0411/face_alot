# -*- coding: utf-8 -*-
from docx import Document
from pathlib import Path

paths = [
    Path(r"D:\duongpv\BAO_CAO_DA_DIEN_NGU_VAN\BAO_CAO_DA_DIEN_NGU_VAN\KE_HOACH_NGHIEN_CUU_KHKT_2025_EduSelf_NguVan_AI.docx"),
    Path(r"D:\duongpv\BAO_CAO_DA_DIEN_NGU_VAN\BAO_CAO_DA_DIEN_NGU_VAN\1_Bia_EduSelf_NguVan_AI.docx"),
    Path(r"D:\duongpv\BAO_CAO_DA_DIEN_NGU_VAN\BAO_CAO_DA_DIEN_NGU_VAN\3_Thuyet_minh_EduSelf_NguVan_AI.docx"),
]
for path in paths:
    print("=" * 80)
    print(path.name)
    print("=" * 80)
    doc = Document(path)
    for i, p in enumerate(doc.paragraphs[:80]):
        t = p.text.strip()
        if t:
            print(f"P{i}: {t[:200]}")
    print()
