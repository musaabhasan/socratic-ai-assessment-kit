"""Ways to reach a language model. The engine depends only on read() and ask()."""
from __future__ import annotations

import json
import re
import urllib.error
import urllib.request

from pydantic import ValidationError

from .engine import ModelError, Reading, Task, Turn
from .prompts import ASK_PROMPT, READ_PROMPT


class ScriptedModel:
    """Replays prepared readings and questions, so the engine can be tested and demonstrated without a model."""

    def __init__(self, readings: list[Reading | Exception], questions: list[str] | None = None):
        self.readings, self.questions = list(readings), list(questions or [])

    def read(self, task, history, answer) -> Reading:
        item = self.readings.pop(0)
        if isinstance(item, Exception):
            raise item
        return item

    def ask(self, task, history, answer, missing, level) -> str:
        if not self.questions:
            raise ModelError("no scripted question")
        return self.questions.pop(0)


class OpenAICompatibleModel:
    """Any service with an OpenAI-style /chat/completions endpoint, hosted or local."""

    def __init__(self, base_url: str, model: str, api_key: str = "", timeout: float = 30):
        if not base_url.startswith(("https://", "http://localhost", "http://127.0.0.1")):
            raise ValueError("Use https for any model that is not on this machine")
        self.url, self.model, self.api_key, self.timeout = base_url.rstrip("/") + "/chat/completions", model, api_key, timeout

    def read(self, task: Task, history: list[Turn], answer: str) -> Reading:
        text = self.chat(READ_PROMPT, _context(task, history, answer), json_only=True)
        try:
            return Reading.model_validate(json.loads(text))
        except (json.JSONDecodeError, ValidationError) as error:
            raise ModelError("unusable reading") from error

    def ask(self, task: Task, history: list[Turn], answer: str, missing: str, level: int) -> str:
        return self.chat(ASK_PROMPT, _context(task, history, answer) + f"\n\nMissing part: {missing}")

    def chat(self, system: str, user: str, json_only: bool = False) -> str:
        body = {"model": self.model, "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
        if json_only:
            body["response_format"] = {"type": "json_object"}
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        request = urllib.request.Request(self.url, json.dumps(body).encode(), headers)
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                return json.load(response)["choices"][0]["message"]["content"].strip()
        except (OSError, urllib.error.URLError, KeyError, IndexError, AttributeError, json.JSONDecodeError) as error:
            raise ModelError("model request failed") from error


def _context(task: Task, history: list[Turn], answer: str) -> str:
    """Everything the model sees. No names, no identifiers, no other students."""
    earlier = "\n".join(f"STUDENT: {_fence(t.answer)}\nTUTOR: {t.message}" for t in history) or "(none)"
    return (f"TASK\n{task.instructions}\n\nMATERIAL\n{task.material}\n\nIDEA BEING TESTED (never reveal)\n{task.target_idea}\n\n"
            f"COMMON MISCONCEPTION (never reveal)\n{task.misconception}\n\nEARLIER IN THE CONVERSATION\n{earlier}\n\n"
            f"<<<ANSWER\n{_fence(answer)}\nANSWER>>>")


def _fence(text: str) -> str:
    """Stop student text from closing its own markers."""
    return re.sub(r"<<<|>>>", "", text)
