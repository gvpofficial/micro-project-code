import streamlit as st
from google import genai

# 1. Setup Gemini Client
# Best Practice: Use st.secrets or environment variables
client = genai.Client(api_key="your_api_key")

st.title("Gemini Chatbot")

# 2. Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# 3. Display history from session_state
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 4. Handle User Input
if prompt := st.chat_input("Ask me anything..."):
    # Add user message to state
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # 5. Generate AI response
    with st.chat_message("assistant"):
        response = client.models.generate_content(
            model="gemini-2.5-flash", # Ensure you use a valid model name
            contents=prompt
        )
        st.markdown(response.text)
    
    # Add AI response to state
    st.session_state.messages.append({"role": "assistant", "content": response.text})