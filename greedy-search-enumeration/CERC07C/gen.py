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

MAX_POINTS = 2000
MAX_RADIUS = 9999
COORD_LIMIT = 9999
SMALL_LIMIT = 60
RADIUS_EPSILON = 0.0000001


def brute_answer(points, radius):
    if radius == 0:
        return 1
    candidates = list(points)
    radius_squared = radius * radius
    for first in range(len(points)):
        for second in range(first + 1, len(points)):
            delta_x = points[second][0] - points[first][0]
            delta_y = points[second][1] - points[first][1]
            distance_squared = delta_x * delta_x + delta_y * delta_y
            if distance_squared == 0 or distance_squared > 4 * radius_squared:
                continue
            distance = math.sqrt(distance_squared)
            middle_x = (points[first][0] + points[second][0]) / 2.0
            middle_y = (points[first][1] + points[second][1]) / 2.0
            height = math.sqrt(max(0.0, radius_squared - distance_squared / 4.0))
            offset_x = height * delta_y / distance
            offset_y = height * delta_x / distance
            candidates.append((middle_x - offset_x, middle_y + offset_y))
            candidates.append((middle_x + offset_x, middle_y - offset_y))
    limit = (radius + RADIUS_EPSILON) ** 2
    best = 1
    for center_x, center_y in candidates:
        covered = 0
        for point_x, point_y in points:
            difference_x = point_x - center_x
            difference_y = point_y - center_y
            if difference_x * difference_x + difference_y * difference_y <= limit:
                covered += 1
        if covered > best:
            best = covered
    return best


def bounding_box_covered(points, radius):
    xs = [point[0] for point in points]
    ys = [point[1] for point in points]
    delta_x = max(xs) - min(xs)
    delta_y = max(ys) - min(ys)
    return delta_x * delta_x + delta_y * delta_y <= 4 * radius * radius


def all_separated(points, radius):
    for first in range(len(points)):
        for second in range(first + 1, len(points)):
            delta_x = points[second][0] - points[first][0]
            delta_y = points[second][1] - points[first][1]
            if delta_x * delta_x + delta_y * delta_y <= 4 * radius * radius:
                return False
    return True


def collinear_answer(points, radius):
    if len({point[1] for point in points}) != 1:
        return None
    xs = sorted(point[0] for point in points)
    reach = 2 * radius
    best = 0
    left = 0
    for right in range(len(xs)):
        while xs[right] - xs[left] > reach:
            left += 1
        if right - left + 1 > best:
            best = right - left + 1
    return best


def large_answer(points, radius):
    if bounding_box_covered(points, radius):
        return len(points)
    collinear = collinear_answer(points, radius)
    if collinear is not None:
        return collinear
    if all_separated(points, radius):
        return 1
    raise ValueError("no certificate for a large scenario")


def oracle_scenario(points, radius):
    if len(points) <= SMALL_LIMIT:
        return brute_answer(points, radius)
    return large_answer(points, radius)


def parse(text):
    tokens = [int(value) for value in text.split()]
    cursor = 0
    scenarios = []
    while cursor + 1 < len(tokens):
        count = tokens[cursor]
        radius = tokens[cursor + 1]
        cursor += 2
        if count == 0 and radius == 0:
            break
        points = []
        for _ in range(count):
            points.append((tokens[cursor], tokens[cursor + 1]))
            cursor += 2
        scenarios.append((points, radius))
    return scenarios


def oracle(text):
    answers = []
    for points, radius in parse(text):
        answers.append(f"It is possible to cover {oracle_scenario(points, radius)} points.")
    return "\n".join(answers) + "\n"


