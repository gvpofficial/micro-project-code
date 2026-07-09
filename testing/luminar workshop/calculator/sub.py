import streamlit as st
st.title("Subtraction Calculator")

num1 = st.number_input("Enter first number:")
num2 = st.number_input("Enter second number:")

if st.button("Subtract"):
    result = num1 - num2
    st.write(f"The difference is: {result}")