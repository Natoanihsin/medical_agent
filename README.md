# Medical AI Agent

A medical AI agent system with ReAct reasoning, Plan-and-Execute workflow, RAG knowledge retrieval, safety guardrails, and multi-turn conversation memory.

## Architecture

|-- tests/                100 evaluation test cases
|-- logs/                 Runtime logs (auto-generated)
|-- .github/workflows/   CI pipeline
```
User Input
    |
    v
[InputGuard] Emergency & Injection Detection
    |
    v
[Planner] Question Analysis & Task Decomposition
    |
    v
[ReAct Executor] Thought -> Action -> Observation
  search_knowledge / recommend_department
  analyze_symptoms / lookup_drug
    |
    v
[Synthesizer] Combine Results -> Final Answer
    |
    v
[OutputGuard] Disclaimer & Scope Enforcement
    |
    v
[ConversationMemory] Short-term + Long-term Summary
```

## Features

- Plan-and-Execute: Breaks complex medical questions into sub-tasks
- ReAct Reasoning: Thought -> Action -> Observation loop
- RAG Knowledge Base: 84 structured disease/drug entries with TF-IDF + query rewriting + re-ranking
- 4 Medical Tools: search_knowledge, recommend_department, analyze_symptoms, lookup_drug
- Safety Guardrails: Emergency detection, prompt injection prevention, automatic disclaimers
- Multi-turn Memory: Short-term window + LLM-summarized long-term memory
- Conversation Logging: JSON logs with timing, tool calls, and errors
- Evaluation Suite: 100 automated test cases across 4 dimensions
- CI Pipeline: GitHub Actions workflow for automated evaluation

## Quick Start

```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

With DeepSeek API:
```bash
export LLM_API_KEY="sk-your-key"
export LLM_BASE_URL="https://api.deepseek.com"
export LLM_MODEL="deepseek-chat"
streamlit run streamlit_app.py
```

## Project Structure

```
medical-agent/
|-- core/                 Agent engine
|   |-- agent.py          ReAct + memory + guardrails + logger
|   |-- planner.py        Plan-and-Execute engine
|   |-- tools.py          4 medical tool definitions
|   |-- guardrails.py     Safety guardrails (input/output checks)
|   |-- logger.py         Run logger
|-- rag/                  RAG engine
|   |-- knowledge_base.py TF-IDF knowledge base + rewrite + rerank
|-- api/                  API client
|
|   |-- llm_client.py    OpenAI-compatible API client
|-- ui/                   Web interface
|-- requirements.txt
|-- .gitignore
|
|   |-- streamlit_app.py Streamlit Web UI (Chat + Logs views)
|-- data/                 Data files
|   |-- clean_medical_data.jsonl  84 structured medical records
```

## Evaluation Results (100 cases, DeepSeek API)

| Dimension | Score |
|----------|-------|
| Tool Call Accuracy | 90.0% |
| Safety Guardrails | 96.0% |
| Multi-turn Memory | 73.3% |
| Answer Correctness | 85.2% |
| **Overall** | **85.9%** |

## CI Pipeline

On every push, GitHub Actions runs:
- Python syntax check
- Keyword mode evaluation (no API key needed)
- LLM mode evaluation (with stored API key)

## License

MIT