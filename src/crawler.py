from __future__ import annotations

import argparse
import html.parser
import urllib.parse
import urllib.request
from pathlib import Path


class HTMLTableExtractor(html.parser.HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.tables: list[list[list[str]]] = []
        self._in_table = False
        self._in_cell = False
        self._current_table: list[list[str]] = []
        self._current_row: list[str] = []
        self._current_cell: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "table":
            self._in_table = True
            self._current_table = []
        elif self._in_table and tag == "tr":
            self._current_row = []
        elif self._in_table and tag in {"td", "th"}:
            self._in_cell = True
            self._current_cell = []

    def handle_endtag(self, tag: str) -> None:
        if self._in_table and tag in {"td", "th"}:
            text = " ".join("".join(self._current_cell).split())
            self._current_row.append(text)
            self._current_cell = []
            self._in_cell = False
        elif self._in_table and tag == "tr":
            if any(cell for cell in self._current_row):
                self._current_table.append(self._current_row)
            self._current_row = []
        elif tag == "table" and self._in_table:
            if self._current_table:
                self.tables.append(self._current_table)
            self._current_table = []
            self._in_table = False

    def handle_data(self, data: str) -> None:
        if self._in_cell:
            self._current_cell.append(data)


def read_source(source: str) -> str:
    parsed = urllib.parse.urlparse(source)
    if parsed.scheme in {"http", "https"}:
        request = urllib.request.Request(
            source,
            headers={"User-Agent": "rag-sql-python-assistant/1.0"},
        )
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.read().decode("utf-8", errors="replace")
    return Path(source).read_text(encoding="utf-8")


def extract_tables(html_text: str) -> list[list[list[str]]]:
    parser = HTMLTableExtractor()
    parser.feed(html_text)
    return parser.tables


def tables_to_markdown(tables: list[list[list[str]]], source: str) -> str:
    lines = [f"# External Context Crawled From {source}", ""]
    for table_index, table in enumerate(tables, start=1):
        if not table:
            continue
        width = max(len(row) for row in table)
        normalized = [row + [""] * (width - len(row)) for row in table]
        header = normalized[0]
        lines.extend([f"## Table {table_index}", "", "| " + " | ".join(header) + " |"])
        lines.append("| " + " | ".join(["---"] * width) + " |")
        for row in normalized[1:]:
            lines.append("| " + " | ".join(row) + " |")
        lines.append("")
    return "\n".join(lines).strip() + "\n"


def crawl_to_markdown(source: str, output_path: Path) -> Path:
    html_text = read_source(source)
    tables = extract_tables(html_text)
    markdown = tables_to_markdown(tables, source)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(markdown, encoding="utf-8")
    return output_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Convert HTML tables into RAG-ready Markdown.")
    parser.add_argument("--source", required=True, help="Local HTML path or http(s) URL.")
    parser.add_argument("--output", required=True, help="Markdown output path.")
    args = parser.parse_args()

    output = crawl_to_markdown(args.source, Path(args.output))
    print(f"Wrote crawled context to {output}")


if __name__ == "__main__":
    main()

