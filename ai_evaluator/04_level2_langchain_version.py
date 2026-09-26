import os
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI

# Set your API key as an environment variable
os.environ["GOOGLE_API_KEY"] = "YOUR_API_KEY"

# Initialize the Gemini model
llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")

# -----------------------------
# 1. Define LCEL Chains
# -----------------------------

# Question Generator Prompt & Chain
question_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a technical interviewer."),
    ("human", """Candidate skills:{skills}
                 Job role:{job_role}
                Generate ONE interview question for this candidate.
                This is question {question_num} of {total_questions}.
                Ask a relevant technical or project-based question.Return only the question.""")
    ])

question_chain = question_prompt | llm | StrOutputParser()

# Evaluator Prompt & Chain
evaluation_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a technical interview evaluator."),
    ("human", """Job role:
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

Be fair and concise.""")
])

evaluation_chain = evaluation_prompt | llm | StrOutputParser()


# -----------------------------
# 2. Get candidate information
# -----------------------------

skills = input("Enter your skills: ")
job_role = input("Enter your job role: ")
number_of_questions = int(input("How many questions? "))

print("\n==============================")
print("       AI INTERVIEW STARTED")
print("==============================\n")


# -----------------------------
# 3. Interview loop
# -----------------------------

for i in range(number_of_questions):

    # Generate question using question_chain
    question = question_chain.invoke({
        "skills": skills,
        "job_role": job_role,
        "question_num": i + 1,
        "total_questions": number_of_questions
    }).strip()

    print(f"\nQuestion {i + 1}:")
    print(question)

    # Get student's answer
    answer = input("\nYour answer: ")

    # Evaluate answer using evaluation_chain
    evaluation = evaluation_chain.invoke({
        "job_role": job_role,
        "skills": skills,
        "question": question,
        "answer": answer
    })

    print("\n----- AI Evaluation -----")
    print(evaluation)
    print("-------------------------")