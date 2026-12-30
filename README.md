# AI Engineer Practice: Phase 1

## Terminal chatbot (chat.py)
A command-line chatbot that runs fully on my Mac with a local LLM (Ollama + Qwen3).
It remembers the conversation, replies in English or Portuguese, streams its answers,
and shows token usage and speed for every turn.

Run: `ollama pull qwen3:8b`, activate the virtual environment, then `python chat.py`.
Commands: `/reset`, `/save`, `/model <name>`, `/quit`


## Other files
- queries.sql, db_practice.py: SQL and PostgreSQL practice
- llm_lab.py: temperature, tokens, hallucination experiments
- notes.md: my notes and definitions

## What I learned
- ... (example: the API is stateless, so the whole history is sent every turn)
- ... (example: how temperature changes answers)
- ... (example: 8B vs 14B speed and quality)