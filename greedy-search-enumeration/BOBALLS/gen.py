#!/usr/bin/env python3
import itertools
import os
import random
import sys

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
from fractions import Fraction
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MAX_SIDE = 100
MAX_TESTS = 100
TINY_SIDE = 6


def cell_values(rows):
    return [[0 if cell == 'P' else int(cell) for cell in row] for row in rows]


def enumerate_paths(rows, start_column):
    row_count = len(rows)
    column_count = len(rows[0])
    paths = []

    def walk(row, column, probability, visited):
        visited = set(visited)
        visited.add((row, column))
        if row == row_count - 1:
            paths.append((probability, frozenset(visited)))
            return
        if rows[row + 1][column] != 'P':
            walk(row + 1, column, probability, visited)
            return
        for direction in (-1, 1):
            step = column + direction
            extended = set(visited)
            while 0 <= step < column_count and rows[row + 1][step] == 'P':
                extended.add((row, step))
                step += direction
            extended.add((row, step))
            walk(row + 1, step, probability * Fraction(1, 2), frozenset(extended))

    walk(0, start_column, Fraction(1), frozenset())
    return paths


def exact_answer(rows):
    grid = cell_values(rows)
    column_count = len(rows[0])
    paths = [enumerate_paths(rows, column) for column in range(column_count)]
    best = Fraction(0)
    for first in range(column_count):
        for second in range(first, column_count):
            expected = Fraction(0)
            for first_probability, first_cells in paths[first]:
                for second_probability, second_cells in paths[second]:
                    score = sum(grid[row][column] for row, column in first_cells | second_cells)
                    expected += first_probability * second_probability * score
            if expected > best:
                best = expected
    return best


def vector_answer(rows):
    row_count = len(rows)
    column_count = len(rows[0])
    values = np.array(cell_values(rows), dtype=np.float64)
    current = np.zeros((column_count, column_count))
    for column in range(column_count):
        current[column][column] = 1.0
    overlap = np.zeros((column_count, column_count))
    single = np.zeros(column_count)
    for row in range(row_count):
        visits = current.copy()
        if row < row_count - 1:
            following = np.zeros((column_count, column_count))
            platform_row = rows[row + 1]
            column = 0
            while column < column_count:
                if platform_row[column] != 'P':
                    following[column] += current[column]
                    column += 1
                    continue
                run_start = column
                while column < column_count and platform_row[column] == 'P':
                    column += 1
                run_end = column - 1
                run_sum = current[run_start:run_end + 1].sum(axis=0)
                visits[run_start:run_end + 1] += 0.5 * (run_sum - current[run_start:run_end + 1])
                visits[run_start - 1] += 0.5 * run_sum
                visits[run_end + 1] += 0.5 * run_sum
                following[run_start - 1] += 0.5 * run_sum
                following[run_end + 1] += 0.5 * run_sum
            current = following
        single += values[row] @ visits
        weighted = visits * values[row][:, None]
        overlap += weighted.T @ visits
    best = 0.0
    for first in range(column_count):
        for second in range(first, column_count):
            candidate = single[first] + single[second] - overlap[first][second]
            if candidate > best:
                best = candidate
    return best


def format_score(value):
    scaled = int(value * 10000 + 0.5)
    return f"{scaled // 10000}.{scaled % 10000:04d}"


def oracle_case(rows):
    if all('P' not in row for row in rows):
        column_sums = [sum(int(row[column]) for row in rows) for column in range(len(rows[0]))]
        column_sums.sort()
        return format_score(float(column_sums[-1] + column_sums[-2]))
    if len(rows) <= TINY_SIDE and len(rows[0]) <= TINY_SIDE:
        return format_score(float(exact_answer(rows)))
    return format_score(vector_answer(rows))


def oracle(text):
    tokens = text.split()
    position = 0
    test_count = int(tokens[position])
    position += 1
    answers = []
    for _ in range(test_count):
        row_count = int(tokens[position])
        column_count = int(tokens[position + 1])
        position += 2
        rows = tokens[position:position + row_count]
        position += row_count
        answers.append(oracle_case(rows))
    return "\n".join(answers) + "\n"


def check_legal(rows):
    row_count = len(rows)
    column_count = len(rows[0])
    for row in range(row_count):
        for column in range(column_count):
            if rows[row][column] != 'P':
                continue
            if row == 0 or row == row_count - 1 or column == 0 or column == column_count - 1:
                return False
            for rowStep in (-1, 1):
                for columnStep in (-1, 1):
                    if rows[row + rowStep][column + columnStep] == 'P':
                        return False
    return True


