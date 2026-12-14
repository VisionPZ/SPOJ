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

SAMPLE = "3\n0 0 1\n0 0 1\n100 100 1\n"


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
    return "%.3f\n" % union_area(circles)


assert oracle(SAMPLE) == "6.283\n"
assert oracle("1\n0 0 1\n") == "3.142\n"
assert oracle("2\n0 0 1\n2 0 1\n") == "6.283\n"


def document(circles):
    text = f"{len(circles)}\n"
    for x, y, r in circles:
        text += f"{x} {y} {r}\n"
    return text


generator = random.Random(20261210)

MAX_INPUT = document([(-1000, -1000, 1000)] * 1000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

perimeter = []
for side in range(4):
    for step in range(250):
        t = -1000 + 8 * step
        if side == 0:
            perimeter.append((t, -1000, 1000))
        elif side == 1:
            perimeter.append((1000, t, 1000))
        elif side == 2:
            perimeter.append((-t, 1000, 1000))
        else:
            perimeter.append((-1000, -t, 1000))
MAX_OUTPUT = document(perimeter)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_OUTPUT_EXPECTED) == 13, MAX_OUTPUT_EXPECTED

suite = Suite("CIRU", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(0, 0, 0)]),
    document([(0, 0, 1)]),
    document([(0, 0, 1), (0, 0, 1)]),
    document([(0, 0, 1), (2, 0, 1)]),
    document([(0, 0, 5), (0, 0, 1)]),
])
suite.add_many("03_boundary", [
    document([(1000, 1000, 1000)]),
    document([(-1000, -1000, 1000)]),
    document([(0, 0, 0), (1000, -1000, 0)]),
    document([(-1000, 1000, 1000), (1000, -1000, 1000)]),
])
suite.add_many("04_structured", [
    document([(i, 0, 3) for i in range(50)]),
    document([(-i, i, 2) for i in range(50)]),
    document([(i, i, i % 7 + 1) for i in range(50)]),
    document([(0, 0, r) for r in range(1, 51)]),
])
suite.add_many("05_adversarial", [
    document([(0, 0, 1000)] + [(k, 0, 900) for k in range(-100, 101)]),
    document([(0, 0, 500)] + [(k, 0, 400) for k in range(-200, 201)]),
    document([(0, 0, 1000)] + [(int(round(1000 * math.cos(k * TAU / 16))),
                                int(round(1000 * math.sin(k * TAU / 16))), 999)
                               for k in range(16)]),
    document([(0, 0, 1000)] + [(k, k, 999) for k in range(-20, 21)]),
])

suite.random_cases(lambda rng, count: document(
    [(rng.randint(-1000, 1000), rng.randint(-1000, 1000),
      rng.choice([0, rng.randint(1, 40), rng.randint(1, 1000)]))
     for _ in range(rng.randint(1, count))]),
    seeds=32, per_seed=25)


def exhaustive_blocks():
    pool = [(0, 0, 2), (1, 0, 2), (0, 1, 3), (3, 0, 1)]
    index = 0
    for size in (1, 2):
        for combo in itertools.combinations_with_replacement(pool, size):
            yield f"g{index:03d}", document(list(combo))
            index += 1


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "corner_cluster", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "perimeter_cover", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 0 0 1 \n 100 100 1 \n",
    "2\r\n0 0 1\r\n100 100 1\r\n",
    "2\n+0 0 001\n 100  100  1\n",
])
suite.add_many("11_state", [
    document([(5, 5, 10)] * 301),
    document([(1, 2, 3), (4, 5, 6), (1, 2, 3)]),
    document([(1, 2, 3), (4, 5, 6)]),
    document([(4, 5, 6), (1, 2, 3)]),
])
suite.add_many("12_numeric", [
    document([(-1000, -1000, 1000), (1000, 1000, 1000),
              (-1000, 1000, 0), (1000, -1000, 0)]),
    document([(0, 0, 0)] * 10),
    document([(1000, 1000, 1000), (1000, 1000, 1)]),
])
suite.add_many("13_long_run", [
    document([(7, -7, 1000)] * 1000),
    document([(i * 2 - 998, 0, 1) for i in range(1000)]),
    document([(i - 500, 0, 500) for i in range(1000)]),
])
suite.add("14_extreme", "combined_maxima", document(
    [(generator.choice([-1000, 1000]), generator.choice([-1000, 1000]),
      generator.choice([1000, 999, 500, 0])) for _ in range(1000)]))
suite.add("15_envelope", "no_final_newline", "2\n0 0 1\n100 100 1", raw=True)
suite.add("15_envelope", "tabs", "2\n0\t0\t1\n100\t100\t1\n")
suite.add("15_envelope", "trailing_spaces", "2 \n0 0 1   \n100 100 1\t\n")
suite.skip("16_recursion", "the scan is a flat double loop over circle pairs, with no recursion")
suite.skip("17_memory", "one circle's angular intervals are processed and discarded at a time")
suite.add_many("18_precision", [
    document([(0, 0, 1000), (1999, 0, 1000)]),
    document([(0, 0, 1000), (2000, 0, 1000)]),
    document([(0, 0, 1000), (2001, 0, 1000)]),
    document([(0, 0, 1000), (1, 0, 999)]),
    document([(0, 0, 1000), (0, 1, 1000), (0, -1, 1000), (1, 0, 1000), (-1, 0, 1000)]),
])
suite.skip("19_collision", "the geometry uses no hashing or keyed containers anywhere")
suite.add_many("20_heuristic_trap", [
    document([(0, 0, 1000)] + [(int(1000 * math.cos(k * TAU / 12)),
                                int(1000 * math.sin(k * TAU / 12)), 900)
                               for k in range(12)]),
    document([(0, 0, 10), (9, 0, 10), (-9, 0, 10), (0, 9, 10), (0, -9, 10)]),
    document([(0, 0, 100), (50, 0, 100), (100, 0, 100), (150, 0, 100)]),
])

report = suite.write()
assert report["max_input_bytes"] == len(MAX_INPUT.encode("ascii"))
assert report["max_output_bytes"] == len(MAX_OUTPUT_EXPECTED.encode("ascii"))
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
