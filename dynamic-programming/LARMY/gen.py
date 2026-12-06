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

import numpy as np

MAX_WARRIORS = 5000
MAX_HEIGHT = 100000
INFINITY = 1 << 40


def inversion_table(heights):
    size = len(heights)
    values = np.asarray(heights, dtype=np.int32)
    cost = np.zeros((size, size), dtype=np.int32)
    for right in range(1, size):
        greater = values[:right] > values[right]
        suffix = np.cumsum(greater[::-1])[::-1].astype(np.int32)
        cost[:right, right] = cost[:right, right - 1] + suffix
    return cost


def oracle_single(heights, wanted_rows):
    size = len(heights)
    if wanted_rows >= size:
        return 0
    if wanted_rows == size - 1:
        return min(1 if heights[index] > heights[index + 1] else 0
                   for index in range(size - 1))
    if wanted_rows > 60:
        raise ValueError(f"oracle refuses {wanted_rows} rows for {size} warriors")
    cost = inversion_table(heights)
    if wanted_rows == 1:
        return int(cost[0, size - 1])
    shifted = np.full((size, size), INFINITY, dtype=np.int64)
    shifted[:size - 1, :] = cost[1:, :].astype(np.int64)
    previous = cost[0].astype(np.int64)
    for row_count in range(2, wanted_rows + 1):
        current = np.full(size, INFINITY, dtype=np.int64)
        first_valid = max(0, row_count - 2)
        for start in range(0, size, 512):
            end = min(size, start + 512)
            block = previous[start:end, None] + shifted[start:end, :]
            if start < first_valid:
                block[:first_valid - start, :] = INFINITY
            np.minimum(current, block.min(axis=0), out=current)
        previous = current
    return int(previous[size - 1])


def oracle(text):
    tokens = [int(token) for token in text.split()]
    warrior_count = tokens[0]
    wanted_rows = tokens[1]
    heights = tokens[2:2 + warrior_count]
    return str(oracle_single(heights, wanted_rows)) + "\n"


SAMPLE = "6 3\n20 50 30 60 40 100\n"
SAMPLE_OUT = "0\n"
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("8 3\n20 50 30 60 40 100 5 1\n") == "2\n"
assert oracle("5 1\n5 4 3 2 1\n") == "10\n"
assert oracle("5 5\n5 4 3 2 1\n") == "0\n"
assert oracle("4 2\n4 3 2 1\n") == "2\n"
assert oracle("3 2\n1 1 1\n") == "0\n"


def render(heights, wanted_rows):
    return f"{len(heights)} {wanted_rows}\n" + " ".join(str(value) for value in heights) + "\n"


def random_block(rng, count):
    heights = [rng.randint(1, MAX_HEIGHT) for _ in range(count)]
    wanted_rows = rng.randint(1, min(count, 50))
    return render(heights, wanted_rows)


def exhaustive_blocks():
    values = [1, 2, 3]
    for first in values:
        for second in values:
            for third in values:
                for wanted_rows in (1, 2, 3):
                    yield f"v{first}{second}{third}_k{wanted_rows}", render([first, second, third], wanted_rows)


def add_named(cls, items):
    for label, text in items:
        suite.add(cls, label, text)


suite = Suite("LARMY", oracle, ROOT, level=2,
              max_input_bytes=35000, max_output_bytes=9,
              max_total_bytes=64 * 1024 * 1024)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    render([1], 1),
    render([7, 7], 1),
    render([7, 7], 2),
    render([2, 1], 1),
    render([1, 2], 1),
    render([5, 4, 2], 2),
])

