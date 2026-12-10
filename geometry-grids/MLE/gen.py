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

MAX_POINTS = 100000
MAX_CASES = 15
MAX_COORD = 10 ** 9
LEGAL_MAX_INPUT_BYTES = MAX_CASES * (len("100000\n") + MAX_POINTS * 23) + len("15\n")


def oracle(text):
    tokens = [int(value) for value in text.split()]
    cursor = 0
    case_count = tokens[cursor]
    cursor += 1
    answers = []
    for _ in range(case_count):
        point_count = tokens[cursor]
        cursor += 1
        point_x = [0] * point_count
        point_y = [0] * point_count
        for index in range(point_count):
            point_x[index] = tokens[cursor]
            point_y[index] = tokens[cursor + 1]
            cursor += 2
        for index in range(point_count):
            best = None
            current_x = point_x[index]
            current_y = point_y[index]
            for other in range(point_count):
                if other == index:
                    continue
                delta_x = current_x - point_x[other]
                delta_y = current_y - point_y[other]
                distance = delta_x * delta_x + delta_y * delta_y
                if best is None or distance < best:
                    best = distance
            answers.append(str(best))
    return "".join(answer + "\n" for answer in answers)


SAMPLE = """2
10
17 41
0 34
24 19
8 28
14 12
45 5
27 31
41 11
42 45
36 27
15
0 0
1 2
2 3
3 2
4 0
8 4
7 4
6 3
6 1
8 0
11 0
12 2
13 1
14 2
15 0
"""
SAMPLE_OUT = """200
100
149
100
149
52
97
52
360
97
5
2
2
2
5
1
1
2
4
5
5
2
2
2
5
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1\n2\n0 0\n3 4\n") == "25\n25\n"
assert oracle("1\n3\n0 0\n1 0\n3 0\n") == "1\n1\n4\n"
assert oracle("1\n4\n0 0\n0 1\n0 3\n0 6\n") == "1\n1\n4\n9\n"


def grid_nearest(points):
    point_count = len(points)
    min_x = min(x for x, _ in points)
    max_x = max(x for x, _ in points)
    min_y = min(y for _, y in points)
    max_y = max(y for _, y in points)
    span = max(max_x - min_x, max_y - min_y)
    cells_per_axis = max(1, int(math.sqrt(point_count)))
    cell_size = max(1, span // cells_per_axis)
    cells = {}
    cell_keys = []
    for index, (x, y) in enumerate(points):
        key = ((x - min_x) // cell_size, (y - min_y) // cell_size)
        cell_keys.append(key)
        bucket = cells.get(key)
        if bucket is None:
            cells[key] = [index]
        else:
            bucket.append(index)
    answers = [0] * point_count
    for index, (x, y) in enumerate(points):
        base_x, base_y = cell_keys[index]
        best = None
        ring = 0
        while True:
            if ring == 0:
                for other in cells[(base_x, base_y)]:
                    if other != index:
                        delta_x = x - points[other][0]
                        delta_y = y - points[other][1]
                        distance = delta_x * delta_x + delta_y * delta_y
                        if best is None or distance < best:
                            best = distance
            else:
                bottom = base_y - ring
                top = base_y + ring
                for column in range(base_x - ring, base_x + ring + 1):
                    for row in (bottom, top):
                        bucket = cells.get((column, row))
                        if bucket is not None:
                            for other in bucket:
                                delta_x = x - points[other][0]
                                delta_y = y - points[other][1]
                                distance = delta_x * delta_x + delta_y * delta_y
                                if best is None or distance < best:
                                    best = distance
                for row in range(bottom + 1, top):
                    for column in (base_x - ring, base_x + ring):
                        bucket = cells.get((column, row))
                        if bucket is not None:
                            for other in bucket:
                                delta_x = x - points[other][0]
                                delta_y = y - points[other][1]
                                distance = delta_x * delta_x + delta_y * delta_y
                                if best is None or distance < best:
                                    best = distance
            if best is not None and (ring * cell_size) * (ring * cell_size) >= best:
                break
            ring += 1
        answers[index] = best
    return answers


def grid_answer_text(case_points):
    answers = []
    for points in case_points:
        answers.extend(str(value) for value in grid_nearest(points))
    return "".join(answer + "\n" for answer in answers)


def random_legal_maximum_case(rng, case_count, point_count):
    quadrants = [(1, 1), (-1, -1), (1, -1), (-1, 1)]
    cases = []
    lines = [str(case_count)]
    for case_index in range(case_count):
        sign_x, sign_y = quadrants[case_index % len(quadrants)]
        points = []
        seen = set()
        while len(points) < point_count:
            point = (sign_x * rng.randint(10 ** 8 + 1, MAX_COORD),
                     sign_y * rng.randint(10 ** 8 + 1, MAX_COORD))
            if point in seen:
                continue
            seen.add(point)
            points.append(point)
        lines.append(str(point_count))
        lines.extend(f"{x} {y}" for x, y in points)
        cases.append(points)
    return "\n".join(lines) + "\n", grid_answer_text(cases)


def points_text(cases):
    lines = [str(len(cases))]
    for points in cases:
        lines.append(str(len(points)))
        lines.extend(f"{x} {y}" for x, y in points)
    return "\n".join(lines) + "\n"


def constant_answer(count, value):
    return "".join(f"{value}\n" for _ in range(count))


def line_points(count, start, step, y=0):
    return [(start + index * step, y) for index in range(count)]


def grid_points(count, spacing):
    width = 1
    while width * width < count:
        width += 1
    return [((index % width) * spacing, (index // width) * spacing)
            for index in range(count)]


def cluster_points(cluster_count, per_cluster, spacing, gap):
    points = []
    for cluster in range(cluster_count):
        origin_x = cluster * gap
        origin_y = (cluster * 7919) % gap
        width = 1
        while width * width < per_cluster:
            width += 1
        for index in range(per_cluster):
            points.append((origin_x + (index % width) * spacing,
                           origin_y + (index // width) * spacing))
    return points


def random_block(rng, count):
    coordinate_range = rng.choice([10, 1000, MAX_COORD])
    points = []
    seen = set()
    while len(points) < count:
        point = (rng.randint(-coordinate_range, coordinate_range),
                 rng.randint(-coordinate_range, coordinate_range))
        if point in seen:
            continue
        seen.add(point)
        points.append(point)
    return points_text([points])


def exhaustive_cases():
    grid = [(x, y) for x in range(3) for y in range(3)]
    for index, triple in enumerate(itertools.combinations(grid, 3)):
        yield f"c{index:03d}", points_text([list(triple)])


small_rng = random.Random(20261204)

legal_maximum_text, legal_maximum_answers = random_legal_maximum_case(
    random.Random(20261205), MAX_CASES, MAX_POINTS)
assert len(legal_maximum_text) * 10 >= LEGAL_MAX_INPUT_BYTES * 9, len(legal_maximum_text)
assert legal_maximum_answers.count("\n") == MAX_CASES * MAX_POINTS

suite = Suite("MLE", oracle, ROOT, level=2,
              max_input_bytes=LEGAL_MAX_INPUT_BYTES, max_output_bytes=2000000,
              max_total_bytes=128 * 1024 * 1024)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    points_text([[(0, 0), (1, 0)]]),
    points_text([[(0, 0), (0, 1), (0, 3)]]),
    points_text([[(0, 0), (3, 4), (6, 8)]]),
    points_text([[(0, 0), (1, 1), (2, 2), (3, 3)]]),
    points_text([[(5, 5), (5, 6)]]),
])
suite.add_many("03_boundary", [
    points_text([[(-MAX_COORD, -MAX_COORD), (MAX_COORD, MAX_COORD)]]),
    points_text([[(-MAX_COORD, MAX_COORD), (MAX_COORD, -MAX_COORD),
                  (0, 0)]]),
    points_text([[(0, 0), (1, 0), (0, 1), (1, 1)]]),
])
suite.add("03_boundary", "line_max",
          points_text([line_points(MAX_POINTS, 0, 1)]),
          expected=constant_answer(MAX_POINTS, 1))
suite.add("03_boundary", "line_span",
          points_text([line_points(MAX_POINTS, -MAX_COORD, 20000)]),
          expected=constant_answer(MAX_POINTS, 400000000))
suite.add_many("04_structured", [
    points_text([line_points(50, 0, 1)]),
    points_text([line_points(50, 49, -1)]),
    points_text([[(0, index) for index in range(50)]]),
    points_text([grid_points(64, 1)]),
    points_text([[(0, 0), (0, 10), (10, 0), (10, 10), (5, 5)]]),
    points_text([[(index, 0) for index in range(30)] + [(1000, index) for index in range(30)]]),
])
suite.add("05_adversarial", "collinear",
          points_text([line_points(MAX_POINTS, 0, 7)]),
          expected=constant_answer(MAX_POINTS, 49))
suite.add("05_adversarial", "wide_grid",
          points_text([grid_points(MAX_POINTS, 10000)]),
          expected=constant_answer(MAX_POINTS, 100000000))
suite.add("05_adversarial", "medium_random",
          points_text([[(small_rng.randint(-1000000, 1000000),
                         small_rng.randint(-1000000, 1000000)) for _ in range(800)]]))
suite.add("05_adversarial", "two_lines",
          points_text([line_points(2000, 0, 3) + line_points(2000, 0, 3, 10 ** 6)]),
          expected=constant_answer(4000, 9))
suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_cases)
suite.add("08_max_input", "legal_maximum_random",
          legal_maximum_text, expected=legal_maximum_answers)
suite.add("08_max_input", "full",
          points_text([line_points(MAX_POINTS, -MAX_COORD, 19000),
                       line_points(MAX_POINTS, MAX_COORD - 1, -19000, 1)]),
          expected=constant_answer(2 * MAX_POINTS, 19000 * 19000))
suite.add("09_max_output", "full",
          points_text([line_points(MAX_POINTS, -MAX_COORD, 20000),
                       line_points(MAX_POINTS, MAX_COORD - (MAX_POINTS - 1) * 20000, 20000, 1)]),
          expected=constant_answer(2 * MAX_POINTS, 400000000))
suite.add_many("10_format", [
    points_text([[(0, 0), (1, 0)]]).replace("\n", "\r\n"),
    "\n" + points_text([[(0, 0), (1, 0)]]),
    points_text([[(0, 0), (1, 0)]]).replace(" ", "\t"),
    points_text([[(0, 0), (1, 0)]]).replace(" ", "  "),
    "1\n2\n0 0\n1 0\n\n",
])
suite.add_many("11_state", [
    points_text([[(0, 0), (1, 0)], [(0, 0), (1, 0)], [(5, 5), (5, 6)]]),
    points_text([[(0, 0), (10, 0)]] * 10),
    points_text([[(index, 0), (index, 1)] for index in range(5)]),
])
suite.add_many("12_numeric", [
    points_text([[(-MAX_COORD, -MAX_COORD), (MAX_COORD, MAX_COORD - 1)]]),
    points_text([[(-MAX_COORD, 0), (MAX_COORD, 0), (0, 0)]]),
    points_text([[(-MAX_COORD, -MAX_COORD), (MAX_COORD, MAX_COORD),
                  (-MAX_COORD, MAX_COORD), (MAX_COORD, -MAX_COORD)]]),
    points_text([[(MAX_COORD, MAX_COORD), (MAX_COORD, MAX_COORD - 1)]]),
])
suite.add("13_long_run", "full",
          points_text([cluster_points(50, 2000, 1000, 10 ** 7),
                       grid_points(MAX_POINTS, 9000),
                       line_points(MAX_POINTS, -MAX_COORD, 20000),
                       cluster_points(100, 1000, 500, 5 * 10 ** 6)]),
          expected=constant_answer(MAX_POINTS, 1000000)
                   + constant_answer(MAX_POINTS, 81000000)
                   + constant_answer(MAX_POINTS, 400000000)
                   + constant_answer(MAX_POINTS, 250000))
suite.add("14_extreme", "full",
          points_text([line_points(MAX_POINTS, -MAX_COORD, 20000),
                       [(-MAX_COORD, -MAX_COORD), (MAX_COORD, MAX_COORD)]]),
          expected=constant_answer(MAX_POINTS, 400000000)
                   + constant_answer(2, 8000000000000000000))
suite.add_many("15_envelope", [
    "1\r\n2\r\n0 0\r\n1 0",
    "\r\n\r\n1\t\n2\n0\t0\n1\t0\n",
    "001\n002\n0000 0000\n0001 0000\n",
    "1\n2\n0 0\n1 0\n\n\n",
])
suite.add("17_memory", "full",
          points_text([cluster_points(100, 1000, 250, 9 * 10 ** 6)]),
          expected=constant_answer(MAX_POINTS, 62500))
suite.skip("16_recursion",
            "the input is a flat point set, so tree depth is logarithmic and not shaped by the input")
suite.skip("18_precision",
            "all coordinates and distances are integers and the statement uses no floating-point arithmetic")
suite.skip("19_collision",
            "the statement has no hash container or string keys, only integer coordinates")
suite.skip("20_heuristic_trap",
            "the nearest-neighbor answer is exact and the statement offers no greedy or approximate choice")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
