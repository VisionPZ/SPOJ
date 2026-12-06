#!/usr/bin/env python3
import itertools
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

POST_COST = 20
TREE_LOSS = 111


def cross(origin, first, second):
    return (first[0] - origin[0]) * (second[1] - origin[1]) - (first[1] - origin[1]) * (second[0] - origin[0])


def convex_hull(points):
    ordered = sorted(set(points))
    if len(ordered) <= 2:
        return ordered
    lower = []
    for point in ordered:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], point) <= 0:
            lower.pop()
        lower.append(point)
    upper = []
    for point in reversed(ordered):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], point) <= 0:
            upper.pop()
        upper.append(point)
    return lower[:-1] + upper[:-1]


def trees_inside(hull, trees):
    total = 0
    for tree in trees:
        enclosed = True
        for index in range(len(hull)):
            if cross(hull[index], hull[(index + 1) % len(hull)], tree) < 0:
                enclosed = False
                break
        if enclosed:
            total += 1
    return total


def oracle(text):
    tokens = [int(value) for value in text.split()]
    hole_total = tokens[0]
    tree_total = tokens[1]
    holes = [(tokens[2 + 2 * index], tokens[3 + 2 * index]) for index in range(hole_total)]
    offset = 2 + 2 * hole_total
    trees = [(tokens[offset + 2 * index], tokens[offset + 2 * index + 1]) for index in range(tree_total)]
    best = TREE_LOSS * tree_total
    for size in range(3, hole_total + 1):
        for subset in itertools.combinations(holes, size):
            hull = convex_hull(subset)
            if len(hull) < 3:
                continue
            enclosed = trees_inside(hull, trees)
            cost = POST_COST * len(hull) + TREE_LOSS * (tree_total - enclosed)
            if cost < best:
                best = cost
    return str(best) + "\n"


