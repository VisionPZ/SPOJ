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

SAMPLE = "4\n-1 1\n-2 0\n0 0\n1 1\n0\n"


def distinct_slopes(points):
    slopes = set()
    for first in range(len(points)):
        for second in range(first + 1, len(points)):
            dx = points[second][0] - points[first][0]
            dy = points[second][1] - points[first][1]
            divisor = math.gcd(abs(dx), abs(dy))
            dx //= divisor
            dy //= divisor
            if dx < 0 or (dx == 0 and dy < 0):
                dx, dy = -dx, -dy
            slopes.add((dx, dy))
    return len(slopes)


def brute(points):
    slopes = set()
    for first in range(len(points)):
        for second in range(first + 1, len(points)):
            dx = points[second][0] - points[first][0]
            dy = points[second][1] - points[first][1]
            slopes.add(None if dx == 0 else Fraction(dy, dx))
    return len(slopes)


for trial in range(200):
    generator = random.Random(6800 + trial)
    count = generator.randint(2, 8)
    points = set()
    while len(points) < count:
        points.add((generator.randint(-5, 5), generator.randint(-5, 5)))
    points = sorted(points)
    assert distinct_slopes(points) == brute(points), points


def oracle(text):
    tokens = text.split()
    position = 0
    answers = []
    while position < len(tokens):
        count = int(tokens[position])
        position += 1
        if count == 0:
            break
        points = []
        for _ in range(count):
            points.append((int(tokens[position]), int(tokens[position + 1])))
            position += 2
        answers.append(str(distinct_slopes(points)))
    return "".join(answer + "\n" for answer in answers)


assert oracle(SAMPLE) == "4\n"


def document(cases):
    text = []
    for points in cases:
        text.append(f"{len(points)}\n")
        text.extend(f"{x} {y}\n" for x, y in points)
    text.append("0\n")
    return "".join(text)


def random_points(generator, count):
    points = []
    used = set()
    while len(points) < count:
        point = (generator.randint(-1000, 1000), generator.randint(-1000, 1000))
        if point in used:
            continue
        used.add(point)
        points.append(point)
    return points


def on_line(start, step, count):
    points = []
    x, y = start
    for _ in range(count):
        points.append((x, y))
        x += step[0]
        y += step[1]
    return points


def grid(width, height, spacing):
    return [(column * spacing, row * spacing)
            for column in range(width) for row in range(height)]


def parabola(count):
    return [(x, x * x // 1000) for x in range(-1000, -1000 + count * 10, 10)]


generator = random.Random(20261213)
MAX_CASES = [random_points(generator, 200) for _ in range(20)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
OUTPUT_CASES = [random_points(generator, 200) for _ in range(20)]
MAX_OUTPUT = document(OUTPUT_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("LINES", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    document([[(0, 0), (1, 0)]]),
    document([[(0, 0), (0, 1)]]),
    document([[(0, 0), (1, 1), (2, 2)]]),
    document([[(0, 0), (1, 0), (0, 1)]]),
    document([[(5, 5), (-3, 7)]]),
])

suite.add_many("03_boundary", [
    document([[(0, 0), (1000, 1000)]]),
    document([[(0, 0), (0, 1000)]]),
    document([[(-1000, -1000), (1000, 1000)]]),
    document([[(-1000, 1000), (1000, -1000)]]),
    document([[(x, y) for x in (-1000, 1000) for y in (-1000, 1000)]]),
    document([[(-1000, -1000), (-1000, 1000), (1000, -1000)]]),
])

suite.add_many("04_structured", [
    document([on_line((-500, -700), (5, 7), 200)]),
    document([on_line((0, -100), (0, 1), 200)]),
    document([grid(20, 10, 10)]),
    document([[(index, index * index % 101) for index in range(200)]]),
    document([sorted([(index % 20 - 10, index // 20 - 5) for index in range(200)])]),
    document([[(index % 2 * 10, index) for index in range(200)]]),
])

suite.add_many("05_adversarial", [
    document([parabola(200)]),
    document([[(999 - index, 1000 - index) for index in range(200)]]),
    document([on_line((-900, -900), (9, 9), 100) + on_line((-900, -891), (9, 9), 100)]),
    document([[(index, 1000 - index) for index in range(150)] + [(75, 500)]]),
])

suite.random_cases(lambda rng, count: document(
    [random_points(rng, rng.choice([2, 3, 5, 10, 50, 100, 200]))
     for _ in range(3 + count % 6)]),
    seeds=32, per_seed=10)


def exhaustive_blocks():
    cells = [(x, y) for x in range(3) for y in range(3)]
    cases = [list(pair) for pair in itertools.combinations(cells, 2)]
    cases += [list(triple) for triple in itertools.combinations(cells, 3)]
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "twenty_output_cases", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 4 \n-1 1\n-2 0\n0 0\n1 1\n 0 \n",
    "2\r\n0 0\r\n1 0\r\n0\r\n",
    "2\n0 0\n1 0\n\n\n2\n0 0\n0 1\n0\n",
    "2\n0\t0\n1\t0\n0\n",
])

STATE_CASE = [(0, 0), (10, 0), (0, 10), (10, 10), (5, 7)]
suite.add_many("11_state", [
    document([STATE_CASE, STATE_CASE]),
    document([STATE_CASE, list(reversed(STATE_CASE)), STATE_CASE]),
    document([STATE_CASE, [(0, 0), (1, 0)]]),
    document([[(0, 0), (1, 0)], STATE_CASE]),
])

suite.add_many("12_numeric", [
    document([[(0, 0), (1000, 0)]]),
    document([[(0, 0), (0, -1000)]]),
    document([[(1000, 1000), (-1000, -1000)]]),
    document([[(-1000, -1000), (1000, -1000)]]),
    document([[(-1000, 999), (1000, -999)]]),
    document([[(index % 2 * 1000, index // 2 * 10 - 1000) for index in range(200)]]),
])

suite.add("13_long_run", "twenty_more_max_cases",
          document([random_points(generator, 200) for _ in range(20)]))

suite.add_many("14_extreme", [
    document([[(x, y) for x in (-1000, 1000) for y in range(-1000, -950)] +
              [(x, y) for x in (-1000, 1000) for y in range(950, 1000)]]),
    document([[(-1000 + index, 1000 - index) for index in range(200)]]),
])

suite.add("15_envelope", "no_final_newline", "2\n0 0\n1 0\n0", raw=True)
suite.add("15_envelope", "trailing_spaces", "2\n0 0   \n1 0\n0\n")
suite.add("15_envelope", "crlf", "2\r\n0 0\r\n0 1\r\n0\r\n")
suite.add("15_envelope", "tabs", "3\n0\t0\n1\t0\n0\t1\n0\n", raw=True)

suite.add_many("19_collision", [
    document([grid(20, 10, 7)]),
    document([on_line((0, 0), (1, 2), 200)]),
    document([[(index, 0) for index in range(100)] + [(index, 1) for index in range(100)]]),
])

suite.add_many("20_heuristic_trap", [
    document([on_line((-999, -999), (10, 3), 200)]),
    document([[(index, 0) for index in range(100)] + [(index, 100) for index in range(100)]]),
    document([grid(10, 10, 3) + on_line((1, 1), (3, 3), 100)]),
])

suite.skip("16_recursion", "no recursion: the solution scans every point pair once")
suite.skip("17_memory", "the largest allocation is a 200-point array and a slope set")
suite.skip("18_precision", "slopes are exact reduced integers with no floating point")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
