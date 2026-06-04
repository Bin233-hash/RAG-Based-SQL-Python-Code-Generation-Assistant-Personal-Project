from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


TOKEN_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_]+|\d+")


@dataclass(frozen=True)
class DocumentChunk:
    source: str
    text: str


@dataclass(frozen=True)
class RetrievalResult:
    source: str
    text: str
    score: float


def tokenize(text: str) -> list[str]:
    return [token.lower() for token in TOKEN_RE.findall(text)]


def chunk_markdown(path: Path, max_chars: int = 900) -> list[DocumentChunk]:
    text = path.read_text(encoding="utf-8")
    sections = [section.strip() for section in re.split(r"\n(?=#|\- |\d+\. )", text) if section.strip()]
    chunks: list[DocumentChunk] = []
    current: list[str] = []
    current_len = 0

    for section in sections:
        if current and current_len + len(section) > max_chars:
            chunks.append(DocumentChunk(source=path.name, text="\n".join(current)))
            current = []
            current_len = 0
        current.append(section)
        current_len += len(section)

    if current:
        chunks.append(DocumentChunk(source=path.name, text="\n".join(current)))
    return chunks


class SimpleRAGIndex:
    def __init__(self, chunks: Iterable[DocumentChunk]) -> None:
        self.chunks = list(chunks)
        self.term_counts = [Counter(tokenize(chunk.text)) for chunk in self.chunks]
        self.doc_freq: Counter[str] = Counter()
        for counts in self.term_counts:
            self.doc_freq.update(counts.keys())
        self.document_count = max(len(self.chunks), 1)

    @classmethod
    def from_docs(cls, docs_dir: Path) -> "SimpleRAGIndex":
        chunks: list[DocumentChunk] = []
        for path in sorted(docs_dir.glob("*.md")):
            chunks.extend(chunk_markdown(path))
        return cls(chunks)

    def _idf(self, token: str) -> float:
        return math.log((1 + self.document_count) / (1 + self.doc_freq.get(token, 0))) + 1

    def retrieve(self, query: str, top_k: int = 4) -> list[RetrievalResult]:
        query_counts = Counter(tokenize(query))
        if not query_counts:
            return []

        results: list[RetrievalResult] = []
        for chunk, counts in zip(self.chunks, self.term_counts):
            score = 0.0
            for token, query_tf in query_counts.items():
                if token in counts:
                    score += query_tf * counts[token] * self._idf(token)
            if score > 0:
                results.append(RetrievalResult(source=chunk.source, text=chunk.text, score=score))

        return sorted(results, key=lambda result: result.score, reverse=True)[:top_k]

    def context_for(self, query: str, top_k: int = 4) -> str:
        results = self.retrieve(query, top_k=top_k)
        return "\n\n".join(
            f"[Source: {result.source}; score={result.score:.2f}]\n{result.text}"
            for result in results
        )

