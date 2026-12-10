#!/usr/bin/env python3
import itertools
import random
import sys
from pathlib import Path

import numpy

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MAX_FIELD = 5000
MAX_VALUE = 10 ** 18
RESULT_MODULO = 1000000007


def build_row(field_size, start, factor, offset, modulus):
    row = [0] * field_size
    current = start
    for column in range(field_size):
        row[column] = current
        current = (factor * current + offset) % modulus
    return numpy.array(row, dtype=numpy.int64)


def sliding_minimum(values, window_size):
    length = values.shape[0]
    if window_size == 1:
        return values
    levels = [values]
    level = 0
    while (1 << (level + 1)) <= window_size:
        half = 1 << level
        previous = levels[-1]
        levels.append(numpy.minimum(previous[:-half], previous[half:]))
        level += 1
    block = 1 << (window_size.bit_length() - 1)
    span = length - window_size + 1
    return numpy.minimum(levels[-1][:span], levels[-1][window_size - block:window_size - block + span])


def oracle(text):
    tokens = [int(value) for value in text.split()]
    field_size = tokens[0]
    window_size = tokens[1]
    cursor = 2
    grid = numpy.empty((field_size, field_size), dtype=numpy.int64)
    for row_index in range(field_size):
        start = tokens[cursor]
        factor = tokens[cursor + 1]
        offset = tokens[cursor + 2]
        modulus = tokens[cursor + 3]
        cursor += 4
        grid[row_index] = build_row(field_size, start, factor, offset, modulus)
    if window_size == 1:
        minima = grid
    else:
        row_minima = numpy.empty((field_size, field_size - window_size + 1), dtype=numpy.int64)
        for row_index in range(field_size):
            row_minima[row_index] = sliding_minimum(grid[row_index], window_size)
        column_minima = numpy.empty((field_size - window_size + 1,
                                     field_size - window_size + 1), dtype=numpy.int64)
        for column_index in range(field_size - window_size + 1):
            column_minima[:, column_index] = sliding_minimum(row_minima[:, column_index], window_size)
        minima = column_minima
    reduced = minima % RESULT_MODULO
    return f"{int(reduced.sum()) % RESULT_MODULO}\n"


