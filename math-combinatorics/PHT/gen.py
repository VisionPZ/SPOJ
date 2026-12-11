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

SAMPLE = "2\n15\n24\n"
MAX_N = 10**12
T_MAX = 100000


def formula(n):
    return max(math.isqrt(n + 1) - 1, 0)


def brute(n):
    level = 0
    used = 0
    while used + 2 * (level + 1) + 1 <= n:
        level += 1
        used += 2 * level + 1
    return level


for value in range(0, 5000):
    assert formula(value) == brute(value), value
assert formula(15) == 3
assert formula(24) == 4

for trial in range(200):
    generator = random.Random(9100 + trial)
    value = generator.randint(0, 10**7)
    assert formula(value) == brute(value), value


def oracle(text):
    tokens = text.split()
    lines = []
    for index in range(1, int(tokens[0]) + 1):
        lines.append(f"Case {index}: {formula(int(tokens[index]))}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "Case 1: 3\nCase 2: 4\n"


def document(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


generator = random.Random(20261210)
MAX_INPUT = document([MAX_N] * T_MAX)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([MAX_N - 1] * T_MAX)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("PHT", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([3]),
    document([4]),
])
suite.add_many("03_boundary", [
    document([MAX_N]),
    document([MAX_N - 1]),
    document([MAX_N - 2]),
    document([8]),
    document([9]),
])
suite.add_many("04_structured", [
    document(list(range(1, 1001))),
    document(list(range(1000, 0, -1))),
    document([MAX_N] * 1000),
    document([1, MAX_N] * 500),
])
suite.add_many("05_adversarial", [
    document([k * k - 1 for k in (1000, 999999, 1000000)]),
    document([k * k - 2 for k in (1000, 999999, 1000000)]),
    document([k * k for k in (1000, 999999, 1000000)]),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, MAX_N) for _ in range(rng.randint(1, 50))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(1, 201))
    for index in range(0, len(values), 50):
        yield f"g{index:03d}", document(values[index:index + 50])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_limits", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "full_output", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 15 \n 24 \n",
    "\n2\n\n15\n24\n\n",
])
suite.add_many("11_state", [
    document([5, 5, 5, 5]),
    document([10, 1, 10]),
])
suite.add_many("12_numeric", [
    document([2**31 - 1]),
    document([2**31]),
    document([2**31 + 1]),
    document([2**32 - 1]),
])
suite.add("13_long_run", "max_repeated", document([MAX_N - 2] * T_MAX))
suite.add("14_extreme", "alternating", document([MAX_N, 1] * (T_MAX // 2)))
suite.add("15_envelope", "no_final_newline", "1\n15", raw=True)
suite.add("15_envelope", "crlf", "2\r\n15\r\n24\r\n", raw=True)
suite.add_many("15_envelope", [
    "2\n15\t24\n",
    "2\n00015\n000024\n",
    "2\n15 \n24 \n",
])
suite.skip("16_recursion", "the answer is a closed form with no recursion or chain")
suite.skip("17_memory", "the program keeps a single 64-bit value per test case")
suite.add_many("18_precision", [
    document([k * k - 1 for k in (2, 3, 7, 1000, 31622, 999999)]),
    document([k * k - 2 for k in (2, 3, 7, 1000, 31622, 999999)]),
])
suite.skip("19_collision", "no hashing or keyed container is used in this arithmetic")
suite.add_many("20_heuristic_trap", [
    document([k * k for k in (1000, 999999)]),
    document([k * k - 1 for k in (999998, 999999)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
