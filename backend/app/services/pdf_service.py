# import pdfplumber
# import os
# import uuid


# def extract_text_from_pdf(file_path: str) -> str:
#     try:
#         text_parts = []
#         with pdfplumber.open(file_path) as pdf:
#             for page in pdf.pages:
#                 text = page.extract_text()
#                 if text:
#                     text_parts.append(text)
#         return "\n\n".join(text_parts)
#     except Exception as e:
#         # The 'except' block handles the error
#         print("An exception occurred:", e)


# def save_upload(file_bytes: bytes, filename: str, storage_path: str) -> str:
#     os.makedirs(storage_path, exist_ok=True)
#     unique_name = f"{uuid.uuid4()}_{filename}"
#     full_path = os.path.join(storage_path, unique_name)
#     with open(full_path, "wb") as f:
#         f.write(file_bytes)
#     return full_path


# ----

# import pdfplumber
# import fitz  # pymupdf
# import os
# import uuid


# def extract_text_from_pdf(file_path: str) -> str:
#     # Try pdfplumber first
#     text = _extract_with_pdfplumber(file_path)
    
#     # Fall back to pymupdf if empty
#     if not text.strip():
#         text = _extract_with_pymupdf(file_path)
    
#     return text


# def _extract_with_pdfplumber(file_path: str) -> str:
#     try:
#         text_parts = []
#         with pdfplumber.open(file_path) as pdf:
#             for page in pdf.pages:
#                 text = page.extract_text()
#                 if text:
#                     text_parts.append(text)
#         return "\n\n".join(text_parts)
#     except Exception:
#         return ""


# def _extract_with_pymupdf(file_path: str) -> str:
#     try:
#         text_parts = []
#         doc = fitz.open(file_path)
#         for page in doc:
#             text = page.get_text()
#             if text:
#                 text_parts.append(text)
#         doc.close()
#         return "\n\n".join(text_parts)
#     except Exception:
#         return ""


# def save_upload(file_bytes: bytes, filename: str, storage_path: str) -> str:
#     os.makedirs(storage_path, exist_ok=True)
#     unique_name = f"{uuid.uuid4()}_{filename}"
#     full_path = os.path.join(storage_path, unique_name)
#     with open(full_path, "wb") as f:
#         f.write(file_bytes)
#     return full_path

import pdfplumber
import fitz  # pymupdf
import pytesseract
from pdf2image import convert_from_path
import os
import uuid


def extract_text_from_pdf(file_path: str) -> str:
    # 1. Try pdfplumber
    text = _extract_with_pdfplumber(file_path)
    if text.strip():
        return text

    # 2. Try pymupdf
    text = _extract_with_pymupdf(file_path)
    if text.strip():
        return text

    # 3. Fall back to OCR
    text = _extract_with_ocr(file_path)
    return text


def _extract_with_pdfplumber(file_path: str) -> str:
    try:
        text_parts = []
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    text_parts.append(text)
        return "\n\n".join(text_parts)
    except Exception:
        return ""


def _extract_with_pymupdf(file_path: str) -> str:
    try:
        text_parts = []
        doc = fitz.open(file_path)
        for page in doc:
            text = page.get_text()
            if text:
                text_parts.append(text)
        doc.close()
        return "\n\n".join(text_parts)
    except Exception:
        return ""


def _extract_with_ocr(file_path: str) -> str:
    try:
        images = convert_from_path(file_path, dpi=300)
        text_parts = []
        for image in images:
            text = pytesseract.image_to_string(image, lang="eng")
            if text:
                text_parts.append(text)
        return "\n\n".join(text_parts)
    except Exception:
        return ""


def save_upload(file_bytes: bytes, filename: str, storage_path: str) -> str:
    os.makedirs(storage_path, exist_ok=True)
    unique_name = f"{uuid.uuid4()}_{filename}"
    full_path = os.path.join(storage_path, unique_name)
    with open(full_path, "wb") as f:
        f.write(file_bytes)
    return full_path