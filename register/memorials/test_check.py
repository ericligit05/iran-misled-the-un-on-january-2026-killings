import unittest
from check import compare, key
from gilan import compare as compare_gilan


def fake(row,name,digit):
    return dict(row=row,name=key(name),suffix=digit*6,given=name,surname="",father="")


class Cases(unittest.TestCase):
    def test_normalization(self):
        self.assertEqual(key("أَك‌ ى"),key("اکی"))
        self.assertNotEqual(key("ض"),key("ص"))

    def test_shorter_string(self):
        first=[fake(2,"alphaextra","a")]
        revised=[fake(2,"alphaextra","a"),fake(3,"alpha","b")]
        stats,tables=compare({"A":["alpha"]},first,revised)
        self.assertEqual(stats["groups"]["A"]["revision_only"],1)
        self.assertTrue(any("containment" in x["reason"] and x["edition"]=="first" for x in tables["choices"]))

    def test_duplicate_loss_and_collision(self):
        first=[fake(2,"alpha","a"),fake(3,"alpha","a"),fake(4,"bravo","b")]
        revised=[fake(2,"bravo","b"),fake(3,"bravo","c")]
        stats,_=compare({"A":["alpha","bravo","delta"]},first,revised)
        self.assertEqual(stats["lost_rows"],2)
        self.assertEqual(stats["lost_suffixes"],1)
        self.assertEqual(stats["new_rows_with_string"],1)
        self.assertEqual(stats["groups"]["A"],dict(total=3,both=1,first_only=1,revision_only=0,
                                                   neither=1,nonunique=2))


class GilanTests(unittest.TestCase):
    def setUp(self):
        self.names = ["a", "b", "c", "d", "e", "f", "g h", "i"]
        self.early = [(v, str(i)) for i, v in enumerate(["a", "b", "c", "d", "i j"])]
        self.later = self.early[:-1] + [("ij", "4"), ("e", "5"), ("f", "6"), ("gh", "7")]
        self.later += [("other", str(i)) for i in range(8, 102)]

    def test_prefix_is_separate_and_spacing_is_immaterial(self):
        result = compare_gilan(self.names, self.early, self.later)
        self.assertEqual(result, dict(both=4, new_exact=2, new_space=1, prefix_only=1))

    def test_new_name_with_old_number_fails(self):
        self.later[5] = ("e", "0")
        self.later.append(("other", "5"))
        with self.assertRaisesRegex(ValueError, "Check new entry"):
            compare_gilan(self.names, self.early, self.later)

    def test_second_new_match_for_same_name_fails(self):
        self.later.append(("gh", "7"))
        with self.assertRaisesRegex(ValueError, "Check new entry"):
            compare_gilan(self.names, self.early, self.later)


if __name__ == "__main__":
    unittest.main()
