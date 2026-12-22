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

CODE = "HATEAM"
MAX_X = 1000
MAX_Y = 30
MAX_PLAYERS = 1000
MAX_CASES = 100
MAX_INPUT_BYTES = 689804
MAX_OUTPUT_BYTES = 1192

SAMPLE = """3
3
10 10
8 15
12 7
5
1 1
2 1
3 1
4 1
5 1
3
1 1
2 2
3 1
"""


def build_adjacency(points):
    count = len(points)
    rows = {}
    for index, (x, y) in enumerate(points):
        rows.setdefault(y, []).append((x, index))
    for y in rows:
        rows[y].sort()
    adjacency = [set() for _ in range(count)]
    for index, (x, y) in enumerate(points):
        for row in (y - 1, y, y + 1):
            if row not in rows:
                continue
            for xx, other in rows[row]:
                if xx > x:
                    adjacency[index].add(other)
                    adjacency[other].add(index)
                    break
    return adjacency


def case_answer(points):
    count = len(points)
    adjacency = build_adjacency(points)
    if all(not neighbours for neighbours in adjacency):
        return 1
    triangles = []
    for first in range(count):
        for second in adjacency[first]:
            if second <= first:
                continue
            for third in adjacency[first] & adjacency[second]:
                if third > second:
                    triangles.append((first, second, third))
    if not triangles:
        return 2
    edge_owner = {}
    for triangle_index, (a, b, c) in enumerate(triangles):
        for edge in ((a, b), (a, c), (b, c)):
            edge_owner.setdefault(edge, []).append(triangle_index)
    dual = [set() for _ in triangles]
    for owners in edge_owner.values():
        for i in owners:
            for j in owners:
                if i != j:
                    dual[i].add(j)
                    dual[j].add(i)
    color = [-1] * len(triangles)
    for start in range(len(triangles)):
        if color[start] >= 0:
            continue
        color[start] = 0
        queue = [start]
        while queue:
            current = queue.pop()
            for other in dual[current]:
                if color[other] < 0:
                    color[other] = 1 - color[current]
                    queue.append(other)
                elif color[other] == color[current]:
                    return 4
    return 3


def exact_answer(points):
    count = len(points)
    adjacency = build_adjacency(points)
    order = sorted(range(count), key=lambda vertex: -len(adjacency[vertex]))
    color = [-1] * count
    best = [count + 1]

    def search(position, used):
        if used >= best[0]:
            return
        if position == count:
            best[0] = used
            return
        vertex = order[position]
        taken = {color[other] for other in adjacency[vertex] if color[other] >= 0}
        for choice in range(used + 1):
            if choice in taken:
                continue
            color[vertex] = choice
            search(position + 1, max(used, choice + 1))
            color[vertex] = -1

    search(0, 0)
    return best[0]


def oracle(text):
    tokens = text.split()
    cursor = 0
    case_count = int(tokens[cursor])
    cursor += 1
    lines = []
    for case_index in range(1, case_count + 1):
        player_count = int(tokens[cursor])
        cursor += 1
        points = []
        for _ in range(player_count):
            x = int(tokens[cursor])
            y = int(tokens[cursor + 1])
            cursor += 2
            points.append((x, y))
        lines.append(f"Case #{case_index}: {case_answer(points)}")
    return "\n".join(lines) + "\n"


def one_case_text(points):
    lines = [str(len(points))]
    for x, y in points:
        lines.append(f"{x} {y}")
    return "\n".join(lines) + "\n"


def many_cases(cases):
    return str(len(cases)) + "\n" + "".join(one_case_text(points) for points in cases)


def single(points):
    return "1\n" + one_case_text(points)


def canonical(points):
    return sorted(points)


def random_points(rng, count, max_x=MAX_X, max_y=MAX_Y):
    xs = rng.sample(range(1, max_x + 1), count)
    return canonical((x, rng.randint(1, max_y)) for x in xs)


def full_case(rng, low_y, high_y):
    xs = list(range(1, MAX_X + 1))
    rng.shuffle(xs)
    return canonical((x, rng.randint(low_y, high_y)) for x in xs)


def odd_wheel(center, ring):
    return canonical([center] + ring)


WHEEL_FIVE = [(1, 2), (2, 1), (3, 2), (4, 1), (5, 3), (6, 2)]
WHEEL_SEVEN = [(10, 5), (2, 4), (6, 4), (12, 4), (15, 5), (13, 6), (4, 6), (1, 5)]


