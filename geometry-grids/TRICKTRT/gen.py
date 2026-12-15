#!/usr/bin/env python3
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

SAMPLE = """2
1.5 1.5
3 0

1
0 0

4
1 4
4 4
-3 3
2 4

5
4 7
-4 0
7 -6
-2 4
8 -5

0
"""

SAMPLE_EXPECTED = ("1.500000000 1.500000000\n"
                   "0.000000000 0.000000000\n"
                   "1.000000000 5.000000000\n"
                   "3.136363636 7.136363636\n")


def parse(text):
    tokens = text.split()
    cases = []
    position = 0
    while position < len(tokens):
        count = int(tokens[position])
        position += 1
        if count == 0:
            break
        cases.append([(float(tokens[position + 2 * index]),
                       float(tokens[position + 2 * index + 1]))
                      for index in range(count)])
        position += 2 * count
    return cases


def solve_case(points):
    count = len(points)
    xs = [point[0] for point in points]
    ys = [point[1] for point in points]
    low = 0.0
    high = 0.0
    for index in range(count):
        high = max(high, math.sqrt(xs[index] * xs[index] + ys[index] * ys[index]))
    for _ in range(100):
        middle = 0.5 * (low + high)
        if middle == low or middle == high:
            break
        lower = -1e300
        upper = 1e300
        possible = True
        for index in range(count):
            remaining = middle * middle - ys[index] * ys[index]
            if remaining < 0.0:
                possible = False
                break
            reach = math.sqrt(remaining)
            lower = max(lower, xs[index] - reach)
            upper = min(upper, xs[index] + reach)
        if possible and lower <= upper:
            high = middle
        else:
            low = middle
    lower = -1e300
    upper = 1e300
    for index in range(count):
        remaining = high * high - ys[index] * ys[index]
        reach = math.sqrt(remaining if remaining > 0.0 else 0.0)
        lower = max(lower, xs[index] - reach)
        upper = min(upper, xs[index] + reach)
    meeting = 0.5 * (lower + upper)
    slowest = 0.0
    for index in range(count):
        dx = xs[index] - meeting
        slowest = max(slowest, math.sqrt(dx * dx + ys[index] * ys[index]))
    return meeting, slowest


def oracle(text):
    lines = []
    for points in parse(text):
        meeting, slowest = solve_case(points)
        lines.append(f"{meeting:.9f} {slowest:.9f}")
    return "\n".join(lines) + "\n" if lines else ""


assert oracle(SAMPLE) == SAMPLE_EXPECTED, oracle(SAMPLE)


def exact_squared_radius(points):
    fractions = [(Fraction(x), Fraction(y)) for x, y in points]
    candidates = [x for x, _ in fractions]
    for first in range(len(fractions)):
        xi, yi = fractions[first]
        for second in range(first + 1, len(fractions)):
            xj, yj = fractions[second]
            if xi == xj:
                continue
            candidates.append((xj * xj - xi * xi + yj * yj - yi * yi)
                              / (2 * (xj - xi)))
    best = None
    for meeting in candidates:
        value = max((meeting - x) * (meeting - x) + y * y for x, y in fractions)
        if best is None or value < best:
            best = value
    return best


for trial in range(200):
    generator = random.Random(5100 + trial)
    wanted = generator.randint(1, 5)
    chosen = set()
    while len(chosen) < wanted:
        chosen.add((generator.randint(-4, 4), generator.randint(-4, 4)))
    point_set = list(chosen)
    meeting, slowest = solve_case(point_set)
    exact = float(exact_squared_radius(point_set))
    assert abs(slowest * slowest - exact) <= 1e-6 * max(1.0, exact), (point_set, meeting, slowest, exact)


def document(cases, fmt=lambda value: f"{value}"):
    text = ""
    for points in cases:
        text += f"{len(points)}\n"
        for x, y in points:
            text += f"{fmt(x)} {fmt(y)}\n"
        text += "\n"
    text += "0\n"
    return text


def distinct(pairs):
    seen = set()
    result = []
    for point in pairs:
        if point in seen:
            continue
        seen.add(point)
        result.append(point)
    return result


generator = random.Random(20261210)
max_points = set()
while len(max_points) < 50000:
    max_points.add((round(generator.uniform(-200000, 200000), 6),
                    round(generator.uniform(-200000, 200000), 6)))
MAX_INPUT = document([sorted(max_points)], fmt=lambda value: f"{value:.6f}")
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[(200000.0, 200000.0)]], fmt=lambda value: f"{value:.6f}")
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

long_line = [(index - 25000, (index % 7) * 0.5) for index in range(50000)]
LONG_INPUT = document([long_line])
LONG_INPUT_EXPECTED = oracle(LONG_INPUT)

extreme_points = [((200000.0 if index % 2 == 0 else -200000.0),
                   (-199999.999999 if index % 2 == 0 else 199999.999999))
                  for index in range(50000)]
EXTREME_INPUT = document([extreme_points], fmt=lambda value: f"{value:.6f}")
EXTREME_INPUT_EXPECTED = oracle(EXTREME_INPUT)

memory_generator = random.Random(777001)
memory_points = set()
while len(memory_points) < 50000:
    angle = memory_generator.uniform(0.0, 2.0 * math.pi)
    radius = memory_generator.uniform(0.0, 200000.0)
    memory_points.add((round(radius * math.cos(angle), 6),
                       round(radius * math.sin(angle), 6)))
