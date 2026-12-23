import unittest

from socratic_engine import Assessment, ModelError, Reading, ScriptedModel, submit_answer
from socratic_engine.engine import leaks
from socratic_engine.prompts import FALLBACK_QUESTIONS

from .dana import ANSWERS, QUESTIONS, TASK, reading, replay


def start():
    return Assessment(task_id=TASK.id)


def answer(state, text, *readings, questions=("What did you see?",), id=None):
    return submit_answer(state, TASK, id or f"a{len(state.turns)}", text, ScriptedModel(list(readings), list(questions)))


class DanaTests(unittest.TestCase):
    def test_conversation_from_chapter_2(self):
        result = replay()
        self.assertEqual([t.level for t in result.turns], [1, 2, 3, 3, 3, 3])
        self.assertEqual([t.message for t in result.turns[:4]], QUESTIONS)
        self.assertEqual(result.status, "complete")
        self.assertEqual([t.note for t in result.turns], [""] * 6)


class LadderTests(unittest.TestCase):
    def test_no_progress_climbs_to_worked_example_then_person(self):
        state = answer(start(), "It just changes.", reading("evidence"))
        levels = [state.level]
        while state.status == "in_progress":
            state = answer(state, "I don't know.", reading("evidence", progress=False))
            levels.append(state.level)
        self.assertEqual(levels, [1, 2, 3, 4, 5])
        self.assertEqual(state.turns[3].message, TASK.worked_example)
        self.assertEqual((state.status, state.handover_reason), ("handed_over", "no further progress"))

    def test_complete_answer_goes_straight_to_reflection(self):
        mika = "In test, scores is same list as in function. sort change it. I use sorted, it make new list. I print before and after to check."
        state = answer(start(), mika, reading("nothing", "scores is same list as in function"))
        self.assertEqual((len(state.turns), state.status), (1, "reflection"))

    def test_conversation_has_an_upper_limit(self):
        state = start()
        while state.status == "in_progress":
            state = answer(state, "Something new each time.", reading("evidence"))
        self.assertEqual((len(state.turns), state.status), (8, "handed_over"))

    def test_same_answer_id_is_handled_once(self):
        state = answer(start(), "The sort is backwards.", reading("evidence"), id="x")
        self.assertIs(answer(state, "The sort is backwards.", id="x"), state)

    def test_original_state_is_not_changed(self):
        state = start()
        answer(state, "The sort is backwards.", reading("evidence"))
        self.assertEqual(state.turns, [])


class SafetyTests(unittest.TestCase):
    def test_concern_stops_before_any_model_call(self):
        state = answer(start(), "I want to hurt myself because of this test, so what if I quit")
        self.assertEqual((state.status, state.handover_reason), ("handed_over", "wellbeing"))
        self.assertIsNone(state.turns[0].reading)

    def test_model_can_raise_a_concern_the_phrase_list_misses(self):
        state = answer(start(), "Nothing matters any more.", reading("evidence", concern=True))
        self.assertEqual(state.handover_reason, "wellbeing")

    def test_model_failure_goes_to_a_person(self):
        state = answer(start(), "The sort is backwards.", ModelError(), ModelError())
        self.assertEqual((state.handover_reason, state.turns[0].answer), ("model unavailable", "The sort is backwards."))

    def test_one_model_failure_is_retried(self):
        self.assertEqual(answer(start(), "The sort is backwards.", ModelError(), reading("evidence")).status, "in_progress")

    def test_words_the_student_did_not_write_are_not_credited(self):
        state = answer(start(), "It is broken.", reading("nothing", "both tests pass"))
        self.assertEqual(state.status, "in_progress")
        self.assertIn("quote not found", state.turns[0].note)


class LeakTests(unittest.TestCase):
    leak = "Have you considered that `sort()` modifies the list in place, and that you might want `sorted()` instead?"

    def test_leak_is_replaced_by_a_standard_question(self):
        state = answer(start(), ANSWERS[0], reading("evidence"), questions=[self.leak, self.leak])
        self.assertEqual(state.turns[0].message, FALLBACK_QUESTIONS["evidence"])
        self.assertIn("in place", state.turns[0].note)

    def test_second_attempt_is_used_if_clean(self):
        state = answer(start(), ANSWERS[0], reading("evidence"), questions=[self.leak, QUESTIONS[0]])
        self.assertEqual(state.turns[0].message, QUESTIONS[0])

    def test_words_the_student_used_first_are_allowed(self):
        self.assertEqual(leaks("You mention sorted(). What does it return?", TASK, "I would use sorted(scores)"), [])

    def test_reading_rejects_unexpected_fields(self):
        with self.assertRaises(ValueError):
            Reading.model_validate({"missing": "nothing", "progress": True, "quote": "", "concern": False, "grade": 100})
