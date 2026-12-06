#!/usr/bin/env python3
import io
import random
import sys
from bisect import bisect_left
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MAX_COORD = 10 ** 9
MAX_SOLDIERS = 10 ** 6
SMALL_LIMIT = 400


def parse_points(text):
    values = [int(token) for token in text.split()]
    count = values[0]
    return [(values[1 + 2 * index], values[2 + 2 * index])
            for index in range(count)]


def brute_frontline(points):
    frontline = 0
    for point_index, (coord_x, coord_y) in enumerate(points):
        dominated = False
        for other_index, (other_x, other_y) in enumerate(points):
            if other_index == point_index:
                continue
            if other_x >= coord_x and other_y >= coord_y:
                dominated = True
                break
        if not dominated:
            frontline += 1
    return frontline


def query_frontline(points):
    group_x = sorted({coord_x for coord_x, _ in points})
    group_height = {}
    for coord_x, coord_y in points:
        if coord_y > group_height.get(coord_x, -1):
            group_height[coord_x] = coord_y
    suffix_height = [-1] * (len(group_x) + 1)
    for index in range(len(group_x) - 1, -1, -1):
        suffix_height[index] = max(suffix_height[index + 1],
                                   group_height[group_x[index]])
    frontline = 0
    for coord_x, coord_y in points:
        if group_height[coord_x] > coord_y:
            continue
        if suffix_height[bisect_left(group_x, coord_x) + 1] >= coord_y:
            continue
        frontline += 1
    return frontline


def oracle(text):
    points = parse_points(text)
    if len(points) <= SMALL_LIMIT:
        return str(brute_frontline(points)) + "\n"
    return str(query_frontline(points)) + "\n"


def point_block(points):
    return str(len(points)) + "\n" + "".join(
        "%d %d\n" % point for point in points)


def sequence_block(count, make_point):
    text = io.StringIO()
    text.write(str(count))
    text.write("\n")
    for index in range(count):
        coord_x, coord_y = make_point(index)
        text.write("%d %d\n" % (coord_x, coord_y))
    return text.getvalue()


SAMPLE = """6
0 1
1 5
3 5
3 2
4 4
5 1
"""

assert oracle(SAMPLE) == "3\n"
assert oracle(SAMPLE) == str(brute_frontline(parse_points(SAMPLE))) + "\n"
assert oracle("1\n7 9\n") == "1\n"
assert oracle("3\n5 1\n5 4\n5 2\n") == "1\n"
assert oracle("4\n0 4\n1 3\n2 2\n3 1\n") == "4\n"
assert oracle("2\n0 0\n1000000000 0\n") == "1\n"
assert oracle("3\n0 0\n0 5\n1000000000 9\n") == "1\n"

for check_seed in range(24):
    check_rng = random.Random(9000 + check_seed)
    check_points = set()
    check_span = 4 + check_seed % 3
    check_target = min(40, check_span * check_span)
    while len(check_points) < check_target:
        check_points.add((check_rng.randrange(check_span),
                          check_rng.randrange(check_span)))
    check_points = sorted(check_points)
    assert brute_frontline(check_points) == query_frontline(check_points)


def random_block(rng, count):
    span = 40 if rng.random() < 0.4 else MAX_COORD
    distinct = set()
    limit = min(count, (span + 1) * (span + 1))
    while len(distinct) < limit:
        distinct.add((rng.randrange(span + 1), rng.randrange(span + 1)))
    return point_block(sorted(distinct))


def exhaustive_blocks():
    grid = [(coord_x, coord_y) for coord_x in range(3) for coord_y in range(3)]
    label_index = 0
    for size in range(1, 4):
        for selection in combinations(grid, size):
            label_index += 1
            yield "g%03d" % label_index, point_block(sorted(selection))


worst_rng = random.Random(20261203)
worst_points = sequence_block(
    MAX_SOLDIERS, lambda index: (index, worst_rng.randrange(MAX_COORD + 1)))
max_input_points = sequence_block(
    MAX_SOLDIERS, lambda index: (index, MAX_COORD - index))
max_output_points = sequence_block(
    MAX_SOLDIERS, lambda index: (index, MAX_SOLDIERS - 1 - index))
