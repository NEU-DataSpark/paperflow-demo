#!/usr/bin/env python3
"""Run the associativity experiment for one number domain.

Draw random triples (a, b, c) from the domain, compute (a+b)+c and a+(b+c) with exact
arithmetic, and compare the two results exactly (no tolerance).

    python3 tools/generate.py collect --domain integer --out data/D-001
    python3 tools/generate.py derive  --domain integer --out data/D-001
    python3 tools/generate.py deviation --domain float64 --source data/D-005 --out data/D-006
    python3 tools/generate.py collect --domain sat8 --out data/D-007

`collect` writes raw/triples.csv, `derive` writes derived/summary.csv from it.
`deviation` is a second study of the same raw triples: it reads the triples of another dataset (`--source`)
and writes derived/summary.csv with how large the differences are, as defined in rules/deviation.yaml.
Parameters (sample size, seed) come from rules/equality.yaml, except for `sat8`, whose sample size,
seed and range come from rules/saturation.yaml.
"""
import argparse
import csv
import random
from decimal import Decimal, getcontext
from fractions import Fraction
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DOMAINS = ["integer", "decimal", "complex", "real", "float64"]
EXTRA = ["sat8"]  # domains with their own rule (rules/saturation.yaml), not part of the equality rule
getcontext().prec = 60


def frac(f):
    return str(f.numerator) if f.denominator == 1 else f"{f.numerator}/{f.denominator}"


def rand_frac(rng):
    return Fraction(rng.randint(-1000, 1000), rng.randint(1, 12))


# Each domain: draw(rng) -> value, add(x, y) -> value, show(x) -> str
def d_integer():
    return (lambda rng: rng.randint(-1_000_000, 1_000_000), lambda x, y: x + y, str)


def d_decimal():
    draw = lambda rng: Decimal(rng.randint(-10**9, 10**9)).scaleb(-6)
    return (draw, lambda x, y: x + y, lambda x: format(x, "f"))


def d_complex():
    draw = lambda rng: (rand_frac(rng), rand_frac(rng))  # re + im*i, rational parts
    add = lambda x, y: (x[0] + y[0], x[1] + y[1])
    show = lambda x: f"({frac(x[0])})+({frac(x[1])})i"
    return (draw, add, show)


def d_real():
    draw = lambda rng: (rand_frac(rng), rand_frac(rng))  # a + b*sqrt(2), rational a, b
    add = lambda x, y: (x[0] + y[0], x[1] + y[1])
    show = lambda x: f"({frac(x[0])})+({frac(x[1])})*sqrt2"
    return (draw, add, show)


def d_float64():
    # Control: the same six-digit decimals as the decimal domain, but held as IEEE 754 doubles.
    draw = lambda rng: float(Decimal(rng.randint(-10**9, 10**9)).scaleb(-6))
    return (draw, lambda x, y: x + y, repr)


def load_rule(name):
    return yaml.safe_load((ROOT / "rules" / f"{name}.yaml").read_text(encoding="utf-8"))["params"]


def d_sat8():
    # Saturating addition (rules/saturation.yaml): the exact sum clamped to [min, max].
    p = load_rule("saturation")
    lo, hi = p["min"], p["max"]
    return (lambda rng: rng.randint(lo, hi), lambda x, y: max(lo, min(hi, x + y)), str)


FACTORY = {"integer": d_integer, "decimal": d_decimal, "complex": d_complex, "real": d_real,
           "float64": d_float64, "sat8": d_sat8}


def sample(domain):
    """Sample size and seed of one domain."""
    if domain == "sat8":
        p = load_rule("saturation")
        return p["triples"], p["seed"]
    p = load_rule("equality")
    return p["triples_per_domain"], p["seed_base"] + DOMAINS.index(domain)


def collect(domain, out):
    n, seed = sample(domain)
    draw, add, show = FACTORY[domain]()
    rng = random.Random(seed)
    rows = []
    for i in range(1, n + 1):
        a, b, c = draw(rng), draw(rng), draw(rng)
        lhs, rhs = add(add(a, b), c), add(a, add(b, c))
        rows.append([f"{domain}-{i:05d}", show(a), show(b), show(c), show(lhs), show(rhs),
                     "true" if lhs == rhs else "false"])
    path = Path(out) / "raw" / "triples.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["id", "a", "b", "c", "lhs", "rhs", "equal"])
        w.writerows(rows)


def derive(domain, out):
    rows = list(csv.DictReader(open(Path(out) / "raw" / "triples.csv", encoding="utf-8")))
    n = len(rows)
    violations = sum(1 for r in rows if r["equal"] != "true")
    path = Path(out) / "derived" / "summary.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["domain", "n", "violations", "violation_rate"])
        w.writerow([domain, n, violations, f"{violations / n:.6f}".rstrip("0").rstrip(".") if violations else "0"])


def deviation(domain, source, out):
    """How large the differences are. Only for the float64 control, where the operands are plain numbers.

    abs_diff is |lhs - rhs|; rel_diff is abs_diff divided by the largest operand magnitude (rules/deviation.yaml).
    """
    rows = list(csv.DictReader(open(Path(source) / "raw" / "triples.csv", encoding="utf-8")))
    abs_diffs, rel_diffs = [], []
    for r in rows:
        a, b, c = float(r["a"]), float(r["b"]), float(r["c"])
        diff = abs(float(r["lhs"]) - float(r["rhs"]))
        abs_diffs.append(diff)
        rel_diffs.append(diff / max(abs(a), abs(b), abs(c)))
    differing = sum(1 for d in abs_diffs if d > 0)
    path = Path(out) / "derived" / "summary.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["domain", "n", "differing", "max_abs_diff", "max_rel_diff"])
        w.writerow([domain, len(rows), differing, f"{max(abs_diffs):.3e}", f"{max(rel_diffs):.3e}"])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["collect", "derive", "deviation"])
    ap.add_argument("--domain", required=True, choices=DOMAINS + EXTRA)
    ap.add_argument("--out", required=True)
    ap.add_argument("--source", help="dataset whose raw triples `deviation` reads")
    a = ap.parse_args()
    if a.step == "deviation":
        deviation(a.domain, a.source, a.out)
    else:
        (collect if a.step == "collect" else derive)(a.domain, a.out)
