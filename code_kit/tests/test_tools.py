import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from evaluation.agreement import exact, mean_difference, weighted_kappa
from evaluation.sample_size import per_group, per_group_clustered
from operations.cost import Activity
from stylometry import extract_features, spread


class ToolTests(unittest.TestCase):
    def test_agreement(self):
        self.assertEqual(weighted_kappa([0, 1, 2, 3], [0, 1, 2, 3]), 1)
        self.assertAlmostEqual(weighted_kappa([0, 0, 3, 3], [0, 3, 0, 3]), 0)
        self.assertEqual((exact([1, 2], [1, 3]), mean_difference([1, 2], [1, 3])), (0.5, 0.5))

    def test_sample_size_matches_published_table(self):
        # Cohen (1992) gives 64 per group for a medium effect with the t test; the normal approximation gives 63.
        self.assertEqual(per_group(0.5), 63)
        self.assertGreater(per_group_clustered(0.5, 25, 0.1), 3 * per_group(0.5))

    def test_cost(self):
        activity = Activity(100, 5, 2, 1000, 100, 1.0, 10.0, retry_share=0)
        self.assertAlmostEqual(activity.model_cost(), 2.0)

    def test_stylometry_needs_enough_text(self):
        self.assertEqual(extract_features("One two. Three four.")["mean_sentence_length"], 2)
        with self.assertRaises(ValueError):
            spread("Too short.")

    def test_transcription_runs_once_and_refuses_paths(self):
        try:
            from api import tasks
        except ImportError:
            self.skipTest("celery is not installed")
        with tempfile.TemporaryDirectory() as folder, patch.dict("os.environ", {"TRANSCRIPT_DIR": folder}), \
                patch("multimodal.analyze_audio.transcribe_audio", return_value="hello") as model:
            tasks.transcribe_recording("r1")
            tasks.transcribe_recording("r1")
            self.assertEqual(model.call_count, 1)
            self.assertIn("waiting for the student", Path(folder, "r1.json").read_text(encoding="utf-8"))
            with self.assertRaises(ValueError):
                tasks.transcribe_recording("../r1")


if __name__ == "__main__":
    unittest.main()
