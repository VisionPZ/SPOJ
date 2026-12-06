#!/usr/bin/env python3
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
from scipy.optimize import linear_sum_assignment

CODE = "RESOURCE"
MAX_SIDE = 15
MAX_HEIGHT = 100
BIG_EDGE = 1000000
MAX_OUTPUT_BYTES = 7


def solve_case(rows, columns, ticket_cost, heights):
    cell_count = rows * columns
    cost = np.zeros((cell_count, cell_count), dtype=np.int64)
    drop = [[0] * cell_count for _ in range(cell_count)]
    for row in range(rows):
        for column in range(columns):
            cell = row * columns + column
            for delta_row, delta_column in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                neighbor_row = row + delta_row
                neighbor_column = column + delta_column
                if 0 <= neighbor_row < rows and 0 <= neighbor_column < columns:
                    neighbor = neighbor_row * columns + neighbor_column
                    if heights[neighbor] < heights[cell]:
                        difference = heights[cell] - heights[neighbor]
                        cost[cell][neighbor] = difference - BIG_EDGE
                        drop[cell][neighbor] = difference
    row_indices, column_indices = linear_sum_assignment(cost)
    matched = 0
    effort = 0
    for cell, neighbor in zip(row_indices, column_indices):
        if drop[cell][neighbor] > 0:
            matched += 1
            effort += drop[cell][neighbor]
    rides = cell_count - matched - 1
    return rides * ticket_cost, effort


def oracle(text):
    tokens = [int(token) for token in text.split()]
    cursor = 0
    lines = []
    while cursor + 2 < len(tokens):
        rows = tokens[cursor]
        columns = tokens[cursor + 1]
        ticket_cost = tokens[cursor + 2]
        cursor += 3
        if rows == 0 and columns == 0 and ticket_cost == 0:
            break
        cell_count = rows * columns
        heights = tokens[cursor:cursor + cell_count]
        cursor += cell_count
        dollars, effort = solve_case(rows, columns, ticket_cost, heights)
        lines.append(f"{dollars} {effort}")
    return "\n".join(lines) + "\n"


def case_text(rows, columns, ticket_cost, heights):
    lines = [f"{rows} {columns} {ticket_cost}"]
    for row in range(rows):
        lines.append(" ".join(str(value) for value in
                              heights[row * columns:(row + 1) * columns]))
    return "\n".join(lines) + "\n"


def block(cases):
    return "".join(case_text(*case) for case in cases) + "0 0 0\n"


SAMPLE = """2 2 1
1 2
4 3
3 3 7
1 2 1
4 5 3
1 2 1
0 0 0
"""
SAMPLE_OUT = "0 3\n21 8\n"
assert oracle(SAMPLE) == SAMPLE_OUT

descending = [MAX_SIDE * MAX_SIDE - index for index in range(MAX_SIDE * MAX_SIDE)]
rng_check = random.Random(303)
for rows in range(1, 6):
    for columns in range(1, 6):
        for _ in range(8):
            heights = [rng_check.randrange(1, 11) for _ in range(rows * columns)]
            text = block([(rows, columns, rng_check.randrange(1, 16), heights)])
            result = oracle(text).strip().split()
            assert len(result) == 2
            assert int(result[0]) >= 0 and int(result[1]) >= 0

max_cases = []
for index in range(120):
    heights = [((row * 37 + column * 53 + index * 17) % MAX_HEIGHT) + 1
               for row in range(MAX_SIDE) for column in range(MAX_SIDE)]
    max_cases.append((MAX_SIDE, MAX_SIDE, 15, heights))
max_text = block(max_cases)

suite = Suite(CODE, oracle, ROOT, level=2,
              max_input_bytes=len(max_text), max_output_bytes=MAX_OUTPUT_BYTES)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    block([(1, 1, 1, [1])]),
    block([(1, 2, 5, [5, 1])]),
    block([(2, 1, 3, [1, 9])]),
    block([(2, 2, 1, [1, 1, 1, 1])]),
    block([(1, 1, 15, [100])]),
    block([(2, 2, 15, [100, 1, 100, 1])]),
])

suite.add_many("03_boundary", [
    block([(1, 15, 1, [1] * 15)]),
    block([(15, 1, 15, [100] * 15)]),
    block([(MAX_SIDE, MAX_SIDE, 1, [1] * (MAX_SIDE * MAX_SIDE))]),
    block([(MAX_SIDE, MAX_SIDE, 15, [MAX_HEIGHT] * (MAX_SIDE * MAX_SIDE))]),
    block([(MAX_SIDE, MAX_SIDE, 1, descending)]),
])

suite.add_many("04_structured", [
    block([(MAX_SIDE, MAX_SIDE, 7, [((row + column) % 5) * 20 + 1
                                    for row in range(MAX_SIDE)
                                    for column in range(MAX_SIDE)])]),
    block([(MAX_SIDE, MAX_SIDE, 7, [MAX_HEIGHT - ((row * 7 + column * 3) % 90)
                                    for row in range(MAX_SIDE)
                                    for column in range(MAX_SIDE)])]),
    block([(MAX_SIDE, MAX_SIDE, 7, [1 if (row + column) % 2 == 0 else MAX_HEIGHT
                                    for row in range(MAX_SIDE)
                                    for column in range(MAX_SIDE)])]),
    block([(4, 4, 2, [16, 2, 3, 13, 5, 11, 10, 8, 9, 7, 6, 12, 4, 14, 15, 1])]),
])

