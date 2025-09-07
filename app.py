# app.py — Final ready-to-run Smart Resume Reviewer (with AI Copilot)
import os
import io
import unicodedata
import streamlit as st
import pdfplumber
from pdf2image import convert_from_bytes
import pytesseract
from fpdf import FPDF
from wordcloud import WordCloud
import matplotlib.pyplot as plt
import openai

# ------------------ CONFIG ------------------
# Put your API key here or set OPENAI_API_KEY in environment variables
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "") or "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"
client = openai.OpenAI(api_key=OPENAI_API_KEY)

# Font filename (place DejaVuSans.ttf in same folder for full unicode support)
DEJAVU_TTF = "DejaVuSans.ttf"

# ------------------ STREAMLIT UI ------------------
st.set_page_config(page_title="Smart Resume Reviewer", page_icon="📄", layout="wide")
st.title("📄 Smart Resume Reviewer")
st.write("Upload your resume (PDF/TXT). Get AI-powered feedback, company recommendations & an AI copilot to help you improve.")

with st.expander("Quick notes 🔎", expanded=False):
    st.markdown("""
    - For scanned PDFs: install **poppler** and **Tesseract OCR** on your machine (pdf2image + pytesseract).
    - Put `DejaVuSans.ttf` in the project folder for Unicode-safe PDF export.
    - Install required Python packages:
      `pip install streamlit openai pdfplumber pdf2image pytesseract pillow fpdf matplotlib wordcloud`
    """)

# Sidebar controls
st.sidebar.header("Settings")
lang = st.sidebar.selectbox("Feedback language", ["English", "Hindi", "Spanish", "French"])
show_debug = st.sidebar.checkbox("Show debug info", value=False)

# ------------------ HELPERS ------------------
def extract_text_from_pdf(uploaded_file) -> str:
    """Extract text from PDF. Try pdfplumber first, then OCR fallback via pdf2image+pytesseract."""
    try:
        uploaded_file.seek(0)
    except Exception:
        pass

    text = ""
    try:
        # pdfplumber accepts file-like objects
        with pdfplumber.open(uploaded_file) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    except Exception as e:
        # if pdfplumber can't open, we'll try OCR below
        if show_debug:
            st.write("pdfplumber error:", e)

    # OCR fallback if no extracted text found
    if not text.strip():
        try:
            try:
                uploaded_file.seek(0)
            except Exception:
                pass
            images = convert_from_bytes(uploaded_file.read())
            for img in images:
                # pytesseract can take PIL Image
                text += pytesseract.image_to_string(img) + "\n"
        except Exception as e:
            if show_debug:
                st.write("OCR fallback failed:", e)
            # final fallback: empty string
            text = text or ""
    return text or ""

def read_txt_file(uploaded_file) -> str:
    try:
        uploaded_file.seek(0)
        return uploaded_file.read().decode("utf-8", errors="ignore")
    except Exception:
        return ""

def safe_text_for_ascii(s: str) -> str:
    """If no unicode font, strip/replace characters that break latin1 output."""
    s = s.replace("\u2013", "-").replace("\u2014", "-")
    s = s.replace("\u2018", "'").replace("\u2019", "'")
    s = s.replace("\u201c", '"').replace("\u201d", '"')
    s = unicodedata.normalize("NFKD", s)
    # remove combining characters
    s = "".join(ch for ch in s if ord(ch) < 0x10000)
    return s

def create_pdf_bytes(text: str) -> bytes:
    """
    Create a PDF as bytes. Uses DejaVuSans.ttf if available (unicode),
    otherwise falls back to Arial/latin1-safe output.
    """
    pdf = FPDF()
    pdf.add_page()
    page_width = pdf.w - 2 * pdf.l_margin

    # Try to add unicode font
    font_added = False
    if os.path.exists(DEJAVU_TTF):
        try:
            pdf.add_font("DejaVu", "", DEJAVU_TTF, uni=True)
            pdf.set_font("DejaVu", size=12)
            font_added = True
        except Exception as e:
            if show_debug:
                st.write("Could not add DejaVu font:", e)

    if not font_added:
        # fallback to core font and sanitize text to latin1-friendly
        pdf.set_font("Arial", size=11)

    # Write lines
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            pdf.ln(4)
            continue
        if not font_added:
            line = safe_text_for_ascii(line)
        # ensure we pass a reasonable width (page_width)
        try:
            pdf.multi_cell(page_width, 6, line)
        except Exception as e:
            # if a single character is too wide, replace with '?'
            if show_debug:
                st.write("multi_cell write error, sanitizing line:", e)
            safe_line = "".join(ch if ord(ch) < 256 else "?" for ch in line)
            pdf.multi_cell(page_width, 6, safe_line)

    # fpdf.output(dest="S") returns bytearray — convert to bytes for streamlit
    out = pdf.output(dest="S")
    return bytes(out)

# ------------------ INPUTS ------------------
col_left, col_right = st.columns([2, 1])

with col_left:
    uploaded = st.file_uploader("Upload resume (PDF or TXT)", type=["pdf", "txt"])
    job_role = st.text_input("Target job role (e.g., Data Scientist)")
    job_desc = st.text_area("Optional: paste a job description to compare against", height=140)

