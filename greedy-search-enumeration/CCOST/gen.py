#!/usr/bin/env python3
import bisect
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

MAX_COORD = 10000000
MAX_WEIGHT = 10000
MAX_TREES = 100000
MAX_QUERIES = 50000
BRUTE_LIMIT = 2000000


def brute_case(trees, queries):
    answers = []
    for lower_x, lower_y, upper_x, upper_y in queries:
        total = 0
        for tree_x, tree_y, value in trees:
            if lower_x <= tree_x <= upper_x and lower_y <= tree_y <= upper_y:
                total += value
        answers.append(total)
    return answers


def sweep_case(trees, queries):
    ordered = sorted(trees)
    unique_y = sorted({tree_y for _, tree_y, _ in trees})
    events = []
    for index, (lower_x, lower_y, upper_x, upper_y) in enumerate(queries):
        events.append((upper_x, upper_y, 1, index))
        events.append((lower_x - 1, upper_y, -1, index))
        events.append((upper_x, lower_y - 1, -1, index))
        events.append((lower_x - 1, lower_y - 1, 1, index))
    events.sort()
    answers = [0] * len(queries)
    size = len(unique_y) + 1
    tree = [0] * (size + 1)

    def add(position, delta):
        position += 1
        while position <= size:
            tree[position] += delta
            position += position & -position

    def prefix(position):
        total = 0
        while position > 0:
            total += tree[position]
            position -= position & -position
        return total

    point_index = 0
    for event_x, event_y, sign, query_index in events:
        while point_index < len(ordered) and ordered[point_index][0] <= event_x:
            tree_y, tree_value = ordered[point_index][1], ordered[point_index][2]
            add(bisect.bisect_left(unique_y, tree_y), tree_value)
            point_index += 1
        answers[query_index] += sign * prefix(bisect.bisect_right(unique_y, event_y))
    return answers


def case_answer(trees, queries):
    if len(trees) * len(queries) <= BRUTE_LIMIT:
        return brute_case(trees, queries)
    return sweep_case(trees, queries)


def parse(text):
    tokens = [int(value) for value in text.split()]
    position = 0
    case_count = tokens[position]
    position += 1
    cases = []
    for _ in range(case_count):
        tree_count = tokens[position]
        position += 1
        trees = []
        for _ in range(tree_count):
            trees.append((tokens[position], tokens[position + 1], tokens[position + 2]))
            position += 3
        query_count = tokens[position]
        position += 1
        queries = []
        for _ in range(query_count):
            queries.append(tuple(tokens[position:position + 4]))
            position += 4
        cases.append((trees, queries))
    return cases


def oracle(text):
    answers = []
    for trees, queries in parse(text):
        answers.extend(str(value) for value in case_answer(trees, queries))
    return "\n".join(answers) + "\n" if answers else ""


SAMPLE = """1
3
1 1 2
2 2 3
3 3 4
2
1 1 1 2
0 0 5 5
"""
SAMPLE_OUT = "2\n9\n"
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1\n1\n5 5 7\n1\n0 0 5 5\n") == "7\n"
assert oracle("1\n1\n5 5 7\n1\n0 0 4 3\n") == "0\n"
assert oracle("1\n2\n1 1 3\n1 1 4\n1\n1 1 1 1\n") == "7\n"
assert oracle("2\n1\n2 3 5\n1\n0 0 9 9\n1\n7 8 6\n1\n0 0 9 9\n") == "5\n6\n"
assert oracle("1\n3\n0 0 1\n10000000 10000000 2\n0 10000000 3\n3\n0 0 10000000 10000000\n0 0 0 0\n10000000 0 10000000 10000000\n") == "6\n1\n2\n"
rng = random.Random(20261204)
for _ in range(60):
    count = rng.randint(1, 12)
    trees = [(rng.randint(0, 9), rng.randint(0, 9), rng.randint(0, 20)) for _ in range(count)]
    queries = []
    for _ in range(rng.randint(1, 8)):
        first_x = rng.randint(0, 9)
        second_x = rng.randint(0, 9)
        first_y = rng.randint(0, 9)
        second_y = rng.randint(0, 9)
        queries.append((min(first_x, second_x), min(first_y, second_y),
                        max(first_x, second_x), max(first_y, second_y)))
    assert case_answer(trees, queries) == brute_case(trees, queries)


