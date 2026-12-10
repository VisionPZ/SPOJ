#!/usr/bin/env python3
import random
import sys
from bisect import bisect_right
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MAX_LAND = 200
MAX_ROCKS = 5000
MAX_DEPTH = 10000
INF = 10 ** 9


def parse(text):
    tokens = [int(value) for value in text.split()]
    land_length = tokens[0]
    rock_count = tokens[1]
    rocks = []
    cursor = 2
    for _ in range(rock_count):
        rocks.append((tokens[cursor], tokens[cursor + 1]))
        cursor += 2
    treasure_depth = tokens[cursor]
    treasure_column = tokens[cursor + 1]
    return land_length, rocks, treasure_depth, treasure_column


def next_stop(column_rocks, column, depth):
    depths = column_rocks[column]
    idx = bisect_right(depths, depth)
    return depths[idx] if idx < len(depths) else None


def advance(depth, column, rock, treasure_depth, treasure_column, carried):
    if carried:
        return carried
    if depth == treasure_depth:
        return 1
    if depth > treasure_depth:
        return -1
    if column == treasure_column:
        if rock is None or rock > treasure_depth:
            return -1
        return 0
    if abs(column - treasure_column) == 1:
        if rock is None or rock >= treasure_depth + 1:
            return 1
    return 0


def oracle(text):
    land_length, rocks, treasure_depth, treasure_column = parse(text)
    column_count = land_length
    column_rocks = [[] for _ in range(column_count)]
    stop_depths = {0}
    for depth, column in rocks:
        if 0 <= column < column_count:
            column_rocks[column].append(depth)
            if depth >= 1:
                stop_depths.add(depth - 1)
    for depths in column_rocks:
        depths.sort()
    sorted_depths = sorted(stop_depths)
    best = {d: [INF, INF] for d in sorted_depths}
    for depth in reversed(sorted_depths):
        for carried in (1, 0):
            result = INF
            for column in range(column_count):
                rock = next_stop(column_rocks, column, depth)
                next_carried = advance(depth, column, rock, treasure_depth,
                                       treasure_column, carried)
                if next_carried < 0:
                    continue
                if rock is None:
                    if next_carried == 1:
                        result = 0
                    continue
                stop = rock - 1
                if stop <= depth:
                    continue
                candidate = 1 + best[stop][next_carried]
                if candidate < result:
                    result = candidate
            best[depth][carried] = result
    answer = best[0][0]
    if answer >= INF:
        return "Use dynamite\n"
    return str(answer) + "\n"


def oracle_bfs(text):
    land_length, rocks, treasure_depth, treasure_column = parse(text)
    column_count = land_length
    column_rocks = [[] for _ in range(column_count)]
    for depth, column in rocks:
        column_rocks[column].append(depth)
    for depths in column_rocks:
        depths.sort()
    max_depth = max([0, treasure_depth] + [depth for depth, _ in rocks]) + 1
    state_count = (max_depth + 1) * column_count * 2
    distance = [INF] * state_count
    queue = deque()

    for column in range(column_count):
        state = (0 * column_count + column) * 2
        distance[state] = 0
        queue.append(state)
    answer = INF
    while queue:
        state = queue.popleft()
        cost = distance[state]
        flag = state % 2
        remainder = state // 2
        column = remainder % column_count
        depth = remainder // column_count
        for next_column in range(column_count):
            rock = next_stop(column_rocks, next_column, depth)
            next_flag = advance(depth, next_column, rock, treasure_depth,
                                treasure_column, flag)
            if next_flag < 0:
                continue
            if rock is None:
                if next_flag == 1 and cost < answer:
                    answer = cost
                continue
            next_depth = rock - 1
            if next_depth <= depth:
                continue
            target = (next_depth * column_count + next_column) * 2 + next_flag
            if cost + 1 < distance[target]:
                distance[target] = cost + 1
                queue.append(target)
    if answer >= INF:
        return "Use dynamite\n"
    return str(answer) + "\n"


