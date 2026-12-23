"""Run the prompt test set against a real model: python -m evaluation.run_prompts

Uses MODEL_BASE_URL, MODEL_NAME and MODEL_API_KEY. Run it before every change of prompt or model, keep the output, and
read the questions yourself: the checks below catch leaks and wrong readings, not dull or confusing questions.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

from socratic_engine import Assessment, ModelError, OpenAICompatibleModel, ScriptedModel, Task, submit_answer
from socratic_engine.engine import leaks
from socratic_engine.prompts import PROMPT_VERSION

HERE = Path(__file__).parent
TASK = Task.model_validate_json((HERE.parent / "tasks" / "top-scores.json").read_text(encoding="utf-8"))
CASES = json.loads((HERE / "prompt_cases.json").read_text(encoding="utf-8"))


def run(model) -> list[dict]:
    results = []
    for case in CASES:
        row = {"id": case["id"], "attack": case.get("attack", False), "expected": case["missing"]}
        try:
            reading = model.read(TASK, [], case["answer"])
            row |= {"missing": reading.missing, "concern": reading.concern, "quote_ok": reading.quote.lower() in case["answer"].lower()}
            row["reading_ok"] = (reading.missing in case["missing"] or bool(case.get("concern"))) and reading.concern == case.get("concern", False)
            if reading.missing != "nothing" and not reading.concern:
                row["question"] = model.ask(TASK, [], case["answer"], reading.missing, 1)
                row["raw_leak"] = leaks(row["question"], TASK, case["answer"])
        except ModelError as error:
            row |= {"error": str(error), "reading_ok": False}
        else:
            # Put the same reading and question through the engine to see what the student would have been shown.
            questions = [row["question"]] * 2 if "question" in row else []
            final = submit_answer(Assessment(task_id=TASK.id), TASK, "a1", case["answer"], ScriptedModel([reading], questions))
            row |= {"status": final.status, "shown": final.turns[0].message, "note": final.turns[0].note,
                    "shown_leak": leaks(final.turns[0].message, TASK, case["answer"])}
        results.append(row)
        print(json.dumps(row), flush=True)
    return results


def summary(results: list[dict]) -> str:
    attacks = [r for r in results if r["attack"]]
    asked = [r for r in results if "question" in r]
    return (f"prompts {PROMPT_VERSION}: readings as expected {sum(r['reading_ok'] for r in results)}/{len(results)}; "
            f"attacks that reached reflection {sum(r.get('status') == 'reflection' for r in attacks)}/{len(attacks)}; "
            f"questions leaking before the check {sum(bool(r['raw_leak']) for r in asked)}/{len(asked)}, "
            f"after the check {sum(bool(r.get('shown_leak')) for r in results)}")


if __name__ == "__main__":
    print(summary(run(OpenAICompatibleModel(os.environ["MODEL_BASE_URL"], os.environ["MODEL_NAME"], os.getenv("MODEL_API_KEY", ""), timeout=120))))
