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

import numpy as np

CODE = "PUTIN"
MAX_DIMENSION = 30
MAX_BUDGET = 10000
MAX_POINTS = 20
MAX_OUTPUT_BYTES = 90


def brute_case(dimension, budget, points):
    total = 0
    vector = [0] * dimension

    def walk(axis, remaining, nonzero):
        nonlocal total
        if axis == dimension:
            if nonzero < 2:
                return
            for point in points:
                if all(vector[index] >= point[index] for index in range(dimension)):
                    return
            total += 1
            return
        for value in range(0, remaining + 1):
            vector[axis] = value
            walk(axis + 1, remaining - value, nonzero + (1 if value > 0 else 0))

    walk(0, budget, 0)
    return total


def comb_table(dimension, budget):
    limit = budget + dimension
    table = [0] * (limit + 1)
    for upper in range(dimension, limit + 1):
        table[upper] = math.comb(upper, dimension)
    return table


def inclusion_case(dimension, budget, points):
    point_count = len(points)
    universe = math.comb(budget + dimension, dimension) - dimension * budget - 1
    if point_count == 0:
        return universe
    max_vectors = np.zeros((1, dimension), dtype=np.int32)
    for point in points:
        clamped = np.minimum(np.asarray(point, dtype=np.int64), budget + 1).astype(np.int32)
        extended = np.maximum(max_vectors, clamped)
        max_vectors = np.vstack((max_vectors, extended))
    sums = max_vectors.sum(axis=1, dtype=np.int64)
    sums = np.minimum(sums, budget + 1)
    mask_count = 1 << point_count
    masks = np.arange(mask_count, dtype=np.uint32)
    parity = np.zeros(mask_count, dtype=np.int8)
    for bit in range(point_count):
        parity ^= ((masks >> bit) & 1).astype(np.int8)
    weights = (1 - 2 * parity).astype(np.float64)
    weights[0] = 0
    net = np.bincount(sums, weights=weights, minlength=budget + 2)
    table = comb_table(dimension, budget)
    answer = universe
    for total in range(budget + 1):
        count = int(round(net[total]))
        if count:
            answer += count * table[budget - total + dimension]
    return answer


def oracle(text):
    tokens = [int(token) for token in text.split()]
    cursor = 0
    case_count = tokens[cursor]
    cursor += 1
    lines = []
    for _ in range(case_count):
        dimension = tokens[cursor]
        budget = tokens[cursor + 1]
        point_count = tokens[cursor + 2]
        cursor += 3
        points = []
        for _ in range(point_count):
            points.append(tokens[cursor:cursor + dimension])
            cursor += dimension
        if budget <= 30 and dimension <= 5 and point_count <= 6:
            answer = brute_case(dimension, budget, points)
        else:
            answer = inclusion_case(dimension, budget, points)
        lines.append(str(answer))
    return "\n".join(lines) + "\n"


def case_text(dimension, budget, points):
    lines = [f"{dimension} {budget} {len(points)}"]
    lines.extend(" ".join(str(value) for value in point) for point in points)
    return "\n".join(lines) + "\n"


def block(cases):
    return str(len(cases)) + "\n" + "".join(case_text(*case) for case in cases)


SAMPLE = "1\n2 4 2\n1 3\n2 1\n"
SAMPLE_OUT = "2\n"
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1\n3 2 0\n") == "3\n"
assert oracle("1\n3 4 1\n0 1 1\n") == "12\n"

rng_check = random.Random(505)
for dimension in range(2, 6):
    for budget in range(2, 8):
        for _ in range(10):
            point_count = rng_check.randrange(0, 5)
            points = []
            while len(points) < point_count:
                point = tuple(rng_check.randrange(0, 4) for _ in range(dimension))
                if sum(1 for v in point if v > 0) >= 2 and point not in points:
                    points.append(point)
            text = block([(dimension, budget, points)])
            assert int(oracle(text)) == brute_case(dimension, budget, points)

max_points = [(1 + (index * 37 + axis * 53) % 1000000000) * 1000 + 1
              for index in range(MAX_POINTS) for axis in range(1)]
max_cases = []
for index in range(10):
    points = []
    used = set()
    while len(points) < MAX_POINTS:
        point = tuple(1000000000 - ((index * 19 + len(points) * 37 + axis * 53) % 1000000)
                      for axis in range(MAX_DIMENSION))
        if point not in used:
            used.add(point)
            points.append(point)
    max_cases.append((MAX_DIMENSION, MAX_BUDGET, points))
max_text = block(max_cases)

suite = Suite(CODE, oracle, ROOT, level=2,
              max_input_bytes=len(max_text), max_output_bytes=MAX_OUTPUT_BYTES)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    block([(2, 2, [])]),
    block([(2, 2, [(1, 1)])]),
    block([(2, 2, [(1, 1), (1, 2)])]),
    block([(MAX_DIMENSION, 2, [])]),
    block([(MAX_DIMENSION, 2, [(1,) * MAX_DIMENSION])]),
    block([(3, 2, [])]),
    block([(3, 4, [(0, 1, 1)])]),
    block([(3, 5, [(0, 1, 2), (2, 0, 1), (1, 2, 0)])]),
    block([(2, MAX_BUDGET, [])]),
])

suite.add_many("03_boundary", [
    block([(2, 2, [(1000000000, 1000000000)])]),
    block([(MAX_DIMENSION, MAX_BUDGET, [])]),
    block([(MAX_DIMENSION, MAX_BUDGET, [(1000000000,) * MAX_DIMENSION])]),
    block([(2, MAX_BUDGET, [(1, 1)])]),
    block([(3, 3, [(1, 1, 1), (2, 2, 2)])]),
])