def random_block(rng, per_seed):
    cases = []
    remaining = per_seed
    while remaining > 0:
        max_x = rng.choice([8, 40, 200, MAX_X])
        max_y = rng.choice([1, 2, 4, 12, MAX_Y])
        count = min(remaining, rng.randint(1, 22), max_x)
        remaining -= count
        cases.append(random_points(rng, count, max_x, max_y))
    return many_cases(cases)


def exhaustive_blocks():
    entries = []
    for grid_x, grid_y in ((3, 2), (3, 3), (4, 2)):
        for assignment in itertools.product(range(grid_y + 1), repeat=grid_x):
            points = [(x, row) for x, row in enumerate(assignment, start=1) if row > 0]
            if points:
                entries.append(points)
    for start in range(0, len(entries), MAX_CASES):
        chunk = entries[start:start + MAX_CASES]
        yield f"c{start:03d}", many_cases(chunk)


assert oracle(SAMPLE) == "Case #1: 1\nCase #2: 2\nCase #3: 3\n"
assert case_answer(WHEEL_FIVE) == 4 and case_answer(WHEEL_SEVEN) == 4
assert case_answer([(1, 1)]) == 1 and case_answer([(1, 1), (2, 1)]) == 2
for assignment in itertools.product(range(3), repeat=3):
    tiny = [(x, row) for x, row in enumerate(assignment, start=1) if row > 0]
    if tiny:
        assert case_answer(tiny) == exact_answer(tiny), tiny

suite = Suite(CODE, oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES)

suite.sample(SAMPLE)

suite.add("02_tiny", "single_player", single([(1, 1)]))
suite.add("02_tiny", "two_same_row", single([(1, 1), (2, 1)]))
suite.add("02_tiny", "two_adjacent_rows", single([(1, 1), (2, 2)]))
suite.add("02_tiny", "two_far_rows", single([(1, 1), (2, MAX_Y)]))
suite.add("02_tiny", "three_same_row", single([(1, 4), (2, 4), (3, 4)]))
suite.add("02_tiny", "diagonal_chain", single([(1, 1), (2, 2), (3, 3)]))

suite.add("03_boundary", "corner_coordinates",
          single([(1, 1), (MAX_X, MAX_Y), (1, MAX_Y), (MAX_X, 1)]))
suite.add("03_boundary", "full_row", single([(x, 1) for x in range(1, MAX_X + 1)]))
suite.add("03_boundary", "full_row_last_row",
          single([(x, MAX_Y) for x in range(1, MAX_X + 1)]))
suite.add("03_boundary", "single_case_one_player", single([(MAX_X, MAX_Y)]))
suite.add("03_boundary", "max_cases_min_players",
          many_cases([[(index % MAX_X + 1, index % MAX_Y + 1)]
                      for index in range(MAX_CASES)]))
suite.add("03_boundary", "one_case_three_rows",
          single([(1, 1), (2, 2), (3, 3), (4, 2), (5, 1)]))

suite.add("04_structured", "sorted", many_cases(
    [canonical((x, (x * 7) % 5 + 1) for x in range(1, 41))]))
suite.add("04_structured", "reverse_order", many_cases(
    [canonical((x, (x * 7) % 5 + 1) for x in range(1, 41))[::-1]]))
suite.add("04_structured", "all_same_row", many_cases(
    [[(x, 7) for x in range(1, 51)], [(x, 1) for x in range(1, 31)]]))
suite.add("04_structured", "alternating_rows", many_cases(
    [[(x, 1 + x % 2) for x in range(1, 61)]]))
suite.add("04_structured", "clustered", many_cases([
    [(x, 3) for x in range(1, 11)] + [(x, 4) for x in range(990, 1001)],
    [(x, 2) for x in range(500, 520)] + [(x, 3) for x in range(521, 541)]]))
suite.add("04_structured", "two_rows_dense", many_cases([
    [(x, 1 if x % 2 else 2) for x in range(1, 501)],
    [(x, 2 if x % 2 else 1) for x in range(1, 501)]]))

suite.add("05_adversarial", "odd_wheel_five", single(WHEEL_FIVE))
suite.add("05_adversarial", "odd_wheel_seven", single(WHEEL_SEVEN))
suite.add("05_adversarial", "pending_pile", single(
    [(x, 1) for x in range(1, 401)] + [(x, 2) for x in range(401, 801)]))
