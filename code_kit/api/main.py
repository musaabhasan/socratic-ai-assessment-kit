"""HTTP service for the Socratic engine.

The caller (Moodle, or another learning platform) has already checked who the student is and what they may do. This
service trusts only a caller that holds KIT_API_TOKEN, and it refuses to start work if no token is configured.
"""
from __future__ import annotations

import os
import secrets
from functools import lru_cache
from pathlib import Path

from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from socratic_engine import Assessment, Conflict, ModelError, OpenAICompatibleModel, Store, Task, submit_answer
from socratic_engine.prompts import PROMPT_VERSION

TASKS = Path(__file__).resolve().parents[1] / "tasks"
app = FastAPI(title="Agentic Assessor", version="2.0.0")

Identifier = Field(pattern=r"^[A-Za-z0-9._-]{1,128}$")


class AnswerRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    site: str = Identifier
    activity: str = Identifier
    student: str = Identifier  # a pseudonym made by the caller, never a name or an email address
    task: str = Field(pattern=r"^[a-z0-9-]{1,64}$")
    answer_id: str = Identifier
    answer: str = Field(min_length=1, max_length=4000)


class DraftRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    user: str = Identifier
    instruction: str = Field(max_length=4000)
    prompt: str = Field(min_length=1, max_length=20000)


def require_caller(authorization: str = Header(default="")) -> None:
    token = os.getenv("KIT_API_TOKEN", "")
    if not token:
        raise HTTPException(503, "KIT_API_TOKEN is not configured")
    if not secrets.compare_digest(authorization.encode(), f"Bearer {token}".encode()):
        raise HTTPException(401, "Not authorized")


@lru_cache
def get_store() -> Store:
    return Store(os.getenv("KIT_DATABASE", "assessments.sqlite3"))


@lru_cache
def get_model() -> OpenAICompatibleModel:
    if not (os.getenv("MODEL_BASE_URL") and os.getenv("MODEL_NAME")):
        raise HTTPException(503, "MODEL_BASE_URL and MODEL_NAME are not configured")
    return OpenAICompatibleModel(os.environ["MODEL_BASE_URL"], os.environ["MODEL_NAME"], os.getenv("MODEL_API_KEY", ""))


def load_task(task_id: str) -> Task:
    path = TASKS / f"{task_id}.json"
    if not path.is_file():
        raise HTTPException(404, "Unknown task")
    return Task.model_validate_json(path.read_text(encoding="utf-8"))


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "prompt_version": PROMPT_VERSION}


@app.post("/answers", dependencies=[Depends(require_caller)])
def answer(request: AnswerRequest, store: Store = Depends(get_store), model=Depends(get_model)) -> dict:
    task, key = load_task(request.task), (request.site, request.activity, request.student)
    state, version = store.load(key)
    if state and state.task_id != task.id:
        raise HTTPException(409, "This activity already uses another task")
    before = state or Assessment(task_id=task.id)
    try:
        after = submit_answer(before, task, request.answer_id, request.answer, model)
    except ValueError as error:
        raise HTTPException(409, str(error)) from error
    if after is not before:
        turn = after.turns[-1]
        try:
            store.save(key, after, version, "handed_over" if after.status == "handed_over" else "answered", {
                "answer_id": turn.answer_id, "level": turn.level, "status": after.status, "note": turn.note,
                "reason": after.handover_reason, "prompt_version": PROMPT_VERSION, "model": getattr(model, "model", "scripted")})
        except Conflict as error:
            raise HTTPException(409, "Another answer arrived first; reload and try again") from error
    turn = next(t for t in after.turns if t.answer_id == request.answer_id)
    return {"message": turn.message, "level": turn.level, "status": after.status}


@app.get("/records/{site}/{activity}/{student}", dependencies=[Depends(require_caller)])
def record(site: str, activity: str, student: str, store: Store = Depends(get_store)) -> dict:
    """The full conversation, for an instructor. The caller must check that the reader teaches this student."""
    state, _ = store.load((site, activity, student))
    if state is None:
        raise HTTPException(404, "No conversation")
    return state.model_dump()


@app.post("/drafts", dependencies=[Depends(require_caller)])
def draft(request: DraftRequest, model=Depends(get_model)) -> dict:
    """One-off text for Moodle's built-in AI actions. It keeps no conversation and touches no assessment."""
    try:
        return {"text": model.chat(request.instruction or "Answer briefly.", request.prompt), "model": model.model}
    except ModelError as error:
        raise HTTPException(502, "The model is unavailable") from error
