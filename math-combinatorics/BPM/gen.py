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

SAMPLE = "5\n2\n3\n4\n5\n6\n"


def formula(value):
    return 0 if value % 4 in (0, 3) else 1


def brute(value):
    total = value * (value + 1) // 2
    best = total
    for mask in range(1, (1 << value) - 1):
        part = 0
        for bit in range(value):
            if mask >> bit & 1:
                part += bit + 1
        best = min(best, abs(total - 2 * part))
    return best


for small in range(2, 16):
    assert formula(small) == brute(small), small


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    lines = []
    for index in range(1, count + 1):
        lines.append(f"Case {index}: {formula(int(tokens[index]))}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "Case 1: 1\nCase 2: 0\nCase 3: 0\nCase 4: 1\nCase 5: 1\n"


def document(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


MAX_INPUT = document([1000000000] * 1000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([2] * 1000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_OUTPUT_EXPECTED) == len(MAX_INPUT_EXPECTED)

suite = Suite("BPM", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([2]),
    document([3]),
    document([2, 3]),
])
suite.add_many("03_boundary", [
    document([2, 1000000000]),
    document([999999999, 1000000000]),
    document([4, 5, 6, 7]),
])
suite.add_many("04_structured", [
    document([index for index in range(2, 14)]),
    document([index for index in range(13, 1, -1)]),
    document([2] * 16 + [1000000000] * 16),
])
suite.add_many("05_adversarial", [
    document([7, 8, 11, 12]),
    document([5] * 1000),
    document([1000000000] + [2] * 999),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(2, 1000000000) for _ in range(rng.randint(1, count))]),
    seeds=32, per_seed=64)


def exhaustive_blocks():
    cases = list(range(2, 40))
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thousand_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "thousand_case_numbers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n\n 3 \n",
    "2\n4\n5\n",
])
suite.add_many("11_state", [
    document([2, 2, 2, 2]),
    document([3, 3, 3, 3]),
])
suite.add("12_numeric", "int_boundaries", document([1000000000, 999999999, 536870912]))
suite.add("13_long_run", "thousand_repeats", document([999999999] * 1000))
suite.add("14_extreme", "combined_maxima",
          document([1000000000, 999999999] * 500))
suite.add("15_envelope", "no_final_newline", "1\n7", raw=True)
suite.add_many("15_envelope", [
    "2\n2\t3\n",
    "1\n0000000003\n",
])
suite.add("18_precision", "square_boundary", document([46341, 46340, 1000000]))
suite.add("20_heuristic_trap", "greedy_fails", document([7, 11, 15, 19]))
suite.skip("16_recursion", "one token scan per case, no recursive call anywhere")
suite.skip("17_memory", "constant state: a single integer per test case")
suite.skip("19_collision", "no hashing, maps or keyed containers are used")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