state_points = [(index, (index * 37) % 101) for index in range(120)]
pipe_count = 400000
pipe_x = (list(range(pipe_count // 2))
          + list(range(pipe_count - pipe_count // 2 - 1, -1, -1)))
pipe_points = point_block([(coord_x, index)
                           for index, coord_x in enumerate(pipe_x)])

suite = Suite("FRONT", oracle, ROOT)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    point_block([(3, 7)]),
    point_block([(5, 0), (5, 1)]),
    point_block([(5, 0), (6, 0)]),
    point_block([(5, 1), (6, 0)]),
    point_block([(5, 0), (5, 1), (5, 2)]),
    point_block([(MAX_COORD, MAX_COORD)]),
    point_block([(0, MAX_COORD), (MAX_COORD, 0)]),
    point_block([(5, 5), (6, 6), (7, 7), (8, 8)]),
])
suite.add_many("03_boundary", [
    point_block([(0, 0), (0, MAX_COORD)]),
    point_block([(0, 0), (MAX_COORD, 0)]),
    point_block([(0, 0), (MAX_COORD, MAX_COORD)]),
    point_block([(0, MAX_COORD - 1), (1, MAX_COORD), (MAX_COORD, 0)]),
    point_block([(MAX_COORD, 0), (MAX_COORD, MAX_COORD)]),
    point_block([(0, MAX_COORD), (MAX_COORD, 0), (MAX_COORD, MAX_COORD)]),
    point_block([(MAX_COORD - 1, MAX_COORD), (MAX_COORD, MAX_COORD - 1)]),
    point_block([(0, 0), (1, MAX_COORD), (MAX_COORD, 1)]),
])
suite.add_many("04_structured", [
    point_block([(index, index) for index in range(2000)]),
    point_block([(index, 2000 - index) for index in range(2000)]),
    point_block([(index, 500) for index in range(2000)]),
    point_block([(7, 2000 - index) for index in range(2000)]),
    point_block([(index, 1000 if index % 2 == 0 else 0)
                 for index in range(2000)]),
    point_block([(index // 10, (index * 13) % 1000) for index in range(2000)]),
    point_block([(index, 1000 - (index * 7) % 1000) for index in range(2000)]),
    point_block([(index, (index * 999983) % 1000000) for index in range(2000)]),
])
suite.add_many("05_adversarial", [
    worst_points,
    pipe_points,
    sequence_block(100000, lambda index: (index // 4,
                                          (index * 7919) % MAX_COORD)),
    sequence_block(100000, lambda index: (index, 500000 + (index % 2) * 499999)),
])
suite.random_cases(random_block, seeds=20, per_seed=500)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ascending_x", max_input_points)
suite.add("09_max_output", "all_frontline", max_output_points)
suite.add_many("10_format", [
    SAMPLE.replace("\n", "\r\n"),
    "\n".join(["6", "", "0 1", "", "1 5", "3 5", "3 2", "4 4", "5 1", ""]),
    "6\n0    1\n1\t5\n  3 5\n3 2\n4 4\n5 1\n",
    "\n\n6\n0 1\n1 5\n3 5\n3 2\n4 4\n5 1\n\n\n",
])
suite.add_many("11_state", [
    point_block(state_points),
    point_block(state_points + [(300 + index, coord_y)
                                for index, coord_y in state_points]),
    point_block(state_points + [(300 + index, coord_y)
                                for index, coord_y in state_points]
                + [(600 + index, coord_y) for index, coord_y in state_points]),
    point_block([(index, 100 if index % 60 == 59 else 10)
                 for index in range(600)]),
])
suite.add_many("12_numeric", [
    point_block([(index, 0) for index in range(20000)]),
    point_block([(index, MAX_COORD) for index in range(20000)]),
    point_block([(MAX_COORD, MAX_COORD - index) for index in range(20000)]),
    point_block([(index, MAX_COORD - index) for index in range(20000)]),
    point_block([(index, MAX_COORD - 2 * index) for index in range(20000)]),
])

report = suite.write()
print("%d cases across %d classes" % (
    report["case_count"], len(set(case["class"] for case in report["cases"]))))
