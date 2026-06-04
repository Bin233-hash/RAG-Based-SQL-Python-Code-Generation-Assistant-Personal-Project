from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass

from .llm_client import LLMClient, LLMClientError
from .prompts import build_generation_prompt
from .rag import SimpleRAGIndex


@dataclass(frozen=True)
class GeneratedArtifact:
    question: str
    provider: str
    retrieval_context: str
    sql: str
    python_code: str
    expected_columns: list[str]
    validation_rules: list[str]

    def to_dict(self) -> dict:
        return asdict(self)


class AnalyticsCodeGenerator:
    def __init__(self, rag_index: SimpleRAGIndex, llm_client: LLMClient | None = None) -> None:
        self.rag_index = rag_index
        self.llm_client = llm_client or LLMClient()

    def generate(self, question: str, provider: str = "template") -> GeneratedArtifact:
        context = self.rag_index.context_for(question)
        if provider == "template":
            return self._template_generate(question, context)

        prompt = build_generation_prompt(question, context)
        try:
            llm_result = self.llm_client.generate(provider, prompt)
            payload = self._parse_json(llm_result.text)
            return GeneratedArtifact(
                question=question,
                provider=llm_result.provider,
                retrieval_context=context,
                sql=payload["sql"].strip(),
                python_code=payload["python_code"].strip(),
                expected_columns=list(payload.get("expected_columns", [])),
                validation_rules=list(payload.get("validation_rules", [])),
            )
        except (LLMClientError, KeyError, TypeError, ValueError, json.JSONDecodeError):
            fallback = self._template_generate(question, context)
            return GeneratedArtifact(
                **{**fallback.to_dict(), "provider": f"{provider}-fallback-template"}
            )

    def _parse_json(self, text: str) -> dict:
        text = text.strip()
        if text.startswith("```"):
            text = re.sub(r"^```(?:json)?", "", text).strip()
            text = re.sub(r"```$", "", text).strip()
        return json.loads(text)

    def _template_generate(self, question: str, context: str) -> GeneratedArtifact:
        intent = self._detect_intent(question)
        group_columns = intent["group_columns"]
        metric = intent["metric"]

        if metric == "cancellation_rate":
            select_groups = ",\n    ".join(group_columns)
            group_by = ", ".join(group_columns)
            order_by = "cancellation_rate DESC"
            sql = f"""SELECT
    {select_groups},
    COUNT(*) AS booking_count,
    AVG(CASE WHEN is_canceled = 1 THEN 1.0 ELSE 0 END) AS cancellation_rate
FROM hotel_bookings
GROUP BY {group_by}
ORDER BY {order_by};"""
            metric_columns = ["booking_count", "cancellation_rate"]
            python_code = self._python_groupby_code(group_columns, "is_canceled", "cancellation_rate")
        elif metric == "avg_lead_time":
            sql = self._avg_sql(group_columns, "lead_time", "avg_lead_time")
            metric_columns = ["booking_count", "avg_lead_time"]
            python_code = self._python_groupby_code(group_columns, "lead_time", "avg_lead_time")
        else:
            sql = self._avg_sql(group_columns, "adr", "avg_adr")
            metric_columns = ["booking_count", "avg_adr"]
            python_code = self._python_groupby_code(group_columns, "adr", "avg_adr")

        return GeneratedArtifact(
            question=question,
            provider="template",
            retrieval_context=context,
            sql=sql,
            python_code=python_code,
            expected_columns=[*group_columns, *metric_columns],
            validation_rules=[
                "SQL is read-only SELECT against hotel_bookings",
                "SQL returns at least one row",
                "Python defines analysis(df) and returns a pandas DataFrame",
                "Generated result contains all expected columns",
            ],
        )

    def _detect_intent(self, question: str) -> dict:
        q = question.lower()
        group_columns: list[str]
        if "market" in q or "segment" in q:
            group_columns = ["market_segment"]
        elif "country" in q:
            group_columns = ["country"]
        elif "customer" in q:
            group_columns = ["customer_type"]
        elif "repeated" in q or "repeat" in q:
            group_columns = ["is_repeated_guest"]
        elif "month" in q and "hotel" in q:
            group_columns = ["hotel", "arrival_date_month"]
        elif "month" in q:
            group_columns = ["arrival_date_month"]
        else:
            group_columns = ["hotel"]

        if "lead" in q:
            metric = "avg_lead_time"
        elif "adr" in q or "daily rate" in q or "price" in q:
            metric = "avg_adr"
        else:
            metric = "cancellation_rate"
        return {"group_columns": group_columns, "metric": metric}

    def _avg_sql(self, group_columns: list[str], value_column: str, alias: str) -> str:
        select_groups = ",\n    ".join(group_columns)
        group_by = ", ".join(group_columns)
        return f"""SELECT
    {select_groups},
    COUNT(*) AS booking_count,
    AVG({value_column}) AS {alias}
FROM hotel_bookings
GROUP BY {group_by}
ORDER BY {alias} DESC;"""

    def _python_groupby_code(self, group_columns: list[str], value_column: str, alias: str) -> str:
        groups = repr(group_columns)
        if value_column == "is_canceled":
            aggregation = f"""
        .agg(
            booking_count=("is_canceled", "size"),
            {alias}=("is_canceled", "mean"),
        )"""
        else:
            aggregation = f"""
        .agg(
            booking_count=("{value_column}", "size"),
            {alias}=("{value_column}", "mean"),
        )"""

        return f'''import pandas as pd

def analysis(df: pd.DataFrame) -> pd.DataFrame:
    working = df.copy()
    if "children" in working.columns:
        working["children"] = working["children"].fillna(0)
    result = (
        working.groupby({groups}, dropna=False){aggregation}
        .reset_index()
        .sort_values("{alias}", ascending=False)
    )
    return result
'''

