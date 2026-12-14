#!/usr/bin/env python3
import random
import sys
from math import gcd
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "2\n1\n2\n"


def formula(n):
    if n % 2 == 0:
        return 1, 4 * n
    return (3 * n * n + 1) // 4, 3 * n * n * n


def brute(n):
    hits = 0
    for first in range(1, n + 1):
        for second in range(1, 2 * n + 1):
            third = 2 * second - first
            if 1 <= third <= 3 * n:
                hits += 1
    total = 6 * n * n * n
    divisor = gcd(hits, total)
    return hits // divisor, total // divisor


for value in range(1, 61):
    assert formula(value) == brute(value), value


def oracle(text):
    tokens = text.split()
    lines = []
    for index in range(1, int(tokens[0]) + 1):
        p, q = formula(int(tokens[index]))
        lines.append(f"{p}/{q}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "1/3\n1/8\n"


def document(cases):
    text = f"{len(cases)}\n"
    for value in cases:
        text += f"{value}\n"
    return text


generator = random.Random(20261214)
MAX_INPUT = document([100000] * 100000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([99999] * 100000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("APPROB", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([1, 1]),
    document([1, 2, 3]),
])
suite.add_many("03_boundary", [
    document([100000]),
    document([99999]),
    document([99999, 100000]),
    document([2, 100000]),
])
suite.add_many("04_structured", [
    document(list(range(1, 1001, 2))),
    document(list(range(2, 1002, 2))),
    document([1 + index % 2 for index in range(1000)]),
    document(list(range(1000, 0, -1))),
])
suite.add_many("05_adversarial", [
    document([99997]),
    document([99991, 99992, 99993]),
    document([100000, 1]),
])
suite.random_cases(lambda rng, count: document(
    [rng.randint(1, 100000) for _ in range(rng.randint(1, 50))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(1, 101))
    for index in range(0, len(values), 10):
        yield f"g{index:03d}", document(values[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "all_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "max_output", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n",
    "1\r\n3\r\n",
])
suite.add_many("11_state", [
    document([1, 2, 1, 2]),
    document([2, 1, 2, 1]),
])
suite.add_many("12_numeric", [
    document([99999, 99999]),
    document([100000, 99999, 99998, 99997]),
])
suite.add("13_long_run", "full_sweep", document(list(range(1, 100001))))
suite.add("14_extreme", "combined_maxima",
          document([99999 if index % 2 else 100000 for index in range(100000)]))
suite.add("15_envelope", "no_final_newline", "2\n3\n4", raw=True)
suite.add("15_envelope", "tabs", "2\n1\t2\n")
suite.add("15_envelope", "leading_zeros", "1\n0007\n")
suite.add("15_envelope", "blank_lines", "3\n\n1\n\n2\n\n3\n\n")
suite.skip("16_recursion", "the answer is a closed formula with no recursion anywhere")
suite.skip("17_memory", "only a few scalars are kept, nothing grows with n")
suite.skip("18_precision", "the result is an exact rational in 64-bit integers, no rounding")
suite.skip("19_collision", "no hash table or keyed structure is used at all")
suite.skip("20_heuristic_trap", "the parity split is exact, there is no heuristic to trap")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
