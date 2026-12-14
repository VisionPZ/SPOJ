#!/usr/bin/env python3
import itertools
import math
import random
import sys
from decimal import Decimal, localcontext
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = """4
1 1
4 1
1 5
1000 1000
9
100000 200000
200000 200000
150000 286603
60000 140000
240000 140000
150000 340000
1 340000
300000 340000
150000 87087
-1
"""


def squared(a, b):
    dx = a[0] - b[0]
    dy = a[1] - b[1]
    return dx * dx + dy * dy


def decimal_perimeter(triple):
    with localcontext() as context:
        context.prec = 60
        return sum(Decimal(value).sqrt() for value in triple)


def closest_triplet(points):
    pts = sorted(points)
    count = len(pts)
    best = None
    for index in range(count - 2):
        triple = tuple(sorted((
            squared(pts[index], pts[index + 1]),
            squared(pts[index], pts[index + 2]),
            squared(pts[index + 1], pts[index + 2]))))
        value = sum(math.sqrt(item) for item in triple)
        if best is None or value < best:
            best = value
            best_triple = triple
    near = {best_triple}
    cell = best / 2.0
    grid = {}
    for index in range(count):
        if best < cell:
            cell = best / 2.0
            grid = {}
            for earlier in range(index):
                key = (math.floor(pts[earlier][0] / cell),
                       math.floor(pts[earlier][1] / cell))
                grid.setdefault(key, []).append(earlier)
        key = (math.floor(pts[index][0] / cell), math.floor(pts[index][1] / cell))
        candidates = []
        for ax in (key[0] - 1, key[0], key[0] + 1):
            for ay in (key[1] - 1, key[1], key[1] + 1):
                for other in grid.get((ax, ay), ()):
                    dx = pts[other][0] - pts[index][0]
                    dy = pts[other][1] - pts[index][1]
                    if 2 * abs(dx) >= best or 2 * abs(dy) >= best:
                        continue
                    distance = math.hypot(dx, dy)
                    if 2 * distance >= best:
                        continue
                    candidates.append((other, distance))
        for first in range(len(candidates)):
            qa, da = candidates[first]
            if 2 * da >= best:
                continue
            for second in range(first + 1, len(candidates)):
                qb, db = candidates[second]
                if 2 * db >= best:
                    continue
                cross = squared(pts[qa], pts[qb])
                value = da + db + math.sqrt(cross)
                if value < best:
                    best = value
                if value < best + 1e-6:
                    near.add(tuple(sorted((
                        squared(pts[index], pts[qa]),
                        squared(pts[index], pts[qb]),
                        cross))))
        grid.setdefault(key, []).append(index)
    return min(near, key=decimal_perimeter)


def format_answer(triple):
    value = decimal_perimeter(triple)
    scaled = value * 1000
    whole = int(scaled)
    fraction = scaled - whole
    if abs(fraction - Decimal("0.5")) <= Decimal("1e-12"):
        raise ValueError(f"rounding boundary at {value} for {triple}")
    rounded = whole + 1 if fraction > Decimal("0.5") else whole
    return f"{rounded // 1000}.{rounded % 1000:03d}"


def answer(points):
    return format_answer(closest_triplet(points))


def brute(points):
    best = None
    for a, b, c in itertools.combinations(points, 3):
        value = (math.sqrt(squared(a, b)) + math.sqrt(squared(a, c)) +
                 math.sqrt(squared(b, c)))
        if best is None or value < best:
            best = value
    return best


for trial in range(200):
    generator = random.Random(9100 + trial)
    count = generator.randint(3, 6)
    limit = generator.choice([3, 4, 5, 6])
    pool = [(x, y) for x in range(1, limit + 1) for y in range(1, limit + 1)]
    points = generator.sample(pool, count)
    chosen = closest_triplet(points)
    assert abs(sum(math.sqrt(item) for item in chosen) - brute(points)) < 1e-9, points


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    while position < len(tokens):
        count = int(tokens[position])
        position += 1
        if count == -1:
            break
        points = [(int(tokens[position + 2 * offset]),
                   int(tokens[position + 2 * offset + 1])) for offset in range(count)]
        position += 2 * count
        lines.append(answer(points))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "12.000\n300000.796\n"


