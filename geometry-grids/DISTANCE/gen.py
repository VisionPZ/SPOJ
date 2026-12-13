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

SAMPLE = "3 2\n0 0\n-5 0\n1 1\n"


def l1(first, second):
    return sum(abs(a - b) for a, b in zip(first, second))


def brute(points):
    return max(l1(points[i], points[j])
               for i in range(len(points))
               for j in range(i + 1, len(points)))


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    dims = int(tokens[1])
    masks = 1 << dims
    high = [None] * masks
    low = [None] * masks
    position = 2
    for _ in range(count):
        coords = [int(tokens[position + offset]) for offset in range(dims)]
        position += dims
        for mask in range(masks):
            value = 0
            for axis in range(dims):
                if (mask >> axis) & 1:
                    value += coords[axis]
                else:
                    value -= coords[axis]
            if high[mask] is None or value > high[mask]:
                high[mask] = value
            if low[mask] is None or value < low[mask]:
                low[mask] = value
    best = 0
    for mask in range(masks):
        best = max(best, high[mask] - low[mask])
    return f"{best}\n"


assert oracle(SAMPLE) == "7\n"

for trial in range(300):
    generator = random.Random(9900 + trial)
    dims = generator.randint(1, 4)
    count = generator.randint(2, 7)
    points = set()
    while len(points) < count:
        points.add(tuple(generator.randint(-5, 5) for _ in range(dims)))
    points = sorted(points)
    text = f"{count} {dims}\n" + "".join(
        " ".join(map(str, point)) + "\n" for point in points)
    assert int(oracle(text)) == brute(points), text


def document(points, dims=None):
    if dims is None:
        dims = len(points[0])
    return f"{len(points)} {dims}\n" + "".join(
        " ".join(map(str, point)) + "\n" for point in points)


MAX_INPUT = document([(-1000000,) * 5 + (-1000000 + index,)
                      for index in range(100000)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(-1000000,) * 6, (1000000,) * 6])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "12000000\n"

suite = Suite("DISTANCE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(0,), (7,)]),
    document([(-1000000,), (1000000,)]),
    document([(0, 0), (1, 5)]),
    document([(0,) * 6, (0,) * 5 + (1,)]),
])
suite.add_many("03_boundary", [
    document([(-1000000,) * 6, (-1000000,) * 5 + (-999999,)]),
    document([(-1000000,), (0,)]),
    document([(0,), (1000000,)]),
])
suite.add_many("04_structured", [
    document([(index, index) for index in range(1000)]),
    document([(index, 999 - index) for index in range(1000)]),
    document([((index % 2) * 2000 - 1000, index) for index in range(1000)]),
])
suite.add_many("05_adversarial", [
    document(list(itertools.product((-1, 1), repeat=6))),
    document([(-1000000 + index, 1000000 - index) for index in range(1000)]),
])


def random_block(generator, count):
    dims = generator.randint(1, 6)
    target = generator.randint(2, count)
    points = set()
    while len(points) < target:
        points.add(tuple(generator.randint(-1000000, 1000000)
                         for _ in range(dims)))
    return document(sorted(points), dims)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    line_points = [(-2,), (-1,), (0,), (1,), (2,)]
    for index, pair in enumerate(itertools.combinations(line_points, 2)):
        yield f"line{index:02d}", document(list(pair), 1)
    plane_points = list(itertools.product((0, 1), repeat=2))
    for index, pair in enumerate(itertools.combinations(plane_points, 2)):
        yield f"plane{index:02d}", document(list(pair), 2)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "six_dims", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "opposite_corners", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \t 2 \n 0  0 \n -5\t0 \n 1 1 \n",
    "3 2\r\n0 0\r\n-5 0\r\n1 1\r\n",
    "3 2 0 0 -5 0 1 1\n",
])
suite.add_many("11_state", [
    document([(3,), (5,)]),
    document([(-5,), (-3,)]),
])
suite.add("12_numeric", "near_max",
          document([(1000000,) * 5 + (999999,), (-1000000,) * 6]))
suite.add("13_long_run", "alternating_line",
          document([(index - 50000,) for index in range(100000)], 1))
extreme_generator = random.Random(20261213)
extreme_points = []
extreme_seen = set()
while len(extreme_points) < 100000:
    point = tuple(extreme_generator.randint(-1000000, 1000000)
                  for _ in range(6))
    if point not in extreme_seen:
        extreme_seen.add(point)
        extreme_points.append(point)
suite.add("14_extreme", "combined_maxima", document(extreme_points))
suite.add("15_envelope", "no_final_newline", "2 2\n0 0\n3 4", raw=True)
suite.add("15_envelope", "leading_zeros", "2 2\n00 00\n03 04\n")
suite.add("15_envelope", "tabs", "2\t2\n0\t0\n3\t4\n")
suite.add("15_envelope", "trailing_spaces", "2 2\n0 0 \n3 4 \n")
suite.skip("16_recursion",
           "no recursion exists: the algorithm is a fixed loop over the 2^d sign masks")
suite.skip("17_memory",
           "the entire state is two tables of 2^d integers, so no large allocation exists")
suite.add("18_precision", "signed_corner", document([
    (1000000, -1000000, 1000000, -1000000, 1000000, -1000000),
    (0, 0, 0, 0, 0, 0),
    (-1000000, 1000000, -1000000, 1000000, -1000000, 1000000),
]))
suite.skip("19_collision",
           "no hash table or keyed structure is used, only integer sign sums")
suite.add("20_heuristic_trap", "two_step_greedy",
          document([(6, 6), (0, 0), (10, 0), (0, 10)]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
