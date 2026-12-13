#!/usr/bin/env python3
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "4\n10 15 3 15\n10 15 3 20\n5 12 2 50\n5 12 2 7\n"


def formula(p0, p1, t, p):
    if p0 == p1:
        return 0.0
    return t * math.log(p / p0) / math.log(p1 / p0)


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for index in range(1, int(tokens[0]) + 1):
        p0, p1, t, p = (int(tokens[position + offset]) for offset in range(4))
        position += 4
        lines.append(f"Scenario #{index}: {formula(p0, p1, t, p):.2f}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == (
    "Scenario #1: 3.00\n"
    "Scenario #2: 5.13\n"
    "Scenario #3: 5.26\n"
    "Scenario #4: 0.77\n"
), oracle(SAMPLE)


def document(cases):
    text = f"{len(cases)}\n"
    for p0, p1, t, p in cases:
        text += f"{p0} {p1} {t} {p}\n"
    return text


MAX_INPUT = document([(100, 100, 100, 100)] * 100)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(99, 100, 100, 1)] * 100)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("VPL2_AA", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    document([(1, 1, 1, 1)]),
    document([(1, 2, 1, 1)]),
    document([(2, 1, 1, 2)]),
    document([(1, 100, 1, 100)]),
])

suite.add_many("03_boundary", [
    document([(1, 100, 100, 100), (100, 1, 100, 1)]),
    document([(1, 2, 100, 100), (2, 1, 100, 100)]),
    document([(100, 100, 100, 100), (1, 1, 100, 1)]),
    document([(99, 100, 100, 1), (100, 99, 100, 1)]),
])

suite.add_many("04_structured", [
    document([(1, 2, 1, 1), (2, 4, 1, 2), (4, 8, 1, 4), (8, 16, 1, 8)]),
    document([(8, 16, 1, 8), (4, 8, 1, 4), (2, 4, 1, 2), (1, 2, 1, 1)]),
    document([(5, 5, 5, 5), (7, 7, 7, 7)]),
    document([(10, 20, 3, 40), (10, 20, 3, 40), (10, 20, 3, 10)]),
    document([(1, 2, 2, 1), (2, 1, 2, 2), (1, 2, 2, 1), (2, 1, 2, 2)]),
])

suite.add_many("05_adversarial", [
    document([(99, 100, 100, 2), (100, 99, 100, 2)]),
    document([(1, 100, 100, 1), (100, 1, 100, 100)]),
    document([(1, 2, 100, 100), (2, 3, 100, 100)]),
    document([(50, 60, 100, 50), (50, 40, 100, 50)]),
    document([(10, 15, 3, 15)]),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        p0 = rng.randint(1, 100)
        p1 = rng.randint(1, 100)
        while p1 == p0:
            p1 = rng.randint(1, 100)
        cases.append((p0, p1, rng.randint(1, 100), rng.randint(1, 100)))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [(p0, p1, t, p)
             for p0 in (1, 2)
             for p1 in (2, 3)
             for t in (1, 2)
             for p in (1, 2, 4)]
    for index in range(0, len(cases), 8):
        yield f"g{index:03d}", document(cases[index:index + 8])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_longest", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2  3  1  2 \n",
    "2\n1 2 1 1\n\n1 2 1 2\n",
    "1\r\n2 3 1 2\r\n",
    "1\n\n\n2 3 1 2\n\n",
])
suite.add_many("11_state", [
    document([(10, 15, 3, 20), (10, 15, 3, 20), (20, 15, 3, 10)]),
    document([(20, 15, 3, 10), (10, 15, 3, 20), (20, 15, 3, 10)]),
    document([(3, 7, 11, 5), (3, 7, 11, 5)]),
])
suite.add_many("12_numeric", [
    document([(100, 100, 100, 100)]),
    document([(1, 100, 100, 100)]),
    document([(100, 1, 100, 1)]),
    document([(2, 100, 100, 2)]),
    document([(100, 2, 100, 100)]),
    document([(1, 2, 100, 100)]),
])
suite.add("13_long_run", "hundred_mixed", document(
    [(2, 3, 5, 4), (3, 2, 7, 3), (5, 8, 1, 6), (8, 5, 9, 7), (7, 9, 3, 8)] * 20))
suite.add("14_extreme", "combined_maxima", document(
    [(1, 100, 100, 100), (100, 1, 100, 1), (100, 99, 100, 1), (99, 100, 100, 1)] * 25))
suite.add("15_envelope", "no_final_newline", "1\n2 3 1 2", raw=True)
suite.add("15_envelope", "tabs", "1\n2\t3\t1\t2\n")
suite.add("15_envelope", "leading_zeros", "1\n002 003 01 002\n")
suite.add("15_envelope", "trailing_spaces", "1\n2 3 1 2   \n")
suite.add("15_envelope", "crlf_no_newline", "1\r\n2 3 1 2", raw=True)
suite.add("18_precision", "rounding_boundary", document(
    [(45, 58, 36, 51), (43, 72, 15, 91), (94, 41, 32, 20),
     (2, 29, 59, 15), (86, 81, 49, 28), (43, 72, 45, 91)]))
suite.skip("16_recursion", "no recursion: the answer is one closed-form logarithm")
suite.skip("17_memory", "constant memory: four integers and one double per case")
suite.skip("19_collision", "no hashing or keyed lookup anywhere in the formula")
suite.skip("20_heuristic_trap", "the growth law is exact, there is no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
