"""Dana's conversation from Chapter 2, as data. Run `python -m tests.dana` to replay it through the engine."""
from pathlib import Path

from socratic_engine import Assessment, Reading, ScriptedModel, Task, submit_answer

TASK = Task.model_validate_json((Path(__file__).parents[1] / "tasks" / "top-scores.json").read_text(encoding="utf-8"))

ANSWERS = [
    "The sort is backwards. Take out reverse=True and it will pass.",
    "It's comparing scores. It had 95, 80, 70 and it wanted 70, 95, 80. Oh, so without reverse it would be 70, 80, 95. "
    "That's still not what it wants. But I don't get why scores changed at all. I only asked for the top two.",
    "scores.sort I guess. But that's the function's own scores. The function gets a copy when you call it, so it "
    "shouldn't matter what it does to it.",
    "If it's a copy, the test's list stays 70, 95, 80. If it's the same one, it comes out sorted. It came out sorted. "
    "So it's the same list?? The function doesn't get a copy. It gets the actual list, and sort changes it.",
    "Use sorted(scores, reverse=True)[:n], because sorted makes a new list. Both tests pass now.",
    "A function gets the same list you passed in, not a copy. So if it sorts it or appends to it, your list changes too. "
    "It matters if I need the original order later. If the function only reads the list, it doesn't matter.",
]


def reading(missing, quote="", progress=True, concern=False):
    return Reading(missing=missing, progress=progress, quote=quote, concern=concern)


READINGS = [
    reading("evidence", "The sort is backwards"),
    reading("connection", "I don't get why scores changed at all"),
    reading("alternatives", "The function gets a copy when you call it"),
    reading("repair", "It gets the actual list, and sort changes it"),
    reading("nothing", "Both tests pass now"),
    reading("nothing", "A function gets the same list you passed in"),
]
QUESTIONS = [
    "Look at the last line of the failing test. Which list is it comparing, and what did that list contain when the test ran?",
    "Good question to ask. You have seen that `scores` changed. Which line could have changed it, and how would a line inside the function reach a list that belongs to the test?",
    "So there are two possibilities. Either the function has its own copy of the list, or it is using the same list as "
    "the test. If you were to print `scores` in the test, just after the call, what would each possibility predict?",
    "That fits what you observed. What would you change, and how will you know that it worked?",
]


def replay() -> Assessment:
    state, model = Assessment(task_id=TASK.id), ScriptedModel(READINGS, QUESTIONS)
    for number, answer in enumerate(ANSWERS, 1):
        state = submit_answer(state, TASK, f"a{number}", answer, model)
    return state


if __name__ == "__main__":
    result = replay()
    for turn in result.turns:
        print(f"level {turn.level}  missing: {turn.reading.missing:<12}  {turn.message[:70]}")
    print("status:", result.status)
