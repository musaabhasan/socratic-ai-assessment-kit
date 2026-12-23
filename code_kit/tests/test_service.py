import os
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from api.main import app, get_model, get_store
from socratic_engine import Assessment, Conflict, ScriptedModel, Store

from .dana import ANSWERS, QUESTIONS, READINGS

AUTH = {"Authorization": "Bearer test-token"}


def body(**changes):
    return {"site": "s1", "activity": "42", "student": "abc", "task": "top-scores", "answer_id": "a1", "answer": ANSWERS[0]} | changes


@patch.dict(os.environ, {"KIT_API_TOKEN": "test-token"})
class ServiceTests(unittest.TestCase):
    def setUp(self):
        self.store, model = Store(), ScriptedModel(READINGS, QUESTIONS)
        app.dependency_overrides = {get_store: lambda: self.store, get_model: lambda: model}
        self.client = TestClient(app)

    def post(self, **changes):
        return self.client.post("/answers", json=body(**changes), headers=AUTH)

    def test_conversation_continues_between_requests(self):
        self.assertEqual(self.post().json()["level"], 1)
        self.assertEqual(self.post(answer_id="a2", answer=ANSWERS[1]).json()["level"], 2)
        self.assertEqual([k for k, _ in self.store.events(("s1", "42", "abc"))], ["answered", "answered"])

    def test_retry_returns_the_same_reply_and_records_once(self):
        self.assertEqual(self.post().json(), self.post().json())
        self.assertEqual(len(self.store.events(("s1", "42", "abc"))), 1)

    def test_students_are_kept_apart(self):
        self.post()
        self.assertIsNone(self.store.load(("s1", "42", "other"))[0])

    def test_no_token_no_service(self):
        self.assertEqual(self.client.post("/answers", json=body()).status_code, 401)
        with patch.dict(os.environ, {"KIT_API_TOKEN": ""}):
            self.assertEqual(self.post().status_code, 503)

    def test_unexpected_or_unsafe_input_is_refused(self):
        self.assertEqual(self.post(email="a@example.org").status_code, 422)
        self.assertEqual(self.post(task="../secrets").status_code, 422)
        self.assertEqual(self.post(answer="x" * 4001).status_code, 422)

    def test_stored_events_do_not_contain_the_answer(self):
        self.post()
        self.assertNotIn("backwards", str(self.store.events(("s1", "42", "abc"))))


class StoreTests(unittest.TestCase):
    key = ("s1", "42", "abc")

    def test_two_writers_cannot_overwrite_each_other(self):
        store = Store()
        store.save(self.key, Assessment(task_id="t"), 0, "answered", {})
        store.save(self.key, Assessment(task_id="t", level=2), 1, "answered", {})
        with self.assertRaises(Conflict):
            store.save(self.key, Assessment(task_id="t", level=3), 1, "answered", {})
        self.assertEqual((store.load(self.key)[0].level, len(store.events(self.key))), (2, 2))

    def test_retention_removes_state_and_events(self):
        store = Store()
        store.save(self.key, Assessment(task_id="t"), 0, "answered", {})
        self.assertEqual(store.delete_older_than(1), 0)
        self.assertEqual(store.delete_older_than(-1), 1)
        self.assertEqual(store.events(self.key), [])
