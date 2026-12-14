#!/usr/bin/env python3
import itertools
import math
import random
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "4\n1 1\n1 0\n0 1\n0 0\n"


def cross(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def dist2(a, b):
    return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2


def incircle(a, b, c, d):
    ax, ay = a[0] - d[0], a[1] - d[1]
    bx, by = b[0] - d[0], b[1] - d[1]
    cx, cy = c[0] - d[0], c[1] - d[1]
    return ((ax * ax + ay * ay) * (bx * cy - by * cx)
            - (bx * bx + by * by) * (ax * cy - ay * cx)
            + (cx * cx + cy * cy) * (ax * by - ay * bx))


def contained(circle, point, points):
    kind = circle[0]
    if kind == 0:
        return points[circle[1]] == point
    if kind == 1:
        a, b = points[circle[1]], points[circle[2]]
        return ((point[0] - a[0]) * (point[0] - b[0])
                + (point[1] - a[1]) * (point[1] - b[1])) <= 0
    a, b, c = points[circle[1]], points[circle[2]], points[circle[3]]
    return incircle(a, b, c, point) * cross(a, b, c) >= 0


def mec(points):
    points = list(points)
    circle = (0, 0, 0, 0)
    for i in range(1, len(points)):
        if contained(circle, points[i], points):
            continue
        circle = (0, i, 0, 0)
        for j in range(i):
            if contained(circle, points[j], points):
                continue
            circle = (1, i, j, 0)
            for k in range(j):
                if contained(circle, points[k], points):
                    continue
                if cross(points[i], points[j], points[k]) == 0:
                    dij = dist2(points[i], points[j])
                    dik = dist2(points[i], points[k])
                    djk = dist2(points[j], points[k])
                    if dij >= dik and dij >= djk:
                        circle = (1, i, j, 0)
                    elif dik >= djk:
                        circle = (1, i, k, 0)
                    else:
                        circle = (1, j, k, 0)
                else:
                    circle = (2, i, j, k)
    return circle


def exact_diameter_sq(points, circle):
    kind = circle[0]
    if kind == 0:
        return Fraction(0)
    if kind == 1:
        return Fraction(dist2(points[circle[1]], points[circle[2]]))
    a, b, c = points[circle[1]], points[circle[2]], points[circle[3]]
    area = cross(a, b, c)
    return Fraction(dist2(a, b) * dist2(a, c) * dist2(b, c), area * area)


def brute_diameter_sq(points):
    best = None
    for i in range(len(points)):
        for j in range(i + 1, len(points)):
            a, b = points[i], points[j]
            if all((p[0] - a[0]) * (p[0] - b[0]) + (p[1] - a[1]) * (p[1] - b[1]) <= 0
                   for p in points):
                value = Fraction(dist2(a, b))
                best = value if best is None or value < best else best
    for i in range(len(points)):
        for j in range(i + 1, len(points)):
            for k in range(j + 1, len(points)):
                a, b, c = points[i], points[j], points[k]
                area = cross(a, b, c)
                if area == 0:
                    continue
                if any(incircle(a, b, c, p) * area < 0 for p in points):
                    continue
                value = Fraction(dist2(a, b) * dist2(a, c) * dist2(b, c), area * area)
                best = value if best is None or value < best else best
    return best if best is not None else Fraction(0)


for trial in range(400):
    generator = random.Random(9100 + trial)
    count = generator.randint(1, 6)
    sample_points = [(generator.randint(0, 6), generator.randint(0, 6))
                     for _ in range(count)]
    assert exact_diameter_sq(sample_points, mec(sample_points)) == \
        brute_diameter_sq(sample_points), sample_points


def format_diameter(value):
    if value == 0:
        return "0.00"
    diameter = math.sqrt(float(value.numerator) / float(value.denominator))
    scaled = diameter * 100.0
    if abs((scaled - math.floor(scaled)) - 0.5) < 1e-4:
        raise ValueError(f"diameter {diameter} sits on a rounding boundary")
    return f"{diameter:.2f}"


def document(points):
    text = f"{len(points)}\n"
    for x, y in points:
        text += f"{x} {y}\n"
    return text


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    points = [(int(tokens[1 + 2 * i]), int(tokens[2 + 2 * i])) for i in range(count)]
    return format_diameter(exact_diameter_sq(points, mec(points))) + "\n"


assert oracle(SAMPLE) == "1.41\n"

MAX_INPUT = document([(1000, 1000)] * 300)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(0, 0), (1000, 1000)] * 150)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("QCJ4", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(5, 6)]),
    document([(7, 7), (7, 7)]),
    document([(10, 10), (20, 20)]),
    document([(0, 5), (1, 5), (2, 5)]),
    document([(0, 5), (0, 5), (9, 9)]),
    document([(0, 5), (9, 9), (0, 5)]),
])
suite.add_many("03_boundary", [
    document([(1000, 1000)]),
    document([(0, 0), (1000, 1000)]),
    document([(0, 1000), (1000, 0)]),
    document([(0, 0), (1000, 0), (0, 1000)]),
    document([(0, 0), (500, 0), (1000, 0)]),
    document([(0, 0), (1000, 0), (0, 1000), (1000, 1000)]),
    document([(0, 0), (0, 1000)]),
])
suite.add_many("04_structured", [
    document([(i, 500) for i in range(300)]),
    document([(299 - i, 500) for i in range(300)]),
    document([(500, 500)] * 300),
    document([(x * 50, y * 50) for x in range(20) for y in range(15)]),
    document([(i, i % 2 * 1000) for i in range(300)]),
    document([(i % 2 * 1000, i) for i in range(300)]),
])


