\# LLM Supplier Assistant



An AI assistant for retail supplier support, built step by step with the OpenAI API.

Focus: reliable, testable outputs, not just demos.



\## What's inside



| File | What it does |

|---|---|

| `lesson1.py` | First LLM API call; temperature and token-cost analysis |

| `lesson2.py` | Supplier ticket classifier with JSON-schema structured outputs + a 6-case eval (6/6 pass) |

| `lesson3.py` | Policy Q\&A grounded in a document, with clause citations and "I don't know" handling |

| `policy.txt` | Sample supplier payment policy used for grounding |



\## Key findings



\- \*\*Over-refusal vs hallucination:\*\* a strict "answer only from the policy" prompt avoided hallucination but refused an answerable inference question. Adding a few-shot reasoning example fixed it without bringing back hallucination (4/4 pass, re-tested all cases).

\- \*\*Determinism:\*\* temperature 0 gave mostly consistent answers across runs, but not identical, so evals should repeat runs.

\- \*\*Cost:\*\* about $0.0004 per call on gpt-5.4-mini; output tokens were about 70% of tokens and about 93% of cost.



\## Roadmap



\- \[x] Week 1: LLM API, structured outputs, grounding

\- \[ ] Week 2: RAG with embeddings and a vector DB

\- \[ ] Week 3: Eval suite (30–50 cases, LLM-as-judge)

\- \[ ] Week 4: Agent with tool calling, deployed on Azure



\## Setup



pip install openai python-dotenv

Create a `.env` file with `OPENAI\_API\_KEY=...`, then run `python lesson1.py`.