SAMPLE = """8 2
1 2
5 3
5 4
1 4
8 2
4 5
7 5
3 3

2 100
0 100
0 -100

0 0
"""
SAMPLE_OUT = """It is possible to cover 4 points.
It is possible to cover 2 points.
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1 0\n0 0\n0 0\n") == "It is possible to cover 1 points.\n"
assert oracle("2 5\n0 0\n0 10\n0 0\n") == "It is possible to cover 2 points.\n"
assert oracle("3 1\n0 0\n0 2\n0 4\n0 0\n") == "It is possible to cover 2 points.\n"
assert oracle("4 2\n2 0\n-2 0\n0 2\n0 -2\n0 0\n") == "It is possible to cover 4 points.\n"
assert oracle("5 1\n1 1\n1 0\n0 1\n1 2\n2 1\n0 0\n") == "It is possible to cover 5 points.\n"


def scenario_text(points, radius):
    return (f"{len(points)} {radius}\n" +
            "".join(f"{point[0]} {point[1]}\n" for point in points) + "\n")


def file_text(scenarios):
    return "".join(scenario_text(points, radius) for points, radius in scenarios) + "0 0\n"


def expected_text(answers):
    return "".join(f"It is possible to cover {answer} points.\n" for answer in answers)


def dense_grid(count, side, radius, offset_x=0, offset_y=0):
    points = []
    for row in range(side):
        for column in range(side):
            if len(points) < count:
                points.append((offset_x + column, offset_y + row))
    return points


def collinear_points(count, spacing, offset=0):
    return [(offset + index * spacing, 0) for index in range(count)]


def cluster_points(cluster_count, per_cluster, spread, spacing):
    points = []
    for cluster in range(cluster_count):
        base_x = (cluster % 7) * spacing
        base_y = (cluster // 7) * spacing
        for index in range(per_cluster):
            points.append((base_x + index % spread, base_y + index // spread))
    return points


def ring_points(count, radius, radius_limit):
    points = []
    seen = set()
    step = 0
    while len(points) < count:
        angle = 2.0 * math.pi * step / (count * 3)
        point = (int(round(radius * math.cos(angle))), int(round(radius * math.sin(angle))))
        if point not in seen:
            seen.add(point)
            points.append(point)
        step += 1
    return points


def random_points(rng, count, spread):
    seen = set()
    points = []
    while len(points) < count:
        point = (rng.randint(-spread, spread), rng.randint(-spread, spread))
        if point not in seen:
            seen.add(point)
            points.append(point)
    return points


def random_block(rng, item_limit):
    scenarios = []
    for _ in range(item_limit):
        count = rng.randint(1, 9)
        spread = rng.choice([2, 5, 20, 60])
        radius = rng.choice([0, 1, 2, 3, 5, 10, 25])
        scenarios.append((random_points(rng, count, spread), radius))
    return file_text(scenarios)


MAX_INPUT_SCENARIOS = [(cluster_points(40, 50, 5, 1500), 100)] * 3
MAX_INPUT_TEXT = file_text(MAX_INPUT_SCENARIOS)
MAX_OUTPUT_TEXT = file_text([
    (collinear_points(MAX_POINTS, 1), 40),
    (dense_grid(MAX_POINTS, 45, 32), 32),
    (cluster_points(40, 50, 5, 1500), 100),
])
MAX_OUTPUT_ANSWERS = expected_text([81, MAX_POINTS, 50])
suite = Suite("CERC07C", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT_TEXT),
              max_output_bytes=len(MAX_OUTPUT_ANSWERS))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    file_text([([(3, 3)], 0)]),
    file_text([([(0, 0)], 5)]),
    file_text([([(0, 0), (0, 10)], 0)]),
    file_text([([(0, 0), (0, 10)], 5)]),
    file_text([([(0, 0), (0, 10)], 4)]),
    file_text([([(-9999, -9999)], 9999)]),
    file_text([([(0, 0), (9999, 9999)], 1)]),
    file_text([([(5, 5)], 1)]),
])
suite.add_many("03_boundary", [
    file_text([([(0, 0), (0, 0 + 2)], 9999)]),
    file_text([([(-9999, -9999), (9999, 9999)], 9999)]),
    file_text([([(-9999, -9999), (9999, -9999), (-9999, 9999), (9999, 9999)], 9999)]),
    file_text([([(0, 0), (3, 0)], 0)]),
    file_text([([(0, 0), (3, 0)], 1)]),
    file_text([([(0, 0), (9999, 0)], 4999)]),
    file_text([([(0, 0), (9999, 0)], 5000)]),
    file_text([([(0, 0), (200, 0)], 100)]),
])
suite.add_many("04_structured", [
    file_text([(collinear_points(30, 1), 3)]),
    file_text([(collinear_points(30, 2), 5)]),
    file_text([(collinear_points(30, 7), 30)]),
    file_text([(dense_grid(49, 7, 10), 10)]),
    file_text([(ring_points(40, 50, 50), 50)]),
    file_text([(cluster_points(4, 9, 3, 1000), 5)]),
    file_text([([(index, index) for index in range(40)], 10)]),
    file_text([([(0, index) for index in range(40)], 7)]),
])
suite.add_many("05_adversarial", [
    file_text([(dense_grid(MAX_POINTS, 45, 32), 32)]),
    file_text([(collinear_points(MAX_POINTS, 1), 40)]),
    file_text([([(index, 0) for index in range(MAX_POINTS)], MAX_RADIUS)]),
])
suite.add("05_adversarial", "clusters", file_text([(cluster_points(40, 50, 5, 1500), 100)]),
          expected=expected_text([50]))
suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_layouts():
    positions = [(0, 0), (0, 1), (1, 0), (1, 1), (0, 2), (2, 0)]
    layouts = []
    for count in (1, 2, 3):
        for combination in itertools.combinations(range(len(positions)), count):
            points = [positions[index] for index in combination]
            for radius in (0, 1):
                layouts.append((points, radius))
    return layouts


suite.exhaustive_cases(lambda: [
    (f"c{index:03d}", file_text([(points, radius)]))
    for index, (points, radius) in enumerate(exhaustive_layouts())
])

suite.add("08_max_input", "full", MAX_INPUT_TEXT,
          expected=expected_text([50, 50, 50]))
suite.add("09_max_output", "full", MAX_OUTPUT_TEXT, expected=MAX_OUTPUT_ANSWERS)
suite.add_many("10_format", [
    SAMPLE.replace("\n", "\r\n"),
    "\n\n8 2\n\n1 2\n5 3\n5 4\n1 4\n8 2\n4 5\n7 5\n3 3\n\n0 0\n",
    "  2   100 \n 0  100\n 0  -100\n\n0 0\n",
    "1 5\n0003 0004\n0 0\n",
])
suite.add_many("11_state", [
    file_text([([(0, 0), (0, 10), (10, 0)], 5)] * 12),
    file_text([([(0, 0), (0, 10)], 5), ([(0, 0), (0, 10)], 4)] * 10),
    file_text([([(index, 0) for index in range(20)], 3)] * 8),
])
suite.add_many("12_numeric", [
    file_text([([(0, 0), (-9999, -9999)], 9999)]),
    file_text([([(-9999, 9999), (9999, -9999)], 9999)]),
    file_text([([(-9999, 0), (9999, 0)], 9999)]),
    file_text([([(1, 1), (201, 1)], 100)]),
    file_text([([(0, 0), (199, 0)], 99)]),
])
suite.add("13_long_run", "many_cases", file_text([
    (dense_grid(MAX_POINTS, 45, 32), 32) for _ in range(3)
]), expected=expected_text([MAX_POINTS] * 3))
suite.add("14_extreme", "combined", file_text([
    (dense_grid(MAX_POINTS, 45, 32), 32),
    (collinear_points(MAX_POINTS, 1), 40),
    (cluster_points(40, 50, 5, 1500), 100),
]), expected=expected_text([MAX_POINTS, 81, 50]))
for envelope_label, envelope_text in [
    ("no_final_newline", "8 2\n1 2\n5 3\n5 4\n1 4\n8 2\n4 5\n7 5\n3 3\n\n2 100\n0 100\n0 -100\n\n0 0"),
    ("tabs", "3\t1\n0\t0\n0\t2\n0\t3\n\n0 0\n"),
    ("leading_zeros", "2 5\n0000 0000\n0000 0010\n0 0\n"),
    ("crlf", "2 5\r\n0 0\r\n0 10\r\n\r\n0 0\r\n"),
]:
    suite.add("15_envelope", envelope_label, envelope_text, raw=True)
suite.skip("16_recursion", "The angular sweep is iterative; the statement defines a point set, not a recursion or a chain.")
suite.skip("17_memory", "A scenario holds at most 2000 points and 4000 angle events; the statement sets no larger allocation.")
suite.add("18_precision", "boundary_ties", file_text([
    ([(1, 1), (1, 0), (0, 1), (1, 2), (2, 1)], 1),
    ([(0, 0), (2, 0), (1, 1)], 1),
    ([(0, 0), (3, 0), (4, 0)], 1),
    ([(0, 0), (6, 0), (3, 5)], 3),
]))
suite.skip("19_collision", "Points sit in plain integer arrays compared by value; the statement has no keys or hash container.")
suite.skip("20_heuristic_trap", "The statement asks for the exact maximum covered count; the sweep is exact and makes no greedy choice.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