SAMPLE = """4
5 5
53214
53214
53214
54214
53214
5 5
00000
0P0P0
00000
01P20
00000
5 5
09090
0P0P0
00000
01P20
00000
6 6
112214
211243
30PPP2
423378
1P9753
220102
"""
SAMPLE_OUT = """45.0000
2.2500
19.3125
35.5000
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1\n3 3\n123\n456\n789\n") == "33.0000\n"
assert oracle("1\n3 3\n000\n000\n000\n") == "0.0000\n"
assert oracle("1\n3 3\n111\n1P1\n111\n") == "6.0000\n"
assert oracle("1\n3 3\n999\n9P9\n999\n") == "54.0000\n"
rng = random.Random(20261204)
for _ in range(40):
    row_count = rng.randint(3, 5)
    column_count = rng.randint(3, 5)
    rows = []
    for row_index in range(row_count):
        row = []
        for column_index in range(column_count):
            if 0 < row_index < row_count - 1 and 0 < column_index < column_count - 1 and rng.random() < 0.3:
                row.append('P')
            else:
                row.append(str(rng.randint(0, 9)))
        rows.append("".join(row))
    exact = format_score(float(exact_answer(rows)))
    assert oracle_case(rows) == exact, (rows, oracle_case(rows), exact)
    assert format_score(vector_answer(rows)) == exact, (rows, format_score(vector_answer(rows)), exact)


def encode(tests):
    parts = [str(len(tests))]
    for rows in tests:
        parts.append(f"{len(rows)} {len(rows[0])}")
        parts.extend(rows)
    return "\n".join(parts) + "\n"


def legal_rows(rng, row_count, column_count, run_length, gap, shift_step, digit_high, platform_period=2):
    rows = []
    for row_index in range(row_count):
        if row_index == 0 or row_index == row_count - 1 or row_index % platform_period != 1:
            rows.append("".join(str(rng.randint(1, digit_high)) for _ in range(column_count)))
            continue
        offset = ((row_index // platform_period) * shift_step) % max(run_length + gap, 1)
        row = [str(rng.randint(1, digit_high)) for _ in range(column_count)]
        column = 1 + offset
        while column < column_count - 1:
            for run_index in range(run_length):
                if column + run_index < column_count - 1:
                    row[column + run_index] = 'P'
            column += run_length + gap
        rows.append("".join(row))
    assert check_legal(rows), (row_count, column_count, run_length, gap)
    return rows


def dense_case(seed, run_length=20, gap=2, shift_step=1, digit_high=9):
    return legal_rows(random.Random(seed), MAX_SIDE, MAX_SIDE, run_length, gap, shift_step, digit_high)


def random_block(rng, item_limit):
    tests = []
    for _ in range(item_limit):
        row_count = rng.randint(3, 8)
        column_count = rng.randint(3, 8)
        run_length = rng.randint(1, max(1, (column_count - 3) // 3))
        gap = rng.randint(1, 3)
        tests.append(legal_rows(rng, row_count, column_count, run_length, gap, rng.randint(0, 2), 9))
    return encode(tests)


def digit_rows(seed, digit):
    rng = random.Random(seed)
    return ["".join(str(digit if rng.random() < 0.5 else rng.randint(1, 9)) for _ in range(MAX_SIDE)) for _ in range(MAX_SIDE)]

MAX_INPUT_TESTS = [digit_rows(7000 + index, 9) for index in range(MAX_TESTS)]
MAX_INPUT_TEXT = encode(MAX_INPUT_TESTS)
DENSE_CASES = [dense_case(20261300 + index, run_length=20, gap=2, shift_step=1) for index in range(MAX_TESTS)]
DENSE_TEXT = encode(DENSE_CASES)
DENSE_ANSWERS = "".join(oracle_case(rows) + "\n" for rows in DENSE_CASES)
LONG_CASES = [dense_case(20261500 + index, run_length=2, gap=2, shift_step=2) for index in range(MAX_TESTS)]
LONG_TEXT = encode(LONG_CASES)
LONG_ANSWERS = "".join(oracle_case(rows) + "\n" for rows in LONG_CASES)
EXTREME_CASES = [dense_case(20261400 + index, run_length=[1, 2, 10, 20][index % 4], gap=2, shift_step=index % 3) for index in range(MAX_TESTS)]
EXTREME_TEXT = encode(EXTREME_CASES)
EXTREME_ANSWERS = "".join(oracle_case(rows) + "\n" for rows in EXTREME_CASES)

suite = Suite("BOBALLS", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT_TEXT), max_output_bytes=len(DENSE_ANSWERS))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    encode([["123", "456", "789"], ["987", "654", "321"], ["111", "222", "333"]]),
    encode([["010", "0P0", "101"]]),
    encode([["222", "2P2", "222"]]),
    encode([["000", "000", "000"]]),
    encode([["123", "456", "789"]]),
    encode([["999", "9P9", "999"]]),
    encode([["555", "5P5", "555"]]),
    encode([["101", "0P1", "110"], ["000", "000", "000"]]),
])
suite.add_many("03_boundary", [
    encode([legal_rows(random.Random(1), 3, 3, 1, 1, 0, 9)]),
    encode([legal_rows(random.Random(2), MAX_SIDE, MAX_SIDE, 1, 1, 0, 9)]),
    encode([legal_rows(random.Random(3), MAX_SIDE, MAX_SIDE, 1, 3, 1, 9)]),
    encode([legal_rows(random.Random(4), 3, MAX_SIDE, 1, 2, 0, 9)]),
    encode([legal_rows(random.Random(5), MAX_SIDE, 3, 1, 1, 0, 9)]),
    encode([["121", "2P2", "121"]]),
])
suite.add_many("04_structured", [
    encode([legal_rows(random.Random(7), MAX_SIDE, MAX_SIDE, 1, 2, 0, 1)]),
    encode([legal_rows(random.Random(8), MAX_SIDE, MAX_SIDE, 2, 2, 2, 9)]),
    encode([legal_rows(random.Random(9), MAX_SIDE, MAX_SIDE, 10, 2, 1, 9)]),
    encode([["9" * 10] + ["9" + "P" * 8 + "9"] * 8 + ["9" * 10]]),
    encode([["1" * 10] + ["1" + ("P" if row % 2 == 0 else "9") * 8 + "1" for row in range(8)] + ["1" * 10]]),
    encode([legal_rows(random.Random(10), 10, 10, 1, 1, 0, 5)]),
    encode([legal_rows(random.Random(11), 20, 20, 2, 2, 1, 7)]),
])
suite.add_many("05_adversarial", [
    encode([dense_case(11, run_length=20, gap=2, shift_step=1)]),
    encode([dense_case(12, run_length=1, gap=1, shift_step=1)]),
    encode([dense_case(13, run_length=16, gap=1, shift_step=2)]),
    encode([dense_case(14, run_length=2, gap=1, shift_step=1)]),
])

suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_cases():
    items = []
    label = 0
    boundary_digits = ("0", "1")
    for interior in ("0", "P"):
        for top in itertools.product(boundary_digits, repeat=3):
            for bottom in itertools.product(boundary_digits, repeat=3):
                rows = ["".join(top), "1" + interior + "1", "".join(bottom)]
                items.append((f"c{label:03d}", encode([rows])))
                label += 1
    return items


suite.exhaustive_cases(exhaustive_cases)
suite.add("08_max_input", "full", MAX_INPUT_TEXT)
suite.add("09_max_output", "full", DENSE_TEXT, expected=DENSE_ANSWERS)
suite.add_many("10_format", [
    SAMPLE.replace("\n", "\r\n"),
    "\n\n4\n\n5 5\n\n53214\n53214\n53214\n54214\n53214\n\n5 5\n00000\n0P0P0\n00000\n01P20\n00000\n\n5 5\n09090\n0P0P0\n00000\n01P20\n00000\n\n6 6\n112214\n211243\n30PPP2\n423378\n1P9753\n220102\n\n",
    "4\n5 5\n 53214 \n53214\n53214\n54214\n53214\n5 5\n00000\n0P0P0\n00000\n01P20\n00000\n5 5\n09090\n0P0P0\n00000\n01P20\n00000\n6 6\n112214\n211243\n30PPP2\n423378\n1P9753\n220102\n",
    "2\n03 03\n123\n456\n789\n3 3\n000\n0P0\n000\n",
])
suite.add_many("11_state", [
    encode([["123", "456", "789"]] * 50),
    encode([dense_case(21, run_length=2, gap=2, shift_step=1)] * 20),
    encode([["000", "0P0", "000"], ["111", "1P1", "111"]] * 25),
])
suite.add_many("12_numeric", [
    encode([dense_case(24, run_length=20, gap=2, shift_step=1)]),
    encode([legal_rows(random.Random(25), MAX_SIDE, MAX_SIDE, 1, 2, 0, 9)]),
    encode([dense_case(22, run_length=1, gap=1, shift_step=1)]),
    encode([legal_rows(random.Random(23), 4, 4, 1, 1, 0, 1)]),
])
suite.add("13_long_run", "many_cases", LONG_TEXT, expected=LONG_ANSWERS)
suite.add("14_extreme", "combined", EXTREME_TEXT, expected=EXTREME_ANSWERS)
for envelope_label, envelope_text in [
    ("no_final_newline", "4\n5 5\n53214\n53214\n53214\n54214\n53214\n5 5\n00000\n0P0P0\n00000\n01P20\n00000\n5 5\n09090\n0P0P0\n00000\n01P20\n00000\n6 6\n112214\n211243\n30PPP2\n423378\n1P9753\n220102"),
    ("tabs", "1\t\n3\t3\n123\n456\n789\n"),
    ("leading_zeros", "1\n03 03\n001\n002\n003\n"),
    ("crlf", "1\r\n3 3\r\n123\r\n456\r\n789\r\n"),
]:
    suite.add("15_envelope", envelope_label, envelope_text, raw=True)
suite.skip("16_recursion", "The probability pass is a flat row loop over columns; the statement defines a grid, not recursion.")
suite.add("17_memory", "max_tables", encode(
    [dense_case(31 + index, run_length=20, gap=2, shift_step=1) for index in range(8)]))
suite.add("18_precision", "half_ties", encode([
    ["000", "0P0", "000"],
    ["100", "0P0", "001"],
    ["999", "9P9", "999"],
    ["123", "4P6", "789"],
    ["090", "9P0", "090"],
]))
suite.skip("19_collision", "Grid cells are indexed directly in flat arrays; the statement has no keys or hash container.")
suite.skip("20_heuristic_trap", "The statement asks for the exact maximum expected score; the pair scan is exhaustive and makes no greedy choice.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
