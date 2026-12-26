import json
import sqlite3
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI()
CHAT_MODEL = "gpt-5.4-mini"

# 1. The real function (your code, your database)
def get_invoice_status(invoice_id):
    conn = sqlite3.connect("freshmart.db")
    row = conn.execute(
        "SELECT invoice_id, supplier, amount, paid_amount, status, reason FROM invoices WHERE invoice_id = ?",
        (invoice_id,)
    ).fetchone()
    conn.close()
    if row is None:
        return {"error": f"Invoice {invoice_id} not found"}
    keys = ["invoice_id", "supplier", "amount", "paid_amount", "status", "reason"]
    return dict(zip(keys, row))

# 2. The tool description the LLM sees (a "menu")
tools = [{
    "type": "function",
    "function": {
        "name": "get_invoice_status",
        "description": "Look up the payment status of a specific supplier invoice by its invoice ID.",
        "parameters": {
            "type": "object",
            "properties": {"invoice_id": {"type": "string", "description": "The invoice number, e.g. 8812"}},
            "required": ["invoice_id"],
            "additionalProperties": False
        },
        "strict": True
    }
}]

SYSTEM = """You are a FreshMart supplier support assistant.
For questions about a specific invoice, use the get_invoice_status tool. Never guess invoice data.
If the tool returns an error, tell the supplier the invoice was not found."""

# 3. The two-step loop
def ask(question):
    messages = [{"role": "system", "content": SYSTEM},
                {"role": "user", "content": question}]

    resp = client.chat.completions.create(model=CHAT_MODEL, messages=messages, tools=tools, temperature=0)
    msg = resp.choices[0].message

    if not msg.tool_calls:                     # LLM answered directly
        return msg.content, "no tool"

    messages.append(msg)                       # keep the LLM's tool request in the conversation
    for tc in msg.tool_calls:
        args = json.loads(tc.function.arguments)          # e.g. {"invoice_id": "8812"}
        result = get_invoice_status(**args)               # YOUR code runs the query
        messages.append({"role": "tool", "tool_call_id": tc.id, "content": json.dumps(result)})

    final = client.chat.completions.create(model=CHAT_MODEL, messages=messages, temperature=0)
    return final.choices[0].message.content, f"called {tc.function.name}({args})"

# 4. Test
questions = [
    "What's the status of invoice 8812?",
    "Why was invoice 4521 not paid?",
    "Has invoice 1234 been paid?",
    "Hi, what can you help me with?",
]
for q in questions:
    ans, tool_used = ask(q)
    print(f"Q: {q}\nTool: {tool_used}\nA: {ans}\n")