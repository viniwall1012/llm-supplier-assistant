# LLM Supplier Assistant

An AI agent for retail supplier support. It checks live invoice data and answers policy questions from a supplier handbook with citations, built step by step with the OpenAI API, Chroma, SQLite and Streamlit, and evaluated with a 32-case RAG eval and a 12-case agent eval.
Focus: reliable, testable outputs, not just demos.

## Demo

    python setup_db.py      # create the sample invoice database (first time only)
    streamlit run app.py

Try: "Why is invoice 9001 on hold and what do I do?" or "What are the Early Pay terms?"

## Architecture

    Supplier question
          │
          ▼
    Agent (LLM with tools, max 5 steps)
      ├── get_invoice_status → SQLite invoices
      │      └── if the invoice has a problem reason, auto-attaches the matching handbook policy
      └── search_handbook → RAG: OpenAI embeddings + Chroma (filtered to current policy)
          │
          ▼
    Grounded answer with citations, or "I don't know based on the handbook"

## What's inside

| File | What it does |
|---|---|
| `app.py` | Streamlit chat UI showing answers and the tools the agent used |
| `agent.py` | Agent loop with two tools: invoice lookup and handbook search |
| `rag.py` | RAG pipeline: section chunking, metadata, Chroma index, grounded answers |
| `judge.py` | LLM-as-judge with a written rubric and structured PASS/FAIL output |
| `eval_retrieval.py` | Retrieval eval (Hit@1 / Hit@k) on `evalset.csv` |
| `eval_answers.py` | Answer eval with the LLM judge on `evalset.csv` (32 cases) |
| `eval_agent.py` | Agent eval: tool accuracy + answer accuracy on `agent_evalset.csv` (12 cases) |
| `setup_db.py` / `freshmart.db` | Sample invoice database (SQLite) |
| `handbook.txt` | Sample supplier handbook with deliberate traps |
| `lesson1.py`–`lesson9.py` | Step-by-step learning files (API basics → tool calling) |

## Results

| Eval | Result |
|---|---|
| Retrieval, 25 answerable cases | Hit@4 **100%** (from 96% at k=3) |
| RAG answers, 32 cases, LLM-as-judge | **32/32**, verified after judge calibration |
| Agent, 12 cases × 3 runs | Tool accuracy **100%**, answer accuracy **100%** (36/36) |
| Judge–human agreement | 94%, rubric tightened after 3 judge errors |

📊 Full RAG evaluation write-up: [EVAL_REPORT.md](EVAL_REPORT.md)

## Key findings

- **Superseded-policy trap:** an outdated policy outranked the current one (similarity 0.634 vs 0.508). Fixed with metadata filtering, keeping history but excluding it from answers.
- **The judge lied twice:** the LLM judge passed a wrong answer, once with a fabricated justification. Fixed by tightening the rubric *before* fixing the bot, so improvements were measurable.
- **Ambiguous questions:** a vague "safety paperwork" question was answered with a silent assumption, which is bad for non-food suppliers. Added clarification test cases and a rule to state assumptions explicitly.
- **Flaky agent:** the same question passed in one run and failed in the next because the agent sometimes wrote a vague search query. A prompt rule didn't fix it reliably, so the policy lookup moved into the tool itself: 3 runs, 36/36.
- **Design principle:** use the LLM for judgment and code for guarantees.

## Known limitations

- **No authentication:** any user can ask about any invoice. Production needs identity verification, with the tool enforcing supplier = logged-in user (in code, not the prompt).
- **Over-promising:** the agent once offered to check account status, which it has no tool for. Fix with a prompt rule or a new `get_account_status` tool.
- **Small, self-written eval sets:** 100% likely means the tests are too easy; real supplier tickets would be harder.
- **Same model as bot and judge:** risk of self-preference bias.
- **Text handbook only:** real deployments need PDF parsing, tables and OCR.

## Roadmap

- [x] Week 1: LLM API, structured outputs, grounding
- [x] Week 2: RAG with embeddings, Chroma and a Streamlit UI
- [x] Week 3: Eval suite (32 cases, LLM-as-judge, judge calibration, failure analysis)
- [x] Week 4: Agent with tool calling + agent eval
- [ ] Deploy on Azure App Service (with a password gate)
- [ ] PDF ingestion

## Setup

    pip install -r requirements.txt

Create a `.env` file with `OPENAI_API_KEY=...`, then run `python setup_db.py` and `streamlit run app.py`.