with col_right:
    st.markdown("### Quick actions")
    if st.button("Use sample resume (demo)"):
        # optional: you can ship sample_resume.pdf in your folder
        st.info("Use your own resume for real results.")
    st.write("")
    st.caption("Tip: For scanned PDFs install Tesseract & Poppler for best OCR results.")

# ------------------ PROCESS UPLOAD ------------------
resume_text = ""
if uploaded is not None:
    if uploaded.type == "application/pdf":
        resume_text = extract_text_from_pdf(uploaded)
    elif uploaded.type == "text/plain":
        resume_text = read_txt_file(uploaded)

    if show_debug:
        st.write("Detected file type:", uploaded.type)
        st.write("Extracted length:", len(resume_text))

    if resume_text.strip():
        st.success("✅ Resume text extracted")
        st.write(resume_text[:2000] + ("\n\n... (truncated)" if len(resume_text) > 2000 else ""))
    else:
        st.error("⚠️ Could not extract text. Try a different file (text-based PDF or TXT) or enable OCR tools.")

# ------------------ LLM PROMPTS ------------------
SYSTEM_PROMPT = "You are a helpful, precise career coach and resume expert."

def call_feedback_llm(resume_text: str, job_role: str, job_desc: str, language: str = "English") -> str:
    """
    Use OpenAI v1 client to call chat completions.
    """
    if not OPENAI_API_KEY or OPENAI_API_KEY.startswith("YOUR_"):
        return "OpenAI API key not configured. Please set OPENAI_API_KEY in environment or in the script."

    user_prompt = f"""
Provide feedback in {language}. Review the resume for the role: {job_role}.

Resume:
{resume_text}

Job Description:
{job_desc}

Return structured output:
- Short summary (2 lines)
- Missing skills/keywords (bullet list)
- Formatting/clarity suggestions (bullet list)
- Redundant or vague phrases to remove (bullet list)
- Section-wise scores (Education, Skills, Experience, Projects) out of 100
- Overall hireability score out of 100
- Short improved version draft (3-6 concise bullets)
- Top 5 companies that fit this candidate
- Quick AI Copilot tips (5 bullets)
"""
    try:
        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt}
            ],
            max_tokens=1200,
            temperature=0.2,
        )
        return resp.choices[0].message.content
    except Exception as e:
        return f"LLM call failed: {e}"

def call_copilot_llm(history_messages):
    """history_messages: list of dicts with role/content (user+assistant)"""
    try:
        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=history_messages,
            max_tokens=500,
            temperature=0.2,
        )
        return resp.choices[0].message.content
    except Exception as e:
        return f"LLM call failed: {e}"

# ------------------ ANALYZE BUTTON ------------------
if st.button("🔍 Analyze resume"):
    if not resume_text.strip():
        st.error("Upload a valid resume first.")
    elif not job_role.strip():
        st.error("Enter a target job role.")
    else:
        with st.spinner("Calling AI to analyze..."):
            feedback = call_feedback_llm(resume_text, job_role, job_desc, language=lang)
        st.subheader("✨ AI Feedback")
        st.markdown(feedback)

        # Download feedback as TXT
        st.download_button("⬇️ Download feedback (TXT)", feedback, file_name="resume_feedback.txt", mime="text/plain")

        # Create and download PDF (bytes)
        pdf_bytes = create_pdf_bytes(feedback)
        st.download_button("⬇️ Download feedback (PDF)", pdf_bytes, file_name="resume_feedback.pdf", mime="application/pdf")

        # Word Cloud visualization (from feedback & resume keywords)
        wc_text = feedback + "\n" + resume_text
        try:
            wc = WordCloud(width=800, height=400, background_color="white").generate(wc_text)
            st.subheader("☁️ Keyword cloud")
            plt.figure(figsize=(10, 4))
            plt.imshow(wc, interpolation="bilinear")
            plt.axis("off")
            st.pyplot(plt)
        except Exception as e:
            st.info("Word cloud generation failed: " + str(e))

# ------------------ AI COPILOT ------------------
st.markdown("---")
st.subheader("🤖 AI Copilot — Ask for help or rewrite sections")
if "copilot_history" not in st.session_state:
    # initialize with system role so model knows it's a copilot
    st.session_state.copilot_history = [{"role": "system", "content": SYSTEM_PROMPT}]

copilot_input = st.text_input("Ask the Copilot (e.g., 'Improve my Experience bullet about X')")

if st.button("Send to Copilot"):
    if copilot_input.strip():
        st.session_state.copilot_history.append({"role": "user", "content": copilot_input})
        reply = call_copilot_llm(st.session_state.copilot_history)
        st.session_state.copilot_history.append({"role": "assistant", "content": reply})

# show history
for msg in st.session_state.copilot_history:
    if msg["role"] == "system":
        continue
    if msg["role"] == "user":
        st.markdown(f"**You:** {msg['content']}")
    else:
        st.markdown(f"**Copilot:** {msg['content']}")

# ------------------ DEBUG FILE LIST ------------------
if show_debug:
    st.markdown("---")
    st.write("Files in working dir:", os.listdir("."))
    st.write("DejaVu file exists:", os.path.exists(DEJAVU_TTF))