def circle_points(radius, center, count):
    result = []
    for index in range(count):
        angle = 2.0 * math.pi * index / count
        x = center[0] + int(round(radius * math.cos(angle)))
        y = center[1] + int(round(radius * math.sin(angle)))
        result.append((min(1000, max(0, x)), min(1000, max(0, y))))
    return result


suite.add_many("05_adversarial", [
    document(circle_points(500, (500, 500), 300)),
    document(circle_points(300, (500, 500), 300)),
    document([(i, i) for i in range(150)] + [(1000 - i, 1000 - i) for i in range(150)]),
    document([(0, 0), (1000, 0), (500, 500)]),
    document([(3, 3), (997, 3), (500, 862)]),
])

suite.random_cases(lambda rng, limit: document(
    [(rng.randint(0, 1000), rng.randint(0, 1000))
     for _ in range(rng.randint(1, limit))]), seeds=32, per_seed=120)


def exhaustive_blocks():
    grid = [(0, 0), (0, 1), (1, 0), (1, 1)]
    items = []
    for size in range(1, 5):
        for combo in itertools.combinations_with_replacement(grid, size):
            items.append(document(list(combo)))
    for index in range(0, len(items), 10):
        for offset, text in enumerate(items[index:index + 10]):
            yield f"g{index + offset:03d}", text


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "all_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "opposite_corners", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 4 \n 1 1 \n 1 0 \n 0 1 \n 0 0 \n",
    "4\r\n1 1\r\n1 0\r\n0 1\r\n0 0\r\n",
    "4\n\n1 1\n\n\n1 0\n0 1\n0 0\n",
    "4\n001 01\n01 00\n00 01\n000 000\n",
])
suite.add_many("11_state", [
    document([(42, 42)] * 300),
    document([(i % 7, i % 5) for i in range(300)]),
])
suite.add_many("12_numeric", [
    document([(0, 0), (1000, 1000), (0, 1000)]),
    document([(0, 0), (1000, 0), (1000, 1000)]),
    document([(1000, 1000), (0, 0), (1000, 0), (0, 1000)]),
    document([(1000, 0), (0, 1000)]),
    document([(0, 1000), (1000, 0)] * 150),
])
suite.add_many("13_long_run", [
    document([(i * 7 % 1001, 500) for i in range(300)]),
    document([(i * 3 % 1001, i * 13 % 1001) for i in range(300)]),
    document([(i, 1000 - i) for i in range(300)]),
    document([(i * 10 % 1001, i * 10 % 1001) for i in range(300)]),
])
suite.add_many("14_extreme", [
    document([(i % 2 * 1000, (i // 2) % 2 * 1000) for i in range(300)]),
    document([(1000 if i % 3 else 0, 1000 if i % 5 < 2 else 0) for i in range(300)]),
])
suite.add("15_envelope", "no_final_newline", "4\n1 1\n1 0\n0 1\n0 0", raw=True)
suite.add_many("15_envelope", [
    "4\n1\t1\n1\t0\n0\t1\n0\t0\n",
    "4 \n1 1 \n1 0 \n0 1 \n0 0 \n",
    "+4\n+1 +1\n1 0\n0 1\n0 0\n",
])
suite.skip("16_recursion", "the incremental search is iterative, with no recursion anywhere")
suite.skip("17_memory", "the whole state is 300 points, a few kilobytes in one vector")
suite.add_many("18_precision", [
    document([(0, 0), (3, 0), (0, 4)]),
    document([(0, 0), (30, 40)]),
    document([(0, 0), (6, 0), (0, 8)]),
    document([(0, 0), (5, 0)]),
])
suite.skip("19_collision", "no hashing, no maps, only integer geometry on a vector")
suite.add_many("20_heuristic_trap", [
    document([(0, 0), (1000, 0), (500, 866)]),
    document([(0, 0), (10, 0), (1, 1)]),
    document([(0, 0), (1000, 0), (500, 866), (500, 500)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