def encode(cases):
    parts = [str(len(cases))]
    for trees, queries in cases:
        parts.append(str(len(trees)))
        for tree_x, tree_y, value in trees:
            parts.append(f"{tree_x} {tree_y} {value}")
        parts.append(str(len(queries)))
        for query in queries:
            parts.append(" ".join(str(value) for value in query))
    return "\n".join(parts) + "\n"


def random_case(rng, tree_count, query_count, spread):
    trees = [(rng.randint(0, spread), rng.randint(0, spread), rng.randint(0, MAX_WEIGHT))
             for _ in range(tree_count)]
    queries = []
    for _ in range(query_count):
        first = rng.randint(0, spread)
        second = rng.randint(0, spread)
        third = rng.randint(0, spread)
        fourth = rng.randint(0, spread)
        queries.append((min(first, second), min(third, fourth), max(first, second), max(third, fourth)))
    return trees, queries


def clustered_case(rng, tree_count, query_count, cluster_count, spread):
    centers = [(rng.randint(0, MAX_COORD), rng.randint(0, MAX_COORD)) for _ in range(cluster_count)]
    trees = []
    for _ in range(tree_count):
        center = centers[rng.randrange(cluster_count)]
        trees.append((min(MAX_COORD, max(0, center[0] + rng.randint(-spread, spread))),
                      min(MAX_COORD, max(0, center[1] + rng.randint(-spread, spread))),
                      rng.randint(0, MAX_WEIGHT)))
    queries = []
    for _ in range(query_count):
        center = centers[rng.randrange(cluster_count)]
        lower_x = min(MAX_COORD, max(0, center[0] + rng.randint(-spread, 0)))
        lower_y = min(MAX_COORD, max(0, center[1] + rng.randint(-spread, 0)))
        upper_x = min(MAX_COORD, max(0, center[0] + rng.randint(0, spread)))
        upper_y = min(MAX_COORD, max(0, center[1] + rng.randint(0, spread)))
        queries.append((lower_x, lower_y, upper_x, upper_y))
    return trees, queries


def grid_case(per_side, multiplicity, weight):
    trees = []
    for row in range(per_side):
        for column in range(per_side):
            for _ in range(multiplicity):
                trees.append((column * 100000, row * 100000, weight))
    queries = []
    for row in range(per_side):
        for column in range(per_side):
            queries.append((column * 100000, row * 100000, column * 100000, row * 100000))
    return trees, queries


def grid_answers(per_side, multiplicity, weight, queries):
    prefix = [[0] * (per_side + 1) for _ in range(per_side + 1)]
    for row in range(per_side):
        for column in range(per_side):
            prefix[row + 1][column + 1] = prefix[row][column + 1] + prefix[row + 1][column] - \
                prefix[row][column] + weight * multiplicity
    answers = []
    for lower_x, lower_y, upper_x, upper_y in queries:
        first_column = lower_x // 100000
        last_column = upper_x // 100000
        first_row = lower_y // 100000
        last_row = upper_y // 100000
        answers.append(prefix[last_row + 1][last_column + 1] - prefix[first_row][last_column + 1] -
                       prefix[last_row + 1][first_column] + prefix[first_row][first_column])
    return answers


def point_case(tree_count, query_count, point, weight):
    trees = [point + (weight,) for _ in range(tree_count)]
    queries = [(0, 0, MAX_COORD, MAX_COORD) for _ in range(query_count)]
    return trees, queries


MAX_INPUT_CASES = [random_case(random.Random(20261205 + index), MAX_TREES, MAX_QUERIES, MAX_COORD)
                   for index in range(4)]