def document(cases):
    text = ""
    for points in cases:
        text += f"{len(points)}\n"
        text += "".join(f"{x} {y}\n" for x, y in points)
    return text + "-1\n"


def unique(points):
    seen = set()
    result = []
    for point in points:
        if point not in seen:
            seen.add(point)
            result.append(point)
    return result


def random_points(rng, count, limit=1000000):
    if count > limit * limit:
        raise ValueError("not enough distinct points available")
    seen = set()
    result = []
    while len(result) < count:
        point = (rng.randint(1, limit), rng.randint(1, limit))
        if point not in seen:
            seen.add(point)
            result.append(point)
    return result


planned = []


def plan(cls, label, text, seed="", raw=False):
    planned.append((cls, label, text, seed, raw))


max_rng = random.Random(20261214)
MAX_INPUT = document([random_points(max_rng, 3000) for _ in range(3)])
MAX_OUTPUT = document([[(1, 1), (1000000, 1000000), (1, 1000000)]] * 300)

plan("01_sample", "sample", SAMPLE)
plan("02_tiny", "c000", document([[(1, 1), (1, 2), (2, 1)]]))
plan("02_tiny", "c001", document([[(1, 1), (2, 2), (3, 3)]]))
plan("02_tiny", "c002", document([[(1, 1), (1, 2), (1, 3)]]))
plan("02_tiny", "c003", document([[(1, 1), (1000000, 1000000), (1, 1000000)]]))
plan("03_boundary", "c000", document([[(1, 1), (1, 1000000), (1000000, 1)]]))
plan("03_boundary", "c001", document([[(1, 1), (1000000, 1), (1000000, 1000000)]]))
plan("03_boundary", "c002", document([[(1, 1), (1, 2), (1000000, 1000000)]]))
plan("03_boundary", "c003", document([[(999999, 999999), (1000000, 999999), (999999, 1000000)]]))
plan("04_structured", "line", document([[(index, 1) for index in range(1, 51)]]))
plan("04_structured", "reverse", document([[(index, 1) for index in range(50, 0, -1)]]))
plan("04_structured", "diagonal", document([[(index, index) for index in range(1, 41)]]))
plan("04_structured", "grid", document([[(x, y) for x in range(1, 11) for y in range(1, 11)]]))
plan("04_structured", "zigzag", document([[(index, 1 + index % 2) for index in range(1, 61)]]))
plan("05_adversarial", "vertical", document([[(5, index) for index in range(1, 101)]]))
plan("05_adversarial", "circle", document([unique([
    (500000 + round(400000 * math.cos(2 * math.pi * step / 120)),
     500000 + round(400000 * math.sin(2 * math.pi * step / 120))) for step in range(120)])]))
plan("05_adversarial", "cluster_outlier", document([
    [(x, y) for x in range(1, 7) for y in range(1, 7)] + [(1000000, 1000000)]]))
plan("05_adversarial", "near_collinear", document([[(index * 1000, index * 1000 + index % 2)
                                                   for index in range(1, 51)]]))
plan("08_max_input", "three_max_cases", MAX_INPUT)
plan("09_max_output", "many_cases", MAX_OUTPUT)
plan("10_format", "spaces", " 3 \n 1  1 \n 4 1 \n 1 5 \n -1 \n")
plan("10_format", "crlf", "3\r\n1 1\r\n4 1\r\n1 5\r\n-1\r\n")
plan("10_format", "tabs", "3\n1\t1\n4\t1\n1\t5\n-1\n")
plan("10_format", "blank_lines", "3\n1 1\n2 2\n3 3\n\n3\n1 1\n2 2\n1 3\n\n-1\n")
plan("10_format", "leading_zeros", "3\n000001 000002\n000003 000004\n000005 000006\n-1\n")
plan("11_state", "repeated", document([[(1, 1), (4, 1), (1, 5)], [(1, 1), (4, 1), (1, 5)]]))
plan("11_state", "swapped", document([[(1, 1), (4, 1), (1, 5)], [(5, 1), (1, 4), (1, 1)]]))
plan("12_numeric", "corners", document([[(1, 1), (1000000, 1000000), (1000000, 1)]]))
plan("12_numeric", "overflow_square", document([[(1, 1), (1000000, 999999), (999999, 1000000)]]))
plan("12_numeric", "far_pair", document([[(1, 1000000), (1000000, 1), (1000000, 1000000)]]))
plan("13_long_run", "two_max_cases", document([random_points(max_rng, 3000),
                                              random_points(max_rng, 3000),
                                              [(1, 1), (2, 2), (3, 3)]]))
