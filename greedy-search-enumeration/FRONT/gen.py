#!/usr/bin/env python3
import random
import sys
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def find_tools_directory():
    for parent in ROOT.parents:
        for relative in (Path("skills") / "spoj" / "tools", Path("bin")):
            candidate = parent / relative
            if (candidate / "spoj_hardcases.py").exists():
                return candidate
    raise SystemExit("spoj_hardcases.py not found above the problem directory")


sys.path.insert(0, str(find_tools_directory()))
from spoj_hardcases import Suite

MAX_COORD = 10 ** 9
MAX_SOLDIERS = 10 ** 6
BRUTE_LIMIT = 400
MAX_INPUT_BYTES = 21000009
MAX_OUTPUT_BYTES = 8


def point_block(points):
    return "%d\n" % len(points) + "".join(
        "%d %d\n" % point for point in points)


def sequence_block(count, make_point):
    return "%d\n" % count + "".join(
        "%d %d\n" % make_point(index) for index in range(count))


def parse_points(text):
    values = text.split()
    count = int(values[0])
    return [(int(values[1 + 2 * index]), int(values[2 + 2 * index]))
            for index in range(count)]


def brute_frontline(points):
    frontline = 0
    for point_index, (coord_x, coord_y) in enumerate(points):
        covered = False
        for other_index, (other_x, other_y) in enumerate(points):
            if other_index != point_index and other_x >= coord_x and other_y >= coord_y:
                covered = True
                break
        if not covered:
            frontline += 1
    return frontline


def sweep_by_height(points):
    tallest_x = {}
    for coord_x, coord_y in points:
        previous = tallest_x.get(coord_y)
        if previous is None or coord_x > previous:
            tallest_x[coord_y] = coord_x
    frontline = 0
    best_right_x = None
    for height in sorted(tallest_x, reverse=True):
        group_max_x = tallest_x[height]
        if best_right_x is None or group_max_x > best_right_x:
            frontline += 1
            best_right_x = group_max_x
    return frontline


def oracle(text):
    values = text.split()
    count = int(values[0])
    if count <= BRUTE_LIMIT:
        return str(brute_frontline(parse_points(text))) + "\n"
    numbers = list(map(int, values))
    tallest_x = {}
    for index in range(count):
        coord_x = numbers[1 + 2 * index]
        coord_y = numbers[2 + 2 * index]
        previous = tallest_x.get(coord_y)
        if previous is None or coord_x > previous:
            tallest_x[coord_y] = coord_x
    frontline = 0
    best_right_x = None
    for height in sorted(tallest_x, reverse=True):
        group_max_x = tallest_x[height]
        if best_right_x is None or group_max_x > best_right_x:
            frontline += 1
            best_right_x = group_max_x
    return "%d\n" % frontline


SAMPLE = """6
0 1
1 5
3 5
3 2
4 4
5 1
"""

assert oracle(SAMPLE) == "3\n"
assert brute_frontline(parse_points(SAMPLE)) == 3
assert oracle("1\n7 9\n") == "1\n"
assert oracle("3\n5 1\n5 4\n5 2\n") == "1\n"
assert oracle("4\n0 4\n1 3\n2 2\n3 1\n") == "4\n"
assert oracle("2\n0 0\n1000000000 0\n") == "1\n"
assert oracle("3\n0 0\n0 5\n1000000000 9\n") == "1\n"
assert oracle("3\n0 5\n1 4\n2 6\n") == "1\n"
assert oracle("2\n0 5\n1 5\n") == "1\n"

for check_seed in range(40):
    check_rng = random.Random(7000 + check_seed)
    check_span = 2 + check_seed % 5
    check_points = set()
    check_target = min(60, (check_span + 1) * (check_span + 1))
    while len(check_points) < check_target:
        check_points.add((check_rng.randrange(check_span + 1),
                          check_rng.randrange(check_span + 1)))
    check_points = sorted(check_points)
    assert brute_frontline(check_points) == sweep_by_height(check_points)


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


