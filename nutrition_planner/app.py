import streamlit as st
from google import genai
import os

# Setup Client
client = genai.Client(api_key="your_api_key")

st.title("🍎 Kerala Nutrition Planner")

# Inputs
col1, col2 = st.columns(2)
with col1:
    gender = st.selectbox("Gender", ["Male", "Female"])
    age = st.number_input("Age", min_value=1, max_value=100, value=25)
    activity = st.selectbox("Activity Level", ["Sedentary", "Lightly Active", "Moderately Active", "Very Active"])
with col2:
    weight = st.number_input("Current Weight (kg)", min_value=30.0, value=70.0)
    height = st.number_input("Height (cm)", min_value=100.0, value=170.0)
    goal_weight = st.number_input("Goal Weight (kg)", min_value=30.0, value=65.0)
    duration = st.number_input("Duration (months)", min_value=1, max_value=12, value=3)

if st.button("Generate Plan"):
    with st.spinner("Calculating and crafting your Kerala diet plan..."):
        # 1. Calculation Logic (Simplified Mifflin-St Jeor)
        s = 5 if gender == "Male" else -161
        bmr = (10 * weight) + (6.25 * height) - (5 * age) + s
        
        # Activity multipliers
        multipliers = {"Sedentary": 1.2, "Lightly Active": 1.375, "Moderately Active": 1.55, "Very Active": 1.725}
        tdee = bmr * multipliers[activity]
        
        # Calorie adjustment for weight goal
        weight_diff = weight - goal_weight
        daily_calorie_adjustment = (weight_diff * 7700) / (duration * 30)
        target_calories = tdee - daily_calorie_adjustment

        # 2. AI Request for Diet Plan
        prompt = f"""
        Act as a nutritionist specializing in Kerala cuisine. 
        Create a one-week meal plan for someone aiming to go from {weight}kg to {goal_weight}kg in {duration} months.
        Daily calorie target: {int(target_calories)} kcal.
        Include traditional items like Matta rice, Upma, and Idly. 
        Ensure it is healthy and balanced.
        """
        
        response = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
        
        # 3. Output
        st.subheader(f"Your Target: {int(target_calories)} kcal/day")
        st.markdown(response.text)