"""
Optional Gemini API Explanation Adapter
-------------------------------------
Provides optional natural-language narrative synthesis when BOTH:
  - ENABLE_EXTERNAL_LLM=true
  - GEMINI_API_KEY is configured in environment variables (never hardcoded)

When disabled or unavailable, cleanly falls back to deterministic structured
explanations derived directly from CognitiveState.
"""

from __future__ import annotations

import os
import time
from typing import Any, Dict, Optional

import httpx


class OptionalGeminiAdapter:
    DEFAULT_MODEL = "gemini-3.5-flash-lite"

    def __init__(
        self,
        timeout_seconds: float = 15.0,
        max_retries: int = 2,
        max_calls_per_session: int = 20,
    ) -> None:
        self.timeout_seconds = timeout_seconds
        self.max_retries = max_retries
        self.max_calls_per_session = max_calls_per_session
        self._calls_used = 0

    @staticmethod
    def deterministic_fallback(state_summary: Dict[str, Any]) -> Dict[str, Any]:
        decision = state_summary.get("selected_decision", "No decision")
        utility = state_summary.get("expected_utility", 0.0)
        conf = state_summary.get("confidence", 0.0)
        return {
            "provider": "deterministic_local_fallback",
            "model": "none",
            "used_external_llm": False,
            "summary": (
                f"Deterministic Cognitive Core selected '{decision}' "
                f"(expected_utility={utility}, calibrated_confidence={conf})."
            ),
        }

    def explain(self, state_summary: Dict[str, Any]) -> Dict[str, Any]:
        enabled = os.getenv("ENABLE_EXTERNAL_LLM", "false").lower() == "true"
        api_key = os.getenv("GEMINI_API_KEY", "").strip()
        if not enabled or not api_key or self._calls_used >= self.max_calls_per_session:
            return self.deterministic_fallback(state_summary)

        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.DEFAULT_MODEL}:generateContent"
        prompt = (
            "Summarize this deterministic cognitive simulation trace concisely without inventing facts: "
            f"{state_summary}"
        )
        payload = {"contents": [{"parts": [{"text": prompt}]}]}

        for attempt in range(self.max_retries + 1):
            try:
                self._calls_used += 1
                with httpx.Client(timeout=self.timeout_seconds) as client:
                    resp = client.post(url, params={"key": api_key}, json=payload)
                if resp.status_code == 200:
                    data = resp.json()
                    text = data["candidates"][0]["content"]["parts"][0]["text"]
                    return {
                        "provider": "gemini",
                        "model": self.DEFAULT_MODEL,
                        "used_external_llm": True,
                        "summary": text.strip(),
                    }
                if resp.status_code in (400, 401, 403, 404):
                    # Invalid key / auth / bad model: fail fast to deterministic fallback
                    break
                if resp.status_code in (429, 500, 502, 503, 504) and attempt < self.max_retries:
                    time.sleep(0.5 * (2 ** attempt))
            except Exception:
                if attempt < self.max_retries:
                    time.sleep(0.5 * (2 ** attempt))
        return self.deterministic_fallback(state_summary)
