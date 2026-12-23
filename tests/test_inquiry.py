"""Independent finite checks for S23 and the opening calculation of S28."""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
import unittest

import restart
import stopping


def services(bits):
    """Set the four free signs of an odd function, then fill in their negatives."""
    positive = dict(zip([(1,) + x for x in product((1, -1), repeat=2)], bits))
    return {**positive, **{tuple(-z for z in x): -v for x, v in positive.items()}}


def majority(x):
    return 1 if sum(x) > 0 else -1


def advance(rule, position):
    def conditional(x):
        return sum(F(3 if y[position] == majority(x) else 1, 16) * v
                   for y, v in rule.items())
    return services([conditional(x) for x in rule if x[0] == 1])


class TestInquiry(unittest.TestCase):
    def test_stopping_boundary(self):
        self.assertEqual(F(stopping.adaptive(487)["net_exact"]), 0)
        result = stopping.adaptive(488)
        self.assertEqual(result["threshold"], 8)
        self.assertEqual(F(result["net_exact"]), F(320443843, 1220946952448))

    def test_odd_rules(self):
        axes = []
        for bits in product((-1, 1), repeat=4):
            rule = services(bits)
            coefficients = []
            for j in (1, 2):
                axis = sum(F(v * x[j], 8) for x, v in rule.items())
                coefficients.append(axis)
                first = advance(rule, j)
                for table, denominator in [(first, 8), (advance(first, j), 32)]:
                    score = sum((F(1, 2) + majority(x) * v / 4) / 8 for x, v in table.items())
                    self.assertEqual(score, F(1, 2) + axis / denominator)
            axes.append(coefficients)
        for p in (0, F(1, 2), 1):
            self.assertEqual(max(p * u + (1 - p) * v for u, v in axes), max(p, 1 - p))

    def test_purchase_under_unknown_law(self):
        # Enumerate observation likelihoods directly and solve the posterior tree.
        laws = restart.LAWS
        likelihood = {}
        for record in product((-1, 1), repeat=5):
            probs = tuple(F(all(record[i] == sign * record[i - lag] for i in range(lag, 5)),
                            2**lag) for lag, sign in laws)
            if any(probs):
                likelihood[record] = probs
        agree = [sum(v[i] for x, v in likelihood.items() if x[0] == x[1])
                 for i in range(len(laws))]
        price = F(1, 50)

        @lru_cache(None)
        def solve(belief):
            p = sum(w * a for w, a in zip(belief, agree))
            stop = p * (1 - p)
            oracle = sum(w * a * (1 - a) for w, a in zip(belief, agree))
            if stop - oracle <= price:
                return stop, F(0), 0
            outcomes = Counter()
            for v in likelihood.values():
                joint = tuple(a * b for a, b in zip(v, belief))
                mass = sum(joint)
                if mass:
                    outcomes[tuple(z / mass for z in joint)] += mass
            self.assertEqual(sum(outcomes.values()), 1)
            risk, count, depth = price, F(1), 0
            for next_belief, mass in outcomes.items():
                cost, steps, longest = solve(next_belief)
                risk += mass * cost
                count += mass * steps
                depth = max(depth, longest + 1)
            return (risk, count, depth) if risk < stop else (stop, F(0), 0)

        self.assertEqual(solve((F(1, 6),) * 6), (F(38081, 175200), F(97, 48), 3))
