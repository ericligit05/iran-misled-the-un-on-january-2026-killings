"""Offline examples use synthetic tokens. No archive or PDF reader is needed."""

from pathlib import Path
from unittest import TestCase, main
import json
import compare
import screen
import verify
from sources import minor, adult


def record(name):
    return {
        "name": name,
        "given": "A",
        "family": "B",
        "parent": "P",
        "suffix": "synthetic",
    }


class ComparisonTests(TestCase):
    def test_whitespace_and_keyboard_forms(self):
        self.assertEqual(compare.key(" ي\u200c ك"), compare.key("یک"))
        self.assertEqual(compare.key("A\u202c B"), "AB")
        self.assertNotEqual(compare.key("آ"), compare.key("ا"))

    def test_no_unrequested_alias_merging(self):
        self.assertNotEqual(compare.key("a (b) c"), "ac")
        self.assertEqual(compare.unbracketed("a (b) c"), "ac")
        self.assertEqual(compare.unbracketed("a )b( c"), "ac")
        self.assertEqual(compare.unbracketed("(x)"), "(x)")

    def test_no_fuzzy_promotion(self):
        got = compare.compare(
            [record("a b"), record("cd"), record("c d")],
            [record("ab"), record("cd"), record("abc")],
        )
        self.assertEqual(
            {k: len(v) for k, v in got.items()}, {"unique": 1, "multiple": 1, "none": 1}
        )

    def test_repeated_rights_key_fails(self):
        with self.assertRaises(ValueError):
            compare.compare([record("ab")], [record("ab"), record("a b")])

    def test_wrong_source_fails(self):
        class Corrupt:
            name = "office.xls"

            def read_bytes(self):
                return b"altered"

        with self.assertRaises(ValueError):
            compare.verify(Corrupt())

    def test_age_boundary(self):
        self.assertTrue(minor("17"))
        self.assertFalse(minor("18"))
        self.assertTrue(adult("18"))
        self.assertTrue(minor("کودک"))
        self.assertFalse(minor("?"))
        self.assertFalse(adult("?"))
        self.assertTrue(minor("4.5ماهه"))

    def test_day_boundaries(self):
        self.assertEqual(screen.event_day("18دی"), "2026-01-08")
        self.assertEqual(screen.event_day("19دی"), "2026-01-09")
        self.assertEqual(screen.event_day("1بهمن"), "2026-01-21")
        self.assertEqual(screen.event_day("دی ماه"), "")
        self.assertEqual(screen.event_day("18یا 19دی"), "")

    def test_adult_or_conflicting_day_never_prioritized(self):
        child = dict(name="AB", place="area", age="16", date="18دی")
        state = [record("AB")]
        matches = [
            dict(child, src="IHR-S1"),
            dict(child, src="HRA-C", age="کودک", status="تایید شد"),
        ]
        result = lambda m: screen.screen(state, state, [child], m)["AB"]
        self.assertTrue(result(matches)["priority"])
        self.assertFalse(result(matches + [dict(child, src="BBC", age="18")])["strict"])
        self.assertFalse(
            result(matches + [dict(child, src="IV", date="2026-01-09")])["strict"]
        )
        self.assertFalse(
            result([matches[0], dict(matches[1], status="pending")])["strict"]
        )

    def test_similar_forms_are_flags(self):
        self.assertEqual(screen.caution("abcdefgh", "abcdefgi"), "edit")
        self.assertEqual(screen.caution("abcdefg", "abcdefgxyz"), "prefix")
        self.assertFalse(screen.near("xabc", "abcx"))

    def test_repeated_suffix_and_two_entries(self):
        x, y = record("AB"), record("other")
        stats = screen.revision([x, x, y], [], [x], [])
        self.assertEqual(
            (stats["lost_names"], stats["lost_rows"], stats["affected_rows"]), (1, 2, 3)
        )

    def test_corrupt_aggregate_fails(self):
        data = json.loads(
            Path(__file__).with_name("aggregate.json").read_text(encoding="utf8")
        )
        verify.check(data)
        data["primary"]["revised"]["unique"] += 1
        with self.assertRaises(ValueError):
            verify.check(data)


if __name__ == "__main__":
    main()
