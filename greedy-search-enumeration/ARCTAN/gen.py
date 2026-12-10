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

MAX_A = 60000


def best_pair(a):
    n = a * a + 1
    low, high = 1, n
    divisor = 1
    while divisor * divisor <= n:
        if n % divisor == 0:
            other = n // divisor
            if divisor + other < low + high:
                low, high = divisor, other
        divisor += 1
    return low, high


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    count = int(tokens[0])
    lines = []
    for index in range(count):
        a = int(tokens[1 + index])
        low, high = best_pair(a)
        lines.append(str(2 * a + low + high))
    return "\n".join(lines) + "\n"


def document(values):
    return f"{len(values)}\n" + "\n".join(str(value) for value in values) + "\n"


assert oracle("1\n1\n") == "5\n"
assert best_pair(2) == (1, 5)
assert best_pair(3) == (2, 5)

MAX_INPUT = document([MAX_A] * 1000)
MAX_OUTPUT_EXPECTED = oracle(MAX_INPUT)

suite = Suite("ARCTAN", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample("1\n1\n")
suite.add_many("02_tiny", [
    document([7]),
    document([2]),
    document([3]),
    document([1, 2, 3]),
    document([4, 5, 6]),
])
suite.add_many("03_boundary", [
    document([MAX_A]),
    document([MAX_A - 1]),
    document([1, MAX_A]),
    document([2, MAX_A]),
])
suite.add_many("04_structured", [
    document(list(range(1, 101))),
    document(list(range(100, 0, -1))),
    document([10 ** power for power in range(1, 5)]),
    document([index * index for index in range(1, 101)]),
])
suite.add_many("05_adversarial", [
    document([MAX_A] * 100),
    document([(MAX_A - index) for index in range(100)]),
    document([59998]),
])


def random_block(generator, count):
    return document([generator.randint(1, MAX_A) for _ in range(count)])


suite.random_cases(random_block, seeds=32, per_seed=50)


def exhaustive_blocks():
    for start in range(1, 201, 20):
        yield f"g{start:03d}", document(list(range(start, start + 20)))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thousand_max", MAX_INPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add("09_max_output", "thousand_mixed",
          document([(index * 37) % MAX_A + 1 for index in range(1000)]))
suite.add_many("10_format", [
    " 1 \n 1 \n",
    "1\r\n1\r\n",
    "\n\n1\n\n1\n\n",
    "1\t1\t",
])
suite.add_many("11_state", [
    document([1] * 50),
    document([100] * 50),
    document([1, 100] * 25),
])
suite.add_many("12_numeric", [
    document([MAX_A, MAX_A - 1, 1]),
    document([59999, 60000]),
])
suite.add("13_long_run", "mixed_thousand",
          document([(index * 13) % MAX_A + 1 for index in range(1000)]))
suite.add("14_extreme", "alternating_max", document([MAX_A if index % 2 == 0 else 1 for index in range(1000)]))
suite.add("15_envelope", "no_final_newline", "1\n5", raw=True)
suite.add("15_envelope", "no_count_newline", "2\n5\n7", raw=True)
suite.skip("16_recursion",
           "the divisor scan is a flat loop over candidate divisors with no recursion")
suite.skip("17_memory",
           "the program keeps a few 64-bit scalars per query and no arrays at all")
suite.skip("18_precision",
           "every value is an exact integer, fitting easily in a signed 64-bit word")
suite.skip("19_collision", "divisors are scanned by value, not stored in a hash container")
suite.skip("20_heuristic_trap",
           "every divisor pair is examined, so the closest pair is the true minimum")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
