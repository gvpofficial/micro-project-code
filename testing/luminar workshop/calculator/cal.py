import streamlit as st

st.title("Addition Calculator")

num1 = st.number_input("Enter first number:")
num2 = st.number_input("Enter second number:")

if st.button("Add"):
    result = num1 + num2
    st.write(f"The sum is: {result}")

if st.button("Subtract"):
    result = num1 - num2
    st.write(f"The difference is: {result}")

if st.button("Divide"):
    result = num1 / num2
    st.write(f"The quotient is: {result}")

if st.button("Multiplication"):
    result = num1 * num2
    st.write(f"The product is: {result}")