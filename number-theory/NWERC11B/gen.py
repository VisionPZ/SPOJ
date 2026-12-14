#!/usr/bin/env python3
import math
import random
import re
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "3\n1/2\n2/5\n7/3\n"


def descent(a, b, cap=200000):
    steps = []
    while a != b:
        if a > b:
            steps.append("R")
            a, b = b, a - b
        else:
            steps.append("L")
            a, b = b - a, a
        if len(steps) > cap:
            raise ValueError(f"path longer than {cap}")
    return "".join(steps)


def tree_paths(depth):
    paths = {}
    level = [((1, 0, 0, 1), "")]
    for _ in range(depth):
        nxt = []
        for (p, q, r, s), path in level:
            paths[Fraction(p + q, r + s)] = path
            nxt.append(((q, p + q, s, r + s), path + "L"))
            nxt.append(((p + q, p, r + s, r), path + "R"))
        level = nxt
    return paths


for value, path in tree_paths(6).items():
    assert descent(value.numerator, value.denominator) == path, (value, path)


def oracle(text):
    header = re.match(r"\s*(\d+)", text)
    assert header, text
    found = [(int(a), int(b)) for a, b in re.findall(r"(\d+)\s*/\s*(\d+)", text)]
    assert len(found) == int(header.group(1)), (header.group(1), len(found))
    return "\n".join(descent(a, b) for a, b in found) + "\n"


assert oracle(SAMPLE) == "L\nLRR\nRLLR\n"


def document(cases):
    return f"{len(cases)}\n" + "".join(f"{a}/{b}\n" for a, b in cases)


def legal(pairs):
    return [(a, b) for a, b in pairs
            if math.gcd(a, b) == 1 and not (a == 1 and b == 1)]


FIB = [0, 1]
while FIB[-1] <= 10 ** 9:
    FIB.append(FIB[-1] + FIB[-2])
BIG_PAIRS = [(FIB[k], FIB[k - 1]) for k in range(44, 34, -1)]
MAX_INPUT = document([BIG_PAIRS[index % len(BIG_PAIRS)] for index in range(100)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

LONG_PAIRS = [(q * (10001 - q) + 1, 10001 - q) for q in range(1, 101)]
assert all(len(descent(a, b)) == 10000 for a, b in LONG_PAIRS)
MAX_OUTPUT = document(LONG_PAIRS)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("NWERC11B", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "1\n1/2\n",
    "1\n2/1\n",
    "1\n1/3\n",
    "1\n3/1\n",
    "1\n2/3\n",
    "1\n3/2\n",
])
suite.add_many("03_boundary", [
    document([(1, 10001)]),
    document([(10001, 1)]),
    document([(1, 10000)]),
    document([(701408733, 433494437)]),
    document([(433494437, 701408733)]),
])
suite.add_many("04_structured", [
    document([(1, 2), (2, 1), (1, 2), (2, 1)]),
    document([(2, 5), (5, 2), (2, 5), (3, 2), (2, 3)]),
    document(legal([(a, b) for a in range(1, 5) for b in range(1, 5)])),
])
suite.add_many("05_adversarial", [
    document([(10000, 3)]),
    document([(3, 10000)]),
    document([(9999, 1), (1, 9999), (9999, 2), (2, 9999)]),
])
suite.random_cases(lambda rng, count: document(legal(
    [(rng.randint(1, 60), rng.randint(1, 60)) for _ in range(count)])),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    pairs = legal([(a, b) for a in range(1, 8) for b in range(1, 8)])
    for index in range(0, len(pairs), 10):
        yield f"g{index:03d}", document(pairs[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_large", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_longest", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "3\n1 / 2\n2 / 5\n7 / 3\n",
    "3\r\n1/2\r\n2/5\r\n7/3\r\n",
    "3\n 1/2 \n\t2/5\t\n7/3\n",
    "3 1/2 2/5 7/3\n",
    "3\n01/02\n02/05\n07/03\n",
])
suite.add("10_format", "no_final_newline", "3\n1/2\n2/5\n7/3", raw=True)
suite.add_many("11_state", [
    document([(2, 5), (2, 5)]),
    document([(2, 5), (5, 2)]),
    document([(7, 3), (3, 7)] * 25),
])
suite.add_many("12_numeric", [
    document([(701408733, 433494437), (433494437, 701408733), (10001, 9999)]),
    document([(9999, 10001), (10000, 9999), (9999, 10000)]),
])
suite.add_many("13_long_run", [
    document([(2, 5)] * 100),
    document([(1, 101)] * 100),
])
suite.add("14_extreme", "mixed_maxima",
          document(LONG_PAIRS[:50] + BIG_PAIRS[:5] * 10))
suite.add_many("15_envelope", [
    "2\n1/2\t2/5\n",
    "2\n  1/2  \n  2/5  \n",
    "2\r\n1/2\r\n2/5\r\n",
    "2\n1/2\n2/5",
])
suite.skip("16_recursion", "the descent is an iterative loop, so there is no recursion depth to exercise")
suite.skip("17_memory", "the solution stores only two integers and a small output buffer")
suite.skip("18_precision", "all arithmetic is exact integer subtraction with no rounding")
suite.skip("19_collision", "no hashing or keyed lookup is used anywhere")
suite.add_many("20_heuristic_trap", [
    document([(7, 3)]),
    document([(5, 2)]),
    document([(7, 3), (5, 2), (8, 3)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
