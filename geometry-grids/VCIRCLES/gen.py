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

TAU = 2.0 * math.pi
LOW = -10000
HIGH = 10000

SAMPLE = "2\n5 6 3\n5 5 5\n"


def union_area(circles):
    unique = sorted(set(circles))
    kept = []
    for i, (x, y, r) in enumerate(unique):
        if r == 0:
            continue
        contained = False
        for j, (x2, y2, r2) in enumerate(unique):
            if i == j or r2 < r:
                continue
            dx = x2 - x
            dy = y2 - y
            gap = r2 - r
            if dx * dx + dy * dy <= gap * gap:
                contained = True
                break
        if not contained:
            kept.append((x, y, r))
    area = 0.0
    for i, (x, y, r) in enumerate(kept):
        intervals = []
        for j, (x2, y2, r2) in enumerate(kept):
            if i == j:
                continue
            dx = x2 - x
            dy = y2 - y
            d2 = dx * dx + dy * dy
            reach = r + r2
            if d2 >= reach * reach or d2 == 0:
                continue
            gap = r2 - r
            if gap >= 0 and d2 <= gap * gap:
                continue
            d = math.sqrt(d2)
            cosine = (d2 + r * r - r2 * r2) / (2.0 * d * r)
            cosine = max(-1.0, min(1.0, cosine))
            alpha = math.acos(cosine)
            theta = math.atan2(dy, dx)
            start = (theta - alpha) % TAU
            intervals.append((start, start + 2.0 * alpha))
        pieces = []
        for left, right in intervals:
            if right <= TAU:
                pieces.append((left, right))
            else:
                pieces.append((left, TAU))
                pieces.append((0.0, right - TAU))
        pieces.sort()
        covered = 0.0
        arcs = []
        for left, right in pieces:
            if left > covered:
                arcs.append((covered, left))
            if right > covered:
                covered = right
        if covered < TAU:
            arcs.append((covered, TAU))
        for a, b in arcs:
            area += 0.5 * (r * r * (b - a) + x * r * (math.sin(b) - math.sin(a))
                          - y * r * (math.cos(b) - math.cos(a)))
    return area if area > 0.0 else 0.0


def oracle(text):
    tokens = text.split()
    position = 0
    n = int(tokens[position])
    position += 1
    circles = []
    for _ in range(n):
        circles.append((int(tokens[position]), int(tokens[position + 1]),
                        int(tokens[position + 2])))
        position += 3
    return "%.5f\n" % union_area(circles)


def margin(area):
    scaled = area * 1e5
    return abs((scaled - math.floor(scaled)) - 0.5)


def valid(circle):
    x, y, r = circle
    return (r >= 0 and LOW <= x - r and x + r <= HIGH
            and LOW <= y - r and y + r <= HIGH)


def document(circles):
    for circle in circles:
        assert valid(circle), circle
    assert margin(union_area(circles)) > 0.02, circles
    text = f"{len(circles)}\n"
    for x, y, r in circles:
        text += f"{x} {y} {r}\n"
    return text


def two_circle_union(r1, r2, d):
    if d >= r1 + r2:
        return math.pi * (r1 * r1 + r2 * r2)
    if d <= abs(r1 - r2):
        big = max(r1, r2)
        return math.pi * big * big
    a1 = math.acos((d * d + r1 * r1 - r2 * r2) / (2.0 * d * r1))
    a2 = math.acos((d * d + r2 * r2 - r1 * r1) / (2.0 * d * r2))
    lens = math.sqrt((-d + r1 + r2) * (d + r1 - r2)
                     * (d - r1 + r2) * (d + r1 + r2))
    overlap = r1 * r1 * a1 + r2 * r2 * a2 - 0.5 * lens
    return math.pi * (r1 * r1 + r2 * r2) - overlap


def grid_area(circles, steps=220):
    kept = [c for c in circles if c[2] > 0]
    if not kept:
        return 0.0
    lo_x = min(x - r for x, y, r in kept)
    hi_x = max(x + r for x, y, r in kept)
    lo_y = min(y - r for x, y, r in kept)
    hi_y = max(y + r for x, y, r in kept)
    dx = (hi_x - lo_x) / steps
    dy = (hi_y - lo_y) / steps
    total = 0
    for i in range(steps):
        px = lo_x + (i + 0.5) * dx
        for j in range(steps):
            py = lo_y + (j + 0.5) * dy
            for x, y, r in kept:
                if (px - x) ** 2 + (py - y) ** 2 <= r * r:
                    total += 1
                    break
    return total * dx * dy


