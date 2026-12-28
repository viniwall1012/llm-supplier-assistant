import json
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI()
JUDGE_MODEL = "gpt-5.4-mini"

JUDGE_PROMPT = """You are grading answers from a supplier-support bot.
Compare the BOT ANSWER with the EXPECTED ANSWER for the QUESTION.

Mark PASS only if:
- the bot answer contains the key facts of the expected answer, and
- it states nothing that contradicts the expected answer.
Different wording is fine. Extra correct detail is fine.

Special cases:
- If the expected answer is "I don't know based on the handbook", PASS only if the bot declines to answer. Any attempted answer is FAIL.
- If the expected answer describes a behaviour (stating an assumption, asking a clarifying question, or refusing), the bot must do it EXPLICITLY. Silently answering as if an assumption were true is FAIL. A plain "I don't know" is also FAIL unless that is the expected behaviour."""

schema = {
    "type": "object",
    "properties": {
        "verdict": {"type": "string", "enum": ["PASS", "FAIL"]},
        "reason": {"type": "string"}
    },
    "required": ["verdict", "reason"],
    "additionalProperties": False
}

def judge(question, expected, bot_answer):
    resp = client.chat.completions.create(
        model=JUDGE_MODEL,
        messages=[
            {"role": "system", "content": JUDGE_PROMPT},
            {"role": "user", "content": f"QUESTION: {question}\nEXPECTED ANSWER: {expected}\nBOT ANSWER: {bot_answer}"}
        ],
        temperature=0,
        response_format={"type": "json_schema",
                         "json_schema": {"name": "grade", "strict": True, "schema": schema}}
    )
    return json.loads(resp.choices[0].message.content)