adversarial_rng = random.Random(20261207)
max_input_points = sequence_block(
    MAX_SOLDIERS, lambda index: (MAX_COORD - MAX_SOLDIERS + 1 + index, MAX_COORD))
assert len(max_input_points) == MAX_INPUT_BYTES
max_output_points = sequence_block(
    MAX_SOLDIERS, lambda index: (index, MAX_SOLDIERS - 1 - index))
max_output_answer = oracle(max_output_points)
assert max_output_answer == "%d\n" % MAX_SOLDIERS
assert len(max_output_answer) == MAX_OUTPUT_BYTES
scattered_points = sequence_block(
    250000, lambda index: (index, adversarial_rng.randrange(MAX_COORD + 1)))
reversed_points = sequence_block(
    100000, lambda index: (100000 - index, adversarial_rng.randrange(MAX_COORD + 1)))
paired_points = sequence_block(
    120000, lambda index: (index // 2, (index * 7919) % MAX_COORD))
alternating_points = sequence_block(
    100000, lambda index: (index, 500000 + (index % 2) * 499999))
long_run_points = sequence_block(
    400000, lambda index: (index, (index * 37) % 1000))
extreme_points = sequence_block(
    300000, lambda index: (index * 3000, (index % 2) * MAX_COORD))
clustered_points = sequence_block(
    100000, lambda index: (index // 10000, (index * 104729) % MAX_COORD))
trap_points = point_block(sorted(
    [(index, 5 if index % 2 == 0 else 1) for index in range(100000)]
    + [(100000, 100)]))
state_points = [(index, (index * 37) % 101) for index in range(120)]

suite = Suite("FRONT", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES,
              max_output_bytes=MAX_OUTPUT_BYTES)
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
    point_block([(index, 1000 if index % 2 == 0 else 0) for index in range(2000)]),
    point_block([(index // 10, (index * 13) % 1000) for index in range(2000)]),
    point_block([(index, 1000 - (index * 7) % 1000) for index in range(2000)]),
    point_block([(index, (index * 999983) % 1000000) for index in range(2000)]),
])
suite.add_many("05_adversarial", [
    scattered_points,
    reversed_points,
    paired_points,
    alternating_points,
])
suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ascending_heights", max_input_points)
suite.add("09_max_output", "all_frontline", max_output_points,
          expected=max_output_answer)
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
    point_block([(index, 100 if index % 60 == 59 else 10) for index in range(600)]),
])
suite.add_many("12_numeric", [
    point_block([(index, 0) for index in range(20000)]),
    point_block([(index, MAX_COORD) for index in range(20000)]),
    point_block([(MAX_COORD, MAX_COORD - index) for index in range(20000)]),
    point_block([(index, MAX_COORD - index) for index in range(20000)]),
    point_block([(index, MAX_COORD - 2 * index) for index in range(20000)]),
])
suite.add("13_long_run", "repeated_heights", long_run_points)
suite.add("14_extreme", "max_coordinate_rows", extreme_points)
suite.add("15_envelope", "no_trailing_newline", "4\n0 0\n1 1\n2 0\n3 3")
suite.add("15_envelope", "leading_zeros", "5\n0 1\n1 5\n3 5\n3 2\n5 000000001")
suite.add("15_envelope", "crlf_and_tabs",
          SAMPLE.replace("\n", "\r\n").replace(" ", "\t"))
suite.skip("16_recursion", "The statement gives one flat coordinate list with no recursive structure to deepen.")
suite.skip("17_memory", "One flat array holds every soldier, so the largest allocation is the 08_max_input case.")
suite.skip("18_precision", "The answer is an integer count with no rounding step, so precision limits cannot apply.")
suite.add("19_collision", "clustered_x_values", clustered_points)
suite.add("20_heuristic_trap", "local_maximum_chain", trap_points)

report = suite.write()
print("%d cases across %d classes" % (
    report["case_count"], len(set(case["class"] for case in report["cases"]))))
