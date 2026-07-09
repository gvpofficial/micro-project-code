import streamlit as st

from google import genai

client = genai.Client(api_key="your_api_key")

st.title("CHAT APP")

prompt=st.chat_input("ASK ME ANYTHING.....")

if prompt:

    with st.chat_message("user"):

        st.markdown(prompt)

    with st.chat_message("assistant"):

        response=client.models.generate_content(
            model = "gemini-2.5-flash",
            contents=prompt
        )

        st.markdown(response.text)

        

    