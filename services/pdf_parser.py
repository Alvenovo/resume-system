# -*- coding: utf-8 -*-
"""简历文本提取服务 - 支持 PDF / DOCX / 图片 OCR"""

import os
import io
import re
from typing import Optional, List

# PDF
try:
    import pdfplumber
except ImportError:
    pdfplumber = None

try:
    import PyPDF2
except ImportError:
    PyPDF2 = None

# DOCX
try:
    from docx import Document
except ImportError:
    Document = None

# OCR
try:
    from PIL import Image
except ImportError:
    Image = None

try:
    import pytesseract
except ImportError:
    pytesseract = None


def extract_text_from_pdf(file_path: str, use_ocr: bool = False) -> str:
    """从 PDF 提取文本，可选 OCR"""
    text = ""
    # 优先尝试 pdfplumber（保留布局信息）
    if pdfplumber:
        try:
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            if text.strip():
                return text.strip()
        except Exception:
            pass

    # 降级到 PyPDF2
    if PyPDF2:
        try:
            with open(file_path, "rb") as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            if text.strip():
                return text.strip()
        except Exception:
            pass

    # 如启用 OCR 且无文本
    if use_ocr and not text.strip():
        text = _ocr_pdf(file_path)

    return text.strip()


def extract_text_from_docx(file_path: str) -> str:
    """从 DOCX 提取文本（含表格）"""
    if not Document:
        raise ImportError("python-docx 未安装")

    doc = Document(file_path)
    parts = []

    for para in doc.paragraphs:
        if para.text.strip():
            parts.append(para.text.strip())

    for table in doc.tables:
        for row in table.rows:
            cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
            if cells:
                parts.append(" | ".join(cells))

    return "\n".join(parts)


def extract_text_from_image(file_path: str, lang: str = "chi_sim+jpn") -> str:
    """从图片 OCR 识别文本"""
    if not Image or not pytesseract:
        raise ImportError("Pillow 或 pytesseract 未安装")

    img = Image.open(file_path)
    text = pytesseract.image_to_string(img, lang=lang)
    return text.strip()


def extract_text(file_path: str, use_ocr: bool = True) -> str:
    """自动识别文件类型并提取文本"""
    ext = os.path.splitext(file_path)[1].lower()

    if ext == ".pdf":
        return extract_text_from_pdf(file_path, use_ocr=use_ocr)
    elif ext in (".docx", ".doc"):
        return extract_text_from_docx(file_path)
    elif ext in (".jpg", ".jpeg", ".png", ".bmp", ".tiff"):
        return extract_text_from_image(file_path)
    else:
        raise ValueError(f"不支持的文件类型: {ext}")


def _ocr_pdf(file_path: str, lang: str = "chi_sim+jpn") -> str:
    """对 PDF 逐页 OCR"""
    if not pdfplumber or not Image or not pytesseract:
        raise ImportError("缺少 OCR 依赖")

    text = ""
    with pdfplumber.open(file_path) as pdf:
        for i, page in enumerate(pdf.pages):
            img = page.to_image(resolution=300)
            pil_img = img.original
            page_text = pytesseract.image_to_string(pil_img, lang=lang)
            if page_text:
                text += page_text + "\n"
    return text.strip()
