# LLM Supplier Assistant

A RAG (Retrieval-Augmented Generation) assistant that answers retail supplier questions from a policy handbook, with section citations and "I don't know" handling. Built step by step with the OpenAI API, Chroma and Streamlit.
Focus: reliable, testable outputs, not just demos.

## Demo

Run locally: `streamlit run app.py`

## Architecture

    handbook.txt → section chunks + metadata (current/superseded)
      → OpenAI embeddings → Chroma (persistent vector DB)
    question → embed → top-3 search (filtered to current policy)
      → grounded prompt → LLM answer with citations

## What's inside

| File | What it does |
|---|---|
| `app.py` | Streamlit chat UI showing answers and retrieved sections |
| `rag.py` | RAG pipeline: indexing, search with metadata filter, grounded answers |
| `lesson1.py`–`lesson3.py` | Week 1: API basics, structured-output classifier, document grounding |
| `lesson4.py`–`lesson7.py` | Week 2: embeddings and cosine similarity, chunking, search from scratch, full RAG |
| `lesson8.py` | RAG on Chroma with a test run |
| `handbook.txt` | Sample supplier handbook with deliberate traps (role limits, superseded policy, acronyms) |

## Key findings

- **Retrieval alone:** Hit@1 = 50%, Hit@3 = 100% on 4 answerable test questions, so the app retrieves the top 3 sections.
- **Superseded-policy trap:** an outdated 2025 policy outranked the current one (similarity 0.634 vs 0.508). Fixed with metadata filtering, keeping history in the DB but excluding it from answers.
- **Scores can't detect missing answers:** an out-of-scope question scored higher (0.324) than a valid acronym question (0.241), so "I don't know" is handled by the grounded prompt, not a score threshold.
- **End-to-end:** 5/5 on the test set (correct role limit, current discount, acronym, Pending-account reasoning, correct refusal).
- **Over-refusal vs hallucination (Week 1):** a strict prompt refused an answerable inference question; a few-shot example fixed it without bringing back hallucination.
- **Cost:** about $0.0004 per chat call; the Chroma index is persistent, so documents are embedded once.
📊 Full evaluation write-up: [EVAL_REPORT.md](EVAL_REPORT.md)

## Roadmap

- [x] Week 1: LLM API, structured outputs, grounding
- [x] Week 2: RAG with embeddings, Chroma and a Streamlit UI
- [ ] Week 3: Eval suite (30–50 cases, LLM-as-judge, failure analysis)
- [ ] Week 4: Agent with tool calling, deployed on Azure

## Setup

    pip install -r requirements.txt

Create a `.env` file with `OPENAI_API_KEY=...`, then run `streamlit run app.py`.