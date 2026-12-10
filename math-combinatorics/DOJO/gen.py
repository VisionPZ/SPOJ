#!/usr/bin/env python3
import random
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MAX_ROWS = 32
LONG_DIGITS = 2000
MAX_COLUMNS = 10 ** 2000
MAX_ODD_COLUMNS = MAX_COLUMNS - 1
MAX_INPUT_BYTES = 4_008_005
MAX_OUTPUT_BYTES = 12_000


def can_tile(rows, columns, hole_row, hole_column):
    hole = (hole_row - 1) * columns + (hole_column - 1)
    total_cells = rows * columns

    @lru_cache(maxsize=None)
    def search(position, mask):
        if position == total_cells:
            return mask == 0
        if position == hole:
            if mask & 1:
                return False
            return search(position + 1, mask >> 1)
        if mask & 1:
            return search(position + 1, mask >> 1)
        row, column = divmod(position, columns)
        if column + 1 < columns and position + 1 != hole and not (mask & 2):
            if search(position + 1, (mask >> 1) | 1):
                return True
        if row + 1 < rows and position + columns != hole:
            if search(position + 1, (mask >> 1) | 1):
                return True
        return False

    return search(0, 0)


def brute_tileable(rows, columns, hole_row, hole_column):
    if columns > rows:
        return can_tile(columns, rows, hole_column, hole_row)
    return can_tile(rows, columns, hole_row, hole_column)


def construction_possible(rows, columns, hole_row, hole_column):
    if rows % 2 == 0 or columns % 2 == 0:
        return False
    if (hole_row + hole_column) % 2 == 1:
        return False
    if hole_row % 2 == 1:
        left_width = hole_column - 1
        right_width = columns - hole_column
        upper_height = hole_row - 1
        lower_height = rows - hole_row
        return (left_width % 2 == 0 and right_width % 2 == 0
                and upper_height % 2 == 0 and lower_height % 2 == 0)
    upper_strip = hole_row - 2
    lower_strip = rows - hole_row - 1
    left_strip = hole_column - 2
    right_strip = columns - hole_column - 1
    return (rows >= 3 and columns >= 3
            and upper_strip % 2 == 0 and lower_strip % 2 == 0
            and left_strip % 2 == 0 and right_strip % 2 == 0)


def board_is_tileable(rows, columns, hole_row, hole_column):
    if rows * columns <= 400 and min(rows, columns) <= 10:
        return brute_tileable(rows, columns, hole_row, hole_column)
    return construction_possible(rows, columns, hole_row, hole_column)


def oracle(text):
    tokens = text.split()
    case_count = int(tokens[0])
    answers = []
    position = 1
    for _ in range(case_count):
        rows = int(tokens[position])
        columns = int(tokens[position + 1])
        hole_row = int(tokens[position + 2])
        hole_column = int(tokens[position + 3])
        position += 4
        answers.append("Possible." if board_is_tileable(
            rows, columns, hole_row, hole_column) else "Impossible.")
    return "\n".join(answers) + "\n"


def case_block(cases):
    return str(len(cases)) + "\n" + "".join(
        f"{rows} {columns} {hole_row} {hole_column}\n"
        for rows, columns, hole_row, hole_column in cases)


def long_number(rng):
    return rng.randrange(10 ** (LONG_DIGITS - 1), 10 ** LONG_DIGITS)


def sorted_pair(rng):
    first = long_number(rng)
    second = long_number(rng)
    if second > first:
        first, second = second, first
    return first, second


assert oracle("2\n3 3 2 2\n3 3 1 2\n") == "Possible.\nImpossible.\n"
assert oracle("1\n1 1 1 1\n") == "Possible.\n"
assert oracle("1\n2 3 1 1\n") == "Impossible.\n"
assert oracle(f"1\n3 {MAX_ODD_COLUMNS} 2 2\n") == "Possible.\n"
for rows in range(1, 9):
    for columns in range(1, 9):
        for hole_row in range(1, rows + 1):
            for hole_column in range(1, columns + 1):
                assert brute_tileable(
                    rows, columns, hole_row, hole_column) == construction_possible(
                        rows, columns, hole_row, hole_column)
for rows in (9, 10):
    for hole_row in range(1, rows + 1):
        for hole_column in range(1, rows + 1):
            assert brute_tileable(
                rows, rows, hole_row, hole_column) == construction_possible(
                    rows, rows, hole_row, hole_column)

