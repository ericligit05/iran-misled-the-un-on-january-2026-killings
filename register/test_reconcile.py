"""Offline regression tests. Use synthetic symbols only."""
import io
from contextlib import redirect_stdout
import json
from pathlib import Path
import unittest

from rasht import order_counts
from reconcile import blind_trials, max_density, normalize, summarize


class Controls(unittest.TestCase):
    def test_full_id_and_visible_digits_give_different_orders(self):
        # Deliberately supply the matches in neither local nor national order.
        pairs = [({"printed": "0010000020", "item": "10"}, {"row": 9}),
                 ({"printed": "0009000030", "item": "3"}, {"row": 4}),
                 ({"printed": "0011000010", "item": "1"}, {"row": 12})]
        expected = dict(sample_comparisons=3, sample_full_id_reversals=0,
                        sample_last_six_reversals=3, sample_sheet_reversals=2,
                        sample_same_prefix_pairs=1, sample_within_prefix_reversals=1)
        self.assertEqual(order_counts(pairs, "sample"), expected)
        self.assertEqual(order_counts(pairs[:2], "sample")["sample_comparisons"], 1)
        pairs[0][1]["row"] = 2
        self.assertEqual(order_counts(pairs, "sample")["sample_full_id_reversals"], 1)

    def test_ties_and_duplicate_matches_fail(self):
        first = ({"printed": "0001000010", "item": "1"}, {"row": 1})
        for code, item, row in (("0001000010", 2, 2), ("0002000010", 2, 2),
                                ("0002000020", 1, 2), ("0002000020", 2, 1)):
            with self.subTest(item=item, row=row, code=code), self.assertRaises(ValueError):
                order_counts([first, ({"printed": code, "item": str(item)}, {"row": row})],
                             "sample")

    def test_width_is_inclusive_and_repeats_count_once(self):
        self.assertEqual(max_density(["0", "0", "102", "103"], 103), 2)

    def test_father_and_name_select_before_looking_at_digits(self):
        sample = [dict(key="test", full_name="A B", father="F", digits_used=5, printed="12345")]
        records = [dict(given="A", surname="B", father="F", row=2, suffix="000000"),
                   dict(given="A", surname="B", father="G", row=3, suffix="012345")]
        tests, log = blind_trials(sample, records, set())
        self.assertEqual(tests["normalized"], [["new", 5, 1]])
        self.assertEqual(tests["ignore_father"], [])
        self.assertEqual({z["revised_row"] for z in log}, {2})

    def test_zero_width_is_missing(self):
        sample = [dict(key="test", full_name="A B", father="F", digits_used=0, printed="")]
        records = [dict(given="A", surname="B", father="F", row=2, suffix="000000")]
        self.assertEqual(blind_trials(sample, records, set())[1], [])

    def test_unicode(self):
        self.assertEqual(normalize("ي\u200cك"), normalize("ی ک"))

    def test_changed_control_fails_even_without_hash(self):
        path = Path(__file__).with_name("controls.json")
        data = json.loads(path.read_text(encoding="utf-8"))
        data["national"]["gaps"][0][1] -= 1
        with redirect_stdout(io.StringIO()), self.assertRaises(ValueError):
            summarize(data)


if __name__ == "__main__":
    unittest.main()
