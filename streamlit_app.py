import streamlit as st
from fpdf import FPDF
import os
from openai import OpenAI

# OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

st.title("📄 Smart Resume Reviewer + AI Copilot")

# Resume upload
uploaded_file = st.file_uploader("Upload your resume (PDF)", type=["pdf"])

if uploaded_file:
    st.success("✅ Resume uploaded successfully!")

    # Button to analyze
    if st.button("Analyze Resume"):
        # AI Review
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a resume reviewer."},
                {"role": "user", "content": "Review this resume critically."},
            ],
        )

        feedback = response.choices[0].message.content
        st.subheader("🔍 AI Feedback")
        st.write(feedback)

        # PDF download
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", size=12)
        pdf.multi_cell(0, 10, feedback)

        pdf_output = "feedback.pdf"
        pdf.output(pdf_output)

        with open(pdf_output, "rb") as f:
            st.download_button("⬇️ Download Feedback as PDF", f, file_name="feedback.pdf")
