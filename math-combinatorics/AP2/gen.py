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

SAMPLE = "1\n3 8 55\n"


def series(first, difference, length):
    return [first + index * difference for index in range(length)]


def brute(third, thirdLast, total):
    for length in range(7, 200):
        if length == 5:
            continue
        if (thirdLast - third) % (length - 5):
            continue
        difference = (thirdLast - third) // (length - 5)
        first = third - 2 * difference
        if first <= 0:
            continue
        values = series(first, difference, length)
        if sum(values) == total and values[2] == third and values[-3] == thirdLast:
            return length, values
    return None


def parse(text):
    tokens = text.split()
    return [tuple(int(tokens[index + offset]) for offset in range(3))
            for index in range(1, 3 * int(tokens[0]) + 1, 3)]


def oracle(text):
    lines = []
    for third, thirdLast, total in parse(text):
        length = 2 * total // (third + thirdLast)
        difference = (thirdLast - third) // (length - 5)
        first = third - 2 * difference
        values = series(first, difference, length)
        assert values[2] == third and values[-3] == thirdLast and sum(values) == total
        lines.append(str(length))
        lines.append(" ".join(str(value) for value in values))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "10\n1 2 3 4 5 6 7 8 9 10\n"

for trial in range(200):
    generator = random.Random(1500 + trial)
    length = generator.randint(7, 60)
    difference = generator.randint(0, 5)
    first = generator.randint(1, 20)
    values = series(first, difference, length)
    found = brute(values[2], values[-3], sum(values))
    assert found == (length, values), (values, found)


def document(cases):
    return f"{len(cases)}\n" + "".join(f"{third} {thirdLast} {total}\n"
                                      for third, thirdLast, total in cases)


def case_from(first, difference, length):
    values = series(first, difference, length)
    return values[2], values[-3], sum(values)


generator = random.Random(20261210)
MAX_CASES = []
for _ in range(100):
    length = generator.randint(7, 1000)
    difference = generator.randint(0, 1000)
    first = generator.randint(1, 10 ** 9)
    MAX_CASES.append(case_from(first, difference, length))
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([case_from(1, 1, 100000)] * 1)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("AP2", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([case_from(1, 1, 7)]),
    document([case_from(5, 0, 7)]),
    document([case_from(1, 2, 7)]),
    document([case_from(1, 0, 8)]),
])
suite.add_many("03_boundary", [
    document([(5, 10, 75)]),
    document([case_from(10 ** 9, 10 ** 6, 1000)]),
    document([case_from(10 ** 9, 0, 10 ** 6)]),
])
suite.add_many("04_structured", [
    document([case_from(index, index, 20) for index in range(1, 10)]),
    document([case_from(1, 0, length) for length in (7, 10, 100)]),
])
suite.add_many("05_adversarial", [
    document([case_from(1, 1, 7), case_from(1, 2, 7), case_from(2, 1, 7)]),
    document([case_from(10 ** 9, 10 ** 6, 100000)]),
])


def random_block(generator, count):
    return document([case_from(generator.randint(1, 1000),
                               generator.randint(0, 50),
                               generator.randint(7, 300)) for _ in range(4)])


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for length in (7, 8, 9):
        for difference in (0, 1, 2):
            for first in (1, 2, 5):
                cases.append(case_from(first, difference, length))
    for start in range(0, len(cases), 6):
        yield f"g{start:03d}", document(cases[start:start + 6])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "long_series", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3  8  55 \n",
    "1\r\n3 8 55\r\n",
    "1\n4 9 65",
])
suite.add_many("11_state", [
    document([(3, 8, 55)] * 3),
    document([(3, 8, 55), (1, 7, 28), (3, 8, 55)]),
])
suite.add("12_numeric", "sixty_four_bit_sum",
          document([(10 ** 9, 10 ** 9 + 6, 7 * 10 ** 9 + 21)]))
suite.add("13_long_run", "many_cases", document(MAX_CASES[:50]))
suite.add("14_extreme", "combined_maxima",
          document([case_from(10 ** 9, 10 ** 6, 100000),
                    case_from(1, 1, 100000)]))
suite.add("15_envelope", "no_final_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add("15_envelope", "tabs", "1\n3\t8\t55\n")
suite.skip("16_recursion", "closed-form arithmetic with no recursion")
suite.skip("17_memory", "a handful of 64-bit scalars")
suite.skip("18_precision", "the 128-bit product keeps the length exact; 12_numeric covers the edge")
suite.skip("19_collision", "no hashing is used, only exact integer arithmetic")
suite.skip("20_heuristic_trap", "the formulas are exact, with no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
