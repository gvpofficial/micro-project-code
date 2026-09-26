from google import genai

client = genai.Client(api_key="")

# -----------------------------
# 1. Get candidate information
# -----------------------------

skills = input("Enter your skills: ")
job_role = input("Enter your job role: ")
number_of_questions = int(input("How many questions? "))

print("\n==============================")
print("       AI INTERVIEW STARTED")
print("==============================\n")


# -----------------------------
# 2. Interview loop
# -----------------------------

for i in range(number_of_questions):

    # Generate question
    question_prompt = f"""
                        You are a technical interviewer.

                        Candidate skills:
                        {skills}

                        Job role:
                        {job_role}

                        Generate ONE interview question for this candidate.

                        This is question {i + 1} of {number_of_questions}.

                        Ask a relevant technical or project-based question.
                        Return only the question.
                    """

    question_response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=question_prompt
    )

    question = question_response.text.strip()

    print(f"\nQuestion {i + 1}:")
    print(question)

    # -----------------------------
    # 3. Get student's answer
    # -----------------------------

    answer = input("\nYour answer: ")

    # -----------------------------
    # 4. Evaluate answer
    # -----------------------------

    evaluation_prompt = f"""
You are a technical interview evaluator.

Job role:
{job_role}

Candidate skills:
{skills}

Interview question:
{question}

Candidate's answer:
{answer}

Evaluate the candidate's answer.

Give:

Score: X/10

Remarks:
Explain briefly what was good, what was missing,
and how the candidate can improve.

Be fair and concise.
"""

    evaluation_response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=evaluation_prompt
    )

    print("\n----- AI Evaluation -----")
    print(evaluation_response.text)
    print("-------------------------")