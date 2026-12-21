import json
import tempfile
import unittest
from pathlib import Path

from scripts.validate_dataset import validate_dataset


class ValidateDatasetTests(unittest.TestCase):
    def test_seed_dataset_is_valid_and_covers_multiple_categories(self):
        repository_root = Path(__file__).resolve().parents[1]
        count, categories = validate_dataset(repository_root / "data" / "devops_sre_seed.jsonl")

        self.assertEqual(count, 800)
        self.assertGreaterEqual(len(categories), 12)

    def test_invalid_json_reports_line_number(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "broken.jsonl"
            path.write_text('{"category":\n', encoding="utf-8")

            with self.assertRaisesRegex(ValueError, "line 1: invalid JSON"):
                validate_dataset(path)

    def test_conversation_must_end_with_assistant(self):
        example = {
            "category": "test",
            "messages": [
                {"role": "system", "content": "Be safe."},
                {"role": "user", "content": "What now?"},
                {"role": "user", "content": "More context."},
            ],
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad_roles.jsonl"
            path.write_text(json.dumps(example) + "\n", encoding="utf-8")

            with self.assertRaisesRegex(ValueError, "end with assistant"):
                validate_dataset(path)


if __name__ == "__main__":
    unittest.main()
