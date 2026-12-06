#!/usr/bin/env python3
import itertools
import random
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

CODE = "RECTANGL"
MAX_POINTS = 250000
MIN_COORDINATE = -2147483648
MAX_COORDINATE = 2147483647
MAX_INPUT_BYTES = 6000007
MAX_OUTPUT_BYTES = 12


def brute_count(points):
    point_set = set(points)
    total = 0
    ordered = sorted(points)
    for first in range(len(ordered)):
        x1, y1 = ordered[first]
        for second in range(first + 1, len(ordered)):
            x2, y2 = ordered[second]
            if x1 == x2 or y1 >= y2:
                continue
            if (x1, y2) in point_set and (x2, y1) in point_set:
                total += 1
    return total


def formula_count(points):
    columns = defaultdict(list)
    for x_coordinate, y_coordinate in points:
        columns[x_coordinate].append(y_coordinate)
    y_values = sorted({y_coordinate for _, y_coordinate in points})
    y_id = {value: index for index, value in enumerate(y_values)}
    column_list = [[y_id[y] for y in column] for column in columns.values()]
    pair_total = sum(len(column) * (len(column) - 1) // 2 for column in column_list)
    scan_total = len(column_list) * len(points) // 2
    if pair_total <= scan_total:
        counts = {}
        for column in column_list:
            for first in range(len(column)):
                base = column[first] * len(y_values)
                for second in range(first + 1, len(column)):
                    key = base + column[second]
                    counts[key] = counts.get(key, 0) + 1
        return sum(count * (count - 1) // 2 for count in counts.values())
    marks = [-1] * len(y_values)
    total = 0
    for first in range(len(column_list)):
        for y in column_list[first]:
            marks[y] = first
        for second in range(first + 1, len(column_list)):
            common = 0
            for y in column_list[second]:
                if marks[y] == first:
                    common += 1
            total += common * (common - 1) // 2
    return total


def oracle(text):
    tokens = [int(token) for token in text.split()]
    point_count = tokens[0]
    points = [(tokens[1 + 2 * index], tokens[2 + 2 * index])
              for index in range(point_count)]
    if point_count <= 400:
        return str(brute_count(points)) + "\n"
    return str(formula_count(points)) + "\n"


def case_text(points):
    return str(len(points)) + "\n" + "".join(f"{x} {y}\n" for x, y in points)


SAMPLE = """6
-1 0
-1 1
0 0
0 1
1 0
1 1
"""
SAMPLE_OUT = "3\n"
assert oracle(SAMPLE) == SAMPLE_OUT

rng_check = random.Random(77)
for _ in range(120):
    size = rng_check.randrange(1, 25)
    points = rng_check.sample([(x, y) for x in range(-3, 4) for y in range(-3, 4)], size)
    text = case_text(points)
    assert oracle(text) == str(brute_count(points)) + "\n"

suite = Suite(CODE, oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    case_text([(0, 0)]),
    case_text([(0, 0), (0, 1)]),
    case_text([(0, 0), (1, 0), (1, 1)]),
    case_text([(0, 0), (1, 1), (0, 1), (1, 0)]),
    case_text([(5, 5), (5, 6), (6, 5), (6, 6)]),
    case_text([(0, 0), (0, 1), (1, 2), (2, 0), (2, 1)]),
])

suite.add_many("03_boundary", [
    case_text([(MIN_COORDINATE, MIN_COORDINATE)]),
    case_text([(MAX_COORDINATE, MAX_COORDINATE), (MIN_COORDINATE, MIN_COORDINATE)]),
    case_text([(MIN_COORDINATE, MIN_COORDINATE), (MIN_COORDINATE, MAX_COORDINATE),
               (MAX_COORDINATE, MIN_COORDINATE), (MAX_COORDINATE, MAX_COORDINATE)]),
    case_text([(index, MIN_COORDINATE) for index in range(100000)]),
    case_text([(MAX_COORDINATE - index, index) for index in range(100000)]),
])

suite.add_many("04_structured", [
    case_text([(x, y) for x in range(50) for y in range(20)]),
    case_text([(x, y) for x in range(50) for y in range(19, -1, -1)]),
    case_text([(x, 7) for x in range(200)]),
    case_text([(x, x) for x in range(200)]),
    case_text([(0, y) for y in range(100)] + [(1, y) for y in range(100)]),
])

suite.add("05_adversarial", "many_wide_columns",
         case_text([(x, y) for x in range(100) for y in range(1000)]))
suite.add("05_adversarial", "many_narrow_columns",
         case_text([(x, y) for x in range(500) for y in range(200)]))
suite.add("05_adversarial", "one_column",
         case_text([(0, y) for y in range(MAX_POINTS)]))
suite.add("05_adversarial", "two_columns",
         case_text([(0, y) for y in range(MAX_POINTS // 2)] +
                   [(1, y) for y in range(MAX_POINTS // 2)]))


def random_block(rng, count):
    points = set()
    while len(points) < count:
        points.add((rng.randrange(-1000, 1001), rng.randrange(-1000, 1001)))
    return case_text(sorted(points))


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_blocks():
    grid = [(x, y) for x in range(3) for y in range(3)]
    for chosen in itertools.combinations(range(len(grid)), 4):
        points = [grid[index] for index in chosen]
        yield "g" + "".join(str(index) for index in chosen), case_text(points)


suite.exhaustive_cases(exhaustive_blocks)

wide_grid = [(x, y) for x in range(50) for y in range(5000)]
suite.add("08_max_input", "fifty_columns",
         case_text([(-2147483648 + x, -2147483648 + y) for x, y in wide_grid]))

tall_grid = [(x, y) for x in range(100) for y in range(2500)]
suite.add("09_max_output", "hundred_columns",
         case_text([(-1000000000 + x, 1000000000 + y) for x, y in tall_grid]))

for label, text in [
    ("blank", "4\n\n0 0\n1 0\n\n0 1\n1 1\n"),
    ("spaces", "  4 \n 0  0 \n 1  0 \n 0  1 \n 1  1 \n"),
    ("tab", "4\n0\t0\n1\t0\n0\t1\n1\t1\n"),
    ("crlf", "4\r\n0 0\r\n1 0\r\n0 1\r\n1 1\r\n"),
    ("around", "\n\n4\n0 0\n1 0\n0 1\n1 1\n\n"),
]:
    suite.add("10_format", label, text, raw=True)

suite.add("11_state", "repeated_block",
         case_text([(index % 100, (index // 100) % 100) for index in range(10000)]))
suite.add("11_state", "ladder",
         case_text([(index, index % 7) for index in range(5000)]))
suite.add("11_state", "mirrored",
         case_text([(index % 50, index // 50) for index in range(5000)] +
                   [(-1 - index % 50, index // 50) for index in range(5000)]))

suite.add_many("12_numeric", [
    case_text([(MIN_COORDINATE, MIN_COORDINATE), (MIN_COORDINATE, MAX_COORDINATE),
               (MAX_COORDINATE, MIN_COORDINATE), (MAX_COORDINATE, MAX_COORDINATE),
               (0, 0)]),
    case_text([(MIN_COORDINATE + index, MIN_COORDINATE) for index in range(1000)]),
    case_text([(MAX_COORDINATE - index, index) for index in range(1000)]),
    case_text([(0, y) for y in range(1000)] + [(1, y) for y in range(1000)]),
])

suite.add("13_long_run", "wide_worst",
         case_text([(x, y) for x in range(972) for y in range(257)]))
suite.add("14_extreme", "two_max_columns",
         case_text([(MIN_COORDINATE, y) for y in range(MAX_POINTS // 2)] +
                   [(MAX_COORDINATE, y) for y in range(MAX_POINTS // 2)]))
suite.add("17_memory", "single_max_column",
         case_text([(42, MAX_COORDINATE - index) for index in range(MAX_POINTS)]))
suite.add("19_collision", "clustered_row_pairs",
         case_text([(x, y) for x in range(200) for y in range(500)]))

for label, text in [
    ("no_newline", "4\n0 0\n1 0\n0 1\n1 1"),
    ("leading_zeros", "04\n0000 0000\n0001 0000\n0000 0001\n0001 0001\n"),
    ("trailing_spaces", "4\n0 0\n1 0\n0 1\n1 1   "),
    ("crlf_no_newline", "4\r\n0 0\r\n1 0\r\n0 1\r\n1 1"),
]:
    suite.add("15_envelope", label, text, raw=True)

suite.skip("16_recursion",
           "The count is a nested loop over columns and rows; the statement exposes no recursive structure.")
suite.skip("18_precision",
           "All coordinates and the count are exact integers; the statement has no floating-point value.")
suite.skip("20_heuristic_trap",
           "The column-pair count is exact and exhaustive, with no greedy or approximate choice to trap.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
