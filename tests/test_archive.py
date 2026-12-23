"""Small exact fixtures and error cases for the archive calculations."""
import csv
from fractions import Fraction as F
from itertools import permutations
from pathlib import Path
import unittest

import reproduce
from secondary import holm, tail


class TestStudy(unittest.TestCase):
    def setUp(self):
        source = Path(__file__).resolve().parents[1] / "data" / "study_o.csv"
        with source.open(encoding="ascii", newline="") as f:
            self.rows = list(csv.DictReader(f))

    def test_threshold_strict(self):
        self.assertLess(tail(32), F(1, 40))
        self.assertGreater(tail(31), F(1, 40))
        self.assertEqual(tail(44), F(213053, 2**48))
        with self.assertRaises(ValueError):
            tail(49)

    def test_holm_ties_and_monotonicity(self):
        p = dict(a=F(1, 1000), b=F(1, 1000), c=F(1, 5), d=F(1, 4))
        self.assertEqual(holm(p), dict(a=F(1, 250), b=F(1, 250), c=F(2, 5), d=F(2, 5)))

    def test_identifiers_and_linkage(self):
        self.assertEqual(len({row["cold_T"] for row in self.rows}), 48)
        self.rows[1]["block"] = self.rows[0]["block"]
        with self.assertRaises(AssertionError):
            reproduce.study(self.rows)

    def test_inconsistent_verdict(self):
        self.rows[0]["full_pass"] = "0"
        with self.assertRaises(AssertionError):
            reproduce.study(self.rows)

    def test_missing_parent(self):
        self.rows[3]["T_lost"] = "0"
        with self.assertRaises(AssertionError):
            reproduce.study(self.rows)

    def test_matching_against_permutations(self):
        # Include disjoint supports, interleaving and a nonmonotone original order.
        for x, y in [([1, 2], [3, 4]), ([2, 4, 6], [1, 3, 5]),
                     ([5, 2, 8, 4], [3, 6, 7, 1])]:
            brute = {sum(a > b for a, b in zip(x, z)) for z in permutations(y)}
            self.assertEqual(reproduce.win_support(list(zip(x, y))), brute)
