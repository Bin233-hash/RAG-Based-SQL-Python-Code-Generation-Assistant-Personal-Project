# RAG-Based SQL & Python Code Generation Assistant — Personal Project

This file is the GitHub-facing project summary requested for the personal project.

## Summary

Built a RAG-based SQL and Python code generation assistant for hotel booking analytics. The assistant retrieves schema notes, business rules, crawler-generated context, and code examples before generating analytical SQL and Python code. It then validates generated SQL through SQLite execution and validates Python code by running `analysis(df)` against the real hotel booking dataset.

## Skills Demonstrated

- RAG over local Markdown knowledge-base documents
- Prompt engineering for structured SQL and Python code generation
- Optional OpenAI-compatible and local Ollama LLM generation
- Deterministic offline fallback generator
- SQL validation with read-only checks and SQLite execution
- Python validation with `pandas` result checks
- Unit tests for retrieval, generation, validation, and crawler logic
- HTML table crawler that converts external context into Markdown for retrieval

## How to Run

```bash
python3 -m src.app --question "Which hotel type has the highest cancellation rate by month?"
python3 -m unittest discover -s tests
```

