import streamlit as st
from google import genai

client = genai.Client(api_key="your api key here")

st.title("AI Utility Toolkit")

task = st.selectbox(
    "Choose a task",
    [
        "Professional Email Writer",
        "Resume Analyzer",
        "Grammar Corrector"
    ]
)

user_input = st.text_area("Enter your content")

if st.button("Generate"):
    prompt = f"""
    You are an AI assistant.

    Task: {task}

    User input:
    {user_input}

    Give a clear and useful response.
    """

    response = client.models.generate_content(
        model="gemini-3.1-flash-lite",
        contents=prompt
    )

    st.write(response.text)

    #python -m streamlit run ai_utility.py