SAMPLE = """10 20
1 5
2 1
2 2
2 4
2 5
2 6
2 8
2 9
3 3
4 7
4 8
4 9
5 3
5 4
5 5
5 6
6 3
10 1
10 2
10 7
8 6
"""
SAMPLE_OUT = """3
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle_bfs(SAMPLE) == SAMPLE_OUT
assert oracle("1 0\n5 0\n") == "Use dynamite\n"
assert oracle("1 1\n6 0\n5 0\n") == "Use dynamite\n"
assert oracle("2 0\n5 0\n") == "0\n"
assert oracle("2 2\n2 0\n2 1\n5 0\n") == "Use dynamite\n"
assert oracle_bfs("2 2\n2 0\n2 1\n5 0\n") == "Use dynamite\n"
assert oracle("2 1\n10 0\n5 1\n") == "1\n"
assert oracle("3 1\n10 0\n5 2\n") == "0\n"

rng_check = random.Random(44)
for _ in range(300):
    land_length = rng_check.randint(1, 4)
    rock_count = rng_check.randint(0, min(5, 5 * land_length - 1))
    rock_set = set()
    while len(rock_set) < rock_count:
        rock_set.add((rng_check.randint(1, 5), rng_check.randint(0, land_length - 1)))
    treasure = (rng_check.randint(1, 5), rng_check.randint(0, land_length - 1))
    while treasure in rock_set:
        treasure = (rng_check.randint(1, 5), rng_check.randint(0, land_length - 1))
    body = f"{land_length} {len(rock_set)}\n" + "".join(
        f"{depth} {column}\n" for depth, column in sorted(rock_set)) + \
        f"{treasure[0]} {treasure[1]}\n"
    assert oracle(body) == oracle_bfs(body), body


def make_input(land_length, rocks, treasure_depth, treasure_column):
    lines = [f"{land_length} {len(rocks)}"]
    lines.extend(f"{depth} {column}" for depth, column in rocks)
    lines.append(f"{treasure_depth} {treasure_column}")
    return "\n".join(lines) + "\n"


def random_block(rng, item_count):
    rocks = set()
    while len(rocks) < item_count:
        rocks.add((rng.randint(1, 12), rng.randint(0, 7)))
    treasure = (rng.randint(1, 14), rng.randint(0, 7))
    while treasure in rocks:
        treasure = (rng.randint(1, 14), rng.randint(0, 7))
    return make_input(8, sorted(rocks), treasure[0], treasure[1])


def max_rock_set():
    rocks = [(depth, column) for depth in range(9976, 10001)
             for column in range(200)]
    return rocks


def exhaustive_blocks():
    cells = [(depth, column) for depth in range(1, 4) for column in range(3)]
    for depth, column in cells:
        for treasure_depth in (1, 2, 3):
            for treasure_column in range(3):
                if (treasure_depth, treasure_column) == (depth, column):
                    continue
                label = f"r{depth}c{column}y{treasure_depth}x{treasure_column}"
                yield label, make_input(3, [(depth, column)], treasure_depth,
                                        treasure_column)
    pair_cells = [((1, 0), (2, 1)), ((1, 1), (2, 0)), ((1, 2), (2, 1)),
                  ((2, 0), (1, 2)), ((3, 1), (1, 0)), ((3, 2), (2, 2))]
    for index, (first, second) in enumerate(pair_cells):
        for treasure_column in range(3):
            if (1, treasure_column) in (first, second):
                continue
            yield f"pair{index}x{treasure_column}", make_input(
                3, [first, second], 1, treasure_column)


MAX_ROCKS_SET = max_rock_set()
assert len(MAX_ROCKS_SET) == MAX_ROCKS

suite = Suite("RETDIG", oracle, ROOT, level=2,
              max_input_bytes=43000, max_output_bytes=13)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    make_input(1, [], 1, 0),
    make_input(1, [(2, 0)], 1, 0),
    make_input(2, [], 1, 0),
    make_input(2, [], 1, 1),
    make_input(2, [(1, 0)], 1, 1),
    make_input(2, [(2, 0)], 1, 0),
    make_input(2, [(1, 0), (1, 1)], 2, 0),
    make_input(3, [(1, 0), (1, 1), (1, 2)], 3, 1),
])
suite.add_many("03_boundary", [
    make_input(1, [], 2, 0),
    make_input(1, [], 10000, 0),
    make_input(200, [], 10000, 199),
    make_input(200, [(10000, 198)], 10000, 199),
    make_input(2, [(10000, 0), (10000, 1)], 9999, 1),
    make_input(3, [(9999, 0), (10000, 1)], 10000, 0),
    make_input(200, [(1, column) for column in range(200)], 2, 100),
])
suite.add_many("04_structured", [
    make_input(5, [(1, column) for column in range(5)], 2, 2),
    make_input(5, [(depth, 0) for depth in range(1, 6)], 6, 4),
    make_input(5, [(depth, depth - 1) for depth in range(1, 5)], 6, 2),
    make_input(5, [(depth, 4 - (depth - 1)) for depth in range(1, 5)], 6, 2),
    make_input(7, [(depth, column) for depth in range(1, 4) for column in range(7)], 4, 3),
    make_input(7, [(2, 0), (2, 2), (2, 4), (2, 6), (4, 1), (4, 3), (4, 5)], 6, 6),
])
suite.add_many("05_adversarial", [
    make_input(200, [(depth, column) for depth in range(1, 26) for column in range(0, 200, 2)],
               26, 100),
    make_input(200, [(depth, column) for depth in range(1, 26) for column in range(1, 200, 2)],
               26, 101),
    make_input(2, [(depth, 0) for depth in range(1, 60)], 61, 1),
    make_input(3, [(depth, 0) for depth in range(1, 60)], 61, 2),
    make_input(3, [(4, 0), (4, 2), (6, 1)], 5, 1),
    make_input(2, [(2, 0), (2, 1)], 5, 0),
])
suite.random_cases(random_block, seeds=32, per_seed=30)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full", make_input(MAX_LAND, MAX_ROCKS_SET, MAX_DEPTH, 100))
suite.add("09_max_output", "dynamite", make_input(
    2, [(MAX_DEPTH, 0), (MAX_DEPTH, 1)], MAX_DEPTH - 1, 0))
suite.add_many("10_format", [
    SAMPLE.replace("\n", "\r\n"),
    "\n\n" + SAMPLE + "\n",
    "4   2\n 2 1\n 5 2\n7 3\n",
    "4 3\n0002 0001\n0005 0002\n0007 0003\n0004 0001\n",
    "4 2\n2 1\n5 2\n7 3",
])
suite.add_many("11_state", [
    make_input(4, [(1, 0), (2, 0), (3, 0), (1, 1), (2, 1), (3, 1)], 4, 0),
    make_input(4, [(2, 0), (2, 1), (2, 2), (4, 1), (4, 2), (4, 3)], 3, 1),
    make_input(4, [(1, 0), (1, 1), (2, 2), (2, 3), (3, 0), (3, 3)], 2, 0),
])
suite.add_many("12_numeric", [
    make_input(2, [(10000, 0), (9999, 1)], 10000, 1),
    make_input(200, [(10000, 0), (10000, 199)], 10000, 100),
    make_input(200, [(9999, 100), (10000, 101)], 10000, 100),
    make_input(1, [(1, 0)], 10000, 0),
])
suite.add("13_long_run", "many_rocks", make_input(MAX_LAND, MAX_ROCKS_SET, MAX_DEPTH, 0))
suite.add("14_extreme", "combined", make_input(
    MAX_LAND, MAX_ROCKS_SET, 1, 199))
suite.add("15_envelope", "no_newline",
          "4 2\n2 1\n5 2\n7 3", raw=True)
suite.add("15_envelope", "tabs",
          "4\t2\n2\t1\n5\t2\n7\t3\n", raw=True)
suite.add("15_envelope", "leading_zeros",
          "4 1\n0005 0002\n0007 0003\n", raw=True)
suite.add("15_envelope", "crlf_no_final",
          "4\r\n2\r\n2 1\r\n5 2\r\n7 3", raw=True)
suite.add("16_recursion", "long_stop_chain", make_input(
    2, [(depth, 0) for depth in range(1, MAX_ROCKS + 1)], 5001, 1))
suite.add("17_memory", "max_arrays", make_input(
    MAX_LAND, [(depth, column) for depth in range(1, 26) for column in range(0, 200)],
    25, 100))
suite.skip("18_precision", "Every depth, column and bit count is an integer; the statement has no fractional values.")
suite.skip("19_collision", "Rocks are stored in per-column sorted arrays, not in a hash container, so collisions cannot occur.")
suite.add("20_heuristic_trap", "start_column_not_near_treasure", make_input(
    7, [(1, 4), (1, 5), (1, 6), (6, 0)], 5, 5))

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