suite.add_many("03_boundary", [
    render([MAX_HEIGHT] * MAX_WARRIORS, 1),
    render(list(range(1, MAX_WARRIORS + 1)), MAX_WARRIORS),
    render(list(range(MAX_WARRIORS, 0, -1)), MAX_WARRIORS - 1),
    render([1] * MAX_WARRIORS, 2),
    render([MAX_HEIGHT, 1] * (MAX_WARRIORS // 2), 2),
])

structured_specs = [
    ("sorted", list(range(1, 1001)), 20),
    ("reverse", list(range(1000, 0, -1)), 20),
    ("equal", [777] * 1000, 20),
    ("alternating", [1 if index % 2 == 0 else MAX_HEIGHT for index in range(1000)], 20),
    ("organ", list(range(1, 501)) + list(range(500, 0, -1)), 20),
    ("clustered", [1 + (index // 50) * 2000 for index in range(1000)], 20),
    ("duplicates", [1 + (index * 7919) % 17 for index in range(1000)], 20),
]
add_named("04_structured", [(label, render(values, rows))
                            for label, values, rows in structured_specs])

adversarial_specs = [
    ("increasing", list(range(1, MAX_WARRIORS + 1)), 2),
    ("decreasing", list(range(MAX_WARRIORS, 0, -1)), 2),
    ("equal", [42] * MAX_WARRIORS, 2),
    ("sawtooth", [1 + (index * 37) % MAX_HEIGHT for index in range(MAX_WARRIORS)], 2),
    ("two_blocks", [1] * (MAX_WARRIORS // 2) + [MAX_HEIGHT] * (MAX_WARRIORS // 2), 2),
    ("zigzag", [MAX_HEIGHT - 1 if index % 2 == 0 else 1 for index in range(MAX_WARRIORS)], 2),
]
add_named("05_adversarial", [(label, render(values, rows))
                             for label, values, rows in adversarial_specs])

suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_blocks)

max_input_rng = random.Random(9301)
suite.add("08_max_input", "warriors", render(
    [max_input_rng.randint(1, MAX_HEIGHT) for _ in range(MAX_WARRIORS)], 2))

suite.add("09_max_output", "inversions", render(
    list(range(MAX_WARRIORS, 0, -1)), 1))

format_cases = [
    ("crlf", SAMPLE.replace("\n", "\r\n")),
    ("tabs", "6\t3\n20\t50\t30\t60\t40\t100\n"),
    ("spare_spaces", "  6   3  \n  20  50  30  60  40  100  \n"),
    ("leading_zeros", "0006 0003\n000020 000050 000030 000060 000040 000100\n"),
    ("blank_lines", "\n\n6 3\n\n20 50 30 60 40 100\n\n"),
    ("values_on_many_lines", "6 3\n20 50\n30 60\n40 100\n"),
]
for label, text in format_cases:
    suite.add("10_format", label, text, raw=True)

repeat_pattern = [1, 2, 3, 4, 5] * 600
suite.add("11_state", "repeated_blocks", render(repeat_pattern, 3))
suite.add("11_state", "two_halves", render([9, 8, 7, 6, 5] * 300 + [5, 6, 7, 8, 9] * 300, 2))
suite.add("11_state", "same_value_blocks", render([50000] * 1500, 7))

numeric_rng = random.Random(9302)
add_named("12_numeric", [
    ("max_inversions", render(list(range(MAX_WARRIORS - 1, 0, -1)) + [MAX_HEIGHT], 1)),
    ("no_inversions", render(list(range(1, MAX_WARRIORS + 1)), 3)),
    ("many_rows", render([MAX_HEIGHT] + [1] * (MAX_WARRIORS - 1), MAX_WARRIORS)),
    ("max_heights", render([MAX_HEIGHT] * 2000 + [1] * 3000, 3)),
])

long_rng = random.Random(9303)
suite.add("13_long_run", "four_rows", render(
    [long_rng.randint(1, MAX_HEIGHT) for _ in range(MAX_WARRIORS)], 4))

extreme_rng = random.Random(9304)
suite.add("14_extreme", "five_rows", render(
    [extreme_rng.randint(1, MAX_HEIGHT) for _ in range(MAX_WARRIORS)], 5))

suite.add("15_envelope", "no_newline", render([3, 1, 2], 2).rstrip("\n"), raw=True)
suite.add("15_envelope", "cr_only", render([4, 1, 3, 2], 2).replace("\n", "\r"), raw=True)
suite.add("15_envelope", "leading_zeros", "0004 0002\n000004 000001 000003 000002\n", raw=True)

suite.add("16_recursion", "deep_search", render(
    random.Random(9305).sample(range(1, MAX_HEIGHT + 1), MAX_WARRIORS), 2))
suite.add("17_memory", "cost_table", render(
    [1 + (index * 104729) % MAX_HEIGHT for index in range(MAX_WARRIORS)], 2))
suite.skip("18_precision", "Warrior heights and inversion counts are integers; the statement has no floating-point value to round.")
suite.skip("19_collision", "The solution keeps a dense inversion table and two prefix arrays; it never hashes a key, so collision cases cannot exist.")
suite.add("20_heuristic_trap", "late_cut", render([1] * 990 + [3, 2], 2))

report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
