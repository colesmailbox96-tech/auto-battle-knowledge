"""Evaluate two archived hit sequences and exact fixed-horizon boon scenarios."""
from fractions import Fraction as F
from itertools import product
import json
from math import comb
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
OPEN = (F(4), F(4, 5), F(4, 5), F(4, 5))


def mark_hit(prior):
    return 1 + F(min(prior, 20), 5)


def mark_total(hits):
    """Sum 1 + 0.2 * prior landed hits, clipped at +400%."""
    m = min(hits, 21)
    return F(m) + F(m * (m - 1), 10) + 5 * (hits - m)


def opening_total(slots):
    return sum(OPEN[:slots], F(0)) + max(0, slots - 4)


def outcomes(n, p):
    """Expected multiples of one normal hit. First two Smash models count strikes."""
    if n < 0 or not 0 <= p <= 1:
        raise ValueError("invalid strike count or probability")
    distribution = [comb(n, k) * p**k * (1-p)**(n-k) for k in range(n+1)]
    assert sum(distribution) == 1
    mark = sum(w * mark_total(k) for k, w in enumerate(distribution))
    if n <= 21:
        assert mark == n*p + F(n*(n-1), 10)*p*p
    return {
        "mark": mark,
        "smash_attempts": p * opening_total(n),
        "smash_landed": sum(w * opening_total(k) for k, w in enumerate(distribution)),
        "smash_paired_actions": 2 * p * opening_total(n//2) if n % 2 == 0 else None
    }


def compare_fit(row, factor):
    values = row["normal_damage"]
    x = [factor(i + row["first_prior_hits"]) for i in range(len(values))]
    scale = sum(y*k for y, k in zip(values[:3], x[:3])) / sum(k*k for k in x[:3])
    errors = [abs(scale*k-y) for y,k in zip(values[3:], x[3:])]
    return {"base": round(float(scale), 4),
            "predicted_remaining": [round(float(scale*k), 3) for k in x[3:]],
            "mean_abs_error": round(float(sum(errors)/len(errors)), 4),
            "max_abs_error": round(float(max(errors)), 4)}


def verify():
    """Use a second calculation that walks each hit/miss pattern explicitly."""
    for k in range(0, 51):
        assert mark_total(k) == sum(mark_hit(j) for j in range(k))
    assert mark_hit(20) == mark_hit(21) == 5
    assert mark_total(5) == 7 and opening_total(5) == F(37, 5)
    assert mark_total(6) == 9 and opening_total(6) == F(42, 5)
    for p in (F(0), F(3,4), F(1)):
        for n in range(0, 9):
            m = a = l = paired = F(0)
            for pattern in product((0,1), repeat=n):
                prob = p**sum(pattern)*(1-p)**(n-sum(pattern))
                prior = 0
                for index, landed in enumerate(pattern):
                    if landed:
                        m += prob * mark_hit(prior)
                        a += prob * (OPEN[index] if index < 4 else 1)
                        l += prob * (OPEN[prior] if prior < 4 else 1)
                        paired += prob * (OPEN[index//2] if index//2 < 4 else 1)
                        prior += 1
            ev = outcomes(n, p)
            assert (m, a, l) == (ev["mark"],ev["smash_attempts"],ev["smash_landed"])
            if n%2 == 0:
                assert paired == ev["smash_paired_actions"]


def report():
    verify()
    inputs = json.loads((ROOT/"research/mark-observations.json").read_text())
    fits = {row["enemy"]: {name: compare_fit(row, factor) for name, factor in (
        ("fixed_increment", mark_hit), ("compounding", lambda j: F(6,5)**j))}
        for row in inputs["series"]}
    crossings, examples = [], []
    for p in (F(1,2), F(3,4), F(9,10), F(19,20), F(1)):
        first = {"hit_probability":float(p)}
        for n in range(1, 61):
            ev = outcomes(n, p)
            for key in ("smash_attempts","smash_landed","smash_paired_actions"):
                if ev[key] is not None and ev["mark"] > ev[key]:
                    first.setdefault(key, n)
            if p in (F(3,4), F(1)) and n <= 10:
                examples.append({"hit_probability":float(p),"attempts":n,**{
                    k: round(float(v),6) if v is not None else None for k,v in ev.items()}})
            if len(first)==4 and n>=10:
                break
        crossings.append(first)
    return {
        "classification":"mathematical_inference",
        "metric":"Expected raw total in multiples of an unmodified normal hit over a fixed number of attempts",
        "assumptions":["One surviving target, no target switches, identical independent hit chances and equal base damage.",
                       "Misses preserve Mark. No other multipliers, crits, defense, overkill, or secondary effects.",
                       "Alternative Smash counters are hypotheses. The paired scenario assumes both strikes inherit the action multiplier."],
        "fit_design":"Retrospective. Estimate a separate base from the first three normal values in each trace via least squares. Report errors on the rest.",
        "fits":fits, "first_attempt_count_with_mark_strictly_ahead":crossings, "examples":examples
    }


if __name__ == "__main__":
    result = report()
    target = ROOT/"research/boon-results.json"
    if sys.argv[1:] == ["--check"]:
        assert json.loads(target.read_text()) == result
        print("Historical fits, exact expectations, enumerated outcomes and saved results match.")
    elif sys.argv[1:]:
        raise SystemExit("Use --check to validate the saved results or run without arguments to print them.")
    else:
        print(json.dumps(result, ensure_ascii=False, indent=2))
