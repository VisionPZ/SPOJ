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

SAMPLE = "2\n4\n5\n"
LIMIT = 10 ** 18


def is_square(value):
    root = math.isqrt(value)
    return root * root == value


def divisor_count(value):
    count = 0
    index = 1
    while index * index <= value:
        if value % index == 0:
            count += 2 if index * index != value else 1
        index += 1
    return count


for probe in range(1, 501):
    assert is_square(probe) == (divisor_count(probe) % 2 == 1), probe


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    lines = []
    for index in range(1, count + 1):
        value = int(tokens[index])
        lines.append(f"Case {index}: {'Yes' if is_square(value) else 'No'}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "Case 1: Yes\nCase 2: No\n"


def document(values):
    return f"{len(values)}\n" + "\n".join(str(value) for value in values) + "\n"


generator = random.Random(20261211)
MAX_INPUT = document([LIMIT] * 100000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([index * index for index in range(1, 100001)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("TIPTOP", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([3]),
    document([4]),
    document([1, 4, 9, 16]),
])
suite.add_many("03_boundary", [
    document([LIMIT]),
    document([LIMIT - 1]),
    document([LIMIT - 2]),
    document([10 ** 9]),
    document([(10 ** 9 - 1) ** 2]),
    document([(10 ** 9 - 1) ** 2 - 1]),
    document([2 ** 59]),
    document([2 ** 59 - 1]),
    document([LIMIT - 1] * 100000),
])
ordered = sorted(generator.randint(1, LIMIT) for _ in range(2000))
suite.add_many("04_structured", [
    document(ordered),
    document(list(reversed(ordered))),
    document([7] * 2000),
    document([LIMIT] * 2000),
    document([4, 5] * 1000),
])
suite.add_many("05_adversarial", [
    document([base * base - 1 for base in
              (10 ** 9, 999999999, 999999937, 31622776, 1000003)]),
    document([base * base + 1 for base in
              (10 ** 9, 999999999, 999999937, 31622776, 1000003)]),
    document([2 ** 52 - 1, 2 ** 52, 2 ** 52 + 1, 2 ** 53 - 1, 2 ** 53,
              2 ** 53 + 1]),
    document([LIMIT - 1, LIMIT - 2 ** 20, LIMIT - 2 ** 30]),
    document([999999999999999999, 4503599627370497, 4503599761588224]),
])


def random_block(rng, count):
    values = []
    for _ in range(count):
        if rng.random() < 0.5:
            values.append(rng.randint(1, LIMIT))
        else:
            values.append(rng.randint(1, 10 ** 9) ** 2)
    return document(values)


suite.random_cases(random_block, seeds=32, per_seed=100)


def exhaustive_blocks():
    values = list(range(1, 401))
    for index in range(0, len(values), 20):
        yield f"g{index:03d}", document(values[index:index + 20])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "all_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_squares", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 4 \n 5 \n",
    "2\r\n4\r\n5\r\n",
    "2\n\n4\n\n5\n",
])
suite.add_many("11_state", [
    document([4, 5, 4, 5]),
    document([5, 4, 5, 4]),
    document([LIMIT, LIMIT - 1, LIMIT]),
])
suite.add("12_numeric", "largest_values",
          document([LIMIT, LIMIT - 1, LIMIT // 2, 2 ** 59, 2 ** 59 - 1]))
suite.add("13_long_run", "repeat_max", document([LIMIT] * 99999 + [LIMIT - 1]))
suite.add("14_extreme", "combined_maxima",
          document([base * base for base in range(999900001, 1000000001)]))
suite.add("15_envelope", "no_final_newline", "2\n4\n5", raw=True)
suite.add("15_envelope", "tabs", "2\n4\t5\n")
suite.add("15_envelope", "leading_zeros", "1\n0000000000000000004\n")
suite.add("18_precision", "near_squares",
          document([base * base - 1 for base in (10 ** 9, 10 ** 9 - 1)] +
                   [base * base + 1 for base in (10 ** 9, 10 ** 9 - 1)] +
                   [2 ** 52 - 1, 2 ** 52, 2 ** 52 + 1, 2 ** 53 - 1, 2 ** 53]))
suite.add("20_heuristic_trap", "square_like_last_digit",
          document([14, 19, 24, 41, 44, 46, 54, 56, 59, 61, 69, 74, 76, 79,
                    84, 86, 89, 91, 94, 96]))
suite.skip("16_recursion", "the square test is a fixed 31-step binary search, not recursion")
suite.skip("17_memory", "one 64-bit number and two 64-bit bounds are the whole state")
suite.skip("19_collision", "no hashing, map or keyed lookup exists in the solution")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
