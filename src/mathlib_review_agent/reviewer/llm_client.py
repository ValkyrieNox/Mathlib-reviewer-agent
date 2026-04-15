"""Shared LLM client utilities for reviewer generation and evaluation."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from typing import Any

import requests


DEFAULT_MODEL = "gpt-5.4"
DEFAULT_REASONING_EFFORT = "high"


@dataclass(slots=True)
class LLMClientConfig:
    model: str
    api_key: str
    base_url: str | None = None
    timeout_seconds: int = 90
    reasoning_effort: str = DEFAULT_REASONING_EFFORT

    @classmethod
    def from_env(
        cls,
        *,
        model: str | None = None,
        api_key: str | None = None,
        base_url: str | None = None,
        reasoning_effort: str | None = None,
        timeout_seconds: int = 90,
    ) -> "LLMClientConfig":
        effective_api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not effective_api_key:
            raise RuntimeError("LLM-backed review requested but OPENAI_API_KEY is not set.")
        effective_model = model or os.getenv("OPENAI_MODEL") or DEFAULT_MODEL
        effective_base_url = base_url or os.getenv("OPENAI_BASE_URL")
        effective_reasoning_effort = (
            reasoning_effort
            or os.getenv("OPENAI_REASONING_EFFORT")
            or DEFAULT_REASONING_EFFORT
        )
        return cls(
            model=effective_model,
            api_key=effective_api_key,
            base_url=effective_base_url,
            timeout_seconds=timeout_seconds,
            reasoning_effort=effective_reasoning_effort,
        )


def extract_json_payload(content: str) -> Any:
    """Parse a JSON payload from a raw model response."""
    stripped = content.strip()
    if not stripped:
        raise ValueError("empty LLM response")
    try:
        return json.loads(stripped)
    except json.JSONDecodeError:
        first_object = stripped.find("{")
        last_object = stripped.rfind("}")
        if first_object != -1 and last_object != -1 and first_object < last_object:
            return json.loads(stripped[first_object : last_object + 1])
        first_array = stripped.find("[")
        last_array = stripped.rfind("]")
        if first_array != -1 and last_array != -1 and first_array < last_array:
            return json.loads(stripped[first_array : last_array + 1])
        raise


class StreamingChatClient:
    """Small streaming chat-completions client for compatible providers."""

    def __init__(self, config: LLMClientConfig) -> None:
        self.config = config
        self.base_url = (config.base_url or "https://api.openai.com/v1").rstrip("/")

    def complete_text(self, *, system_message: str, user_message: str) -> str:
        headers = {
            "Authorization": f"Bearer {self.config.api_key}",
            "Content-Type": "application/json",
            "Accept": "text/event-stream",
        }
        payload = {
            "model": self.config.model,
            "stream": True,
            "reasoning_effort": self.config.reasoning_effort,
            "messages": [
                {"role": "system", "content": system_message},
                {"role": "user", "content": user_message},
            ],
        }
        parts: list[str] = []
        with requests.post(
            f"{self.base_url}/chat/completions",
            headers=headers,
            json=payload,
            timeout=self.config.timeout_seconds,
            stream=True,
        ) as response:
            response.raise_for_status()
            for raw_line in response.iter_lines(decode_unicode=True):
                if not raw_line or not raw_line.startswith("data: "):
                    continue
                data = raw_line[6:]
                if data == "[DONE]":
                    break
                chunk = json.loads(data)
                delta = (chunk.get("choices") or [{}])[0].get("delta") or {}
                content = delta.get("content")
                if content:
                    parts.append(content)
        return "".join(parts)

    def complete_json(self, *, system_message: str, user_message: str) -> Any:
        return extract_json_payload(
            self.complete_text(system_message=system_message, user_message=user_message)
        )
