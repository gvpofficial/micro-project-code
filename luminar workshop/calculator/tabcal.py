import streamlit as st

st.title("Tabbed Calculator")

tab1, tab2, tab3, tab4 = st.tabs(["Addition", "Subtraction", "Division", "Multiplication"])

with tab1:
    st.header("Addition")
    num1 = st.number_input("Enter first number:")
    num2 = st.number_input("Enter second number:")
    if st.button("Add"):
        result = num1 + num2
        st.write(f"The sum is: {result}")

with tab2:
    st.header("Subtraction")
    num1 = st.number_input("Enter first num:")
    num2 = st.number_input("Enter second num:")
    if st.button("Subtract"):
        result = num1 - num2
        st.write(f"The difference is: {result}")

with tab3:
    st.header("Division")
    num1 = st.number_input("Enter first numb:")
    num2 = st.number_input("Enter second numb:")
    if st.button("Divide"):
        result = num1 / num2
        st.write(f"The quotient is: {result}")

with tab4:
    st.header("Multiplication")
    num1 = st.number_input("Enter first numbe:")
    num2 = st.number_input("Enter second numbe:")
    if st.button("Multiply"):
        result = num1 * num2
        st.write(f"The product is: {result}")