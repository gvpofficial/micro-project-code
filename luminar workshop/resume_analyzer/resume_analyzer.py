
#pip install pypdf2
import streamlit as st
import PyPDF2 # .pdf => text
from google import genai
import os

api_key = "your_api_key"

st.set_page_config(page_title="ATS Resume Analyzer", page_icon="📄")
st.title("📄 ATS Resume Analyzer")

# --- UI Components ---
uploaded_file = st.file_uploader("Upload your Resume (PDF)", type=["pdf"])
job_description = st.text_area("Paste the Job Description here", height=200)

if st.button("Analyze Resume"):
    if uploaded_file and job_description:
        with st.spinner("Analyzing..."):
            try:
                # 1. Extract Text from PDF
                pdf_reader = PyPDF2.PdfReader(uploaded_file)
                resume_text = "".join([page.extract_text() for page in pdf_reader.pages])

                # 2. Setup Gemini Client
                client = genai.Client(api_key=api_key)

                # 3. Define Prompt
                prompt = f"""
                Act as an expert career coach and ATS (Applicant Tracking System) specialist.
                Analyze the following resume against the job description provided.
                
                Requirements:
                1. Provide an ATS compatibility score out of 10.
                2. Provide a bulleted list of the top 5 most important fixes needed to improve the resume for this job.
                
                Job Description:
                {job_description}
                
                Resume Content:
                {resume_text}
                """
                
                # 4. Generate Response
                response = client.models.generate_content(
                    model="gemini-2.5-flash", 
                    contents=prompt
                )
                
                # 5. Display Results
                st.subheader("Analysis Result")
                st.markdown(response.text)
                
            except Exception as e:
                st.error(f"An error occurred: {e}")
    else:
        st.warning("Please upload a resume file and paste the job description to proceed.")
