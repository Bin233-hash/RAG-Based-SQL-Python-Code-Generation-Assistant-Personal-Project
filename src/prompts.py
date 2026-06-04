from __future__ import annotations


SYSTEM_PROMPT = """You are a cautious data analytics code-generation assistant.
Generate read-only SQL and safe Python analytics code for a hotel booking dataset.
Use the retrieved context as the source of truth for table names, column names, business rules, and validation rules.
Return only JSON with these fields:
- sql: a single SELECT query for SQLite
- python_code: Python code defining analysis(df) -> pandas.DataFrame
- expected_columns: list of expected output columns
- validation_rules: list of local validation checks
"""


def build_generation_prompt(question: str, retrieved_context: str) -> str:
    return f"""{SYSTEM_PROMPT}

Retrieved context:
{retrieved_context}

User question:
{question}

Remember:
- SQL must query table hotel_bookings.
- SQL must not modify data.
- Python must define analysis(df).
- Include booking_count for grouped cancellation-rate analysis.
"""

