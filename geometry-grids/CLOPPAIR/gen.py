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

SAMPLE = "5\n0 0\n0 1\n100 45\n2 3\n9 9\n"


def parse(text):
    tokens = text.split()
    count = int(tokens[0])
    return [(int(tokens[1 + 2 * index]), int(tokens[2 + 2 * index])) for index in range(count)]


def brute(points):
    best = None
    pair = None
    for first in range(len(points)):
        for second in range(first + 1, len(points)):
            dx = points[first][0] - points[second][0]
            dy = points[first][1] - points[second][1]
            distance = dx * dx + dy * dy
            if best is None or distance < best:
                best = distance
                pair = (first, second)
    return pair, best


def strip_sweep(points):
    order = sorted(range(len(points)), key=lambda index: (points[index][0], points[index][1]))
    active = []
    best = None
    pair = None
    left = 0
    for position, index in enumerate(order):
        x, y = points[index]
        if best is not None:
            while left < position:
                dx = x - points[order[left]][0]
                if dx * dx <= best:
                    break
                active.remove((points[order[left]][1], order[left]))
                left += 1
        window = math.isqrt(best) + 1 if best is not None else None
        for entry in active:
            if window is not None:
                if entry[0] < y - window:
                    continue
                if entry[0] > y + window:
                    break
            other = entry[1]
            dx = x - points[other][0]
            dy = y - points[other][1]
            candidate = dx * dx + dy * dy
            if best is None or candidate < best:
                best = candidate
                pair = (min(index, other), max(index, other))
        active.append((y, index))
        active.sort()
    return pair, best


def oracle(text):
    points = parse(text)
    pair, best = brute(points) if len(points) <= 300 else strip_sweep(points)
    return f"{pair[0]} {pair[1]} {math.sqrt(best):.6f}\n"


assert oracle(SAMPLE) == "0 1 1.000000\n"

for trial in range(80):
    generator = random.Random(3100 + trial)
    coordinates = generator.sample([(x, y) for x in range(-5, 6) for y in range(-5, 6)],
                                   generator.randint(2, 20))
    assert strip_sweep(coordinates)[1] == brute(coordinates)[1], coordinates


def document(points):
    return f"{len(points)}\n" + "".join(f"{x} {y}\n" for x, y in points)


generator = random.Random(20261210)
MAX_POINTS = set()
while len(MAX_POINTS) < 50000:
    MAX_POINTS.add((generator.randint(-1000000, 1000000), generator.randint(-1000000, 1000000)))
MAX_POINTS = sorted(MAX_POINTS)
MAX_INPUT = document(MAX_POINTS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(index, index) for index in range(50000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("CLOPPAIR", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(0, 0), (1, 1)]),
    document([(0, 0), (0, 5)]),
    document([(1, 1), (2, 2), (5, 5)]),
    document([(-1, -1), (1, 1), (0, 0)]),
])
suite.add_many("03_boundary", [
    document([(-1000000, -1000000), (1000000, 1000000)]),
    document([(index, 0) for index in range(100)]),
    document([(0, index) for index in range(100)]),
])
suite.add_many("04_structured", [
    document([(index * 10, index * 10) for index in range(100)]),
    document([(index, 0) for index in range(1000)]),
    document([(index % 100, index // 100) for index in range(10000)]),
])
suite.add_many("05_adversarial", [
    document([(0, 0), (0, 1), (1000000, 1000000)]),
    document([(index, index) for index in range(50)] + [(-1000, 1000)]),
])

suite.random_cases(lambda rng, count: document(
    rng.sample([(x, y) for x in range(-20, 21) for y in range(-20, 21)], rng.randint(2, 40))),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    import itertools
    grid = [(x, y) for x in range(3) for y in range(3)]
    sets = list(itertools.combinations(grid, 4))
    for index in range(0, len(sets), 6):
        yield f"g{index:03d}", document(list(sets[index]))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "fifty_thousand", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "diagonal", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 0  0 \n 1  1 \n 5  5 \n",
    "3\r\n0 0\r\n1 1\r\n5 5\r\n",
])
suite.add("12_numeric", "extreme_coordinates",
          document([(-1000000, -1000000), (1000000, 1000000), (0, 0)]))
suite.add("13_long_run", "long_line", document([(index, index % 7) for index in range(50000)]))
suite.add("14_extreme", "combined_maxima",
          document([(index, 1000000 - index) for index in range(50000)]))
suite.add("15_envelope", "no_final_newline", "2\n0 0\n1 1", raw=True)
suite.add("15_envelope", "tabs", "2\n0\t0\n1\t1\n")
suite.skip("11_state", "one point set per run with freshly allocated storage")
suite.skip("16_recursion", "the sweep uses a sorted set, no recursion")
suite.skip("17_memory", "a sorted set of at most the point count")
suite.skip("18_precision", "squared distances are exact 64-bit integers; only the final root is rounded")
suite.skip("19_collision", "points are kept in an ordered set keyed exactly, never hashed")
suite.skip("20_heuristic_trap", "the strip sweep is exact, with no heuristic cutoff")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
