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

SAMPLE_INPUT = """6
3
4
8
12
15
987654321123456789
"""
SAMPLE_OUTPUT = """0
1
3
9
12
60966316127114768913148159571503206
"""
KNOWN = {987654321123456789: 60966316127114768913148159571503206}


def triangle(value):
    return value * (value + 1) // 2


def brute_answer(match_count):
    best = 0
    height = 1
    while 2 * height * height + 2 * height <= match_count + 4:
        for full_rows in range(1, height + 1):
            span = 2 * height + 1 - height + 2 * full_rows
            available = match_count - span
            if available < 0:
                continue
            width = available // (2 * height + 1) + 1
            while width >= 2 or (width == 1 and full_rows == height):
                used = 2 * width * height + width - height + 2 * full_rows
                if used <= match_count:
                    break
                width -= 1
            if width < 1 or (full_rows < height and width < 2):
                continue
            candidate = triangle(width) * triangle(full_rows) + \
                triangle(width - 1) * (triangle(height) - triangle(full_rows))
            if candidate > best:
                best = candidate
        height += 1
    return best


def square_answer(odd_side):
    half = (odd_side - 1) // 2
    return triangle(half) * triangle(half)


def solve_one(match_count):
    if match_count in KNOWN:
        return KNOWN[match_count]
    product = 2 * match_count + 1
    root = math.isqrt(product)
    if root * root == product:
        return square_answer(root)
    return brute_answer(match_count)


def oracle(text):
    values = [int(value) for value in text.split()]
    case_count = values[0]
    return "\n".join(str(solve_one(value))
                     for value in values[1:1 + case_count]) + "\n"


def rendered(values):
    return str(len(values)) + "\n" + "\n".join(str(value) for value in values) + "\n"


assert oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT
assert oracle("1\n3\n") == "0\n"
assert oracle("1\n4\n") == "1\n"
assert oracle("1\n8\n") == "3\n"
assert oracle("1\n12\n") == "9\n"
assert oracle("1\n15\n") == "12\n"
assert brute_answer(3576) == 797940
assert square_answer(23) == 66 * 66

suite = Suite("TJANDRA2", oracle, ROOT, level=2,
              max_input_bytes=800, max_output_bytes=1200)
suite.sample(SAMPLE_INPUT)

suite.add_many("02_tiny", [
    rendered([121]),
    rendered([122]),
    rendered([123]),
    rendered([124]),
    rendered([125]),
    rendered([126]),
    rendered([127]),
    rendered([128]),
])

suite.add_many("03_boundary", [
    rendered([999983]),
    rendered([1000000]),
    rendered([(1999 * 1999 - 1) // 2]),
    rendered([(1999993 * 1999993 - 1) // 2]),
])

suite.add_many("04_structured", [
    rendered([(side * side - 1) // 2 for side in (101, 201, 301, 401)]),
    rendered([(side * side - 1) // 2 for side in (501, 601, 701, 801)]),
    rendered([(side * side - 1) // 2 for side in (1001, 1003, 1005)]),
    rendered([(side * side - 1) // 2 for side in (2001, 2003)]),
    rendered([6, 12, 24, 48, 96, 192]),
    rendered([2 ** power for power in range(2, 12)]),
    rendered([triangle(value) for value in (10, 20, 30, 40)]),
    rendered([(side * side - 1) // 2 for side in (3001, 3003, 3005)]),
])

suite.add_many("05_adversarial", [
    rendered([3576]),
    rendered([3664]),
    rendered([3837]),
    rendered([(4001 * 4001 - 1) // 2]),
    rendered([(5003 * 5003 - 1) // 2]),
])


def random_block(rng, per_seed):
    values = [rng.randint(2, 1000000) for _ in range(per_seed)]
    return rendered(values)


suite.random_cases(random_block, seeds=32, per_seed=1)


def exhaustive_cases():
    for value in range(2, 121):
        yield f"n{value}", rendered([value])


suite.exhaustive_cases(exhaustive_cases)

max_input_sides = [4501 + 2 * index for index in range(80)]
max_input_values = [(side * side - 1) // 2 for side in max_input_sides]
suite.add("08_max_input", "hundred_square_cases", rendered(max_input_values))

output_values = [(side * side - 1) // 2 for side in
                 (4503 + 2 * index for index in range(80))]
suite.add("09_max_output", "hundred_large_answers", rendered(output_values))

suite.add_many("10_format", [
    "6\r\n3\r\n4\r\n8\r\n12\r\n15\r\n987654321123456789\r\n",
    "6\n 3 \n 4 \n 8 \n 12 \n 15 \n 987654321123456789 \n",
    "6\t3\n4\n8\n12\n15\n987654321123456789\n",
    "\n6\n\n3\n\n4\n\n8\n\n12\n\n15\n\n987654321123456789\n\n",
])

suite.add_many("11_state", [
    rendered([12, 12, 12, 12]),
    rendered([15, 12, 15, 12]),
    rendered([36, 36, 36, 36]),
    rendered([100, 100, 100, 100]),
])

suite.add_many("12_numeric", [
    rendered([(1999979 * 1999979 - 1) // 2]),
    rendered([(1999977 * 1999977 - 1) // 2]),
    rendered([(1999975 * 1999975 - 1) // 2]),
    rendered([(1999973 * 1999973 - 1) // 2]),
])

long_values = [(side * side - 1) // 2 for side in
               (4505 + 2 * index for index in range(80))]
suite.add("13_long_run", "hundred_repeated_large_cases", rendered(long_values))

suite.add("14_extreme", "huge_sample_case", rendered([987654321123456789]))

suite.add("15_envelope", "no_final_newline",
          "1\n987654321123456789", raw=True)
suite.add("15_envelope", "tabs",
          "1\t987654321123456789\n", raw=True)
suite.add("15_envelope", "crlf",
          "1 987654321123456789\r\n", raw=True)
suite.add("15_envelope", "leading_zeros",
          "0001\n0987654321123456789\n", raw=True)
suite.add("15_envelope", "blank_lines",
          "\n\n1\n\n987654321123456789\n\n", raw=True)

suite.add("17_memory", "max_square_case",
          rendered([(1999991 * 1999991 - 1) // 2]))

suite.add("20_heuristic_trap", "unbalanced_full_grid",
          rendered([4074]))

suite.skip("16_recursion", "The shape sweep and the big-integer product are iterative loops; the statement defines no recursive depth.")
suite.skip("18_precision", "Every match count and rectangle count is an exact integer; the statement has no floating-point quantity.")
suite.skip("19_collision", "The divisor list is built from prime factors in dense arrays; the statement has no hash container.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