suite = Suite("DOJO", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES,
              max_output_bytes=MAX_OUTPUT_BYTES)
suite.sample("2\n3 3 2 2\n3 3 1 2\n")

suite.add_many("02_tiny", [
    case_block([(1, 1, 1, 1)]),
    case_block([(1, 2, 1, 1), (1, 2, 1, 2)]),
    case_block([(2, 1, 1, 1), (2, 1, 2, 1)]),
    case_block([(1, 3, 1, 1), (1, 3, 1, 2), (1, 3, 1, 3)]),
    case_block([(3, 1, 1, 1), (3, 1, 2, 1), (3, 1, 3, 1)]),
    case_block([(2, 2, 1, 1), (2, 2, 1, 2), (2, 2, 2, 1), (2, 2, 2, 2)]),
    case_block([(1, 1, 1, 1), (2, 2, 2, 2), (3, 3, 2, 2), (3, 3, 1, 2)]),
])

suite.add_many("03_boundary", [
    case_block([(1, 1, 1, 1), (32, 1, 32, 1), (1, 32, 1, 32), (32, 32, 32, 32)]),
    case_block([(32, MAX_COLUMNS, 32, MAX_COLUMNS), (32, MAX_COLUMNS, 1, 1)]),
    case_block([(1, MAX_COLUMNS, 1, MAX_COLUMNS), (1, MAX_COLUMNS, 1, 1)]),
    case_block([(31, MAX_ODD_COLUMNS, 31, MAX_ODD_COLUMNS),
                (31, MAX_ODD_COLUMNS, 1, MAX_ODD_COLUMNS - 1)]),
    case_block([(3, MAX_COLUMNS, 2, MAX_COLUMNS), (3, MAX_COLUMNS, 1, MAX_COLUMNS - 1)]),
])

narrow_cases = [(1, columns, 1, hole_column)
                for columns in range(1, 33)
                for hole_column in range(1, columns + 1)]
tall_cases = [(rows, 1, hole_row, 1)
              for rows in range(1, 33)
              for hole_row in range(1, rows + 1)]
corner_cases = [(rows, columns, hole_row, hole_column)
                for rows in range(2, 13)
                for columns in range(2, 13)
                for hole_row, hole_column in ((1, 1), (1, columns),
                                              (rows, 1), (rows, columns))]
diagonal_cases = [(size, size, index, index)
                  for size in range(1, 32)
                  for index in range(1, size + 1)]