MAX_INPUT_TEXT = encode(MAX_INPUT_CASES)
MAX_INPUT_ANSWERS = "\n".join(
    str(value) for trees, queries in MAX_INPUT_CASES for value in case_answer(trees, queries)) + "\n"

GRID_CASES = [grid_case(100, 10, 10000) for _ in range(2)]
GRID_TEXT = encode(GRID_CASES)
GRID_ANSWERS = []
for trees, queries in GRID_CASES:
    GRID_ANSWERS.extend(grid_answers(100, 10, 10000, queries))
GRID_EXPECTED = "\n".join(str(value) for value in GRID_ANSWERS) + "\n"

POINT_CASES = [point_case(MAX_TREES, MAX_QUERIES, (5000000, 5000000), MAX_WEIGHT) for _ in range(2)]
POINT_TEXT = encode(POINT_CASES)
POINT_EXPECTED = "\n".join(str(MAX_TREES * MAX_WEIGHT) for _ in range(2 * MAX_QUERIES)) + "\n"

suite = Suite("CCOST", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT_TEXT), max_output_bytes=len(POINT_EXPECTED))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    encode([([], [])]),
    encode([([], [(0, 0, 0, 0)])]),
    encode([([(5, 5, 0)], [(0, 0, 10, 10)])]),
    encode([([(0, 0, 1)], [(0, 0, 0, 0)])]),
    encode([([(0, 0, 1)], [(0, 1, 1, 1)])]),
    encode([([(0, 0, 1), (0, 0, 2)], [(0, 0, 0, 0)])]),
    encode([([(0, 0, 1)], [(0, 0, 10000000, 10000000)])]),
])
suite.add_many("03_boundary", [
    encode([([(0, 0, MAX_WEIGHT)], [(0, 0, 0, 0)])]),
    encode([([(MAX_COORD, MAX_COORD, MAX_WEIGHT)], [(MAX_COORD, MAX_COORD, MAX_COORD, MAX_COORD)])]),
    encode([([(0, MAX_COORD, 1), (MAX_COORD, 0, 1)], [(0, 0, MAX_COORD, MAX_COORD)])]),
    encode([([(MAX_COORD, 0, 1)], [(0, 0, MAX_COORD - 1, MAX_COORD)])]),
    encode([([(0, 0, 1)], [(1, 1, MAX_COORD, MAX_COORD)])]),
    encode([([(0, 0, MAX_WEIGHT) for _ in range(200)], [(0, 0, 0, 0)])]),
])
suite.add_many("04_structured", [
    encode([([(index, index, index % 7 + 1) for index in range(60)], [(0, 0, 59, 59)])]),
    encode([([(index, 59 - index, 1) for index in range(60)], [(0, 0, 59, 59)])]),
    encode([([(index % 10, index // 10, 5) for index in range(200)], [(0, 0, 9, 19)])]),
    encode([([(5, 5, 3)] * 40, [(0, 0, 10, 10)])]),
    encode([clustered_case(random.Random(7), 500, 200, 5, 1000)]),
    encode([clustered_case(random.Random(8), 300, 100, 20, 50)]),
])
suite.add_many("05_adversarial", [
    encode([([(0, 0, 1)] * 500, [(0, 0, MAX_COORD, MAX_COORD)] * 300)]),
    encode([([(0, 0, MAX_WEIGHT)] * 500, [(0, 0, 0, 0)] * 300)]),
    encode([([(index, 0, 1) for index in range(500)], [(index, 0, index, 0) for index in range(500)])]),
    encode([([(MAX_COORD, index, 1) for index in range(500)], [(0, index, MAX_COORD, index) for index in range(500)])]),
])


def random_block(rng, item_limit):
    return encode([random_case(rng, 200, 200, rng.choice([20, 1000, MAX_COORD]))])


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_cases():
    items = []
    label = 0
    for tree_count in (1, 2):
        for tree_positions in itertools.product(range(2), repeat=2 * tree_count):
            trees = [(tree_positions[2 * index], tree_positions[2 * index + 1], 1 + index)
                     for index in range(tree_count)]
            queries = [box for box in itertools.combinations_with_replacement(range(2), 4)]
            fixed = []
            for lower_x, upper_x, lower_y, upper_y in queries:
                fixed.append((min(lower_x, upper_x), min(lower_y, upper_y),
                              max(lower_x, upper_x), max(lower_y, upper_y)))
            items.append((f"c{label:03d}", encode([(trees, sorted(set(fixed)))])))
            label += 1
    return items


suite.exhaustive_cases(exhaustive_cases)
suite.add("08_max_input", "full", MAX_INPUT_TEXT, expected=MAX_INPUT_ANSWERS)
suite.add("09_max_output", "full", POINT_TEXT, expected=POINT_EXPECTED)
suite.add_many("10_format", [
    SAMPLE.replace("\n", "\r\n"),
    "\n\n1\n\n3\n1 1 2\n2 2 3\n3 3 4\n\n2\n1 1 1 2\n0 0 5 5\n\n",
    "1\n3\n 1  1  2 \n2 2 3\n3 3 4\n2\n 1 1 1 2 \n 0 0 5 5 \n",
    "1\n2\n0000 0000 0001\n0002 0002 0003\n1\n0000 0000 0002 0002\n",
])
suite.add_many("11_state", [
    encode([([(index, index, 3) for index in range(40)], [(0, 0, 39, 39)])] * 10),
    encode([([(5, 5, 1)], [(0, 0, 10, 10)]), ([(5, 5, 2)], [(0, 0, 10, 10)])] * 12),
    encode([([(0, 0, 1)], [(0, 0, 0, 0)])] * 15),
])
suite.add_many("12_numeric", [
    encode([([(0, 0, MAX_WEIGHT)] * 100000, [(0, 0, 0, 0)])]),
    encode([([(0, 0, 1)] * 100000, [(0, 0, 0, 0)] * 50000)]),
    encode([([(MAX_COORD, MAX_COORD, MAX_WEIGHT)] * 1000, [(MAX_COORD, MAX_COORD, MAX_COORD, MAX_COORD)] * 1000)]),
    encode([([(0, 0, MAX_WEIGHT), (MAX_COORD, 0, MAX_WEIGHT)], [(0, 0, MAX_COORD, 0)])]),
])
suite.add("13_long_run", "many_cases", GRID_TEXT, expected=GRID_EXPECTED)
suite.add("14_extreme", "combined", encode([
    random_case(random.Random(20261206), MAX_TREES, MAX_QUERIES, MAX_COORD),
    random_case(random.Random(20261207), MAX_TREES, MAX_QUERIES, MAX_COORD),
]))
for envelope_label, envelope_text in [
    ("no_final_newline", "1\n3\n1 1 2\n2 2 3\n3 3 4\n2\n1 1 1 2\n0 0 5 5"),
    ("tabs", "1\t\n2\n0\t0\t1\n1\t1\t2\n1\n0\t0\t1\t1\n"),
    ("leading_zeros", "1\n2\n00000 00000 00001\n00001 00001 00002\n1\n00000 00000 00001 00001\n"),
    ("crlf", "1\r\n2\r\n0 0 1\r\n1 1 2\r\n1\r\n0 0 1 1\r\n"),
]:
    suite.add("15_envelope", envelope_label, envelope_text, raw=True)
suite.skip("16_recursion", "The sweep and the Fenwick tree are iterative; the statement defines points and rectangles, not recursion.")
suite.add("17_memory", "max_trees", encode([random_case(random.Random(20261208), MAX_TREES, 50000, MAX_COORD)]))
suite.skip("18_precision", "All weights and answers are exact integers; the statement has no floating point or rounding.")
suite.skip("19_collision", "Coordinates are compressed into a sorted array and a Fenwick tree, with no hash container or key set.")
suite.skip("20_heuristic_trap", "The statement asks for the exact rectangle sum; the offline sweep is exact and makes no greedy choice.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
