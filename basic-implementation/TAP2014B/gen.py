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

SAMPLE = "2\n123\n729\n"


def balanced(value):
    digits = []
    while value != 0:
        remainder = value % 3
        if remainder == 0:
            digits.append("0")
            value //= 3
        elif remainder == 1:
            digits.append("+")
            value = (value - 1) // 3
        else:
            digits.append("-")
            value = (value + 1) // 3
    return "".join(reversed(digits))


def evaluate(text):
    total = 0
    for index, character in enumerate(reversed(text)):
        digit = {"0": 0, "+": 1, "-": -1}[character]
        total += digit * 3 ** index
    return total


for value in range(1, 1001):
    text = balanced(value)
    assert text[0] != "0", value
    assert set(text) <= {"0", "+", "-"}, value
    assert evaluate(text) == value, value


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        value = int(tokens[position])
        position += 1
        lines.append(balanced(value))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "+----0\n+000000\n"


def document(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


MAX_INPUT = document([1000] * 200)
MAX_OUTPUT = document([999] * 200)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("TAP2014B", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([3]),
    document([1, 2, 3]),
    document([2, 2]),
])
suite.add_many("03_boundary", [
    document([1000]),
    document([999]),
    document([729]),
    document([728]),
    document([730]),
    document([1, 1000]),
])
suite.add_many("04_structured", [
    document(list(range(1, 101))),
    document(list(range(1000, 900, -1))),
    document([500] * 100),
    document([index % 7 + 1 for index in range(100)]),
    document([1, 3, 9, 27, 81, 243, 729]),
])
suite.add_many("05_adversarial", [
    document([2, 5, 8, 11, 14]),
    document([998] * 150),
    document([728, 729, 730]),
    document([1, 4, 7, 10]),
    document([997, 998, 999, 1000]),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, 1000) for _ in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(1, 1001))
    for index in range(0, len(values), 50):
        yield f"g{index:03d}", document(values[index:index + 50])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_hundred_maxima", MAX_INPUT)
suite.add("09_max_output", "two_hundred_longest", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 123 \n 729 \n",
    "2\r\n123\r\n729\r\n",
    "1\n\t1000\t\n",
    "2\n0123\n0729\n",
])
suite.add_many("11_state", [
    document([123, 123]),
    document([729, 729]),
    document([123, 729, 123]),
])
suite.add("12_numeric", "largest_values", document([1000, 999, 998, 997, 996]))
suite.add("13_long_run", "two_hundred_middles", document([500] * 200))
suite.add("14_extreme", "combined_maxima", document([1000] * 199 + [1]))
suite.add("15_envelope", "no_final_newline", "1\n1000", raw=True)
suite.add("15_envelope", "crlf", "1\r\n1000\r\n")
suite.add("15_envelope", "tabs", "1\n\t999\t\n")
suite.add("15_envelope", "trailing_spaces", "1\n1000   \n")
suite.skip("16_recursion", "the conversion is an iterative loop over at most seven digits")
suite.skip("17_memory", "at most a seven character buffer per test case is needed")
suite.skip("18_precision", "only exact small integer division and modulo are used")
suite.skip("19_collision", "no hashing or keyed container appears in the solution")
suite.skip("20_heuristic_trap", "the remainder rule is exact at every step, with no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
