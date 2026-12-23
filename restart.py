"""Exact shared-outcome forecast comparison in Section 5.1 (S22 and S23).

Generate independent starts under a common hidden law. The experimenter uses
the law to weight paths. The two forecasts only receive the observed records.
"""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product

LAWS = tuple(product((1, 2, 3), (-1, 1)))


def records(lag, sign):
    for start in product((-1, 1), repeat=lag):
        seq = list(start)
        while len(seq) < 12:
            seq.append(sign * seq[-lag])
        # Every possible period divides 12. One full period determines the future.
        yield tuple(seq[:5]), tuple(seq)


def trials():
    for law in LAWS:
        panel = [x for x, _ in records(*law)]
        weight = F(1, len(LAWS) * len(panel)**3)
        for a, b, c in product(panel, repeat=3):
            yield weight, law, a, b, int(c[0] == c[1])


def evaluate():
    continuations = defaultdict(set)
    four = defaultdict(set)
    for law in LAWS:
        for rec, path in records(*law):
            continuations[rec].add(path)
            four[rec[:4]].add(rec[4])
    assert all(len(paths) == 1 for paths in continuations.values())
    assert four[1, 1, -1, -1] == {-1, 1}

    # Aggregate exact joint masses first. There is no fitted parameter.
    outcomes = defaultdict(Counter)
    laws = defaultdict(Counter)
    oracle = defaultdict(Counter)
    for w, law, a, b, y in trials():
        for key in ((a,), (a, b)):
            outcomes[key][y] += w
            laws[key][law] += w
        oracle[law][y] += w
    forecast = {k: v[1] / sum(v.values()) for k, v in outcomes.items()}
    assert forecast[((1,)*5,)] == F(11, 14)
    assert [sum(max(v.values()) for k, v in laws.items() if len(k) == r)
            for r in (1, 2)] == [F(3, 4), F(43, 48)]
    assert [sum(max(v.values()) for k, v in outcomes.items() if len(k) == r)
            for r in (1, 2)] == [F(2, 3)] * 2
    assert sum(max(v.values()) for v in oracle.values()) == F(2, 3)

    first = second = baseline = F(0)
    signs = Counter()
    for w, law, a, b, y in trials():
        p1, p2 = forecast[a,], forecast[a, b]
        d1, d2 = (y - p1)**2, (y - p2)**2
        first += w * d1
        second += w * d2
        baseline += w * (y - oracle[law][1] / sum(oracle[law].values()))**2
        signs[(d1 > d2) - (d1 < d2)] += w
    assert sum(signs.values()) == 1 and min(signs[-1], signs[1]) > 0
    assert first == F(17, 84) and second == F(47, 252)
    assert first - baseline == F(1, 28) and first - second == F(1, 63)
    return first, second, signs


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions for these checks.")
    first, second, signs = evaluate()
    print("Squared loss with one and two records:", first, second)
    print("Expected paired gain:", first - second)
    print("Positive, zero and negative probability:", *(signs[i] for i in (1, 0, -1)))

