"""Study O, Section 2.4 and Table 6. Recompute the 18 gated tests."""
import csv
from fractions import Fraction as F
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parent
N = 48
ALPHA = F(1, 40)


def tail(wins, n=N):
    """Exact one-sided binomial test against a strict-win probability of 1/2."""
    if not 0 <= wins <= n:
        raise ValueError("Invalid strict-win count")
    return F(sum(comb(n, j) for j in range(wins, n + 1)), 2**n)


def holm(tails):
    """Step-down adjusted p-values over one family, including ties."""
    adjusted = {}
    running = F(0)
    for index, key in enumerate(sorted(tails, key=tails.get)):
        running = max(running, (len(tails) - index) * tails[key])
        adjusted[key] = min(running, F(1))
    return adjusted


def read(name):
    with (ROOT / "data" / name).open(encoding="ascii", newline="") as handle:
        return list(csv.DictReader(handle))


def main():
    if not __debug__:
        raise RuntimeError("Run without -O.")
    paired = read("study_o.csv")
    assert len(paired) == N
    primary = sum(int(r["full_pass"]) for r in paired)
    assert primary == 44 and tail(primary) <= ALPHA
    rows = read("secondary.csv")
    probs = {r["contrast"]: tail(int(r["above_margin"])) for r in rows}
    assert len(rows) == len(probs) == 18
    assert all(r["required"] in ("0", "1") for r in rows)
    required = {r["contrast"] for r in rows if r["required"] == "1"}
    assert len(required) == 10

    # These two comparisons also have both per-block arms in the public data.
    for r in rows:
        key = r["contrast"]
        if key in ("S-simple", "T-simple"):
            m = key[0]
            gains = [F(p["full_" + m]) - F(p["restricted_" + m]) for p in paired]
            assert sum(v > F(r["margin"]) for v in gains) == int(r["above_margin"])
            assert abs(sum(gains) / N - F(r["mean_gain"])) < F(1, 10**13)

    adjusted = holm(probs)
    passed = {k for k, p in adjusted.items() if p <= ALPHA}
    assert len(passed) == 11
    assert required - passed == {"S-simple", "T-simple", "T-oldwriter", "T-direct"}
    target = ROOT / "results"
    target.mkdir(exist_ok=True)
    with (target / "secondary.csv").open("w", newline="", encoding="ascii") as handle:
        out = csv.writer(handle, lineterminator="\n")
        out.writerow(["contrast", "p_exact", "holm_exact", "holm_decimal",
                      "passed", "required"])
        for key in sorted(probs):
            out.writerow([key, probs[key], adjusted[key], format(float(adjusted[key]), ".12g"),
                          int(key in passed), int(key in required)])
    print("Holm: 11/18 pass, including 6/10 required tests. Stronger criterion fails.")


if __name__ == "__main__":
    main()