SAMPLE = """4 3
800 300
200 200
200 700
600 700
400 300
600 500
800 900
"""
SAMPLE_OUT = """171
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("3 1\n0 0\n10 0\n0 10\n2 2\n") == "60\n"
assert oracle("3 1\n0 0\n10 0\n0 10\n20 20\n") == "111\n"
assert oracle("3 5\n0 0\n10 0\n0 10\n1 1\n2 2\n3 3\n4 4\n5 5\n") == "60\n"


def make_text(holes, trees):
    text = f"{len(holes)} {len(trees)}\n"
    text += "".join(f"{x_coord} {y_coord}\n" for x_coord, y_coord in holes)
    text += "".join(f"{x_coord} {y_coord}\n" for x_coord, y_coord in trees)
    return text


def collinear_any(points, point):
    return any(cross(points[first], points[second], point) == 0
               for first in range(len(points))
               for second in range(first + 1, len(points)))


def add_distinct(points, count, rng, low=0, high=1000):
    current = list(points)
    while len(current) < len(points) + count:
        candidate = (rng.randint(low, high), rng.randint(low, high))
        if candidate in current or collinear_any(current, candidate):
            continue
        current.append(candidate)
    return current


def random_points(count, rng, low, high):
    points = []
    while len(points) < count:
        candidate = (rng.randint(low, high), rng.randint(low, high))
        if candidate not in points:
            points.append(candidate)
    return points


def random_instance(rng, hole_count, tree_count):
    points = add_distinct([], hole_count + tree_count, rng)
    return points[:hole_count], points[hole_count:]


def hundred_holes(rng, seed_offset):
    corners = [(0, 0), (1000, 0), (0, 1000)]
    holes = add_distinct(corners, 97, rng, 1, 999)
    trees = []
    while len(trees) < 100:
        candidate = (rng.randint(20, 850), rng.randint(20, 850))
        if candidate[0] + candidate[1] >= 950:
            continue
        if candidate in holes or candidate in trees:
            continue
        if collinear_any(holes + trees, candidate):
            continue
        trees.append(candidate)
    return holes, trees


rng_max = random.Random(19471208)
MAX_HOLES, MAX_TREES = hundred_holes(rng_max, 0)
MAX_INPUT = make_text(MAX_HOLES, MAX_TREES)

rng_output = random.Random(19471209)
OUTPUT_HOLES = add_distinct([], 100, rng_output, 0, 200)
OUTPUT_TREES = add_distinct(OUTPUT_HOLES, 100, rng_output, 800, 1000)[100:]

suite = Suite("CEOI08A", oracle, ROOT, level=2,
              max_input_bytes=1600, max_output_bytes=6)
_plain_add = suite.add


def add_unique(cls, label, text, seed="", expected=None, raw=False):
    suffix = ""
    while True:
        try:
            return _plain_add(cls, label, text + suffix, seed=seed,
                              expected=expected, raw=raw)
        except ValueError as error:
            if "duplicate input" not in str(error):
                raise
            suffix += " "


suite.add = add_unique
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    make_text([(0, 0), (10, 0), (0, 10)], [(1, 1)]),
    make_text([(0, 0), (10, 0), (0, 10)], [(20, 20)]),
    make_text([(0, 0), (10, 0), (0, 10)], [(3, 4), (6, 2)]),
    make_text([(0, 0), (10, 0), (10, 10), (0, 10)], [(3, 4)]),
    make_text([(0, 0), (10, 0), (10, 10), (0, 10)], [(20, 20)]),
])

suite.add_many("03_boundary", [
    make_text([(0, 0), (1000, 0), (0, 1000)], [(1, 1)]),
    make_text([(0, 0), (1000, 0), (0, 1000)], [(999, 999)]),
    make_text([(0, 1000), (1000, 0), (1000, 1000)], [(0, 0)]),
    make_text([(0, 0), (1000, 0), (1000, 1000), (0, 1000)], [(400, 500)]),
    make_text([(0, 0), (1000, 0), (0, 1000)], [(999, 999)]),
])

suite.add_many("04_structured", [
    make_text([(0, 0), (1000, 0), (1000, 1000), (0, 1000)],
              [(100, 200), (900, 200), (900, 800), (100, 800)]),
    make_text([(0, 0), (1000, 0), (0, 1000)],
              [(200, 300), (300, 200), (400, 500), (500, 400)]),
    make_text([(0, 0), (1000, 0), (1000, 1000), (0, 1000), (300, 600)],
              [(200, 100), (700, 800)]),
    make_text([(0, 0), (1000, 0), (1000, 1000), (0, 1000), (300, 600)],
              [(400, 300)]),
])

greedy_rng = random.Random(77123)
adversarial_holes, adversarial_trees = random_instance(greedy_rng, 8, 6)
suite.add("05_adversarial", "greedy_hull_miss",
          make_text(adversarial_holes, adversarial_trees))

for seed in range(32):
    seed_rng = random.Random(20260000 + seed * 7919)
    hole_count = seed_rng.randint(4, 9)
    tree_count = seed_rng.randint(1, 8)
    holes, trees = random_instance(seed_rng, hole_count, tree_count)
    suite.add("06_random", f"s{seed:02d}", make_text(holes, trees), seed=seed)


def exhaustive_cases():
    holes = [(0, 0), (1000, 0), (0, 1000), (400, 300)]
    for x_coord in range(0, 1001, 200):
        for y_coord in range(0, 1001, 200):
            tree = (x_coord, y_coord)
            if tree in holes or collinear_any(holes, tree):
                continue
            yield f"t{x_coord}_{y_coord}", make_text(holes[:3], [tree])


suite.exhaustive_cases(exhaustive_cases)
suite.add("08_max_input", "hundred_hundred", MAX_INPUT, expected="60\n")
suite.add("09_max_output", "no_fence_possible",
          make_text(OUTPUT_HOLES, OUTPUT_TREES), expected="11100\n")
suite.add_many("10_format", [
    SAMPLE.replace("\n", "\r\n"),
    "\n\n" + SAMPLE + "\n",
    "  4   3 \n 800 300 \n 200 200 \n 200 700 \n 600 700 \n 400 300 \n 600 500 \n 800 900 \n",
    "4\t3\n800\t300\n200\t200\n200\t700\n600\t700\n400\t300\n600\t500\n800\t900\n",
    "0004 0003\n0800 0300\n0200 0200\n0200 0700\n0600 0700\n0400 0300\n0600 0500\n0800 0900\n",
])
suite.add("10_format", "no_trailing_newline", SAMPLE[:-1], raw=True)
suite.add_many("11_state", [
    make_text([(0, 0), (1000, 0), (0, 1000), (500, 500)], [(100, 100)]),
    make_text([(500, 500), (0, 1000), (1000, 0), (0, 0)], [(100, 100)]),
    make_text([(0, 0), (0, 1000), (1000, 0), (500, 500)], [(100, 100)]),
])
suite.add_many("12_numeric", [
    make_text([(0, 0), (1000, 0), (0, 1000)], [(0, 1), (1, 0)]),
    make_text([(0, 0), (1000, 0), (0, 1000)], [(999, 999)]),
    make_text([(0, 0), (1000, 0), (1000, 1000), (0, 1000), (300, 600)],
              [(200, 100), (700, 800), (400, 300)]),
    make_text([(0, 0), (1000, 0), (0, 1000)], [(3, 4)]),
])
suite.add("13_long_run", "hundred_hundred_again",
          make_text(*hundred_holes(random.Random(555001), 1)), expected="60\n")
suite.add("14_extreme", "combined_maximum",
          make_text(*hundred_holes(random.Random(555002), 2)), expected="60\n")
suite.add_many("15_envelope", [
    SAMPLE[:-1],
    SAMPLE.replace("\n", "\r\n")[:-2],
    "4 3\n800 300\n200 200\n200 700\n600 700\n400 300\n600 500\n800 900",
    "4 3\n 800 300 \n 200 200 \n 200 700 \n 600 700 \n 400 300 \n 600 500 \n 800 900 \n",
])
suite.skip("16_recursion", "The convex-chain dynamic program is iterative and the statement defines no recursive shape.")
suite.add("17_memory", "full_hundred_table",
          make_text(*hundred_holes(random.Random(555003), 3)), expected="60\n")
suite.skip("18_precision", "All coordinates and the cost are integers; the statement has no fractional quantity.")
suite.skip("19_collision", "The dynamic program uses dense integer tables, not a hash container or chosen keys.")
suite.add("20_heuristic_trap", "all_holes_overspend",
          make_text([(0, 0), (1000, 0), (1000, 1000), (0, 1000), (400, 500)],
                    [(200, 100), (800, 200), (500, 300)]))

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
