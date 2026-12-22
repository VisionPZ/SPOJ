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

CODE = "COLDIAM"
SAMPLE = "4\n1 0\n0 1\n1 1\n0 0\n"
OUTER_STEPS = 50
INNER_STEPS = 50


def farthest_sq(points, x, y):
    best = 0.0
    for point_x, point_y in points:
        delta_x = x - point_x
        delta_y = y - point_y
        value = delta_x * delta_x + delta_y * delta_y
        if value > best:
            best = value
    return best


def best_y(points, x):
    low = -1.0
    high = 1001.0
    for _ in range(INNER_STEPS):
        first = low + (high - low) / 3.0
        second = high - (high - low) / 3.0
        if farthest_sq(points, x, first) <= farthest_sq(points, x, second):
            high = second
        else:
            low = first
    return (low + high) / 2.0


def oracle_radius(points):
    low = -1.0
    high = 1001.0
    for _ in range(OUTER_STEPS):
        first = low + (high - low) / 3.0
        second = high - (high - low) / 3.0
        first_value = farthest_sq(points, first, best_y(points, first))
        second_value = farthest_sq(points, second, best_y(points, second))
        if first_value <= second_value:
            high = second
        else:
            low = first
    center_x = (low + high) / 2.0
    center_y = best_y(points, center_x)
    return math.sqrt(farthest_sq(points, center_x, center_y))


def parse_points(text):
    tokens = text.split()
    count = int(tokens[0])
    return [(int(tokens[1 + 2 * index]), int(tokens[2 + 2 * index])) for index in range(count)]


def oracle(text):
    value = oracle_radius(parse_points(text)) * 2.0 * math.pi
    scaled = value * 100.0
    margin = abs((scaled - math.floor(scaled)) - 0.5)
    assert margin > 1e-5, (value, text[:60])
    return f"{value:.2f}\n"


def circumcenter(first, second, third):
    first_x, first_y = first
    second_x, second_y = second
    third_x, third_y = third
    determinant = 2.0 * (first_x * (second_y - third_y) + second_x * (third_y - first_y) + third_x * (first_y - second_y))
    if abs(determinant) < 1e-12:
        return None
    first_sq = first_x * first_x + first_y * first_y
    second_sq = second_x * second_x + second_y * second_y
    third_sq = third_x * third_x + third_y * third_y
    center_x = (first_sq * (second_y - third_y) + second_sq * (third_y - first_y) + third_sq * (first_y - second_y)) / determinant
    center_y = (first_sq * (third_x - second_x) + second_sq * (first_x - third_x) + third_sq * (second_x - first_x)) / determinant
    return center_x, center_y


def brute_radius(points):
    if len(points) == 1:
        return 0.0

    def covers(center_x, center_y, radius):
        return all((center_x - point_x) ** 2 + (center_y - point_y) ** 2 <= radius * radius + 1e-9
                   for point_x, point_y in points)

    best = float("inf")
    count = len(points)
    for first in range(count):
        for second in range(first + 1, count):
            center_x = (points[first][0] + points[second][0]) / 2.0
            center_y = (points[first][1] + points[second][1]) / 2.0
            radius = math.hypot(points[first][0] - center_x, points[first][1] - center_y)
            if radius < best and covers(center_x, center_y, radius):
                best = radius
    for first in range(count):
        for second in range(first + 1, count):
            for third in range(second + 1, count):
                center = circumcenter(points[first], points[second], points[third])
                if center is None:
                    continue
                center_x, center_y = center
                radius = math.hypot(center_x - points[first][0], center_y - points[first][1])
                if radius < best and covers(center_x, center_y, radius):
                    best = radius
    return best


def case_text(points):
    return f"{len(points)}\n" + "".join(f"{x} {y}\n" for x, y in points)


def circle_points(count, center_x, center_y, radius):
    points = []
    for index in range(count):
        angle = 2.0 * math.pi * index / count
        points.append((int(round(center_x + radius * math.cos(angle))),
                       int(round(center_y + radius * math.sin(angle)))))
    return points


def random_block(rng, per_seed):
    mode = rng.randrange(4)
    points = []
    for _ in range(per_seed):
        if mode == 0:
            points.append((rng.randint(0, 1000), rng.randint(0, 1000)))
        elif mode == 1:
            points.append((rng.randint(0, 20), rng.randint(0, 20)))
        elif mode == 2:
            points.append((rng.randint(0, 1000), rng.randint(980, 1000)))
        else:
            points.append((rng.choice([0, 1000, rng.randint(0, 1000)]),
                           rng.choice([0, 1000, rng.randint(0, 1000)])))
    return case_text(points)


def exhaustive_inputs():
    grid = [(x, y) for x in range(3) for y in range(3)]
    for first in range(len(grid)):
        for second in range(first + 1, len(grid)):
            yield f"pair_{first}_{second}", case_text([grid[first], grid[second]])
    square = [(0, 0), (1, 0), (0, 1), (1, 1)]
    for first in range(4):
        for second in range(first + 1, 4):
            for third in range(second + 1, 4):
                yield f"triple_{first}_{second}_{third}", case_text([square[first], square[second], square[third]])


MAX_INPUT_BYTES = len(case_text([(1000, 1000)] * 1000))
MAX_OUTPUT_BYTES = len("4442.88\n")

suite = Suite(CODE, oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES)

assert oracle(SAMPLE) == "4.44\n"
probe_sets = [[(x, y)] for x in range(3) for y in range(3)]
probe_sets += [[(x1, y1), (x2, y2)]
               for x1 in range(3) for y1 in range(3)
               for x2 in range(3) for y2 in range(3) if (x1, y1) != (x2, y2)]
