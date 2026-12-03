import json
import unittest

from tokenzero.core import compact_repeated_lines, select_json_paths


class TokenZeroTests(unittest.TestCase):
    def test_compacts_only_adjacent_identical_lines_and_records_count(self):
        source = "warning\nwarning\ninfo\nwarning\n"
        result = compact_repeated_lines(source)
        self.assertEqual(result, "warning\n[TOKENZERO: previous line repeated 1 more time]\ninfo\nwarning\n")

    def test_compact_preserves_unterminated_last_line(self):
        self.assertEqual(compact_repeated_lines("x\nx"), "x\nx")

    def test_selects_nested_json_paths(self):
        source = json.dumps({"model": "m", "messages": [{"role": "user", "content": "hi"}], "secret": "omit"})
        result = json.loads(select_json_paths(source, ["model", "messages"]))
        self.assertEqual(result, {"model": "m", "messages": [{"role": "user", "content": "hi"}]})
        self.assertNotIn("secret", result)

    def test_rejects_missing_json_path(self):
        with self.assertRaisesRegex(ValueError, "path not found"):
            select_json_paths('{"a": 1}', ["b"])


if __name__ == "__main__":
    unittest.main()
