# Smart Resume Reviewer

Small LLM-powered app that extracts text from resumes, gives structured AI feedback, suggests target companies, and provides an AI Copilot.

## Features
- Upload PDF/TXT resume (OCR fallback for scanned PDFs)
- Target job role and optional job description
- AI feedback (missing skills, formatting, section scores)
- Word cloud, PDF feedback download
- AI Copilot chat for rewriting tips
- Deployable on Streamlit Cloud

## Run locally
1. Install dependencies:
   pip install -r requirements.txt

2. (Optional) Set OpenAI API key locally:
   Windows CMD (temporary): set OPENAI_API_KEY=sk-...
   PowerShell (temporary): $env:OPENAI_API_KEY='sk-...'

3. Run:
   streamlit run app.py

## Notes
- Do NOT commit your OpenAI API key.
- Put DejaVuSans.ttf in the project folder for Unicode-safe PDFs.
