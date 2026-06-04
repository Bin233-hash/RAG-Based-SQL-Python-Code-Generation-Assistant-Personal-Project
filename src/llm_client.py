from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from dataclasses import dataclass


@dataclass(frozen=True)
class LLMResult:
    text: str
    provider: str


class LLMClientError(RuntimeError):
    pass


class LLMClient:
    def __init__(self, timeout_seconds: int = 45) -> None:
        self.timeout_seconds = timeout_seconds

    def generate(self, provider: str, prompt: str) -> LLMResult:
        if provider == "openai":
            return self._generate_openai(prompt)
        if provider == "ollama":
            return self._generate_ollama(prompt)
        raise LLMClientError(f"Unsupported provider: {provider}")

    def _post_json(self, url: str, payload: dict, headers: dict[str, str] | None = None) -> dict:
        data = json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(
            url,
            data=data,
            headers={"Content-Type": "application/json", **(headers or {})},
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout_seconds) as response:
                return json.loads(response.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            raise LLMClientError(str(exc)) from exc

    def _generate_openai(self, prompt: str) -> LLMResult:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise LLMClientError("OPENAI_API_KEY is not set")

        base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
        model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": "Return valid JSON only."},
                {"role": "user", "content": prompt},
            ],
            "temperature": 0,
        }
        result = self._post_json(
            f"{base_url}/chat/completions",
            payload,
            headers={"Authorization": f"Bearer {api_key}"},
        )
        return LLMResult(
            text=result["choices"][0]["message"]["content"],
            provider=f"openai:{model}",
        )

    def _generate_ollama(self, prompt: str) -> LLMResult:
        model = os.getenv("OLLAMA_MODEL", "llama3.1")
        host = os.getenv("OLLAMA_HOST", "http://localhost:11434").rstrip("/")
        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": "Return valid JSON only."},
                {"role": "user", "content": prompt},
            ],
            "stream": False,
            "options": {"temperature": 0},
        }
        result = self._post_json(f"{host}/api/chat", payload)
        return LLMResult(text=result["message"]["content"], provider=f"ollama:{model}")

