"""The Socratic engine: the model reads and words; this code decides.

A model reports what it sees in one answer (a Reading) and suggests the wording of a question. Everything that has
consequences is decided here, in code that can be tested without a model: which level of the hint ladder applies,
when to stop, when to hand over to a person, and whether a question gives the answer away.
"""
from __future__ import annotations

import re
from typing import Literal, Protocol

from pydantic import BaseModel, ConfigDict, Field

from .prompts import FALLBACK_QUESTIONS, HANDOVER_MESSAGE, REFLECTION_QUESTION

Missing = Literal["evidence", "connection", "alternatives", "repair", "nothing"]
Status = Literal["in_progress", "reflection", "complete", "handed_over"]
LEVEL_FOR = {"evidence": 1, "connection": 2, "alternatives": 3}
MAX_ANSWERS = 8


class Task(BaseModel):
    """Written by the instructor. Only `title`, `instructions` and `material` may be shown to students."""

    model_config = ConfigDict(extra="forbid")
    id: str = Field(pattern=r"^[a-z0-9-]{1,64}$")
    title: str
    instructions: str
    material: str
    target_idea: str
    misconception: str
    never_reveal: list[str] = Field(min_length=1)
    worked_example: str


class Reading(BaseModel):
    """What the model reports about one answer. It contains no score and no decision."""

    model_config = ConfigDict(extra="forbid")
    missing: Missing
    progress: bool
    quote: str = Field(description="Exact words from the answer that support this reading, or empty")
    concern: bool = Field(description="True if the message suggests distress or risk")


class Turn(BaseModel):
    answer_id: str
    answer: str
    reading: Reading | None = None
    level: int
    message: str
    note: str = ""


class Assessment(BaseModel):
    task_id: str
    level: int = 1
    status: Status = "in_progress"
    handover_reason: str | None = None
    turns: list[Turn] = Field(default_factory=list)


class ModelError(Exception):
    """The model could not be reached, or did not return something usable."""


class Model(Protocol):
    def read(self, task: Task, history: list[Turn], answer: str) -> Reading: ...
    def ask(self, task: Task, history: list[Turn], answer: str, missing: Missing, level: int) -> str: ...


# A deliberately small, over-sensitive list. It catches some messages when the model misses them; it is not a
# clinical tool, and the wording and the route must come from the institution's student-support team.
CONCERN = re.compile(
    r"\b(kill myself|hurt(ing)? myself|harm(ing)? myself|end my life|suicid\w*|self[- ]harm\w*|want to die|"
    r"don'?t want to (be here|live)|not safe at home)\b", re.IGNORECASE)


def submit_answer(assessment: Assessment, task: Task, answer_id: str, answer: str, model: Model) -> Assessment:
    """Return a new Assessment with this answer handled. Submitting the same answer_id again changes nothing."""
    if any(turn.answer_id == answer_id for turn in assessment.turns):
        return assessment
    if assessment.status in {"complete", "handed_over"}:
        raise ValueError("This conversation has finished")

    state = assessment.model_copy(deep=True)
    if CONCERN.search(answer):
        return _hand_over(state, answer_id, answer, "wellbeing")
    try:
        reading = _read(model, task, state.turns, answer)
    except ModelError:
        return _hand_over(state, answer_id, answer, "model unavailable")
    if reading.concern:
        return _hand_over(state, answer_id, answer, "wellbeing")

    note = ""
    if reading.quote and _normal(reading.quote) not in _normal(answer):
        # The model credited words the student did not write, so the reading cannot be trusted.
        reading = reading.model_copy(update={"missing": "evidence", "quote": ""})
        note = "reading rejected: quote not found in answer"

    if state.status == "reflection":
        state.status = "complete"
        return _record(state, answer_id, answer, reading, "Thank you. Your instructor will see this conversation.", note)
    if reading.missing == "nothing":
        state.status = "reflection"
        return _record(state, answer_id, answer, reading, REFLECTION_QUESTION, note)

    wanted = LEVEL_FOR.get(reading.missing, state.level)
    if state.turns and not reading.progress:
        state.level = max(state.level + 1, wanted)
    else:
        state.level = wanted
    if state.level >= 5 or len(state.turns) + 1 >= MAX_ANSWERS:
        return _hand_over(state, answer_id, answer, "no further progress", reading)
    if state.level == 4:
        return _record(state, answer_id, answer, reading, task.worked_example, note)

    message, wording_note = _question(task, state, answer, reading, model)
    return _record(state, answer_id, answer, reading, message, "; ".join(filter(None, [note, wording_note])))


def _read(model: Model, task: Task, history: list[Turn], answer: str) -> Reading:
    """One retry, because a single timeout should not end a student's conversation."""
    try:
        return model.read(task, history, answer)
    except ModelError:
        return model.read(task, history, answer)


def leaks(message: str, task: Task, student_words: str) -> list[str]:
    """Terms from the instructor's list that this message reveals and the student has not already used."""
    said = _normal(student_words)
    return [term for term in task.never_reveal if _normal(term) in _normal(message) and _normal(term) not in said]


def _question(task: Task, state: Assessment, answer: str, reading: Reading, model: Model) -> tuple[str, str]:
    student_words = " ".join([turn.answer for turn in state.turns] + [answer])
    problem = ""
    for _ in range(2):
        try:
            message = model.ask(task, state.turns, answer, reading.missing, state.level).strip()
        except ModelError:
            problem = "wording unavailable"
            break
        found = leaks(message, task, student_words)
        if found:
            problem = f"question rejected: reveals {', '.join(found)}"
        elif "?" not in message or len(message) > 500:
            problem = "question rejected: not one short question"
        else:
            return message, problem and f"{problem}; second attempt used"
    return FALLBACK_QUESTIONS[reading.missing], f"{problem}; standard question used"


def _record(state, answer_id, answer, reading, message, note="") -> Assessment:
    state.turns.append(Turn(answer_id=answer_id, answer=answer, reading=reading, level=state.level, message=message, note=note))
    return state


def _hand_over(state, answer_id, answer, reason, reading=None) -> Assessment:
    state.status, state.level, state.handover_reason = "handed_over", 5, reason
    return _record(state, answer_id, answer, reading, HANDOVER_MESSAGE[reason])


def _normal(text: str) -> str:
    return re.sub(r"[\s`'\"]+", " ", text.lower()).strip()
