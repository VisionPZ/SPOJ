#!/usr/bin/env python3
import random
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

SAMPLE = "4\n2 0\n2 1\n3 3\n3 2\n"


def formula(n, m):
    return (1 << (n + 1)) - (1 << (m + 1))


def exact_expectation(n):
    a = [Fraction(0)] * (n + 1)
    b = [Fraction(0)] * (n + 1)
    for k in range(n - 1, -1, -1):
        a[k] = 1 + a[k + 1] / 2
        b[k] = (b[k + 1] + 1) / 2
    e0 = a[0] / (1 - b[0])
    return [a[k] + b[k] * e0 for k in range(n + 1)]


for size in range(1, 9):
    solved = exact_expectation(size)
    for start in range(size + 1):
        assert solved[start] == formula(size, start), (size, start)


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        n = int(tokens[position])
        m = int(tokens[position + 1])
        position += 2
        lines.append(f"{formula(n, m)}.00")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "6.00\n4.00\n0.00\n8.00\n"


def document(cases):
    text = f"{len(cases)}\n"
    for n, m in cases:
        text += f"{n} {m}\n"
    return text


MAX_INPUT = document([(1000, 1000)] * 100)
MAX_OUTPUT_INPUT = document([(1000, 0)] * 100)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT_INPUT)

suite = Suite("COINTOSS", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 0)]),
    document([(1, 1)]),
    document([(2, 0)]),
    document([(2, 1), (2, 2)]),
])
suite.add_many("03_boundary", [
    document([(1000, 0)]),
    document([(1000, 1000)]),
    document([(1000, 999)]),
    document([(1, 0), (1, 1), (2, 0), (2, 2)]),
])
suite.add_many("04_structured", [
    document([(n, n) for n in range(1, 21)]),
    document([(n, 0) for n in range(1, 21)]),
    document([(n, 0) for n in range(20, 0, -1)]),
    document([(n, n // 2) for n in range(1, 21)]),
    document([(n, n % 2) for n in range(1, 21)]),
    document([(500, 250)] * 10),
])
suite.add_many("05_adversarial", [
    document([(1000, 0)] * 99 + [(999, 0)]),
    document([(1000, 999)] * 100),
    document([(1000, 500)] * 100),
])

suite.random_cases(lambda rng, count: document(
    [(lambda n: (n, rng.randint(0, n)))(rng.randint(1, 1000))
     for _ in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [(n, m) for n in range(1, 9) for m in range(0, n + 1)]
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_long_pairs", MAX_INPUT,
          expected=oracle(MAX_INPUT))
suite.add("09_max_output", "hundred_big_answers", MAX_OUTPUT_INPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 4 \n 2  0 \n 2 1 \n 3 3 \n 3 2 \n",
    "4\r\n2 0\r\n2 1\r\n3 3\r\n3 2\r\n",
])
suite.add_many("11_state", [
    document([(5, 2), (5, 2)]),
    document([(7, 3), (3, 1)]),
    document([(999, 0), (999, 0), (999, 0)]),
])
suite.add_many("12_numeric", [
    document([(1000, 0), (1000, 1000)]),
    document([(999, 998)]),
    document([(1000, 998)]),
])
suite.add("13_long_run", "all_m_short", document([(1000, k) for k in range(100)]))
suite.add("14_extreme", "alternating_full",
          document([(1000, 1000 if k % 2 == 0 else 0) for k in range(100)]))
suite.add("15_envelope", "no_final_newline", "1\n2 1", raw=True)
suite.add("15_envelope", "tabs", "1\n2\t1\n")
suite.add("15_envelope", "leading_zeros", "2\n0002 0000\n0003 0001\n")
suite.add("15_envelope", "trailing_spaces", "1\n2 1 \n")
suite.skip("16_recursion",
           "the expectation is a closed form, with no recursion in the solution")
suite.skip("17_memory",
           "the whole state is at most 34 base-10^9 limbs, far under any limit")
suite.skip("18_precision",
           "the answer is an exact integer, printed with a fixed .00 suffix")
suite.skip("19_collision",
           "no hashing or keyed lookup is used anywhere in the arithmetic")
suite.skip("20_heuristic_trap",
           "the closed form is exact, so no heuristic choice exists to trap")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