probe_sets += [[(0, 0), (1, 0), (0, 1)], [(0, 0), (1, 0), (1, 1)], [(0, 0), (2, 1), (1, 2)],
              [(0, 0), (1, 0), (2, 0)], [(0, 0), (0, 0), (1, 1)]]
for probe in probe_sets:
    assert abs(oracle_radius(probe) - brute_radius(probe)) < 1e-6, probe

suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    case_text([(0, 0)]),
    case_text([(1000, 1000)]),
    case_text([(5, 5), (5, 5)]),
    case_text([(0, 0), (0, 1000)]),
    case_text([(7, 3), (7, 3), (7, 3), (7, 3)]),
    case_text([(0, 0), (500, 500), (1000, 1000)]),
])

suite.add_many("03_boundary", [
    case_text([(0, 0)] * 2),
    case_text([(1000, 0), (0, 1000)]),
    case_text([(0, 0), (0, 1000), (1000, 0), (1000, 1000)]),
    case_text([(0, 1000), (1000, 0)]),
    case_text([(0, 0)] * 999 + [(1000, 1000)]),
])

suite.add_many("04_structured", [
    case_text([(index, 0) for index in range(64)]),
    case_text([(index, 0) for index in range(63, -1, -1)]),
    case_text([(x, y) for x in range(10) for y in range(10)]),
    case_text([(0, 0) if index % 2 == 0 else (1000, 1000) for index in range(64)]),
    case_text([(5, 5)] * 32 + [(995, 995)] * 32),
    case_text([(index % 7, index % 11) for index in range(100)]),
])

suite.add_many("05_adversarial", [
    case_text(circle_points(720, 500, 500, 499)),
    case_text([(0, 0)] * 100 + [(1000, 1000)] * 100),
    case_text([(index, 500) for index in range(100)] + [(999, 501)]),
    case_text([(0, 0), (1000, 0), (500, 1)]),
    case_text([(500 + int(400 * math.cos(2 * math.pi * index / 200)),
                500 + int(400 * math.sin(2 * math.pi * index / 200))) for index in range(200)]),
])

suite.random_cases(random_block, seeds=32, per_seed=200)

suite.exhaustive_cases(exhaustive_inputs)

suite.add("08_max_input", "all_identical", case_text([(1000, 1000)] * 1000))
suite.add("09_max_output", "corner_diameter", case_text([(0, 0), (1000, 1000)]))

suite.add_many("10_format", [
    "\n\n4\n\n1 0\n0 1\n\n1 1\n0 0\n\n",
    "  4 \n 1  0 \n 0  1 \n 1  1 \n 0  0 \n",
    "4\t1\t0\t0\t1\t1\t1\t0\t0\n",
    "4\r\n1 0\r\n0 1\r\n1 1\r\n0 0\r\n",
    "4 1 0 0 1 1 1 0 0\n",
])

suite.add_many("11_state", [
    case_text([(500, 500)] * 50 + [(0, 0)] * 50 + [(500, 500)] * 50 + [(0, 0)] * 50),
    case_text([(index % 13, index % 17) for index in range(200)] * 2),
    case_text([(250, 250), (750, 750)] * 100),
])

suite.add_many("12_numeric", [
    case_text([(0, 0), (1000, 1000)] * 250),
    case_text([(1000, 1000)] * 500 + [(0, 0)] * 500),
    case_text([(0, 1000), (1000, 0)] * 250),
    case_text([(5, 5), (7, 7)]),
])

suite.add("13_long_run", "thousand_on_circle", case_text(circle_points(1000, 500, 500, 499.5)))
suite.add("14_extreme", "combined_maxima", case_text(circle_points(998, 500, 500, 499.5) + [(0, 0), (1000, 1000)]))

suite.add("15_envelope", "no_trailing_newline", "4\n1 0\n0 1\n1 1\n0 0", raw=True)
suite.add("15_envelope", "leading_zeros", "0004\n0001 0000\n0000 0001\n0001 0001\n0000 0000\n")
suite.add("15_envelope", "tabs", "4\t1\t0\t0\t1\t1\t1\t0\t0", raw=True)
suite.add("15_envelope", "crlf", "3\r\n0 0\r\n10 0\r\n5 8\r\n")
suite.add("15_envelope", "trailing_spaces", "4 \n1 0 \n0 1 \n1 1 \n0 0 \n")
suite.add("15_envelope", "blank_only_separators", "\n\n\n4\n\n\n1 0\n\n0 1\n\n\n1 1\n\n0 0\n\n\n")
suite.add("15_envelope", "huge_token", "000000000000000000000000000004\n1 0\n0 1\n1 1\n0 0\n")

suite.add("17_memory", "thousand_points", case_text([(index % 1001, (index * 37) % 1001) for index in range(1000)]))

suite.add_many("18_precision", [
    case_text([(0, 0), (3, 0), (0, 4)]),
    case_text([(0, 0), (999, 0), (0, 999)]),
    case_text([(0, 0), (1, 0), (0, 2)]),
    case_text([(0, 0), (2, 0), (0, 2)]),
    case_text([(0, 0), (1000, 0), (0, 999)]),
])

suite.add_many("20_heuristic_trap", [
    case_text([(0, 0), (10, 0), (5, 9)]),
    case_text([(0, 0)] * 20 + [(1000, 1000)] * 2),
    case_text([(0, 0), (1000, 0), (500, 2)]),
])

suite.skip("16_recursion",
           "the minimum enclosing circle runs in flat iterative loops over at most 1000 points; the statement has no recursive structure")
suite.skip("19_collision",
           "the points live in a plain seq indexed by position; no hash container is used, so collisions cannot occur")

report = suite.write()
print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")
