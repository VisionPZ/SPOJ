#!/usr/bin/env python3
import random
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MAX_VALUE = 100000000
MAX_INPUT_BYTES = 1800000
MAX_OUTPUT_BYTES = 1100000
SAMPLE_TEXT = """1 9
12 321
5987 6123
12345678 12345679
0 0
"""


@lru_cache(maxsize=None)
def count_one_digit(limit, digit):
    total = 0
    factor = 1
    while factor <= limit:
        higher = limit // (factor * 10)
        current = (limit // factor) % 10
        lower = limit % factor
        if digit != 0:
            if current > digit:
                total += (higher + 1) * factor
            elif current == digit:
                total += higher * factor + lower + 1
            else:
                total += higher * factor
        else:
            if higher == 0:
                break
            if current == 0:
                total += (higher - 1) * factor + lower + 1
            else:
                total += higher * factor
        factor *= 10
    return total


@lru_cache(maxsize=None)
def range_counts(lower, upper):
    if lower > upper:
        lower, upper = upper, lower
    return tuple(count_one_digit(upper, digit) - count_one_digit(lower - 1, digit)
                 for digit in range(10))


def brute_counts(lower, upper):
    if lower > upper:
        lower, upper = upper, lower
    written = "".join(str(value) for value in range(max(1, lower), upper + 1))
    return tuple(written.count(str(digit)) for digit in range(10))


def oracle(text):
    tokens = text.split()
    answers = []
    cursor = 0
    while cursor + 1 < len(tokens):
        lower = int(tokens[cursor])
        upper = int(tokens[cursor + 1])
        cursor += 2
        if lower == 0 and upper == 0:
            break
        counts = range_counts(lower, upper)
        answers.append(" ".join(str(count) for count in counts))
    return "\n".join(answers) + "\n" if answers else ""


def block(pairs):
    return "".join(f"{lower} {upper}\n" for lower, upper in pairs) + "0 0\n"


def repeated_block(pair, count):
    return block([pair] * count)


def random_block(rng, count):
    pairs = []
    for _ in range(max(1, count // 4)):
        first = rng.randint(1, MAX_VALUE)
        second = rng.randint(1, MAX_VALUE)
        if rng.random() < 0.5:
            pairs.append((first, second))
        else:
            pairs.append((min(first, second), max(first, second)))
    return block(pairs)


def exhaustive_blocks():
    pairs = [(first, second) for first in range(1, 41) for second in range(1, 41)]
    for start in range(0, len(pairs), 100):
        yield f"c{start:04d}", block(pairs[start:start + 100])


assert oracle(SAMPLE_TEXT) == """0 1 1 1 1 1 1 1 1 1
61 169 163 83 61 61 61 61 61 61
134 58 28 24 23 36 147 24 27 47
0 2 2 2 2 2 2 2 1 1
"""
assert oracle("1 9\n0 0\n") == "0 1 1 1 1 1 1 1 1 1\n"
assert oracle("9 1\n0 0\n") == "0 1 1 1 1 1 1 1 1 1\n"
assert oracle("100 100\n0 0\n") == "2 1 0 0 0 0 0 0 0 0\n"
assert oracle("1 1\n0 0\n") == "0 1 0 0 0 0 0 0 0 0\n"
assert range_counts(1, 200000) == brute_counts(1, 200000)
for lower_bound in range(1, 61):
    for upper_bound in range(1, 61):
        assert range_counts(lower_bound, upper_bound) == brute_counts(lower_bound, upper_bound)
random_source = random.Random(7411)
for _ in range(400):
    first = random_source.randint(1, 6000)
    second = random_source.randint(1, 6000)
    assert range_counts(first, second) == brute_counts(first, second)

suite = Suite("G11_4", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES)
suite.sample(SAMPLE_TEXT)
suite.add_many("02_tiny", [
    block([(1, 1)]),
    block([(1, 2)]),
    block([(9, 10)]),
    block([(10, 10)]),
    block([(99, 100)]),
    block([(1, 10), (10, 1), (1, 1)]),
])
suite.add_many("03_boundary", [
    block([(1, MAX_VALUE)]),
    block([(MAX_VALUE, MAX_VALUE)]),
    block([(MAX_VALUE - 1, MAX_VALUE)]),
    block([(1, MAX_VALUE - 1)]),
    block([(MAX_VALUE, 1)]),
    block([(MAX_VALUE, MAX_VALUE - 1)]),
])
suite.add_many("04_structured", [
    block([(1, 9), (10, 99), (100, 999), (1000, 9999)]),
    block([(11111111, 11111111), (22222222, 22222222), (99999999, 99999999)]),
    block([(1, MAX_VALUE), (1, MAX_VALUE), (1, MAX_VALUE)]),
    block([(12345678, 87654321)]),
    block([(87654321, 12345678)]),
    block([(1, 2), (2, 1), (10, 20), (20, 10), (100, 200), (200, 100)]),
])
suite.add_many("05_adversarial", [
    repeated_block((1, MAX_VALUE), 5000),
    repeated_block((MAX_VALUE, MAX_VALUE), 5000),
    repeated_block((1, 1), 5000),
    repeated_block((MAX_VALUE, 1), 5000),
])
suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "repeated_max", repeated_block((MAX_VALUE, MAX_VALUE), 81500))
suite.add("09_max_output", "wide_ranges",
          block([(index + 1, MAX_VALUE) for index in range(11500)]))
suite.add("10_format", "crlf", "1 9\r\n12 321\r\n0 0\r\n", raw=True)
suite.add("10_format", "tabs", "1\t9\n0\t0\n", raw=True)
suite.add("10_format", "spaces", " 1   9 \n\n12   321\n0   0\n", raw=True)
suite.add("10_format", "no_final_newline", "1 9\n12 321\n0 0", raw=True)
suite.add("10_format", "blank_edges", "\n\n1\t9\n\n0 0\n\n", raw=True)
suite.add_many("11_state", [
    block([(1, 9), (12, 321), (1, 9), (5987, 6123)] * 10),
    block([(1, 1)] * 100 + [(1, MAX_VALUE)] + [(1, 1)] * 100),
    block([(MAX_VALUE, 1), (1, MAX_VALUE), (MAX_VALUE, MAX_VALUE), (1, 1)] * 25),
])
suite.add_many("12_numeric", [
    block([(2, MAX_VALUE)]),
    block([(MAX_VALUE - 2, MAX_VALUE)]),
    block([(3, 99999998)]),
    block([(9, 10), (99, 100), (999, 1000), (9999999, 10000)]),
    block([(MAX_VALUE, 1), (99999999, 2)]),
    block([(1, 1), (9, 9), (10, 10), (99999999, 99999999), (MAX_VALUE, MAX_VALUE)]),
])
suite.add("13_long_run", "varied_cycle",
          block([(1 + (index % 500) * 1000, MAX_VALUE - (index % 7) * 1000)
                 for index in range(40000)]))
suite.add("14_extreme", "combined_maxima",
          block([(1, MAX_VALUE) if index % 2 == 0 else (MAX_VALUE, MAX_VALUE)
                 for index in range(40000)]))
suite.add("15_envelope", "eof_without_terminator", "1 9\n12 321", raw=True)
suite.add("15_envelope", "eof_after_terminator", "1 9\n0 0", raw=True)
suite.add("15_envelope", "leading_zeros", "000000001 000000009\n000000000 000000000\n", raw=True)
suite.add("15_envelope", "crlf_no_final_newline", "1 9\r\n0 0", raw=True)
suite.add("15_envelope", "spaces_only_line", "1 9\n   \n0 0\n", raw=True)
suite.skip("16_recursion", "The statement counts digits from 1 to 100000000 with fixed arithmetic, so no recursion arises.")
suite.skip("17_memory", "The endpoint bound is 100000000, so the count table stays at ten 64-bit slots and no large allocation arises.")
suite.skip("18_precision", "Every value is a non-negative integer below 10^9, so the statement has no floating-point rounding.")
suite.skip("19_collision", "The solution indexes ten counters directly and uses no hash table, so key collisions cannot arise.")
suite.skip("20_heuristic_trap", "The exact positional count leaves no greedy choice, so the statement has no heuristic to trap.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