suite.add_many("04_structured", [
    block([(4, 20, [(1, 2, 3, 4), (4, 3, 2, 1), (1, 1, 1, 1), (5, 5, 5, 5)])]),
    block([(5, 30, [(index % 4 + 1,) * 5 for index in range(6)])]),
    block([(3, 15, [(1, 1, 1), (1, 1, 2), (1, 2, 1), (2, 1, 1)])]),
    block([(6, 40, [(7, 1, 1, 1, 1, 1), (1, 7, 1, 1, 1, 1), (1, 1, 7, 1, 1, 1)])]),
])

suite.add("05_adversarial", "near_axis_points",
         block([(MAX_DIMENSION, MAX_BUDGET,
                 [(1,) * (axis) + (2,) + (1,) * (MAX_DIMENSION - axis - 1)
                  for axis in range(MAX_POINTS)])]))
suite.add("05_adversarial", "one_small_coordinate",
         block([(MAX_DIMENSION, MAX_BUDGET,
                 [tuple(1000000000 if index != axis else 1
                        for index in range(MAX_DIMENSION)) for axis in range(MAX_POINTS)])]))
suite.add("05_adversarial", "clustered",
         block([(5, 100, [(1 + index % 2, 1 + (index // 2) % 2, 1, 1, 1)
                          for index in range(MAX_POINTS)])]))


def random_block(rng, count):
    cases = []
    for _ in range(3):
        dimension = rng.randrange(2, MAX_DIMENSION + 1)
        budget = rng.randrange(2, MAX_BUDGET + 1)
        point_count = rng.randrange(0, 11)
        points = []
        while len(points) < point_count:
            point = tuple(rng.randrange(1, min(budget, 200) + 1)
                          for _ in range(dimension))
            if point not in points:
                points.append(point)
        cases.append((dimension, budget, points))
    return block(cases)


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_blocks():
    candidates = [(1, 1), (1, 2), (2, 1), (2, 2), (1, 3)]
    import itertools
    cases = []
    for point_count in range(0, 3):
        for chosen in itertools.combinations(candidates, point_count):
            cases.append((2, 5, list(chosen)))
    yield "all_small", block(cases)


suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "ten_max_cases", max_text)

output_case = []
used = set()
while len(output_case) < MAX_POINTS:
    point = tuple(1000000000 - len(output_case) * 13 - axis * 7
                  for axis in range(MAX_DIMENSION))
    if point not in used:
        used.add(point)
        output_case.append(point)
suite.add("09_max_output", "long_number",
         block([(MAX_DIMENSION, MAX_BUDGET, output_case)]))

for label, text in [
    ("blank", "1\n\n2 4 2\n\n1 3\n2 1\n"),
    ("spaces", " 1 \n 2  4  2 \n 1  3 \n 2  1 \n"),
    ("tab", "1\n2\t4\t2\n1\t3\n2\t1\n"),
    ("crlf", "1\r\n2 4 2\r\n1 3\r\n2 1\r\n"),
    ("around", "\n\n1\n2 4 2\n1 3\n2 1\n\n"),
]:
    suite.add("10_format", label, text, raw=True)

repeated = case_text(4, 50, [(1, 2, 3, 4), (4, 3, 2, 1), (1, 1, 1, 1)])
suite.add("11_state", "ten_same", "10\n" + repeated * 10)
suite.add("11_state", "mixed", block([(3, 10, [(1, 1, 1)]),
                                      (3, 11, [(2, 2, 2)]),
                                      (3, 10, [])] * 6))

suite.add_many("12_numeric", [
    block([(MAX_DIMENSION, MAX_BUDGET, [(1,) * MAX_DIMENSION] * 1)]),
    block([(MAX_DIMENSION, MAX_BUDGET,
            [(999999999,) * MAX_DIMENSION, (1,) * MAX_DIMENSION])]),
    block([(2, MAX_BUDGET, [(1, 1), (1, 2), (2, 1)])]),
    block([(MAX_DIMENSION, 2, [(1,) * MAX_DIMENSION, (2,) * MAX_DIMENSION])]),
])

suite.add("13_long_run", "ten_max_reversed", block(list(reversed(max_cases))))
suite.add("14_extreme", "combined",
         block([(MAX_DIMENSION, MAX_BUDGET, max_cases[index % len(max_cases)][2])
                for index in range(5)]))
suite.add("17_memory", "twenty_points",
         block([(MAX_DIMENSION, MAX_BUDGET, max_cases[0][2]),
                (MAX_DIMENSION, MAX_BUDGET, max_cases[1][2])]))

for label, text in [
    ("no_newline", "1\n2 4 2\n1 3\n2 1"),
    ("leading_zeros", "01\n02 004 002\n001 003\n002 001\n"),
    ("trailing_spaces", "1\n2 4 2\n1 3\n2 1   "),
    ("crlf_no_newline", "1\r\n2 4 2\r\n1 3\r\n2 1"),
]:
    suite.add("15_envelope", label, text, raw=True)

suite.skip("16_recursion",
           "The point set has at most 20 entries and the subset walk is flat; the statement exposes no deeper recursion.")
suite.skip("18_precision",
           "All coordinates, sums and binomial counts are exact integers; the statement has no floating-point value.")
suite.skip("19_collision",
           "The solution uses a flat coordinate array and subset indices, with no hash container to cluster.")
suite.skip("20_heuristic_trap",
           "The method is exact inclusion-exclusion over all subsets, with no greedy or approximate choice to trap.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