assert oracle(SAMPLE) == "78.53982\n"
assert oracle("1\n0 0 1\n") == "3.14159\n"
assert oracle("2\n0 0 1\n2 0 1\n") == "6.28319\n"

checker = random.Random(424242)
for _ in range(300):
    r1 = checker.randint(1, 10000)
    r2 = checker.randint(1, 10000)
    d = checker.randint(0, r1 + r2 + 10)
    got = union_area([(0, 0, r1), (d, 0, r2)])
    want = two_circle_union(r1, r2, d)
    assert abs(got - want) <= 1e-4, (r1, r2, d, got, want)

hexagon = [(int(round(1500 * math.cos(k * TAU / 6))),
            int(round(1500 * math.sin(k * TAU / 6))), 1000) for k in range(6)]
trap = [(0, 0, 10), (14, 0, 10), (0, 14, 10), (-14, 0, 10), (0, -14, 10)]
for sample_circles in (hexagon, trap):
    exact = union_area(sample_circles)
    estimate = grid_area(sample_circles)
    assert abs(exact - estimate) <= 0.02 * exact, (exact, estimate)


def random_circles(rng, count):
    circles = []
    for _ in range(count):
        r = rng.choice([0, rng.randint(1, 10), rng.randint(1, 1000),
                        rng.randint(1, 5000), rng.randint(1, 10000)])
        x = rng.randint(r - 10000, 10000 - r)
        y = rng.randint(r - 10000, 10000 - r)
        circles.append((x, y, r))
    return circles


def well_separated(circles):
    for i in range(len(circles)):
        for j in range(i + 1, len(circles)):
            x1, y1, r1 = circles[i]
            x2, y2, r2 = circles[j]
            if r1 == 0 or r2 == 0:
                continue
            d = math.hypot(x2 - x1, y2 - y1)
            if 0.0 < abs(d - (r1 + r2)) < 0.5:
                return False
            if 0.0 < abs(d - abs(r1 - r2)) < 0.5:
                return False
    return True


def stable_document(rng, count):
    while True:
        circles = random_circles(rng, count)
        if not well_separated(circles):
            continue
        if margin(union_area(circles)) > 0.02:
            return document(circles)


MAX_INPUT = document([(-9000, -9000, 1000)] * 50)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
assert len(MAX_INPUT.encode("ascii")) == 3 + 50 * len("-9000 -9000 1000\n")

MAX_OUTPUT = document([(5000, 5000, 5000), (-5000, 5000, 5000),
                       (5000, -5000, 5000), (-5000, -5000, 5000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_OUTPUT_EXPECTED.encode("ascii")) == 16, MAX_OUTPUT_EXPECTED

suite = Suite("VCIRCLES", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(0, 0, 0)]),
    document([(0, 0, 1)]),
    document([(0, 0, 1), (0, 0, 1)]),
    document([(0, 0, 1), (2, 0, 1)]),
    document([(0, 0, 5), (0, 0, 1)]),
    document([(0, 0, 1), (1, 0, 1)]),
])
suite.add_many("03_boundary", [
    document([(10000, 10000, 0)]),
    document([(-10000, -10000, 0)]),
    document([(0, 0, 10000)]),
    document([(9999, -9999, 1), (-9999, 9999, 1)]),
    document([(9999, 0, 1), (-9999, 0, 1)]),
    document([(0, -9999, 1), (0, 9999, 1)]),
])
suite.add_many("04_structured", [
    document([(i, 0, 3) for i in range(50)]),
    document([(0, 0, r) for r in range(1, 51)]),
    document([(i - 25, i - 25, 5) for i in range(50)]),
    document([(0, 0, 10)] * 50),
    document(hexagon),
])
suite.add_many("05_adversarial", [
    document([(int(round(3000 * math.cos(k * TAU / 50))),
               int(round(3000 * math.sin(k * TAU / 50))), 4000) for k in range(50)]),
    document([(int(round(4000 * math.cos(k * TAU / 50))),
               int(round(4000 * math.sin(k * TAU / 50))), 5000) for k in range(50)]),
    document([(i * 350 - 8575, 0, 300) for i in range(50)]),
    document([(int(round(2500 * math.cos(k * TAU / 6))),
               int(round(2500 * math.sin(k * TAU / 6))), 1000) for k in range(6)]),
])