suite.add("05_adversarial", "high_degree_vertex", single(
    [(x, 1) for x in range(1, 501)] + [(500 + 2 * index, 2) for index in range(250)]))
suite.add("05_adversarial", "zigzag_chain", single(
    [(x, 1 + x % 3) for x in range(1, 301)]))
suite.add("05_adversarial", "interleaved_staircase", single(
    [(x, 1 + (x // 2) % 2) for x in range(1, 201)]))

suite.random_cases(random_block, seeds=32, per_seed=200)

suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "hundred_full_cases",
          many_cases([full_case(random.Random(1000 + index), 10, MAX_Y)
                      for index in range(MAX_CASES)]))

suite.add("09_max_output", "hundred_output_lines",
          many_cases([[(index * 7 % MAX_X + 1, index * 3 % MAX_Y + 1)]
                      for index in range(MAX_CASES)]))

suite.add("10_format", "spare_spaces", " 1 \n 3 \n 1 1 \n 2 2 \n 3 1 \n")
suite.add("10_format", "blank_lines", "\n\n1\n\n3\n1 1\n\n2 2\n\n3 1\n\n")
suite.add("10_format", "tabs", "1\n3\n1\t1\n2\t2\n3\t1\n")
suite.add("10_format", "carriage_returns", "1\r\n3\r\n1 1\r\n2 2\r\n3 1\r\n")
suite.add("10_format", "repeated_cases", many_cases(
    [[(1, 1), (2, 2), (3, 1)]] * 5))

suite.add("11_state", "same_case_twice", many_cases(
    [[(1, 1), (2, 2), (3, 1)], [(1, 1), (2, 2), (3, 1)]]))
suite.add("11_state", "mixed_blocks", many_cases(
    [[(1, 1), (2, 2)], [(3, 3), (4, 4)], [(1, 1), (2, 2)], [(5, 5), (6, 6)]]))
suite.add("11_state", "repeat_many", many_cases(
    [[(10, 10), (20, 11), (30, 10), (40, 9)]] * 30))

suite.add("12_numeric", "coordinate_extremes",
          single([(1, 1), (MAX_X, 1), (2, MAX_Y), (MAX_X - 1, MAX_Y),
                     (500, 2), (501, 1), (502, MAX_Y - 1)]))
suite.add("12_numeric", "max_players_max_rows", many_cases([
    canonical((x, x % MAX_Y + 1) for x in range(1, MAX_X + 1)),
    canonical((x, MAX_Y - x % MAX_Y) for x in range(1, MAX_X + 1))]))
suite.add("12_numeric", "answer_four_at_extremes",
          single([(x + 994, y + 27) for x, y in WHEEL_FIVE]))

suite.add("13_long_run", "hundred_full_cases_varied",
          many_cases([full_case(random.Random(5000 + index), 1, MAX_Y)
                      for index in range(MAX_CASES)]))

suite.add("14_extreme", "combined_maxima",
          many_cases([canonical((x, MAX_Y) for x in range(1, MAX_X + 1))
                      for _ in range(MAX_CASES)]))

suite.add("15_envelope", "no_trailing_newline", "1\n3\n1 1\n2 2\n3 1", raw=True)
suite.add("15_envelope", "leading_zeros",
          "0001\n0003\n0001 0001\n0002 0002\n0003 0001\n")
suite.add("15_envelope", "trailing_spaces",
          "1 \n3 \n1 1 \n2 2  \n3 1\t\n")
suite.add("15_envelope", "crlf_with_tabs",
          "1\r\n2\r\n1\t1\r\n2\t2\r\n")
suite.add("15_envelope", "blank_only_separators",
          "\n \n\t\n1\n1\n5 5\n\n\n")
suite.add("15_envelope", "space_only_input_prefix", "   1\n2\n1 1\n2 2\n")

suite.add("17_memory", "dense_multi_row",
          many_cases([canonical((x, (x * 13) % MAX_Y + 1) for x in range(1, MAX_X + 1))
                      for _ in range(5)]))

suite.skip("16_recursion",
           "the solution uses flat loops over players and rows with no recursive call")
suite.skip("18_precision",
           "all coordinates are small integers and the solution uses only integer comparisons")
suite.skip("19_collision",
           "the solution indexes arrays by row and column and binary-searches sorted lists, with no hash container")
suite.skip("20_heuristic_trap",
           "the color criterion is exact, so there is no greedy or approximate choice to trap")

report = suite.write()
print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")
