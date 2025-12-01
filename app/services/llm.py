from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import google.generativeai as genai

from app.config import get_settings


@dataclass
class LLMResult:
    content: str
    provider: str


class GeminiClient:
    def __init__(self, api_key: str, model: str) -> None:
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(model)

    def summarize(self, prompt: str) -> str:
        response = self.model.generate_content(prompt)
        if hasattr(response, "text") and response.text:
            return response.text.strip()
        if response.candidates:
            return response.candidates[0].content.parts[0].text.strip()
        return "LLM response unavailable."


def build_llm_client() -> Optional[GeminiClient]:
    settings = get_settings()
    if settings.ai_provider != "gemini":
        return None
    if not settings.gemini_api_key:
        return None
    return GeminiClient(api_key=settings.gemini_api_key, model=settings.gemini_model)

