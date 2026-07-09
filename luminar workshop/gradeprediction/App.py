import streamlit as st

import joblib

st.title(":red[GradePrediction]")

model = joblib.load("grade_model.pkl")

scaler = joblib.load("sacler.pkl")

StudyTimeWeekly=st.number_input("StudyTimeWeekly")

Absences=st.number_input("Absences")

Tutoring=st.number_input("Tutoring")

ParentalSupport=st.number_input("ParentalSupport")

Extracurricular=st.number_input("Extracurricular")

if st.button("PREDICT GRADE"):

    test_data = [[StudyTimeWeekly,Absences,Tutoring,ParentalSupport,Extracurricular]]

    result = model.predict(scaler.transform(test_data))[0]#

    grade_map={0:"A",1:"B",2:"C",3:"D"}

    st.success(f"your grade is {grade_map.get(result)}")

