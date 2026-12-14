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

LIMIT = 10 ** 11
SAMPLE = "3\n10\n4\n6\n"


def formula(value):
    root = math.isqrt(value)
    return root * root == value


def brute(value):
    divisors = 0
    candidate = 1
    while candidate * candidate <= value:
        if value % candidate == 0:
            divisors += 1 if candidate * candidate == value else 2
        candidate += 1
    return divisors % 2 == 1


for small in range(1, 400):
    assert formula(small) == brute(small), small


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        value = int(tokens[position])
        position += 1
        lines.append("YES" if formula(value) else "NO")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "NO\nYES\nNO\n"


def document(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


MAX_ROOT = math.isqrt(LIMIT)
generator = random.Random(20261210)
MAX_VALUES = [generator.randint(1, LIMIT) for _ in range(100000)]
MAX_INPUT = document(MAX_VALUES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_VALUES = [(index % MAX_ROOT + 1) ** 2 for index in range(100000)]
MAX_OUTPUT = document(MAX_OUTPUT_VALUES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("SINEGGS", oracle, ROOT, level=2,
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
    document([1] * 100000),
    document([LIMIT]),
    document([LIMIT - 1]),
    document([MAX_ROOT ** 2]),
])
suite.add_many("04_structured", [
    document(list(range(1, 1001))),
    document(list(range(1000, 0, -1))),
    document([index * index for index in range(1, 1001)]),
    document([index * index + 1 for index in range(1, 1001)]),
])
suite.add_many("05_adversarial", [
    document([MAX_ROOT ** 2 - 1, MAX_ROOT ** 2, MAX_ROOT ** 2 + 1]),
    document([100000 ** 2 - 1, 100000 ** 2, 100000 ** 2 + 1]),
    document([99999 ** 2 - 1, 99999 ** 2, 99999 ** 2 + 1]),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, LIMIT) for _ in range(rng.randint(1, 2000))]),
    seeds=32, per_seed=2000)


def exhaustive_blocks():
    values = list(range(1, 601))
    for index in range(0, len(values), 30):
        yield f"g{index:03d}", document(values[index:index + 30])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "random_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_squares", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 4 \n",
    "3\r\n10\r\n4\r\n6\r\n",
    "3\n 10\n4 \n 6\n",
])
suite.add_many("11_state", [
    document([4, 4, 4]),
    document([4, 9, 4, 9]),
    document([10, 4, 10]),
])
suite.add("12_numeric", "largest_values",
          document([LIMIT, LIMIT - 1, LIMIT - 2, MAX_ROOT ** 2]))
suite.add("13_long_run", "repeated_max", document([LIMIT] * 100000))
suite.add("14_extreme", "combined_maxima",
          document([MAX_ROOT ** 2 if index % 2 == 0 else LIMIT for index in range(100000)]))
suite.add("15_envelope", "no_final_newline", "1\n4", raw=True)
suite.add("15_envelope", "tabs", "2\n4\t9\n")
suite.add("15_envelope", "leading_zeros", "2\n0004\n000000000010\n")
suite.add("15_envelope", "trailing_spaces", "2 \n4 \n9 \n")
suite.skip("16_recursion", "the check is a closed-form integer square root, so no recursion exists")
suite.skip("17_memory", "each test case needs one 64-bit integer, a constant footprint")
suite.add("18_precision", "near_squares",
          document([value for root in range(2, 501)
                    for value in (root * root - 1, root * root, root * root + 1)]
                   + [MAX_ROOT ** 2 - 1, MAX_ROOT ** 2, MAX_ROOT ** 2 + 1]))
suite.skip("19_collision", "no hashing is involved, the answer is an exact integer square test")
suite.add("20_heuristic_trap", "parity_traps",
          document([2 ** 35, 2 ** 36, 2 ** 34, 3 ** 20, 10 ** 10, 99999999999,
                    96376119840, 16641, 992016]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
