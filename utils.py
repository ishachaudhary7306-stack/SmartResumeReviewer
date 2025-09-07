import fitz  # PyMuPDF
from pdfminer.high_level import extract_text as pdfminer_extract
from pdf2image import convert_from_bytes
import pytesseract

def extract_text_from_pdf(uploaded_file):
    text = ""
    try:
        # ✅ Method 1: PyMuPDF
        with fitz.open(stream=uploaded_file.read(), filetype="pdf") as doc:
            for page in doc:
                text += page.get_text("text")

        if text.strip():
            return text

        # ✅ Method 2: pdfminer
        uploaded_file.seek(0)
        text = pdfminer_extract(uploaded_file)
        if text.strip():
            return text

        # ✅ Method 3: OCR (for scanned PDF)
        uploaded_file.seek(0)
        images = convert_from_bytes(uploaded_file.read())
        for img in images:
            text += pytesseract.image_to_string(img) + "\n"

        return text.strip()

    except Exception as e:
        return ""