SAMPLE = """4 2
8 2 9 9
5 7 9 3
9 7 7 5
7 4 7 3
"""
SAMPLE_OUT = """6
"""
SECOND = """10 8
78 51 99 77
27 95 37 80
76 5 93 32
92 48 56 64
93 17 18 28
70 30 15 73
60 69 36 56
12 11 63 57
18 81 55 60
59 92 68 81
"""
SECOND_OUT = """18
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle(SECOND) == SECOND_OUT
assert oracle("1 1\n0 0 0 1\n") == "0\n"
assert oracle("2 2\n1 1 0 5\n1 1 0 5\n") == "1\n"
assert oracle("2 1\n5 0 0 6\n5 0 0 6\n") == "10\n"


def case_text(field_size, window_size, rows):
    lines = [f"{field_size} {window_size}"]
    lines.extend(" ".join(str(value) for value in row) for row in rows)
    return "\n".join(lines) + "\n"


def brute(text):
    tokens = [int(value) for value in text.split()]
    field_size = tokens[0]
    window_size = tokens[1]
    cursor = 2
    grid = []
    for _ in range(field_size):
        start, factor, offset, modulus = tokens[cursor:cursor + 4]
        cursor += 4
        row = []
        current = start
        for _ in range(field_size):
            row.append(current)
            current = (factor * current + offset) % modulus
        grid.append(row)
    total = 0
    for top in range(field_size - window_size + 1):
        for left in range(field_size - window_size + 1):
            best = min(grid[row][column]
                       for row in range(top, top + window_size)
                       for column in range(left, left + window_size))
            total = (total + best) % RESULT_MODULO
    return f"{total}\n"


check_rng = random.Random(20261203)
for _ in range(300):
    field_size = check_rng.randint(1, 9)
    window_size = check_rng.randint(1, field_size)
    rows = []
    for _ in range(field_size):
        modulus = check_rng.randint(1, 50)
        rows.append((check_rng.randint(0, 60), check_rng.randint(0, 10),
                     check_rng.randint(0, 10), modulus))
    body = case_text(field_size, window_size, rows)
    assert oracle(body) == brute(body), body


suite = Suite("ADASQR", oracle, ROOT, level=2,
              max_input_bytes=390000, max_output_bytes=11)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    case_text(1, 1, [(0, 0, 0, 1)]),
    case_text(1, 1, [(MAX_VALUE - 1, 1, 0, MAX_VALUE)]),
    case_text(2, 2, [(1, 1, 0, 5), (1, 1, 0, 5)]),
    case_text(2, 1, [(5, 0, 0, 6), (5, 0, 0, 6)]),
    case_text(3, 3, [(0, 0, 0, 1), (1, 0, 0, 2), (2, 0, 0, 3)]),
    case_text(3, 2, [(0, 1, 0, 10), (0, 0, 5, 10), (9, 0, 0, 10)]),
    case_text(2, 2, [(0, 1, 1, 2), (1, 1, 0, 2)]),
    case_text(4, 1, [(0, 0, 0, 1), (1, 0, 0, 1), (2, 0, 0, 1), (3, 0, 0, 1)]),
])

suite.add_many("03_boundary", [
    case_text(1, 1, [(MAX_VALUE, 0, 0, MAX_VALUE)]),
    case_text(1, 1, [(MAX_VALUE - 1, MAX_VALUE - 1, MAX_VALUE - 1, MAX_VALUE)]),
    case_text(2, 2, [(MAX_VALUE - 1, 1, 0, MAX_VALUE),
                     (MAX_VALUE - 2, 1, 0, MAX_VALUE)]),
    case_text(2, 1, [(0, 0, MAX_VALUE - 1, MAX_VALUE),
                     (MAX_VALUE - 1, 0, 0, MAX_VALUE)]),
    case_text(100, 100, [(MAX_VALUE - 1, 0, 0, MAX_VALUE)] * 100),
    case_text(100, 50, [(0, 0, 0, 1)] * 100),
    case_text(100, 99, [(0, 0, 0, 1)] * 99 + [(MAX_VALUE - 1, 0, 0, MAX_VALUE)]),
])

suite.add_many("04_structured", [
    case_text(50, 50, [(7, 0, 0, 100)] * 50),
    case_text(50, 50, [(index, 0, 0, 100) for index in range(50)]),
    case_text(50, 25, [(index % 2, 0, 0, 100) for index in range(50)]),
    case_text(50, 1, [(index, 1, 0, 1000) for index in range(50)]),
    case_text(50, 49, [(50 - index, 0, 0, 100) for index in range(50)]),
    case_text(40, 20, [(index * 1000, 1, 1, MAX_VALUE) for index in range(40)]),
    case_text(40, 10, [(0, 0, index, 1000) for index in range(40)]),
    case_text(40, 30, [(MAX_VALUE - 1 if index % 2 else 0, 0, 0, MAX_VALUE)
                       for index in range(40)]),
])

suite.add_many("05_adversarial", [
    case_text(200, 200, [(index, 0, 0, 1000) for index in range(200)]),
    case_text(200, 100, [(index % 3, 1, 0, 1000) for index in range(200)]),
    case_text(200, 1, [(index % 7, 0, 0, 1000) for index in range(200)]),
    case_text(200, 199, [(index, 0, 0, 1000) for index in range(200)]),
    case_text(200, 101, [(MAX_VALUE - 1 - index, 0, 0, MAX_VALUE) for index in range(200)]),
])


def random_block(rng, per_seed):
    field_size = rng.randint(1, 25)
    window_size = rng.randint(1, field_size)
    rows = []
    for _ in range(field_size):
        modulus = rng.choice([1, 2, 3, 10, 1000, MAX_VALUE,
                              rng.randint(1, MAX_VALUE)])
        start = rng.randint(0, MAX_VALUE)
        factor = rng.choice([0, 1, 2, modulus - 1, rng.randint(0, MAX_VALUE)])
        offset = rng.choice([0, 1, modulus - 1, rng.randint(0, MAX_VALUE)])
        rows.append((start, factor, offset, modulus))
    return case_text(field_size, window_size, rows)


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_cases():
    produced = set()
    for field_size in (3,):
        for window_size in range(1, field_size + 1):
            for start in (1, 2):
                for factor in (0, 1):
                    for offset in (0, 1):
                        for modulus in (2, 3):
                            rows = [(start, factor, offset, modulus)] * field_size
                            body = case_text(field_size, window_size, rows)
                            if body in produced:
                                continue
                            produced.add(body)
                            label = (f"n{field_size}_k{window_size}_x{start}_"
                                     f"a{factor}_b{offset}_c{modulus}")
                            yield label, body


suite.exhaustive_cases(exhaustive_cases)

max_rows = [(MAX_VALUE - 1, MAX_VALUE - 1, MAX_VALUE - 1, MAX_VALUE)] * MAX_FIELD
suite.add("08_max_input", "max_digit_rows", case_text(MAX_FIELD, 1, max_rows))

constant_rows = [(250000, 1, 0, RESULT_MODULO)] * 4000
suite.add("09_max_output", "ten_digit_sum", case_text(4000, 1, constant_rows))

suite.add_many("10_format", [
    "4 2\r\n8 2 9 9\r\n5 7 9 3\r\n9 7 7 5\r\n7 4 7 3\r\n",
    "  4   2 \n 8 2 9 9 \n 5 7 9 3 \n 9 7 7 5 \n 7 4 7 3 \n",
    "4\t2\n8\t2\t9\t9\n5\t7\t9\t3\n9\t7\t7\t5\n7\t4\t7\t3\n",
    "\n4 2\n\n8 2 9 9\n\n5 7 9 3\n\n9 7 7 5\n\n7 4 7 3\n\n",
    "4 2\n8 2 9 8\n5 7 9 3\n9 7 7 5\n7 4 7 3",
])

suite.add_many("11_state", [
    case_text(10, 5, [(1, 0, 0, 100)] * 10),
    case_text(10, 5, [(index % 3, 1, 1, 1000) for index in range(10)]),
    case_text(10, 10, [(0, 0, 0, 1)] * 10),
    case_text(10, 1, [(index, 1, 0, 100) for index in range(10)]),
])

suite.add_many("12_numeric", [
    case_text(100, 100, [(MAX_VALUE - 1, MAX_VALUE - 1, MAX_VALUE - 1, MAX_VALUE)] * 100),
    case_text(100, 50, [(0, MAX_VALUE - 1, MAX_VALUE - 1, MAX_VALUE)] * 100),
    case_text(100, 99, [(MAX_VALUE - 1 - index, 1, 0, MAX_VALUE) for index in range(100)]),
])

wide_rows = [(7919 * (index + 1), 6364136223846793005, 1442695040888963407,
              MAX_VALUE) for index in range(MAX_FIELD)]
suite.add("13_long_run", "max_field_half_window",
          case_text(MAX_FIELD, 2500, wide_rows))

extreme_rows = [(MAX_VALUE - 1 - index, MAX_VALUE - 1, MAX_VALUE - 2, MAX_VALUE)
                for index in range(MAX_FIELD)]
suite.add("14_extreme", "max_field_full_window",
          case_text(MAX_FIELD, MAX_FIELD, extreme_rows))

suite.add("15_envelope", "no_final_newline", "2 2\n1 1 0 5\n1 1 0 5", raw=True)
suite.add("15_envelope", "tabs", "2\t2\n1\t1\t0\t5\n1\t1\t0\t5\n", raw=True)
suite.add("15_envelope", "crlf", "2 2\r\n1 1 0 5\r\n1 1 0 5\r\n", raw=True)
suite.add("15_envelope", "leading_zeros", "002 002\n001 001 000 005\n001 001 000 005\n", raw=True)
suite.add("15_envelope", "blank_separators", "\n2 2\n\n1 1 0 5\n\n1 1 0 5\n\n", raw=True)

memory_rows = [(7, 0, index, 1000000000) for index in range(MAX_FIELD)]
suite.add("17_memory", "max_row_table", case_text(MAX_FIELD, 2500, memory_rows))
suite.skip("16_recursion", "The two folding passes are iterative deque loops; the statement defines no recursive structure or depth.")
suite.skip("18_precision", "Heights, products and sums are integers reduced modulo 1000000007; no floating-point quantity exists.")
suite.skip("19_collision", "The field is generated by one recurrence per row; no hash container or chosen key family exists.")
suite.skip("20_heuristic_trap", "The two monotonic passes compute every square minimum exactly; the statement offers no greedy or approximate choice.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
