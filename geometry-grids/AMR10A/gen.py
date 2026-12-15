#!/usr/bin/env python3
import random
import sys
from math import atan2, cos, gcd, pi, sin
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "4 2\n0 0\n0 1\n1 2\n1 0\n1 3\n0 2\n"


def oracle(text):
    tokens = text.split()
    position = 0
    n = int(tokens[position])
    q = int(tokens[position + 1])
    position += 2
    points = []
    for _ in range(n):
        points.append((int(tokens[position]), int(tokens[position + 1])))
        position += 2
    prefix = [0] * n
    for i in range(1, n):
        prefix[i] = (prefix[i - 1] + points[i - 1][0] * points[i][1]
                     - points[i - 1][1] * points[i][0])
    total = abs(prefix[n - 1] + points[n - 1][0] * points[0][1]
                - points[n - 1][1] * points[0][0])
    lines = []
    for _ in range(q):
        a = int(tokens[position])
        b = int(tokens[position + 1])
        position += 2
        if a > b:
            a, b = b, a
        part = abs(prefix[b] - prefix[a] + points[b][0] * points[a][1]
                   - points[b][1] * points[a][0])
        small = min(part, total - part)
        lines.append(f"{small // 2}.{5 if small % 2 else 0}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "0.5\n0.5\n"


def document(points, queries):
    text = f"{len(points)} {len(queries)}\n"
    for x, y in points:
        text += f"{x} {y}\n"
    for a, b in queries:
        text += f"{a} {b}\n"
    return text


def valid_queries(n):
    return [(a, b) for b in range(n) for a in range(b - 1)]


def rectangle(width, height, ox=0, oy=0):
    return [(ox, oy), (ox, oy + height), (ox + width, oy + height), (ox + width, oy)]


def hull(points):
    pts = sorted(set(points))
    if len(pts) <= 2:
        return pts

    def turn(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower = []
    for p in pts:
        while len(lower) >= 2 and turn(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper = []
    for p in reversed(pts):
        while len(upper) >= 2 and turn(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    result = lower[:-1] + upper[:-1]
    result.reverse()
    return result


def circle_polygon(radius, count):
    points = []
    for index in range(count):
        angle = 2 * pi * index / count
        points.append((round(radius * cos(angle)), round(radius * sin(angle))))
    return hull(points)


def random_polygon(rng, limit):
    while True:
        count = rng.randint(6, 30)
        base = rng.uniform(0.3 * limit, limit)
        points = []
        for index in range(count):
            angle = 2 * pi * index / count
            angle += rng.uniform(-0.5, 0.5) * 2 * pi / count
            radius = base * rng.uniform(0.7, 1.0)
            points.append((round(radius * cos(angle)), round(radius * sin(angle))))
        polygon = hull(points)
        if len(polygon) >= 4:
            return polygon


def edge_polygon(pair_count, radius):
    pairs = []
    for a in range(1, radius + 1):
        for b in range(1, radius + 1):
            if a * a + b * b <= radius * radius and gcd(a, b) == 1:
                pairs.append((a, b))
    pairs.sort(key=lambda vector: atan2(vector[1], vector[0]))
    step = max(1, len(pairs) // pair_count)
    chosen = pairs[::step][:pair_count]
    assert len(chosen) == pair_count
    edges = chosen + [(-a, -b) for a, b in chosen]
    edges.sort(key=lambda vector: atan2(vector[1], vector[0]))
    points = []
    x = 0
    y = 0
    for dx, dy in edges:
        points.append((x, y))
        x += dx
        y += dy
    assert (x, y) == (0, 0)
    points.reverse()
    return points


BIG_POINTS = edge_polygon(25000, 800)
assert max(max(abs(x), abs(y)) for x, y in BIG_POINTS) <= 20000000

MAX_INPUT = document(BIG_POINTS, [(49997, 49999)] * 50000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_SQUARE = [(-20000000, -20000000), (-20000000, 20000000),
              (20000000, 20000000), (20000000, -20000000)]
MAX_OUTPUT = document(MAX_SQUARE, [(0, 2)] * 50000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("AMR10A", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(rectangle(1, 1), valid_queries(4)),
    document(rectangle(2, 1), valid_queries(4)),
    document(rectangle(1, 2, -1, -1), valid_queries(4)),
    document([(0, 0), (1, -1), (2, 0), (1, 1)], valid_queries(4)),
])
suite.add_many("03_boundary", [
    document(MAX_SQUARE, valid_queries(4)),
    document(rectangle(1, 1), [(0, 2)]),
    document(rectangle(1, 1), [(0, 3)]),
    document([(-1, -1), (-1, 1), (1, 1), (1, -1)], valid_queries(4)),
    document([(0, 0), (0, 20000000), (20000000, 20000000), (20000000, 0)],
             [(0, 2), (1, 3)]),
])
suite.add_many("04_structured", [
    document([(2, 0), (1, 1), (-1, 1), (-2, 0), (-1, -1), (1, -1)], valid_queries(6)),
    document(circle_polygon(1000, 100), [(0, 50), (10, 90), (0, 99)]),
    document(rectangle(100000, 1), [(0, 2), (1, 3)]),
    document([(0, 1000), (1000, 0), (0, -1000), (-1000, 0)], valid_queries(4)),
    document([(3, 0), (2, 2), (0, 3), (-2, 2), (-3, 0), (-2, -2), (0, -3), (2, -2)],
             [(0, 4), (1, 5), (2, 6), (0, 7)]),
])
suite.add_many("05_adversarial", [
    document(BIG_POINTS, [(0, 25000), (1, 49999), (24999, 25001)]),
    document(rectangle(20000000, 1), [(0, 2), (1, 3)]),
    document(MAX_SQUARE, [(0, 2), (1, 3)]),
    document(circle_polygon(20000000, 5000), [(0, 2500), (100, 2600)]),
])

def random_block(rng, count):
    polygon = random_polygon(rng, rng.choice([10, 1000, 1000000, 20000000]))
    queries = [rng.choice(valid_queries(len(polygon))) for _ in range(count)]
    return document(polygon, queries)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    index = 0
    for width in range(1, 4):
        for height in range(1, 4):
            yield f"g{index:03d}", document(rectangle(width, height, -width, -height),
                                           valid_queries(4))
            index += 1
    for size in range(1, 4):
        diamond = [(0, size), (size, 0), (0, -size), (-size, 0)]
        yield f"g{index:03d}", document(diamond, valid_queries(4))
        index += 1


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "fifty_thousand_each", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "huge_square", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 4  2 \n 0 0 \n 0 1 \n 1 2 \n 1 0 \n 1 3 \n 0 2 \n",
    "4 2\r\n0 0\r\n0 1\r\n1 2\r\n1 0\r\n1 3\r\n0 2\r\n",
    "4\t2\n0\t0\n0\t1\n1\t2\n1\t0\n1\t3\n0\t2\n",
    "04 02\n00 00\n00 01\n01 02\n01 00\n01 03\n00 02\n",
])
suite.add_many("11_state", [
    document(rectangle(2, 2), [(0, 2), (0, 2), (0, 2)]),
    document(rectangle(2, 2), [(0, 2), (1, 3), (0, 2), (1, 3)]),
])
suite.add_many("12_numeric", [
    document([(-19999999, -19999999), (-19999999, 19999999),
              (19999999, 19999999), (19999999, -19999999)], [(0, 2), (1, 3)]),
    document([(-20000000, -20000000), (-20000000, 19999999),
              (20000000, 19999999), (20000000, -20000000)], [(0, 2)]),
    document(circle_polygon(20000000, 3000), [(0, 1500), (700, 2200)]),
    document([(0, 0), (1, 0), (1, 1), (0, 1)], [(0, 2), (1, 3)]),
])
suite.add("13_long_run", "max_n_one_query",
          document(BIG_POINTS, [(12345, 40000)]))
suite.add("14_extreme", "combined_maxima",
          document(BIG_POINTS, [(0, 49999)] * 25000 + [(1, 49998)] * 25000))
suite.add_many("15_envelope", [
    "4 1\n0 0\n0 1\n1 2\n1 0\n1\t3\n",
    "4 1\r\n0 0\r\n0 1\r\n1 2\r\n1 0\r\n1 3\r\n",
])
suite.add("15_envelope", "no_final_newline",
          document(rectangle(3, 1), [(0, 2)]).rstrip("\n"), raw=True)
suite.skip("16_recursion", "the solution is one flat prefix-sum loop with no recursion")
suite.skip("17_memory", "the state is two fixed 50000-entry arrays, exercised by max input")
suite.skip("18_precision", "areas are exact halves of integers, so no rounding exists")
suite.skip("19_collision", "no hashing or keyed container is used anywhere in the solution")
suite.skip("20_heuristic_trap", "the chord split is computed exactly, with no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
