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

SAMPLE = "2\n2 12\n4 23\n"
LIMIT = 1000000000


def odd_upto(n):
    if n <= 0:
        return 0
    digits = [int(d) for d in str(n)]
    length = len(digits)
    total = 0
    power = 1
    for _ in range(1, length):
        power *= 5
        total += power
    tight = True
    for index, digit in enumerate(digits):
        remaining = length - index - 1
        smaller = sum(1 for odd in (1, 3, 5, 7, 9) if odd < digit)
        total += smaller * (5 ** remaining)
        if digit % 2 == 0:
            tight = False
            break
    if tight:
        total += 1
    return total


def formula(left, right):
    return (right - left + 1) - (odd_upto(right) - odd_upto(left - 1))


def brute(left, right):
    count = 0
    for value in range(left, right + 1):
        product = 1
        for digit in str(value):
            product *= int(digit)
        if product % 2 == 0:
            count += 1
    return count


for start in range(1, 60):
    for end in range(start, 60):
        assert formula(start, end) == brute(start, end), (start, end)
for value in range(1, 400):
    expected = sum(1 for x in range(1, value + 1)
                   if all(int(d) % 2 == 1 for d in str(x)))
    assert odd_upto(value) == expected, value


def oracle(text):
    tokens = text.split()
    position = 0
    cases = int(tokens[position])
    position += 1
    lines = []
    for _ in range(cases):
        left = int(tokens[position])
        right = int(tokens[position + 1])
        position += 2
        lines.append(str(formula(left, right)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "6\n12\n"


def document(cases):
    text = f"{len(cases)}\n"
    for left, right in cases:
        text += f"{left} {right}\n"
    return text


MAX_INPUT = document([(LIMIT, LIMIT)] * 100)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(1, LIMIT)] * 100)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("GEEKOUNT", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1)]),
    document([(2, 2)]),
    document([(9, 9)]),
    document([(10, 10)]),
])
suite.add_many("03_boundary", [
    document([(1, 2)]),
    document([(1, 9)]),
    document([(1, 10)]),
    document([(1, LIMIT)]),
    document([(LIMIT, LIMIT)]),
    document([(LIMIT - 1, LIMIT)]),
])
suite.add_many("04_structured", [
    document([(1, 9), (10, 99), (100, 999)]),
    document([(99, 100), (999, 1000), (9999, 10000)]),
    document([(1, 99), (1, 999), (1, 9999)]),
])
suite.add_many("05_adversarial", [
    document([(1, 999999999)]),
    document([(111111111, 999999999)]),
    document([(555555555, 555555555)]),
    document([(1, 1), (3, 3), (11, 11), (13, 13)]),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        left = rng.randint(1, LIMIT)
        right = rng.randint(left, LIMIT)
        cases.append((left, right))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=8)


def exhaustive_blocks():
    pairs = [(left, right) for left in range(1, 25) for right in range(left, 25)]
    for index in range(0, len(pairs), 12):
        yield f"g{index:03d}", document(pairs[index:index + 12])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_value_repeated", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "widest_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 2  12 \n 4   23 \n",
    "2\r\n2 12\r\n4 23\r\n",
    "2\n2 12\n\n4 23\n",
])
suite.add_many("11_state", [
    document([(2, 12), (2, 12)]),
    document([(4, 23), (23, 100)]),
    document([(1, LIMIT), (1, LIMIT), (1, LIMIT)]),
])
suite.add_many("12_numeric", [
    document([(LIMIT, LIMIT), (LIMIT - 1, LIMIT)]),
    document([(987654321, LIMIT)]),
    document([(100000000, LIMIT)]),
    document([(888888888, 888888889)]),
])
suite.add("13_long_run", "hundred_wide_ranges", document([(1, LIMIT - 1)] * 100))
suite.add("14_extreme", "combined_maxima", document(
    [(1, LIMIT) if index % 2 == 0 else (LIMIT, LIMIT) for index in range(100)]))
suite.add("15_envelope", "no_final_newline", "1\n1 1000000000", raw=True)
suite.add("15_envelope", "tabs", "1\n1\t1000000000\n")
suite.add("15_envelope", "leading_zeros", "1\n000000001 000000010\n")
suite.skip("16_recursion", "counting is iterative digit arithmetic; nothing recurses")
suite.skip("17_memory", "the largest input is a few kilobytes and the state is a handful of counters")
suite.skip("18_precision", "every count is at most 10^9 and exact in 64-bit integers")
suite.skip("19_collision", "no hashing, map or keyed lookup is used anywhere")
suite.skip("20_heuristic_trap", "the even-product count is exact by digit enumeration, with no greedy step")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
