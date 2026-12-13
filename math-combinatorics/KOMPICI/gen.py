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

SAMPLE = "3\n4\n20\n44\n"
FULL = 1023


def mask_of(value):
    result = 0
    for digit in str(value):
        result |= 1 << int(digit)
    return result


def count_pairs(values):
    frequency = [0] * 1024
    for value in values:
        frequency[mask_of(value)] += 1
    subset = frequency[:]
    for bit in range(10):
        step = 1 << bit
        for current in range(1024):
            if current & step:
                subset[current] += subset[current ^ step]
    disjoint = sum(frequency[current] * subset[FULL ^ current]
                   for current in range(1024)) // 2
    count = len(values)
    return count * (count - 1) // 2 - disjoint


def brute(values):
    masks = [mask_of(value) for value in values]
    return sum(1 for first in range(len(masks))
               for second in range(first + 1, len(masks))
               if masks[first] & masks[second])


for trial in range(200):
    generator = random.Random(9100 + trial)
    count = generator.randint(1, 8)
    values = generator.sample(range(1, 300), count)
    assert count_pairs(values) == brute(values), values


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    values = [int(token) for token in tokens[1:1 + count]]
    return f"{count_pairs(values)}\n"


assert oracle(SAMPLE) == "1\n"


def document(values):
    return f"{len(values)}\n" + "\n".join(map(str, values)) + "\n"


MAX_VALUES = [10 ** 18 - index for index in range(500000)]
MAX_INPUT = document(MAX_VALUES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

SHARED_VALUES = [10 * index + 1 for index in range(500000)]
MAX_OUTPUT = document(SHARED_VALUES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("KOMPICI", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([7]),
    document([12, 34]),
    document([1, 11]),
    document([10, 20]),
])
suite.add_many("03_boundary", [
    document([10 ** 18]),
    document([1, 10 ** 18]),
    document([10 ** 18 - 1, 10 ** 18]),
    document([999999999999999999, 1]),
])
suite.add_many("04_structured", [
    document(list(range(1, 1001))),
    document(list(range(1000, 0, -1))),
    document([index * 10 + 5 for index in range(1000)]),
    document([index * 7 + 3 for index in range(1000)]),
])
suite.add_many("05_adversarial", [
    document(list(range(1, 10))),
    document([int("1023456789" + str(index)) for index in range(200)]),
    document([12, 21, 112, 121, 211, 1221]),
    document([index * 2 + 1 for index in range(1000)]),
])

suite.random_cases(lambda rng, count: document(
    rng.sample(range(1, 10 ** 18), rng.randint(1, count * 100))),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(1, 10)) + [10]
    pairs = [(first, second) for first in range(len(values))
             for second in range(first + 1, len(values))]
    for index, (first, second) in enumerate(pairs):
        yield f"g{index:03d}", document([values[first], values[second]])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_rows", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_share_one", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "  3 \n 4 \n 20 \n 44 \n",
    "3\n\n4\n\n20\n\n44\n",
])
suite.add_many("11_state", [
    document([7, 70, 77]),
    document([77, 7, 70]),
    document([70, 77, 7]),
])
suite.add_many("12_numeric", [
    document([10 ** 18, 999999999999999999]),
    document([2, 10 ** 18]),
    document([700000000 + index for index in range(65536)]),
])
suite.add("13_long_run", "five_hundred_thousand", document([index * 3 + 1 for index in range(500000)]))
suite.add("14_extreme", "long_shared_nine", document([10 ** 18 - 1 - index for index in range(500000)]))
suite.add("15_envelope", "no_final_newline", "3\n4\n20\n44", raw=True)
suite.add("15_envelope", "tabs", "3\n4\t20\t44\n")
suite.add("15_envelope", "leading_zeros", "3\n004\n020\n044\n")
suite.add("15_envelope", "crlf", "3\r\n4\r\n20\r\n44\r\n", raw=True)
suite.skip("16_recursion", "the algorithm is a fixed ten-level subset loop over 1024 masks, with no recursion")
suite.add("17_memory", "buffered_stream", document([10 ** 18 - 500000 - index for index in range(500000)]))
suite.skip("18_precision", "the answer is an exact 64-bit integer count, with no floating point or rounding")
DIGIT_MAP = str.maketrans("01", "12")
suite.add("19_collision", "two_digit_masks", document(
    [int(bin(index)[2:].translate(DIGIT_MAP)) for index in range(100000)]))
suite.add_many("20_heuristic_trap", [
    document([12, 23, 34]),
    document([19, 91, 99, 11]),
    document([123, 456, 789, 147, 258, 369]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
