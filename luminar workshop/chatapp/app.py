import streamlit as st
from google import genai

api_key="AQ.Ab8RN6LLglMDKYqzows-ggJJY_vjYb78NsyOdStqvrZDXHZRhQ"

#authenticating with Google AI
client = genai.Client(api_key=api_key)

prompt = st.chat_input("Enter your prompt:")

if prompt:
    with st.chat_message("user"):
        st.markdown(prompt)
        
    with st.chat_message("assistant"):
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )

        st.markdown(response.text)