plan("14_extreme", "boundary_max", document([unique(
    [(1, index) for index in range(1, 1001)] +
    [(index, 1) for index in range(1, 1001)] +
    [(1000000, index) for index in range(1, 1001)] +
    [(index, 1000000) for index in range(1, 1001)])]))
plan("15_envelope", "no_final_newline", document([[(1, 1), (4, 1), (1, 5)]])[:-1], raw=True)
plan("15_envelope", "trailing_spaces", "3\n1 1 \n4 1 \n1 5 \n-1 \n")
plan("15_envelope", "crlf", "3\r\n2 2\r\n5 2\r\n2 6\r\n-1\r\n")
plan("17_memory", "linear_store", document([[(index * 333, index * 667 % 999983 + 1)
                                            for index in range(1, 3001)]]))
plan("18_precision", "pythagorean", document([[(1, 1), (4, 1), (1, 5)]]))
plan("18_precision", "scaled", document([[(1, 1), (1 + 3 * 333333, 1), (1, 1 + 4 * 333333)]]))
plan("18_precision", "irrational", document([[(1, 1), (2, 3), (4, 6)]]))
plan("18_precision", "mixed", document([[(1, 1), (3, 1), (1, 4)]]))
plan("19_collision", "dense_cluster", document([[(1000 + x, 1000 + y)
                                                for x in range(10) for y in range(10)]]))
plan("19_collision", "spread_multiples", document([[(index * 16666, index * 7919 % 1000000 + 1)
                                                    for index in range(1, 61)]]))
plan("19_collision", "same_cell", document([[(500000 + index % 7, 500000 + index // 7)
                                            for index in range(1, 50)]]))
plan("20_heuristic_trap", "close_pair_far_third",
     document([[(1, 1), (2, 1), (1000, 1000), (500, 500), (501, 500), (500, 501)]]))
plan("20_heuristic_trap", "edge_pair",
     document([[(1, 1), (1, 2), (1000, 1), (300, 300), (300, 301), (301, 300)]]))


def random_block(rng, count):
    cases = []
    for _ in range(count):
        limit = rng.choice([10, 50, 1000, 1000000])
        size = rng.randint(3, min(80, limit * limit // 2))
        cases.append(random_points(rng, size, limit))
    return document(cases)


for seed in range(32):
    rng = random.Random(20260000 + seed * 7919)
    plan("06_random", f"s{seed:02d}", random_block(rng, 4), seed=seed)


def exhaustive_blocks():
    cells = [(x, y) for x in range(1, 4) for y in range(1, 4)]
    cases = [list(triple) for triple in itertools.combinations(cells, 3)]
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


for label, text in exhaustive_blocks():
    plan("07_exhaustive", label, text)

expected = {}
for cls, label, text, _, _ in planned:
    if text not in expected:
        try:
            expected[text] = oracle(text)
        except Exception:
            print(cls, label, repr(text[:300]))
            raise
max_input_bytes = max(len(text.encode("utf-8")) for _, _, text, _, _ in planned)
max_output_bytes = max(len(value.encode("utf-8")) for value in expected.values())

suite = Suite("CLOSEST", oracle, ROOT, level=2,
              max_input_bytes=max_input_bytes,
              max_output_bytes=max_output_bytes)
for cls, label, text, seed, raw in planned:
    suite.add(cls, label, text, seed=seed, raw=raw)

suite.skip("16_recursion", "the closest-triplet sweep is iterative and never recurses")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
