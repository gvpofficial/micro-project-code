# pip install -U google-genai
from google import genai

client = genai.Client(api_key="your_api_key")

interaction = client.interactions.create(
    model="gemini-3.5-flash",
    input="Explain how AI works in a few words"
)
print(interaction.output_text)