suite.add("05_adversarial", "flat_grid",
         block([(MAX_SIDE, MAX_SIDE, 15, [50] * (MAX_SIDE * MAX_SIDE))]))
suite.add("05_adversarial", "checker",
         block([(MAX_SIDE, MAX_SIDE, 15, [1 if (row + column) % 2 == 0 else 100
                                          for row in range(MAX_SIDE)
                                          for column in range(MAX_SIDE)])]))
suite.add("05_adversarial", "descending_full",
         block([(MAX_SIDE, MAX_SIDE, 15, descending)]))
suite.add("05_adversarial", "ascending_rows",
         block([(MAX_SIDE, MAX_SIDE, 15, [row * 7 + column + 1
                                          for row in range(MAX_SIDE)
                                          for column in range(MAX_SIDE)])]))


def random_block(rng, count):
    cases = []
    for _ in range(5):
        rows = rng.randrange(1, MAX_SIDE + 1)
        columns = rng.randrange(1, MAX_SIDE + 1)
        heights = [rng.randrange(1, MAX_HEIGHT + 1) for _ in range(rows * columns)]
        cases.append((rows, columns, rng.randrange(1, 16), heights))
    return block(cases)


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_blocks():
    values = (1, 5, 9)
    for first in values:
        for second in values:
            for third in values:
                for fourth in values:
                    yield (f"h{first}{second}{third}{fourth}",
                           block([(2, 2, 7, [first, second, third, fourth])]))


suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "many_cases", max_text)
suite.add("09_max_output", "flat_rides", block([(MAX_SIDE, MAX_SIDE, 14, [50] * 225)]))

for label, text in [
    ("blank", "2 2 1\n1 2\n\n4 3\n0 0 0\n"),
    ("spaces", " 2  2  1 \n 1  2 \n 4  3 \n 0 0 0\n"),
    ("tab", "2\t2\t1\n1\t2\n4\t3\n0 0 0\n"),
    ("crlf", "2 2 1\r\n1 2\r\n4 3\r\n0 0 0\r\n"),
    ("around", "\n\n2 2 1\n1 2\n4 3\n\n0 0 0\n\n"),
]:
    suite.add("10_format", label, text, raw=True)

repeated = case_text(MAX_SIDE, MAX_SIDE, 9,
                     [((row * 11 + column * 13) % 100) + 1
                      for row in range(MAX_SIDE) for column in range(MAX_SIDE)])
suite.add("11_state", "ten_same", repeated * 10 + "0 0 0\n")
suite.add("11_state", "mixed", block([
    (3, 3, 1, [9, 8, 7, 6, 5, 4, 3, 2, 1]),
    (3, 3, 15, [1, 2, 3, 4, 5, 6, 7, 8, 9]),
    (3, 3, 7, [5, 5, 5, 5, 50, 5, 5, 5, 5]),
] * 3))

suite.add_many("12_numeric", [
    block([(MAX_SIDE, MAX_SIDE, 15, [MAX_HEIGHT - (index % 100) for index in range(225)])]),
    block([(MAX_SIDE, MAX_SIDE, 15, [1 + (index * 7) % 100 for index in range(225)])]),
    block([(1, 15, 15, [100, 99, 98, 97, 96, 95, 94, 93, 92, 91, 90, 89, 88, 87, 86])]),
    block([(15, 1, 1, [1 + index * 7 for index in range(15)])]),
])

suite.add("13_long_run", "max_cases_reversed",
         block(list(reversed(max_cases[:100]))))
suite.add("14_extreme", "combined_max",
         block([(MAX_SIDE, MAX_SIDE, 15, [MAX_HEIGHT] * 225)] * 60))
suite.add("17_memory", "max_grids",
         block([(MAX_SIDE, MAX_SIDE, 15, [1 + (index % 100) for index in range(225)])] * 2))

for label, text in [
    ("no_newline", "2 2 1\n1 2\n4 3\n0 0 0"),
    ("leading_zeros", "02 02 01\n0001 0002\n0004 0003\n0 0 0\n"),
    ("trailing_spaces", "2 2 1\n1 2\n4 3\n0 0 0   "),
    ("crlf_no_newline", "2 2 1\r\n1 2\r\n4 3\r\n0 0 0"),
]:
    suite.add("15_envelope", label, text, raw=True)

suite.skip("16_recursion",
           "The matching is an iterative assignment over a flat grid; the statement exposes no recursive structure.")
suite.skip("18_precision",
           "Heights, drops and dollar costs are exact integers; the statement has no floating-point arithmetic.")
suite.skip("19_collision",
           "The Hungarian assignment uses dense index arrays and no hash container, so key clustering cannot occur.")
suite.skip("20_heuristic_trap",
           "A greedy trap needs a non-matroid adjacency that the four-neighbor grid cannot form without an augmenting path the exact assignment already handles.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
