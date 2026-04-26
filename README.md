# Claim-to-Evidence Agent

A compact LangGraph research agent that turns a decision question into an evidence-backed memo.

The agent:

- Generates a short research plan and web search queries.
- Searches the web with Tavily.
- Extracts key claims from the sources.
- Links claims to supporting or contradicting evidence.
- Assigns confidence and tracks missing evidence.
- Pauses for human review before writing the final memo.
- Supports a small notebook chat UI with separate user sessions.

## Project Structure

```text
.
+-- Claim_to_Evidence_Agent.ipynb
+-- requirements.txt
+-- .env.example
+-- images/
    +-- workflow.png
    +-- claims_dashboard.png
    +-- chat_ui.png
+-- src/
    +-- chat_ui.py
    +-- config.py
    +-- llm.py
    +-- schemas.py
    +-- search.py
```

## How It Works

The workflow is built with LangGraph:

```text
START
-> planner
-> searcher
-> analyzer
-> human_review
-> memo_writer
-> END
```

If the analyzer decides the evidence is still weak, the graph loops back to the planner once to search for more information.

The main input is a research question, for example:

```text
Should a small edtech startup build an AI English speaking tutor for Vietnamese high school students?
```

The main output is a Markdown decision memo with claims, evidence, confidence, and uncertainty.

## Documentation Preview

### LangGraph Workflow

![LangGraph workflow](images/workflow.png)

### Claims and Evidence Review

![Claims dashboard](images/claims_dashboard.png)

### Notebook Chat UI

![Chat UI](images/chat_ui.png)

## Setup

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file:

```bash
cp .env.example .env
```

Fill in the values:

```text
TAVILY_API_KEY=your_tavily_key
LLM_API_KEY=your_llm_key
LLM_MODEL=gpt-4o-mini
LLM_BASE_URL=
TAVILY_MAX_RESULTS=5
```

For OpenAI, leave `LLM_BASE_URL` empty.

For OpenAI-compatible providers, set `LLM_BASE_URL`. Example for DeepSeek:

```text
LLM_API_KEY=your_deepseek_key
LLM_MODEL=deepseek-chat
LLM_BASE_URL=https://api.deepseek.com
```

## Run

Open the notebook:

```bash
jupyter lab Claim_to_Evidence_Agent.ipynb
```

Then run the cells from top to bottom.

The notebook includes:

- the LangGraph workflow,
- human approval with `interrupt`,
- checkpointing with `MemorySaver`,
- claims and source tables,
- audit log and state history,
- a small chat UI with session IDs.

## Notes

- This project requires real API keys. It does not use mock sources.
- Do not commit `.env`.
- The LLM output is validated with Pydantic schemas in `src/schemas.py`.
- `src/llm.py` includes a JSON fallback for OpenAI-compatible providers that do not support native structured output.
