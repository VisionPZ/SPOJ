#!/usr/bin/env python3
import math
import random
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MAX_ENDPOINT = 10 ** 12


def divisor_sum(limit):
    if limit <= 0:
        return 0
    root = math.isqrt(limit)
    values = np.arange(1, root + 1, dtype=np.int64)
    return 2 * int(np.sum(limit // values)) - root * root


def divisor_sum_up_to(limit, count):
    if count <= 0:
        return 0
    values = np.arange(1, count + 1, dtype=np.int64)
    return int(np.sum(limit // values))


def integer_root(value, exponent):
    if exponent == 1:
        return value
    root = int(round(value ** (1.0 / exponent)))
    while (root + 1) ** exponent <= value:
        root += 1
    while root ** exponent > value:
        root -= 1
    return root


def fairness_prefix(limit):
    if limit < 2:
        return 0
    split = math.isqrt(limit)
    while (split + 1) * split <= limit:
        split += 1
    while split * (split - 1) > limit:
        split -= 1
    total = split * (split - 1) // 2
    total += divisor_sum(limit) - divisor_sum_up_to(limit, split)
    exponent = 2
    while True:
        maximum_base = integer_root(limit, exponent)
        if maximum_base < 2:
            break
        low = 1
        high = maximum_base
        while low < high:
            middle = (low + high + 1) // 2
            if middle ** exponent * (middle - 1) <= limit:
                low = middle
            else:
                high = middle - 1
        switch_base = low
        if switch_base >= 2:
            total += switch_base * (switch_base - 1) // 2
        if maximum_base > switch_base:
            bases = np.arange(switch_base + 1, maximum_base + 1, dtype=np.int64)
            total += int(np.sum(limit // (bases ** exponent)))
        exponent += 1
    return total


def direct_fair(number, base):
    if number == 0:
        return False
    length = 1
    while base ** length <= number - 1:
        length += 1
    counts = [[0] * base for _ in range(length)]
    digits = []
    for value in range(number):
        rest = value
        current = []
        for position in range(length):
            digit = rest % base
            rest //= base
            current.append(digit)
            counts[position][digit] += 1
        digits.append(current)
    scores = [sum(counts[position][current[position]] for position in range(length))
              for current in digits]
    return len(set(scores)) == 1


def direct_factor(number):
    return sum(1 for base in range(2, number + 1) if direct_fair(number, base))


def direct_prefix(limit):
    return sum(direct_factor(number) for number in range(2, limit + 1))


def oracle(text):
    tokens = [int(value) for value in text.split()]
    case_count = tokens[0]
    lines = []
    for index in range(case_count):
        lower = tokens[1 + 2 * index]
        upper = tokens[2 + 2 * index]
        lines.append(str(fairness_prefix(upper) - fairness_prefix(lower - 1)))
    return "\n".join(lines) + "\n"


SAMPLE = """2
4 8
20 30
"""
SAMPLE_OUT = """9
27
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert fairness_prefix(3) == 2
assert fairness_prefix(8) == 11
assert fairness_prefix(30) == 61
assert fairness_prefix(10 ** 12) == 13892875310980
brute_prefix = [0, 0]
for brute_number in range(2, 250):
    brute_prefix.append(brute_prefix[-1] + direct_factor(brute_number))
for check_limit in range(0, 250):
    assert fairness_prefix(check_limit) == brute_prefix[check_limit]


def render(ranges):
    return str(len(ranges)) + "\n" + "".join(
        f"{lower} {upper}\n" for lower, upper in ranges)


def add_named(cls, items):
    for label, text in items:
        suite.add(cls, label, text)


suite = Suite("IOPC1206", oracle, ROOT, level=2,
              max_input_bytes=1, max_output_bytes=1,
              max_total_bytes=96 * 1024 * 1024)
suite.sample(SAMPLE)

add_named("02_tiny", [
    ("min_pair", render([(2, 2), (2, 3), (3, 3), (3, 4), (4, 4)])),
    ("single_points", render([(2, 2), (3, 3), (4, 4), (5, 5), (6, 6), (7, 7)])),
    ("one_step", render([(2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8)])),
])

add_named("03_boundary", [
    ("full_range", render([(2, MAX_ENDPOINT)])),
    ("max_point", render([(MAX_ENDPOINT, MAX_ENDPOINT)])),
    ("max_minus_one", render([(MAX_ENDPOINT - 1, MAX_ENDPOINT)])),
    ("top_ten", render([(MAX_ENDPOINT - value, MAX_ENDPOINT) for value in range(0, 10)])),
    ("bottom_ten", render([(2, 2 + value) for value in range(0, 10)])),
])

add_named("04_structured", [
    ("powers", render([(2, power) for power in (2, 4, 8, 16, 1024, 2 ** 20, 2 ** 32, 10 ** 6, 10 ** 9, 10 ** 12)])),
    ("near_squares", render([(value * value - 1, value * value + 1)
                             for value in (10, 100, 1000, 10000, 100000, 1000000)])),
    ("repeated_lengths", render([(value, value + 5) for value in (100, 1000, 10000, 100000, 1000000)])),
    ("all_equal_blocks", render([(value, value) for value in (999983, 999979, 999961, 999959)])),
])

adversarial_rng = random.Random(20261204)
highly_composite = [735134400, 963761198400, 897612484786617600 // 10 ** 6,
                    698377680, 977728752000, 914819904000]
adversarial = []
for value in highly_composite:
    if value >= 2:
        adversarial.append((max(2, value // 2), min(MAX_ENDPOINT, value)))
adversarial.append((3, MAX_ENDPOINT))
adversarial.append((MAX_ENDPOINT // 2, MAX_ENDPOINT))
adversarial.append((10 ** 6 + 1, MAX_ENDPOINT))
for _ in range(12):
    start = adversarial_rng.randrange(2, MAX_ENDPOINT - 1000)
    adversarial.append((start, start + adversarial_rng.randrange(0, 1000)))
add_named("05_adversarial", [(f"a{index:02d}", render([pair]))
                             for index, pair in enumerate(adversarial)])

for seed in range(32):
    block_rng = random.Random(710000 + seed * 7919)
    pairs = []
    for _ in range(19):
        if seed % 2 == 0:
            lower = block_rng.randrange(2, MAX_ENDPOINT + 1)
            upper = block_rng.randrange(lower, min(MAX_ENDPOINT, lower + 10 ** 6) + 1)
        else:
            lower = block_rng.randrange(2, 5000)
            upper = block_rng.randrange(lower, 5000)
        pairs.append((lower, upper))
    pairs.append((2 + seed, min(MAX_ENDPOINT, 2 + seed * 999983)))
    suite.add("06_random", f"s{seed:02d}", render(pairs), seed=seed)


def exhaustive_blocks():
    pairs = [(lower, upper) for lower in range(2, 40)
             for upper in range(lower, 40)]
    for start in range(0, len(pairs), 20):
        yield f"chunk{start // 20:02d}", render(pairs[start:start + 20])


suite.exhaustive_cases(exhaustive_blocks)

max_input_rng = random.Random(720001)
max_input_pairs = []
for _ in range(20):
    upper = max_input_rng.randrange(MAX_ENDPOINT - 10 ** 9, MAX_ENDPOINT + 1)
    lower = max_input_rng.randrange(2, upper)
    max_input_pairs.append((lower, upper))
max_input_text = render(max_input_pairs)
suite.add("08_max_input", "twenty_max_ranges", max_input_text, expected=oracle(max_input_text))

max_output_pairs = [(2 + index, MAX_ENDPOINT - index) for index in range(20)]
max_output_text = render(max_output_pairs)
max_output_expected = oracle(max_output_text)
suite.add("09_max_output", "widest_answers", max_output_text, expected=max_output_expected)

format_base = "2\n4 8\n20 30\n"
suite.add("10_format", "crlf", format_base.replace("\n", "\r\n"), raw=True)
suite.add("10_format", "tabs", format_base.replace(" ", "\t"), raw=True)
suite.add("10_format", "spaces", "  2 \n 4   8 \n20  30 \n", raw=True)
suite.add("10_format", "no_final_newline", format_base.rstrip("\n"), raw=True)
suite.add("10_format", "blank_runs", "\n\n2\n\n4 8\n\n20 30\n\n", raw=True)

suite.add("11_state", "repeat_block", render([(4, 8), (20, 30), (2, 3), (100, 200)] * 5))
suite.add("11_state", "same_range", render([(MAX_ENDPOINT, MAX_ENDPOINT)] * 20))
suite.add("11_state", "mixed_blocks", render(
    [(value, value + 100) for value in (2, 1000, 10 ** 6, 10 ** 9, MAX_ENDPOINT - 100)] * 4))

add_named("12_numeric", [
    ("max_sum", render([(2, MAX_ENDPOINT), (MAX_ENDPOINT, MAX_ENDPOINT),
                        (MAX_ENDPOINT - 1, MAX_ENDPOINT)])),
    ("near_overflow", render([(MAX_ENDPOINT - 3, MAX_ENDPOINT)] * 5)),
    ("small_bases", render([(2, 3), (2, 4), (2, 5), (3, 9), (4, 16), (5, 25)])),
])

suite.add("13_long_run", "max_repeated", render([(2, MAX_ENDPOINT)] * 20))
suite.add("14_extreme", "max_combined", render([(2, MAX_ENDPOINT)] * 10 +
                                               [(MAX_ENDPOINT, MAX_ENDPOINT)] * 10))

suite.add("15_envelope", "leading_zeros",
          "0003\n000000000004 000000000008\n000000000020 000000000030\n2 2\n", raw=True)
suite.add("15_envelope", "crlf_no_newline",
          "2\r\n4 8\r\n20 30", raw=True)
suite.add("15_envelope", "tabs_and_spaces",
          "1\n\t 4\t8 \t\n", raw=True)

suite.skip("16_recursion", "The prefix count is a loop over exponents and multipliers; no recursive graph or tree structure exists in the statement.")
suite.skip("17_memory", "One prefix evaluation keeps a handful of integers and two 64-bit vectors of square-root size; no table sized by b is allocated.")
suite.skip("18_precision", "Every value is an exact 64-bit integer; floating point appears only in a root estimate that integer multiplication and correction verify.")
suite.skip("19_collision", "The program has no hash container or associative array; values are dense array slots and integer counters.")
suite.skip("20_heuristic_trap", "The fairness count is exact over all bases and powers; the statement has no greedy or approximate decision to trap.")

suite.max_input_bytes = len(max_input_text.encode("utf-8"))
suite.max_output_bytes = len(max_output_expected.encode("utf-8"))
report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
