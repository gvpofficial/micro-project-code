from google import genai

client = genai.Client(api_key="")

# Get input from user
skills = input("Enter your skills separated by comma: ")
job_role = input("Enter your job role: ")
number_of_questions = int(input("How many questions do you want? "))

# Create prompt
prompt = f"""
You are a technical interviewer.

Candidate skills:
{skills}

Job role:
{job_role}

Generate exactly {number_of_questions} interview questions.

Questions should be relevant to:
1. The candidate's skills
2. The selected job role

Return only the questions as a numbered list.
"""

# Send prompt to Gemini
response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents=prompt
)

# Display result
print("\n===== INTERVIEW QUESTIONS =====\n")
print(response.text)