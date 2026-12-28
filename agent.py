import json
import sqlite3
from dotenv import load_dotenv
from openai import OpenAI
from rag import search

load_dotenv()
client = OpenAI()
CHAT_MODEL = "gpt-5.4-mini"

# ---------- Tool 1: database ----------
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
    result = dict(zip(keys, row))

    # NEW: if there's a problem reason, attach the matching handbook policy
    if result["reason"]:
        hits = search(result["reason"], k=2)
        result["related_policy"] = [{"title": h["title"], "text": h["text"]} for h in hits]

    return result

# ---------- Tool 2: handbook (your RAG retrieval) ----------
def search_handbook(query):
    hits = search(query)
    return [{"title": h["title"], "text": h["text"]} for h in hits]

# Name → real function (the "dispatcher")
TOOL_FUNCTIONS = {
    "get_invoice_status": get_invoice_status,
    "search_handbook": search_handbook,
}

# The menu the LLM sees
tools = [
    {"type": "function", "function": {
        "name": "get_invoice_status",
        "description": "Look up facts about a specific supplier invoice (status, amounts, reason) by invoice ID.",
        "parameters": {"type": "object",
                       "properties": {"invoice_id": {"type": "string", "description": "Invoice number, e.g. 8812"}},
                       "required": ["invoice_id"], "additionalProperties": False},
        "strict": True}},
    {"type": "function", "function": {
        "name": "search_handbook",
        "description": "Search the FreshMart supplier handbook for policies, rules, deadlines and how to fix problems.",
        "parameters": {"type": "object",
                       "properties": {"query": {"type": "string", "description": "What to look up, e.g. 'resubmit rejected invoice'"}},
                       "required": ["query"], "additionalProperties": False},
        "strict": True}},
]

SYSTEM = """You are a FreshMart supplier support agent.
- Use get_invoice_status for facts about a specific invoice.
- Use search_handbook for policies, rules and how to fix problems.
- If a question is about a specific invoice AND what to do about it, use both tools.
- When you search the handbook after looking up an invoice, build the query from the specific details in the invoice result (for example the "reason" field).
- If the search results don't cover the issue, search again with different words before answering. Do not suggest steps that are not in the tool results.
- Never guess invoice data or policies. Answer only from tool results.
- If the handbook does not cover something, say "I don't know based on the handbook."
- Cite handbook sections in brackets, like [3. Invoice Requirements]."""

# ---------- The agent loop ----------
def run_agent(question, max_steps=5):
    messages = [{"role": "system", "content": SYSTEM},
                {"role": "user", "content": question}]
    trace = []

    for step in range(max_steps):
        resp = client.chat.completions.create(model=CHAT_MODEL, messages=messages, tools=tools, temperature=0)
        msg = resp.choices[0].message

        if not msg.tool_calls:                         # no more tools needed → final answer
            return msg.content, trace

        messages.append(msg)
        for tc in msg.tool_calls:
            args = json.loads(tc.function.arguments)
            result = TOOL_FUNCTIONS[tc.function.name](**args)     # run the right function
            trace.append(f"{tc.function.name}({args})")
            messages.append({"role": "tool", "tool_call_id": tc.id, "content": json.dumps(result)})

    return "Stopped: too many steps.", trace

# ---------- Test ----------
if __name__ == "__main__":
    questions = [
        "Why was invoice 4521 rejected and how do I fix it?",       # both tools
        "Invoice 9001 is on hold. What do I need to do?",           # both tools
        "What's the status of invoice 7300?",                       # DB only
        "What are the Early Pay terms?",                            # handbook only
        "What is the return policy for damaged goods?",             # handbook → I don't know
    ]
    for q in questions:
        ans, trace = run_agent(q)
        print(f"Q: {q}\nTools: {trace}\nA: {ans}\n")