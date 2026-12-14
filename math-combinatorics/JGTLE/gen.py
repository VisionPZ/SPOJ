#!/usr/bin/env python3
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

SAMPLE = "3\n1 4 3\n3 4 2\n143 342 777\n"
SAMPLE_EXPECTED = "Case 1: 60\nCase 2: 90\nCase 3: 2535110464887\n"


def formula(a, b, c):
    return a * (b * (b + 1) // 2) * (c * (c + 1) // 2)


def brute(a, b, c):
    result = 0
    for _ in range(a):
        for j in range(1, b + 1):
            for k in range(1, c + 1):
                result += j * k
    return result


for trial in range(200):
    generator = random.Random(5300 + trial)
    a = generator.randint(1, 4)
    b = generator.randint(1, 6)
    c = generator.randint(1, 6)
    assert formula(a, b, c) == brute(a, b, c), (a, b, c)


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for case in range(1, int(tokens[0]) + 1):
        a = int(tokens[position])
        b = int(tokens[position + 1])
        c = int(tokens[position + 2])
        position += 3
        lines.append(f"Case {case}: {formula(a, b, c)}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == SAMPLE_EXPECTED


def document(cases):
    text = f"{len(cases)}\n"
    for a, b, c in cases:
        text += f"{a} {b} {c}\n"
    return text


generator = random.Random(20261214)
MAX_CASES = [(30, 100000, 10000)] * 1000
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
NEAR_MAX_OUTPUT = document(MAX_CASES[:-1] + [(30, 99999, 9999)])
NEAR_MAX_OUTPUT_EXPECTED = oracle(NEAR_MAX_OUTPUT)
assert len(MAX_INPUT_EXPECTED) >= len(NEAR_MAX_OUTPUT_EXPECTED)

suite = Suite("JGTLE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_INPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1, 1)]),
    document([(1, 1, 2)]),
    document([(1, 2, 1)]),
    document([(2, 1, 1)]),
    document([(1, 1, 1), (1, 1, 2)]),
])
suite.add_many("03_boundary", [
    document([(30, 1, 1)]),
    document([(1, 100000, 1)]),
    document([(1, 1, 10000)]),
    document([(1, 100000, 10000)]),
    document([(30, 100000, 1)]),
])
suite.add_many("04_structured", [
    document([(index % 30 + 1, index % 100000 + 1, index % 10000 + 1) for index in range(500)]),
    document([(index % 30 + 1, index % 100000 + 1, index % 10000 + 1) for index in range(499, -1, -1)]),
    document([(7, 7, 7)] * 100),
    document([(1, 100000, 1), (30, 1, 10000)] * 50),
])
suite.add("05_adversarial", "alternating_maxima",
          document([(30, 100000, 10000) if index % 2 == 0 else (29, 99999, 9999) for index in range(1000)]))
suite.random_cases(lambda rng, count: document(
    [(rng.randint(1, 30), rng.randint(1, 100000), rng.randint(1, 10000))
     for _ in range(rng.randint(1, count))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [(a, b, c) for a in range(1, 4) for b in range(1, 4) for c in range(1, 4)]
    for index in range(0, len(cases), 9):
        yield f"g{index:03d}", document(cases[index:index + 9])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thousand_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "near_max_output", NEAR_MAX_OUTPUT, expected=NEAR_MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n 1  2  3 \n",
    "1\r\n3\r\n1 2 3\r\n",
    "2\n\n1 2 3\n\n4 5 6\n",
])
suite.add_many("11_state", [
    document([(5, 6, 7), (5, 6, 7)]),
    document([(5, 6, 7), (7, 6, 5)]),
    document([(30, 100000, 10000)] * 3),
])
suite.add_many("12_numeric", [
    document([(30, 100000, 10000)]),
    document([(29, 100000, 10000), (30, 99999, 10000), (30, 100000, 9999)]),
    document([(30, 100000, 9999)]),
])
suite.add("13_long_run", "thousand_repeats", document([(2, 3, 4)] * 1000))
suite.add("14_extreme", "combined_maxima", document([(30, 100000, 10000), (1, 1, 1)]))
suite.add_many("15_envelope", [
    ("no_final_newline", "2\n1 2 3\n4 5 6", ""),
    ("tabs", "1\n4\t5\t6\n", ""),
    ("crlf", "2\r\n1 2 3\r\n4 5 6\r\n", ""),
    ("trailing_spaces", "1\n7 8 9   \n", ""),
])
suite.skip("16_recursion", "the statement has no recursion or call chain, only three nested loops")
suite.skip("17_memory", "no array is ever stored: one scalar per input value and one accumulator")
suite.skip("18_precision", "all arithmetic is exact integer math in signed 64-bit, no rounding")
suite.skip("19_collision", "no hashing or keyed container appears anywhere in the solution")
suite.skip("20_heuristic_trap", "the closed-form product of triangular sums is exact, with no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
