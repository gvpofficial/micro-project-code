import streamlit as st
import random

# 1. Initialize session state variables
if 'secret_number' not in st.session_state:
    st.session_state.secret_number = random.randint(1, 10)
    st.session_state.attempts = 0
    st.session_state.game_over = False

st.title("Guess the Number!")

# 2. Logic for input
if not st.session_state.game_over:
    guess = st.number_input("Guess a number between 1 and 10", min_value=1, max_value=10, step=1)
    
    if st.button("Submit Guess"):
        st.session_state.attempts += 1
        
        if guess == st.session_state.secret_number:
            st.success(f"Congratulations! You guessed it in {st.session_state.attempts} tries! 🎉")
            st.session_state.game_over = True
        elif st.session_state.attempts >= 5:
            st.error(f"Bad luck! 🙅‍♂️ The number was {st.session_state.secret_number}.")
            st.session_state.game_over = True
        else:
            st.warning(f"Wrong! {5 - st.session_state.attempts} attempts left.")

# 3. Reset button
if st.session_state.game_over:
    if st.button("Play Again"):
        st.session_state.secret_number = random.randint(1, 10)
        st.session_state.attempts = 0
        st.session_state.game_over = False
        st.rerun()