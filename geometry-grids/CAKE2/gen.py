#!/usr/bin/env python3
import itertools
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

MAX_LINES = 3000
COORD_LIMIT = 10000
SMALL_LIMIT = 400


def line_coefficients(first, second):
    direction_x = second[0] - first[0]
    direction_y = second[1] - first[1]
    return (direction_y, -direction_x,
            direction_x * first[1] - direction_y * first[0], direction_x, direction_y)


def oracle_small(lines):
    coefficients = [line_coefficients(first, second) for first, second in lines]
    point_counts = {}
    for first_index in range(len(lines)):
        first_a, first_b, first_c = coefficients[first_index][:3]
        for second_index in range(first_index + 1, len(lines)):
            second_a, second_b, second_c = coefficients[second_index][:3]
            determinant = first_a * second_b - second_a * first_b
            if determinant == 0:
                continue
            x_numerator = first_b * second_c - second_b * first_c
            y_numerator = first_c * second_a - second_c * first_a
            if determinant < 0:
                determinant = -determinant
                x_numerator = -x_numerator
                y_numerator = -y_numerator
            point = (x_numerator // math.gcd(abs(x_numerator), determinant),
                     determinant // math.gcd(abs(x_numerator), determinant),
                     y_numerator // math.gcd(abs(y_numerator), determinant),
                     determinant // math.gcd(abs(y_numerator), determinant))
            point_counts[point] = point_counts.get(point, 0) + 1
    extra = 0
    for pair_total in point_counts.values():
        lines_here = 2
        while lines_here * (lines_here - 1) // 2 != pair_total:
            lines_here += 1
        extra += lines_here - 1
    return 1 + len(lines) + extra


def oracle_large(lines):
    coefficients = [line_coefficients(first, second) for first, second in lines]
    total = 1 + len(lines)
    for index in range(len(lines)):
        a_value, b_value, c_value, direction_x, direction_y = coefficients[index]
        parameters = set()
        for previous in range(index):
            other_a, other_b, other_c = coefficients[previous][:3]
            denominator = other_a * direction_x + other_b * direction_y
            if denominator == 0:
                continue
            numerator = -(other_a * lines[index][0][0] + other_b * lines[index][0][1] + other_c)
            if denominator < 0:
                denominator = -denominator
                numerator = -numerator
            divisor = math.gcd(abs(numerator), denominator)
            parameters.add((numerator // divisor, denominator // divisor))
        total += len(parameters)
    return total


def oracle(text):
    tokens = [int(value) for value in text.split()]
    line_count = tokens[0]
    lines = []
    position = 1
    for _ in range(line_count):
        lines.append(((tokens[position], tokens[position + 1]),
                      (tokens[position + 2], tokens[position + 3])))
        position += 4
    if line_count <= SMALL_LIMIT:
        return str(oracle_small(lines)) + "\n"
    return str(oracle_large(lines)) + "\n"


SAMPLE = """4
5 0 0 5
4 0 4 5
2 4 3 4
1 1 1 5
"""
SAMPLE_OUT = "9\n"
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1\n0 0 1 1\n") == "2\n"
assert oracle("2\n0 0 1 1\n0 1 1 2\n") == "3\n"
assert oracle("2\n0 0 1 0\n0 0 0 1\n") == "4\n"
assert oracle("3\n0 0 1 0\n0 0 0 1\n0 0 1 1\n") == "6\n"
assert oracle_small([((0, 0), (1, 1)), ((0, 1), (1, 2)), ((0, 2), (1, 3))]) == 4


def file_text(lines):
    return str(len(lines)) + "\n" + "".join(
        f"{first[0]} {first[1]} {second[0]} {second[1]}\n" for first, second in lines)


def fan_lines(count, origin=(0, 0), spread=9999):
    directions = set()
    lines = []
    candidate = 1
    while len(lines) < count:
        delta_x = (candidate * 7) % (2 * spread + 1) - spread
        delta_y = (candidate * 13) % (2 * spread + 1) - spread
        candidate += 1
        if delta_x == 0 and delta_y == 0:
            continue
        divisor = math.gcd(abs(delta_x), abs(delta_y))
        key = (delta_x // divisor, delta_y // divisor)
        if key in directions:
            continue
        directions.add(key)
        lines.append((origin, (origin[0] + delta_x, origin[1] + delta_y)))
    return lines


def grid_lines(per_direction):
    lines = []
    for index in range(per_direction):
        offset = index * 3 - 4500
        lines.append(((0, offset), (10000, offset)))
    for index in range(per_direction):
        offset = index * 3 - 4500
        lines.append(((offset, 0), (offset, 10000)))
    return lines


def parallel_lines(count):
    return [((0, index), (10000, index)) for index in range(-count // 2, count - count // 2)]


def random_lines(rng, count, spread):
    directions = set()
    lines = []
    while len(lines) < count:
        first = (rng.randint(-spread, spread), rng.randint(-spread, spread))
        second = (rng.randint(-spread, spread), rng.randint(-spread, spread))
        if first == second:
            continue
        delta_x = second[0] - first[0]
        delta_y = second[1] - first[1]
        divisor = math.gcd(abs(delta_x), abs(delta_y))
        key = (delta_x // divisor, delta_y // divisor)
        if key in directions:
            continue
        directions.add(key)
        lines.append((first, second))
    return lines


def random_block(rng, item_limit):
    return file_text(random_lines(rng, item_limit, 9000))


suite = Suite("CAKE2", oracle, ROOT, level=2, max_input_bytes=1000,
              max_output_bytes=8)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    file_text([((0, 0), (1, 0))]),
    file_text([((0, 0), (1, 0)), ((0, 5), (1, 7))]),
    file_text([((0, 0), (1, 0)), ((0, 5), (1, 5))]),
    file_text([((0, 0), (1, 0)), ((0, 0), (0, 1))]),
    file_text([((0, 0), (1, 0)), ((0, 0), (0, 1)), ((0, 0), (1, 1))]),
    file_text(fan_lines(4)),
    file_text([((0, 0), (2, 1)), ((1, 0), (3, 1)), ((2, 0), (4, 1))]),
])
suite.add_many("03_boundary", [
    file_text([((0, 0), (10000, 0))]),
    file_text([((-10000, -10000), (10000, 10000))]),
    file_text([((0, 0), (10000, 0)), ((0, 0), (0, 10000))]),
    file_text([((0, 9999), (10000, 9999)), ((0, -9999), (10000, -9999))]),
    file_text([((0, 0), (9999, 9999)), ((0, 1), (9999, 10000))]),
    file_text(parallel_lines(MAX_LINES)),
])
suite.add_many("04_structured", [
    file_text(grid_lines(3)),
    file_text(grid_lines(10)),
    file_text(fan_lines(50)),
    file_text(parallel_lines(50)),
    file_text([((index, 0), (index, 100)) for index in range(40)]),
    file_text([((0, index), (100, index)) for index in range(40)]),
    file_text([((0, 0), (1, index + 1)) for index in range(40)]),
])
suite.add_many("05_adversarial", [
    file_text(fan_lines(500)),
    file_text(grid_lines(250)),
    file_text(parallel_lines(2000)),
    file_text(fan_lines(2000, (500, -500))),
])
suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_cases():
    families = [
        [((2, 3), (3, 3)), ((2, 4), (3, 4)), ((2, 3), (2, 4))],
        [((5, 5), (6, 5)), ((5, 5), (5, 6)), ((5, 5), (6, 6))],
    ]
    items = []
    label = 0
    for family in families:
        for count in (1, 2, 3):
            for combination in itertools.combinations(range(len(family)), count):
                items.append((f"c{label:03d}", file_text([family[index] for index in combination])))
                label += 1
    return items


suite.exhaustive_cases(exhaustive_cases)

MAX_INPUT_TEXT = file_text(random_lines(random.Random(20261204), MAX_LINES, 9999))
MAX_OUTPUT_TEXT = file_text(random_lines(random.Random(20261205), MAX_LINES, 9000))
suite.max_input_bytes = len(MAX_INPUT_TEXT)
suite.add("08_max_input", "full", MAX_INPUT_TEXT)
suite.add("09_max_output", "full", MAX_OUTPUT_TEXT)
suite.add_many("10_format", [
    SAMPLE.replace("\n", "\r\n"),
    "\n\n4\n\n5 0 0 5\n4 0 4 5\n\n2 4 3 4\n1 1 1 5\n\n",
    "4\n 5  0  0  5 \n4\t0\t4\t5\n2 4 3 4\n1 1 1 5\n",
    "2\n0000 0000 0001 0001\n0000 0001 0001 0002\n",
])
suite.add_many("11_state", [
    file_text(parallel_lines(60)),
    file_text(fan_lines(60)),
    file_text(grid_lines(20)),
])
suite.add_many("12_numeric", [
    file_text([((-10000, -10000), (10000, 10000)), ((10000, -10000), (-10000, 10000))]),
    file_text([((9999, 9999), (10000, 10000)), ((-10000, -10000), (-9999, -9999))]),
    file_text([((0, 0), (9999, 1)), ((0, 1), (9999, 2)), ((0, -1), (9999, -2))]),
    file_text([((-9999, 0), (9999, 1)), ((-9999, 1), (9999, 2))]),
])
suite.add("13_long_run", "many_cases", file_text(random_lines(random.Random(20261206), MAX_LINES, 9000)))
suite.add("14_extreme", "combined", file_text(fan_lines(MAX_LINES)))
for envelope_label, envelope_text in [
    ("no_final_newline", "4\n5 0 0 5\n4 0 4 5\n2 4 3 4\n1 1 1 5"),
    ("tabs", "3\t\n0\t0\t1\t0\n0\t1\t1\t1\n0\t0\t0\t1\n"),
    ("leading_zeros", "2\n00000 00000 00001 00000\n00000 00000 00000 00001\n"),
    ("crlf", "2\r\n0 0 1 1\r\n0 1 1 2\r\n"),
]:
    suite.add("15_envelope", envelope_label, envelope_text, raw=True)
suite.skip("16_recursion", "The region count is an incremental double loop over lines; the statement defines no recursion or chain.")
suite.add("17_memory", "max_lines", file_text(grid_lines(1500)))
suite.skip("18_precision", "All crossings are reduced exact integer fractions; the statement has no floating point or rounding.")
suite.skip("19_collision", "Crossings are grouped by exact reduced fraction pairs sorted per line, with no hash container.")
suite.skip("20_heuristic_trap", "The statement asks for the exact region count from a closed formula; no greedy or approximate choice exists.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
