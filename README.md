# RAG-Based SQL & Python Code Generation Assistant — Personal Project

This project is a small retrieval-augmented generation (RAG) assistant for hotel booking analytics. It retrieves schema notes, business rules, and code examples before generating SQL and Python analysis code from natural-language questions.

The project is designed to demonstrate:

- RAG over local knowledge-base documents
- Prompt engineering for structured SQL/Python generation
- Optional OpenAI-compatible or local Ollama LLM calls
- Deterministic fallback generation for offline testing
- SQL execution and validation against SQLite
- Python code validation against a real `pandas` DataFrame
- Unit tests for retrieval, generation, and validation
- A small crawler that converts HTML tables into RAG-ready Markdown context

## Project Layout

```text
rag_sql_python_assistant/
├── docs/
│   ├── business_rules.md
│   ├── code_examples.md
│   └── schema.md
├── examples/
│   └── tourism_stats_sample.html
├── src/
│   ├── app.py
│   ├── config.py
│   ├── crawler.py
│   ├── data_loader.py
│   ├── generator.py
│   ├── llm_client.py
│   ├── prompts.py
│   ├── rag.py
│   └── validators.py
└── tests/
    ├── test_crawler.py
    ├── test_generator_validation.py
    └── test_rag.py
```

## Quick Start

From this project directory:

```bash
python3 -m src.app --question "Which hotel type has the highest cancellation rate by month?"
```

Run unit tests:

```bash
python3 -m unittest discover -s tests
```

Run the crawler on the included sample HTML:

```bash
python3 -m src.crawler --source examples/tourism_stats_sample.html --output docs/external_context.md
```

## Optional LLM Modes

The assistant runs without an LLM by using deterministic templates. To enable OpenAI-compatible generation:

```bash
export OPENAI_API_KEY="your_key"
export OPENAI_MODEL="your_model"
python3 -m src.app --provider openai --question "Show cancellation rate by market segment"
```

To enable local Ollama generation:

```bash
export OLLAMA_MODEL="llama3.1"
python3 -m src.app --provider ollama --question "Show average ADR by hotel and month"
```

The generated output is always validated locally, regardless of provider.

## Example Resume Bullet

Built a RAG-based SQL and Python code generation assistant for hotel booking analytics, retrieving schema/business-rule documents before generating analysis code; implemented prompt templates, SQLite execution validation, Python result checks, unit tests, and a crawler that converts HTML tables into knowledge-base Markdown.
