
# pip install langchain-google-genai langchain-core
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate

# Initialize the Gemini model
llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    google_api_key=""
)

# Get input from user
skills = input("Enter your skills separated by comma: ")
job_role = input("Enter your job role: ")
number_of_questions = int(input("How many questions do you want? "))

# Create a LangChain PromptTemplate
prompt = PromptTemplate.from_template("""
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
""")

# Build an LCEL chain (Prompt -> Model)
chain = prompt | llm

# Execute the chain with inputs
response = chain.invoke({
    "skills": skills,
    "job_role": job_role,
    "number_of_questions": number_of_questions
})

# Display result
print("\n===== INTERVIEW QUESTIONS =====\n")
print(response.content)