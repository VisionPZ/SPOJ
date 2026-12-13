#!/usr/bin/env python3
import random
import sys
from functools import lru_cache
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "3\n2 2\n1 1\n1 1\n\n1 3\n2 1 1\n\n2 2\n3 2\n3 2\n"


def row_value(values):
    result = 0
    for value in reversed(values):
        if value == 0:
            continue
        result = value if value > result else value - 1
    return result


@lru_cache(maxsize=None)
def row_grundy(state):
    index = 0
    while index < len(state) and state[index] == 0:
        index += 1
    if index == len(state):
        return 0
    options = set()
    for new_value in range(state[index]):
        following = list(state)
        following[index] = new_value
        options.add(row_grundy(tuple(following)))
    mex = 0
    while mex in options:
        mex += 1
    return mex


def check_row_brute():
    for length in range(0, 5):
        for values in product(range(0, 4), repeat=length):
            assert row_value(values) == row_grundy(values), values


def check_matrix_brute(row_count, column_count, limit):
    @lru_cache(maxsize=None)
    def matrix_grundy(cells):
        if not any(cells):
            return 0
        options = set()
        for index, cell in enumerate(cells):
            if cell == 0:
                continue
            if index % column_count != 0 and cells[index - 1] != 0:
                continue
            following = list(cells)
            for new_value in range(cell):
                following[index] = new_value
                options.add(matrix_grundy(tuple(following)))
            following[index] = cell
        mex = 0
        while mex in options:
            mex += 1
        return mex

    for cells in product(range(limit), repeat=row_count * column_count):
        expected = 0
        for row in range(row_count):
            expected ^= row_value(cells[row * column_count:(row + 1) * column_count])
        assert matrix_grundy(cells) == expected, (row_count, column_count, cells)


check_row_brute()
check_matrix_brute(1, 2, 3)
check_matrix_brute(2, 1, 3)
check_matrix_brute(2, 2, 3)


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    lines = []
    for _ in range(case_count):
        row_count = int(tokens[position])
        column_count = int(tokens[position + 1])
        position += 2
        combined = 0
        for _ in range(row_count):
            values = [int(tokens[position + offset]) for offset in range(column_count)]
            position += column_count
            combined ^= row_value(values)
        lines.append("FIRST" if combined != 0 else "SECOND")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "SECOND\nFIRST\nSECOND\n"


def document(cases):
    text = f"{len(cases)}\n"
    for matrix in cases:
        text += f"{len(matrix)} {len(matrix[0])}\n"
        for row in matrix:
            text += " ".join(map(str, row)) + "\n"
    return text


MAX_MATRIX = [[50] * 50 for _ in range(50)]
MAX_INPUT = document([MAX_MATRIX] * 1000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
SECOND_MATRIX = [[1, 1]]
MAX_OUTPUT = document([SECOND_MATRIX] * 1000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "SECOND\n" * 1000

suite = Suite("MATGAME", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[[1]]]),
    document([[[50]]]),
    document([[[1, 1]]]),
    document([[[1, 2]]]),
    document([[[2, 1]]]),
    document([[[1], [1]]]),
])
suite.add_many("03_boundary", [
    document([[[1] * 50] * 50]),
    document([[[49] * 50] * 50]),
    document([[[1 if (row + column) % 2 else 50 for column in range(50)]
               for row in range(50)]]),
    document([[[50]]] * 1000),
])
suite.add_many("04_structured", [
    document([[[column + 1 for column in range(50)] for row in range(50)]]),
    document([[[50 - column for column in range(50)] for row in range(50)]]),
    document([[[(row + column) % 50 + 1 for column in range(50)]
               for row in range(50)]]),
    document([[[1 + (column % 2) * 49 for column in range(50)]
               for row in range(50)]]),
])
suite.add_many("05_adversarial", [
    document([[[1, 2, 2]]]),
    document([[[1, 2, 3]]]),
    document([[[1, 50, 1]]]),
    document([[[2, 2]]]),
])
def random_document(rng, count):
    cases = []
    for _ in range(rng.randint(1, 4)):
        row_count = rng.randint(1, 8)
        column_count = rng.randint(1, 8)
        cases.append([[rng.randint(1, 50) for _ in range(column_count)]
                      for _ in range(row_count)])
    return document(cases)


suite.random_cases(random_document, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [[value] for value in range(1, 4)]
    cases += [[first, second] for first in range(1, 4) for second in range(1, 4)]
    cases += [[first, second, third] for first in range(1, 4)
              for second in range(1, 4) for third in range(1, 4)]
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document([[case] for case in cases[index:index + 10]])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thousand_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_second", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 1 1 \n 1 \n\n 1 1 \n 2 \n\n 1 2 \n 1 1 \n",
    "3\r\n2 2\r\n1 1\r\n1 1\r\n\r\n1 3\r\n2 1 1\r\n\r\n2 2\r\n3 2\r\n3 2\r\n",
    "2\n1 2\n1\t2\n2 1\n1\n1\n",
])
suite.add_many("11_state", [
    document([[[1, 2], [1, 2]]]),
    document([[[1, 2], [2, 1]]]),
])
suite.add_many("12_numeric", [
    document([[[50] * 50]]),
    document([[[50, 1] * 25] * 50]),
    document([[[49, 50] * 25] * 50]),
])
suite.add("13_long_run", "thousand_single_cells", document([[[1]]] * 1000))
suite.add("14_extreme", "single_max_matrix", document([MAX_MATRIX]))
suite.add("15_envelope", "no_final_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add_many("15_envelope", [
    "1\n1 2\n1\t2\n",
    "  1  \n  1   2  \n  1  2  \n",
])
suite.skip("16_recursion", "the row scan is one iterative pass and never recurses")
suite.skip("17_memory", "the whole state is a single 50-int row buffer")
suite.skip("18_precision", "only small integers are used, with no division at all")
suite.skip("19_collision", "no hashing or keyed container exists in the algorithm")
suite.add_many("20_heuristic_trap", [
    document([[[1, 2]], [[1]]]),
    document([[[1, 2, 1]]]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
