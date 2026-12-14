#!/usr/bin/env python3
import random
import sys
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "2\n1 1\n60 80\n"


def formula(m, k):
    return 1.0 / ((m + 1) * k + 1)


def exact_valid(m, k):
    bad = k
    good = m * k + 1
    ways = [[0] * (good + 1) for _ in range(bad + 1)]
    ways[0][0] = 1
    for b in range(bad + 1):
        for g in range(good + 1):
            count = ways[b][g]
            if not count:
                continue
            if b < bad and g - m * (b + 1) > 0:
                ways[b + 1][g] += count
            if g < good:
                ways[b][g + 1] += count
    return ways[bad][good]


for check_m in range(1, 6):
    for check_k in range(1, 5):
        n = (check_m + 1) * check_k + 1
        assert exact_valid(check_m, check_k) * n == comb(n, check_k), (check_m, check_k)


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for index in range(1, int(tokens[0]) + 1):
        m = int(tokens[position])
        k = int(tokens[position + 1])
        position += 2
        lines.append(f"Case #{index}: {formula(m, k):.8f}")
    return "".join(line + "\n" for line in lines)


assert oracle(SAMPLE) == "Case #1: 0.33333333\nCase #2: 0.00020488\n"


def document(cases):
    text = f"{len(cases)}\n"
    for m, k in cases:
        text += f"{m} {k}\n"
    return text


MAX_T = 100000
MAX_INPUT = document([[1000, 1000]] * MAX_T)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[1000, 999]] * MAX_T)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("MARIO2", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[1, 1]]),
    document([[1, 2]]),
    document([[1000, 1]]),
    document([[2, 1]]),
])
suite.add_many("03_boundary", [
    document([[1, 1000]]),
    document([[1000, 1000]]),
    document([[1000, 999]]),
    document([[999, 1000]]),
])
suite.add_many("04_structured", [
    document([(value, value) for value in (1, 2, 3, 4, 5)]),
    document([(6 - value, value) for value in range(1, 6)]),
    document([[7, 7]] * 8),
    document([(1, value) for value in range(1, 6)] + [(value, 1) for value in range(1, 6)]),
])
suite.add_many("05_adversarial", [
    document([[1, 1], [4, 1], [5, 1], [9, 1], [999, 1]]),
    document([[2, 2], [4, 2], [499, 2], [9, 100], [99, 10]]),
    document([[999, 1000], [19, 50], [1, 500], [3, 250]]),
])
suite.random_cases(lambda rng, count: document(
    [(rng.randint(1, 1000), rng.randint(1, 1000)) for _ in range(rng.randint(1, 40))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [(m, k) for m in range(1, 5) for k in range(1, 5)]
    for index in range(0, len(cases), 8):
        yield f"g{index:03d}", document(cases[index:index + 8])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "max_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 1  1 \n 60\t80 \n",
    "2\r\n1000 1000\r\n1 1\r\n",
])
suite.add_many("11_state", [
    document([[1, 2], [1, 2]]),
    document([[1, 2], [2, 1], [1, 2]]),
])
suite.add_many("12_numeric", [
    document([[1000, 1000], [1, 1000], [1000, 1]]),
    document([[1, 1], [1000, 1000]]),
    document([[1000, 500], [500, 1000]]),
])
suite.add("13_long_run", "half_million", document([[500, 500]] * 50000))
suite.add("14_extreme", "alternating_maxima",
          document([[1000, 1], [1, 1000]] * 50000))
suite.add("15_envelope", "no_final_newline", "1\n1 1", raw=True)
suite.add_many("15_envelope", [
    "1\n1\t1\n",
    "1\n01 001\n",
])
suite.add("18_precision", "exact_halves", document([
    [510, 1], [72, 7], [6, 73],
    [340, 3], [92, 11], [32, 31],
    [255, 1], [15, 16], [127, 1], [63, 1], [88, 23], [22, 89],
]))
suite.skip("16_recursion", "the solution is closed form arithmetic with no recursion")
suite.skip("17_memory", "only one integer pair is kept, the solution uses O(1) space")
suite.skip("19_collision", "no hashing or keyed containers are used anywhere")
suite.skip("20_heuristic_trap", "the survival probability is an exact closed form with no choice to trap")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
