from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()          # loads .env into environment variables
client = OpenAI()      # reads OPENAI_API_KEY automatically

resp = client.chat.completions.create(
    model="gpt-5.4-mini",
    messages=[
        {"role": "system", "content": "You are a retail supply-chain expert. Answer in 2 lines."},
        {"role": "user", "content": "What is supplier onboarding and why does it fail?"}
    ],
    temperature=1
)

print(resp.choices[0].message.content)
print(resp.usage)