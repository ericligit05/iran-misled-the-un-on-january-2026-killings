"""Small negative controls. No identifying records."""

from unittest import TestCase, main

import check


def record(*parts, value="123456"):
    return {"fields": parts, "row": 2, "ending": value}


class Verify(TestCase):
    def setUp(self):
        self.base = record("A", "BCD", "F")
        self.city = {
            0: {
                "Name": "A",
                "LastName": "BCD",
                "Father": "F",
                "BirthDate": "1386/10/20",
                "DeathDate": "1404/10/19",
            }
        }

    def pair(self, first=None, revised=None):
        return next(
            check.pairs(
                self.city, {0: (0, 1)}, first or [self.base], revised or [self.base], {}
            )
        )

    def test_birthday(self):
        b = (1386, 10, 20)
        self.assertEqual(check.years(b, (1404, 10, 19)), 17)
        self.assertEqual(check.years(b, (1404, 10, 20)), 18)
        self.assertIsNone(check.years(b, (1385, 10, 19)))

    def test_half_year_and_unknown(self):
        self.assertEqual(check.date("1404/06/31"), (1404, 6, 31))
        for v in (
            "1404/07/31",
            "1404/00/01",
            "1404/12/30",
            "1404/10/00",
            "1404/01",
            "",
            None,
        ):
            self.assertIsNone(check.date(v))
        self.assertIsNone(check.years(None, (1404, 10, 19)))

    def test_spacing_is_not_a_field_boundary(self):
        self.assertTrue(self.pair(revised=[record("A", "BC D", "F")])["spacing"])
        self.assertIsNone(self.pair(revised=[record("AB", "CD", "F")])["revised"])

    def test_father_collision_and_blanks(self):
        self.assertIsNone(self.pair(revised=[record("A", "BCD", "G")])["revised"])
        self.assertIsNone(
            self.pair(revised=[self.base, record("A", "BCD", "G")])["revised"]
        )
        self.city[0]["Father"] = ""
        self.assertIsNone(self.pair(revised=[record("A", "BCD", "")])["revised"])

    def test_repeated_city_name_is_rejected(self):
        self.city[1] = dict(self.city[0], Father="G")
        self.assertIsNone(self.pair()["revised"])

    def test_number_does_not_identify_a_person(self):
        r = self.pair(first=[record("Q", "RST", "F")])
        self.assertFalse(r["new"])
        self.assertFalse(r["both"])
        r = self.pair(first=[record("Q", "RST", "F", value="003456")])
        self.assertTrue(r["new"])
        self.assertEqual(r["first_name_hits"], 0)

    def test_age_does_not_follow_roster(self):
        r = self.pair()
        self.assertEqual(r["age"], 17)
        self.assertIsNone(r["child"])
        self.city[0]["BirthDate"] = ""
        self.assertIsNone(self.pair()["age"])

    def test_count_before_matching(self):
        self.city[1] = dict(self.city[0], Name="X")
        self.city[2] = dict(self.city[0], Name="Y", BirthDate="")
        self.city[3] = dict(self.city[0], Name="Z", BirthDate="1385/10/19")
        for order in [self.city, dict(reversed(self.city.items()))]:
            counts = check.metrics(order, order, [], [self.base], {})
            self.assertEqual(counts["focus_rows"], 4)
            self.assertEqual(counts["focus_age_unknown"], 1)
            self.assertEqual(counts["focus_adults"], 1)
            self.assertEqual(counts["focus_U18_before_matching"], 2)
            self.assertEqual(counts["focus_U18_neither_file"], 1)
            self.assertEqual(counts["focus_U18"], 1)
            self.assertEqual(counts["focus_U18_added_unique_four"], 1)

    def test_unverified_repeat_is_rejected(self):
        with self.assertRaises(ValueError):
            check.metrics(self.city, {}, [self.base], [self.base], {})


if __name__ == "__main__":
    main()