MEMORY_INPUT = document([sorted(memory_points)], fmt=lambda value: f"{value:.6f}")
MEMORY_INPUT_EXPECTED = oracle(MEMORY_INPUT)

suite = Suite("TRICKTRT", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[(0.0, 0.0)]]),
    document([[(5.0, 0.0)]]),
    document([[(0.0, 7.0)]]),
    document([[(-3.0, 4.0)]]),
    document([[(1.0, 1.0), (1.0, -1.0)]]),
    document([[(0.0, 0.0), (4.0, 0.0)]]),
])
suite.add_many("03_boundary", [
    document([[(200000.0, 200000.0)]]),
    document([[(-200000.0, -200000.0)]]),
    document([[(200000.0, 0.0)]]),
    document([[(-200000.0, 0.0)]]),
    document([[(-200000.0, 0.0), (200000.0, 0.0)]]),
    document([[(200000.0, 0.000001), (-200000.0, -0.000001)]]),
])
suite.add_many("04_structured", [
    document([[((index - 500) * 400.0, 0.0) for index in range(1000)]]),
    document([[(12345.5, (index - 500) * 400.0) for index in range(1000)]]),
    document([[(-1000.0 - index, 250.0) for index in range(500)] + [(1000.0 + index, 250.0) for index in range(500)]]),
    document([[(index * 7.0, index * 3.0) for index in range(1000)]]),
    document([[(index % 2 * 500.0, index * 1.5) for index in range(1000)]]),
])
suite.add_many("05_adversarial", [
    document([[(-100000.0, 1000.0), (-99999.0, -1000.0), (100000.0, 500.0), (99999.0, -500.0)]]),
    document([[(0.0, 0.0), (0.0, 100.0), (100.0, 0.0), (100.0, 100.0)]]),
    document([[(-200000.0, 199999.0), (200000.0, 199999.0), (0.0, -199999.0)]]),
    document([[(index * 400.0 - 100000.0, 199999.0 if index % 2 == 0 else -199999.0) for index in range(500)]]),
])

suite.random_cases(lambda rng, count: document([distinct(
    [(round(rng.uniform(-200000, 200000), 3), round(rng.uniform(-200000, 200000), 3))
     for _ in range(rng.randint(1, 40))])], fmt=lambda value: f"{value:.3f}"),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    grid = [(x, y) for x in range(-1, 2) for y in range(0, 3)]
    import itertools
    cases = [list(combo) for combo in itertools.combinations(grid, 3)]
    for index in range(0, len(cases), 12):
        yield f"g{index:03d}", document(cases[index:index + 12])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "fifty_thousand", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "longest_line", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 5  7 \n 0 \n",
    "1\r\n5 7\r\n0\r\n",
    "1\n5\t7\n0\n",
    "1\n1e+3 -2.5e-2\n0\n",
    "1\n1 1\n\n2\n3 4\n-5 6\n\n0\n",
    "1\n+5.5 +7.25\n0\n",
])
suite.add_many("11_state", [
    document([[(0.0, 1.0)], [(100.0, 2.0)], [(0.0, 1.0)], [(100.0, 2.0)]]),
    document([[(200000.0, 200000.0)], [(0.0, 0.0)], [(200000.0, 200000.0)]]),
])
suite.add_many("12_numeric", [
    document([[(-200000.0, 200000.0), (200000.0, -200000.0), (-200000.0, -200000.0), (200000.0, 200000.0)]]),
    document([[(0.000001, -0.000001), (-0.000001, 0.000001)]]),
    document([[(199999.999999, 0.000001), (-199999.999999, -0.000001)]]),
    document([[(0.0, 1.0), (1.0, 0.0)]]),
    document([[(5.0, 3.0), (5.0, -3.0)]]),
])
suite.add("13_long_run", "long_line", LONG_INPUT, expected=LONG_INPUT_EXPECTED)
suite.add("14_extreme", "combined_maxima", EXTREME_INPUT, expected=EXTREME_INPUT_EXPECTED)
suite.add("15_envelope", "no_final_newline", "1\n5 7\n0", raw=True)
suite.add("15_envelope", "no_sentinel", "1\n5 7", raw=True)
suite.add_many("15_envelope", [
    "2\n5\t7\n-3\t-4\n0\n",
    "2\r\n5 7\r\n-3 -4\r\n0\r\n",
    "1\n5 7 \n0 \n",
    "0001\n0005.0 0007.0\n0000\n",
])
suite.skip("16_recursion", "the algorithm is an iterative binary search over the radius")
suite.add("17_memory", "fifty_thousand_circle", MEMORY_INPUT, expected=MEMORY_INPUT_EXPECTED)
suite.add_many("18_precision", [
    document([[(0.0, 0.0), (3.0, 4.0)]]),
    document([[(0.0, 0.0), (1.0, 0.0), (2.0, 0.0)]]),
    document([[(0.0, 0.0), (10.0, 0.0), (5.0, 0.000001)]]),
    document([[(0.123456, -0.654321), (-0.123456, 0.654321), (0.111111, 0.222222)]]),
    document([[(-1.0, 0.0), (1.0, 0.0), (0.0, 1.0)]]),
])
suite.skip("19_collision", "points are scanned in input order, never hashed or grouped by key")
suite.add_many("20_heuristic_trap", [
    document([[(-100.0, 0.0), (100.0, 100.0)]]),
    document([[(0.0, 0.0), (10.0, 1.0)]]),
    document([[(0.0, 0.0), (1.0, 0.0), (100.0, 100.0)]]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
