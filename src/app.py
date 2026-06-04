from __future__ import annotations

import argparse
import json

from .config import ProjectPaths
from .data_loader import ensure_sqlite_database
from .generator import AnalyticsCodeGenerator
from .rag import SimpleRAGIndex
from .validators import validate_python_code, validate_sql


def run(question: str, provider: str = "template") -> dict:
    paths = ProjectPaths.discover()
    ensure_sqlite_database(paths.data_csv, paths.sqlite_db)

    rag_index = SimpleRAGIndex.from_docs(paths.docs_dir)
    generator = AnalyticsCodeGenerator(rag_index)
    artifact = generator.generate(question, provider=provider)

    sql_validation = validate_sql(artifact.sql, paths.sqlite_db, artifact.expected_columns)
    python_validation = validate_python_code(
        artifact.python_code,
        paths.data_csv,
        artifact.expected_columns,
    )

    return {
        "question": question,
        "provider": artifact.provider,
        "sql": artifact.sql,
        "python_code": artifact.python_code,
        "expected_columns": artifact.expected_columns,
        "validation": {
            "sql_passed": sql_validation.passed,
            "sql_checks": sql_validation.checks,
            "sql_errors": sql_validation.errors,
            "sql_preview": sql_validation.preview,
            "python_passed": python_validation.passed,
            "python_checks": python_validation.checks,
            "python_errors": python_validation.errors,
            "python_preview": python_validation.preview,
        },
        "retrieval_context": artifact.retrieval_context,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="RAG-based SQL/Python generation assistant.")
    parser.add_argument("--question", required=True)
    parser.add_argument(
        "--provider",
        choices=["template", "openai", "ollama"],
        default="template",
        help="Generation provider. template is deterministic and offline.",
    )
    args = parser.parse_args()

    result = run(args.question, provider=args.provider)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()