center_cases = [(size, size, (size + 1) // 2, (size + 1) // 2)
                for size in range(1, 32, 2)]
suite.add_many("04_structured", [
    case_block(narrow_cases),
    case_block(tall_cases),
    case_block(corner_cases),
    case_block(diagonal_cases),
    case_block(center_cases),
])

adversarial_rng = random.Random(20261203)
adversarial_cases = []
for _ in range(500):
    columns = long_number(adversarial_rng)
    adversarial_cases.append((31, columns, 31, columns))
suite.add_many("05_adversarial", [
    case_block([(3, MAX_COLUMNS, 2, 2)]),
    case_block([(3, MAX_COLUMNS, 1, 1)]),
    case_block([(1, MAX_COLUMNS, 1, MAX_COLUMNS)]),
    case_block([(31, MAX_COLUMNS, 31, MAX_COLUMNS), (31, MAX_COLUMNS, 1, MAX_COLUMNS)]),
    case_block([(2, MAX_COLUMNS, 1, 1), (32, MAX_COLUMNS, 32, MAX_COLUMNS)]),
    case_block([(3, MAX_ODD_COLUMNS, 1, 1), (3, MAX_ODD_COLUMNS, 2, 2)]),
    case_block(adversarial_cases),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        rows = rng.randint(1, MAX_ROWS)
        digits = rng.choice([1, 1, 1, 2, 3, 5, 10, 50, 500, 1000, 1999, 2000])
        if digits == 1:
            columns = rng.randint(1, 9)
        else:
            columns = rng.randrange(10 ** (digits - 1), 10 ** digits)
        hole_row = rng.randint(1, rows)
        hole_column = rng.randrange(1, columns + 1)
        cases.append((rows, columns, hole_row, hole_column))
    return case_block(cases)


suite.random_cases(random_block, seeds=32, per_seed=200)

exhaustive_cases = [(rows, columns, hole_row, hole_column)
                    for rows in range(1, 9)
                    for columns in range(1, 9)
                    for hole_row in range(1, rows + 1)
                    for hole_column in range(1, columns + 1)]
for start in range(0, len(exhaustive_cases), 648):
    suite.add("07_exhaustive", f"part{start // 648:02d}",
              case_block(exhaustive_cases[start:start + 648]))

max_input_rng = random.Random(20261204)
max_input_cases = []
for _ in range(1000):
    rows = max_input_rng.choice([31, 32])
    columns, hole_column = sorted_pair(max_input_rng)
    hole_row = max_input_rng.randint(1, rows)
    max_input_cases.append((rows, columns, hole_row, hole_column))
suite.add("08_max_input", "full", case_block(max_input_cases))

suite.add("09_max_output", "full", case_block([(2, 2, 1, 1)] * 1000))

suite.add_many("10_format", [
    " 2 \n 3  3  2  2 \n\t3 3 1 2\t\n",
    "2\r\n3 3 2 2\r\n3 3 1 2\r\n",
    "3\n\n3 3 2 2\n\n3 3 1 2\n\n1 1 1 1\n\n",
    "3\n3 3 2 2\n3 3 2 2\n3 3 1 2\n",
])

state_block = [(3, 3, 2, 2), (3, 3, 1, 2), (1, 3, 1, 1), (1, 3, 1, 2)]
suite.add_many("11_state", [
    case_block(state_block * 250),
    case_block(state_block * 125),
    case_block([(3, MAX_COLUMNS, 2, 2), (3, MAX_COLUMNS, 3, 3)] * 200),
    case_block([(32, MAX_COLUMNS, 32, MAX_COLUMNS),
                (31, MAX_COLUMNS, 31, MAX_COLUMNS)] * 250),
])

suite.add_many("12_numeric", [
    case_block([(1, MAX_COLUMNS, 1, 1), (1, MAX_COLUMNS, 1, MAX_COLUMNS)]),
    case_block([(31, MAX_ODD_COLUMNS, 31, MAX_ODD_COLUMNS),
                (31, MAX_ODD_COLUMNS, 1, MAX_ODD_COLUMNS)]),
    case_block([(32, MAX_ODD_COLUMNS, 32, MAX_ODD_COLUMNS), (32, MAX_COLUMNS, 1, 1)]),
    case_block([(31, MAX_COLUMNS, 31, MAX_COLUMNS), (31, MAX_COLUMNS, 30, MAX_COLUMNS)]),
    case_block([(1, MAX_ODD_COLUMNS, 1, MAX_ODD_COLUMNS),
                (1, MAX_ODD_COLUMNS, 1, MAX_ODD_COLUMNS - 1)]),
])

long_run_cases = [(31, MAX_ODD_COLUMNS, 31, MAX_ODD_COLUMNS)] * 1000
suite.add("13_long_run", "full", case_block(long_run_cases))

extreme_cases = []
for index in range(1000):
    rows = MAX_ROWS
    hole_row = MAX_ROWS - (index & 1)
    extreme_cases.append((rows, MAX_ODD_COLUMNS, hole_row, MAX_ODD_COLUMNS - (index & 1)))
suite.add("14_extreme", "full", case_block(extreme_cases))

envelope_rng = random.Random(20261205)
envelope_columns, envelope_hole = sorted_pair(envelope_rng)
envelope_text = (
    "3\r\n00032\t" + str(envelope_columns) + "\t00032\t" + str(envelope_hole) + "\r\n"
    " 1 1 1 1 \n"
    "\t\t1\t\t1\t\t1\t\t1")
suite.add("15_envelope", "mixed", envelope_text)

suite.skip("16_recursion",
           "The statement caps the row count at 32 and the program walks a byte buffer, so no recursion exists.")
suite.skip("17_memory",
           "The program holds one 64 KiB read block and one 128 KiB write block, so no large table is allocated.")
suite.skip("18_precision",
           "Every value reduces to an integer parity test and the output is fixed text, so no floating point appears.")
suite.skip("19_collision",
           "The program scans bytes in order and uses no hash container, so no key set can collide.")
suite.skip("20_heuristic_trap",
           "The answer is a closed parity formula rather than a greedy or approximate choice, so no heuristic trap exists.")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(entry['class'] for entry in report['cases']))} classes")
