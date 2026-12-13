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

LIMIT = 2 ** 63 - 1
SAMPLE = "1\n3 7 55\n"


def series(first, difference, length):
    return [first + index * difference for index in range(length)]


def solve(third, fourth_last, total):
    a_sum = third + fourth_last
    if a_sum == 0:
        return None
    p = 7 * third + 5 * fourth_last + 2 * total
    discriminant = p * p - 48 * a_sum * total
    if discriminant < 0:
        return None
    root = math.isqrt(discriminant)
    if root * root != discriminant:
        return None
    best = None
    for numerator in (p + root, p - root):
        if numerator % (2 * a_sum):
            continue
        length = numerator // (2 * a_sum)
        if length < 7 or length == 6:
            continue
        span = length - 6
        if (fourth_last - third) % span:
            continue
        difference = (fourth_last - third) // span
        first = third - 2 * difference
        last = fourth_last + 3 * difference
        if first < 1 or last < 1:
            continue
        values = series(first, difference, length)
        if values[2] != third or values[-4] != fourth_last or sum(values) != total:
            continue
        if best is None or length > best[0]:
            best = (length, values)
    return best


def oracle(text):
    tokens = text.split()
    lines = []
    for index in range(int(tokens[0])):
        third = int(tokens[1 + 3 * index])
        fourth_last = int(tokens[2 + 3 * index])
        total = int(tokens[3 + 3 * index])
        solved = solve(third, fourth_last, total)
        assert solved is not None, (third, fourth_last, total)
        length, values = solved
        lines.append(str(length))
        lines.append(" ".join(str(value) for value in values))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "10\n1 2 3 4 5 6 7 8 9 10\n"


def brute(third, fourth_last, total):
    a_sum = third + fourth_last
    if a_sum == 0:
        return None
    best = None
    for length in range(7, 12 * total // max(a_sum, 1) + 40):
        span = length - 6
        if span <= 0 or (fourth_last - third) % span:
            continue
        difference = (fourth_last - third) // span
        first = third - 2 * difference
        if first < 1 or fourth_last + 3 * difference < 1:
            continue
        if sum(series(first, difference, length)) == total:
            best = (length, series(first, difference, length))
    return best


for trial in range(150):
    generator = random.Random(9000 + trial)
    length = generator.randint(7, 40)
    difference = generator.randint(-3, 4)
    first = generator.randint(1, 20)
    values = series(first, difference, length)
    if any(value < 1 for value in values):
        continue
    case = (values[2], values[-4], sum(values))
    assert solve(*case) == brute(*case), (values, solve(*case), brute(*case))


def document(cases):
    return f"{len(cases)}\n" + "".join(
        f"{third} {fourth_last} {total}\n" for third, fourth_last, total in cases)


def case_from(first, difference, length):
    values = series(first, difference, length)
    assert all(1 <= value <= LIMIT for value in values), values
    total = sum(values)
    assert total <= LIMIT, total
    return values[2], values[-4], total


generator = random.Random(20261213)
MAX_CASES = []
for _ in range(100):
    length = generator.randint(7, 40)
    difference = generator.randint(0, 10 ** 15)
    first = generator.randint(1, 10 ** 6)
    MAX_CASES.append(case_from(first, difference, length))
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([case_from(1, 1, 100000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("AP3", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([case_from(1, 1, 7)]),
    document([case_from(5, 0, 7)]),
    document([case_from(20, -1, 7)]),
    document([case_from(1, 2, 8)]),
])
suite.add_many("03_boundary", [
    document([case_from(1, 4 * 10 ** 17, 7)]),
    document([case_from(10 ** 18, 10 ** 17, 7)]),
    document([case_from(10 ** 18, 0, 9)]),
])
suite.add_many("04_structured", [
    document([case_from(index, index, 20) for index in range(1, 10)]),
    document([case_from(1, 0, length) for length in (7, 10, 100)]),
    document([case_from(1000, -3, 30)]),
])
suite.add_many("05_adversarial", [
    document([case_from(1, 1, 7), case_from(1, 2, 7), case_from(2, 1, 7)]),
    document([case_from(10 ** 9, 123456789, 1000)]),
    document([case_from(10 ** 18, 0, 7)]),
])


def random_block(rng, count):
    cases = []
    while len(cases) < 4:
        length = rng.randint(7, 60)
        difference = rng.randint(-5, 10 ** 6)
        first = rng.randint(1, 10 ** 9)
        values = series(first, difference, length)
        if min(values) < 1 or sum(values) > LIMIT:
            continue
        cases.append(case_from(first, difference, length))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for length in (7, 8, 9):
        for difference in (-1, 0, 1, 2):
            for first in (1, 2, 7):
                values = series(first, difference, length)
                if min(values) >= 1:
                    cases.append(case_from(first, difference, length))
    for start in range(0, len(cases), 6):
        yield f"g{start:03d}", document(cases[start:start + 6])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "long_series", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3  7  55 \n",
    "1\r\n3 7 55\r\n",
    " 2\n3 7 55\n5 5 35 \n",
])
suite.add_many("11_state", [
    document([(3, 7, 55)] * 3),
    document([(3, 7, 55), (5, 5, 35), (3, 7, 55)]),
])
suite.add("12_numeric", "sixty_four_bit", document([
    case_from(1, 4 * 10 ** 17, 7),
    case_from(10 ** 18, 10 ** 17, 7),
    case_from(10 ** 18, 0, 9),
]))
suite.add("13_long_run", "many_cases", document(MAX_CASES[:50]))
suite.add("14_extreme", "combined_maxima", document([
    case_from(10 ** 18, 10 ** 17, 7),
    case_from(1, 1, 100000),
]))
suite.add("15_envelope", "no_final_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add("15_envelope", "tabs", "1\n3\t7\t55\n")
suite.add("18_precision", "beyond_double", document([
    case_from(10 ** 16, 1, 7),
    case_from(10 ** 16 + 1, 3, 9),
]))
suite.skip("16_recursion", "the length comes from one closed-form quadratic root")
suite.skip("17_memory", "only a handful of 64-bit scalars and one series are held")
suite.skip("19_collision", "no hashing is used anywhere, only exact integer arithmetic")
suite.skip("20_heuristic_trap", "the quadratic root plus exact validation leaves no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