suite.random_cases(lambda rng, count: stable_document(rng, rng.randint(1, count)),
                   seeds=32, per_seed=50)


def exhaustive_blocks():
    pool = [(0, 0, 2), (1, 0, 2), (0, 1, 3), (3, 0, 1), (2, 2, 1)]
    combos = []
    for size in (1, 2):
        for combo in itertools.combinations_with_replacement(pool, size):
            circles = list(combo)
            if margin(union_area(circles)) <= 0.02:
                continue
            combos.append(circles)
    for index in range(0, len(combos), 10):
        block = [circle for combo in combos[index:index + 10] for circle in combo]
        yield f"g{index:03d}", document(block)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "longest_lines", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "corner_cover", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 5 6 3 \n 5 5 5 \n",
    "2\r\n5 6 3\r\n5 5 5\r\n",
    "2\n+5 6 003\n5 5 5\n",
])
suite.add_many("11_state", [
    document([(5, 5, 10)] * 50),
    document([(1, 2, 3), (4, 5, 6), (1, 2, 3)]),
    document([(1, 2, 3), (4, 5, 6)]),
    document([(4, 5, 6), (1, 2, 3)]),
])
suite.add_many("12_numeric", [
    document([(-9999, -9999, 1), (9999, 9999, 1), (-9999, 9999, 0), (9999, -9999, 0)]),
    document([(0, 0, 10000), (0, 0, 9999)]),
    document([(10000, 10000, 0)] * 10),
])
suite.add_many("13_long_run", [
    document([(0, 0, 9999)] * 50),
    document([(i * 300 - 7350, 0, 200) for i in range(50)]),
    document([(i - 25, 0, 500) for i in range(50)]),
])
suite.add("14_extreme", "combined_maxima", document(
    [(0, 0, 10000)]
    + [(sx * 7000, sy * 7000, 3000) for sx in (-1, 1) for sy in (-1, 1)]
    + [(int(round(9000 * math.cos(k * TAU / 45))),
        int(round(9000 * math.sin(k * TAU / 45))), 900) for k in range(45)]))
suite.add("15_envelope", "no_final_newline", "2\n5 6 3\n5 5 5", raw=True)
suite.add("15_envelope", "tabs", "2\n5\t6\t3\n5\t5\t5\n")
suite.add("15_envelope", "trailing_spaces", "2 \n5 6 3   \n5 5 5\t\n")
suite.skip("16_recursion",
           "N is at most 50, so the interval merge is a flat iterative loop")
suite.skip("17_memory",
           "at most 50 circles keep a few hundred intervals in vectors")
suite.add_many("18_precision", [
    document([(-5000, 0, 5000), (5000, 0, 5000)]),
    document([(-5000, 0, 5000), (4999, 0, 5000)]),
    document([(0, 0, 5000), (3, 0, 4998)]),
    document([(0, 0, 5000), (2, 0, 4999)]),
    document([(0, 0, 5000), (1, 0, 5000)]),
])
suite.skip("19_collision",
           "the geometry uses no hashing, only a sorted interval vector")
suite.add_many("20_heuristic_trap", [
    document(trap),
    document([(0, 0, 100), (50, 0, 100), (100, 0, 100), (150, 0, 100)]),
    document([(0, 0, 1000)]
             + [(int(round(1000 * math.cos(k * TAU / 3))),
                 int(round(1000 * math.sin(k * TAU / 3))), 600) for k in range(3)]),
])

report = suite.write()
assert report["max_input_bytes"] == len(MAX_INPUT.encode("ascii"))
assert report["max_output_bytes"] == len(MAX_OUTPUT_EXPECTED.encode("ascii"))
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
