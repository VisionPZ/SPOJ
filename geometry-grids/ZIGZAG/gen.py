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

SAMPLES = [
    "6 8\nDDRRUULL\n",
    "3 8\nDDRRUULL\n",
    "6 10\nRRRRRDDDDD\n",
]


def cell_value(size, row, column):
    diagonal = row + column
    if diagonal < size:
        start = diagonal * (diagonal + 1) // 2 + 1
        lowest = 0
        highest = diagonal
    else:
        start = size * size - (2 * size - diagonal) * (2 * size - 1 - diagonal) // 2 + 1
        lowest = diagonal - (size - 1)
        highest = size - 1
    if diagonal % 2 == 0:
        return start + (highest - row)
    return start + (row - lowest)


def matrix(size):
    grid = [[0] * size for _ in range(size)]
    value = 1
    for diagonal in range(2 * size - 1):
        rows = list(range(max(0, diagonal - (size - 1)), min(diagonal, size - 1) + 1))
        if diagonal % 2 == 0:
            rows.reverse()
        for row in rows:
            grid[row][diagonal - row] = value
            value += 1
    return grid


for size in range(1, 13):
    grid = matrix(size)
    for row in range(size):
        for column in range(size):
            assert cell_value(size, row, column) == grid[row][column], (size, row, column)


def step(row, column, move):
    if move == "U":
        return row - 1, column
    if move == "D":
        return row + 1, column
    if move == "L":
        return row, column - 1
    return row, column + 1


def walk_total(size, moves):
    row = column = 0
    total = cell_value(size, 0, 0)
    for move in moves:
        row, column = step(row, column, move)
        assert 0 <= row < size and 0 <= column < size, (size, move)
        total += cell_value(size, row, column)
    return total


def oracle(text):
    tokens = text.split()
    size = int(tokens[0])
    jump_count = int(tokens[1])
    moves = "".join(tokens[2:])[:jump_count]
    return f"{walk_total(size, moves)}\n"


assert oracle(SAMPLES[0]) == "47\n"
assert oracle(SAMPLES[1]) == "41\n"
assert oracle(SAMPLES[2]) == "203\n"


def document(size, moves):
    return f"{size} {len(moves)}\n{moves}\n"


def legal_options(size, row, column):
    options = []
    if row > 0:
        options.append("U")
    if row < size - 1:
        options.append("D")
    if column > 0:
        options.append("L")
    if column < size - 1:
        options.append("R")
    return options


def legal(size, moves):
    row = column = 0
    for move in moves:
        row, column = step(row, column, move)
        if not (0 <= row < size and 0 <= column < size):
            return False
    return True


def random_walk(rng, size, length):
    row = column = 0
    moves = []
    for _ in range(length):
        move = rng.choice(legal_options(size, row, column))
        moves.append(move)
        row, column = step(row, column, move)
    return "".join(moves)


MAX_SIZE = 100000
MAX_JUMPS = 300000

max_walk = "D" * 99999 + "R" * 99999 + "LR" * 50001
max_bounce = "R" * 99999 + "D" * 99999 + "UD" * 50001
assert len(max_walk) == MAX_JUMPS and len(max_bounce) == MAX_JUMPS
MAX_INPUT = document(MAX_SIZE, max_walk)
MAX_OUTPUT = document(MAX_SIZE, max_bounce)
assert len(MAX_INPUT.encode("ascii")) == 300015
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_INPUT_EXPECTED) == 17
assert len(MAX_OUTPUT_EXPECTED) == 17

suite = Suite("ZIGZAG", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))

SEEN = set()


def add_unique(cls, label, text, expected=None, raw=False):
    key = text if raw else (text if text.endswith("\n") else text + "\n")
    if key in SEEN:
        return False
    SEEN.add(key)
    if expected is None:
        suite.add(cls, label, text, raw=raw)
    else:
        suite.add(cls, label, text, expected=expected, raw=raw)
    return True


add_unique("01_sample", "sample", SAMPLES[0])
add_unique("01_sample", "sample2", SAMPLES[1])
add_unique("01_sample", "sample3", SAMPLES[2])

for label, text in [
    ("one_down", document(2, "D")),
    ("one_right", document(2, "R")),
    ("down_right", document(2, "DR")),
    ("right_down", document(2, "RD")),
    ("three_right", document(3, "R")),
    ("three_down", document(3, "D")),
]:
    assert add_unique("02_tiny", label, text), label

for label, text in [
    ("max_n_one_jump_r", document(100000, "R")),
    ("max_n_one_jump_d", document(100000, "D")),
    ("small_n_max_k_2", document(2, "RDLU" * 75000)),
    ("small_n_max_k_3", document(3, "RDLU" * 75000)),
    ("min_two_cells", document(3, "RD")),
]:
    assert add_unique("03_boundary", label, text), label

for label, text in [
    ("row_run", document(1000, "R" * 999)),
    ("column_run", document(1000, "D" * 999)),
    ("corner_turn", document(1000, "R" * 999 + "D" * 999)),
    ("snake", document(1000, "R" * 999 + "D" * 999 + "L" * 999)),
    ("back_and_forth", document(1000, "R" * 999 + "L" * 999)),
]:
    assert add_unique("04_structured", label, text), label

for label, text in [
    ("staircase_to_corner", document(100000, "DR" * 99999 + "LR")),
    ("dense_cycle_4", document(4, "RDLU" * 75000)),
    ("edge_hug", document(999, "R" * 998 + "D" * 998 + "L" * 998)),
]:
    assert add_unique("05_adversarial", label, text), label


def random_case(rng, hint):
    bucket = rng.random()
    if bucket < 0.4:
        size = rng.randint(5, 12)
        length = rng.randint(10, 200)
    elif bucket < 0.7:
        size = rng.randint(13, 300)
        length = rng.randint(1, 5000)
    else:
        size = rng.randint(300, 100000)
        length = rng.randint(1, 300000)
    return document(size, random_walk(rng, size, length))


suite.random_cases(random_case, seeds=32, per_seed=20)


def emit_exhaustive():
    for size in (2, 3, 4):
        emitted = 0
        for depth in (1, 2, 3, 4):
            for move_tuple in itertools.product("UDLR", repeat=depth):
                moves = "".join(move_tuple)
                if not legal(size, moves):
                    continue
                if add_unique("07_exhaustive", f"n{size}_d{depth}_{moves}",
                              document(size, moves)):
                    emitted += 1
                if emitted >= 8:
                    break
            if emitted >= 8:
                break


emit_exhaustive()

assert add_unique("08_max_input", "corner_walk", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
assert add_unique("09_max_output", "corner_bounce", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)

for label, text in [
    ("spaces", " 6  8 \nDDRRUULL\n"),
    ("crlf", "6 8\r\nDDRRUULL\r\n"),
    ("tab_and_split_moves", "6\t8\nD D R R U U L L\n"),
    ("blank_line", "6 8\n\nDDRRUULL\n"),
]:
    assert add_unique("10_format", label, text), label

suite.skip("11_state", "the statement defines one test case per run, so no state can leak between cases")

for label, text in [
    ("long_row", document(100000, "R" * 99999)),
    ("long_diagonal", document(100000, "D" * 99999 + "R" * 99998)),
    ("corner_reach", document(100000, "D" * 99999 + "R" * 99999)),
]:
    assert add_unique("12_numeric", label, text), label

for label, text in [
    ("triple_run", document(100000, "D" * 99999 + "U" * 99999 + "D" * 99999 + "RLR")),
    ("cycle_1000", document(1000, "RDLU" * 250)),
]:
    assert add_unique("13_long_run", label, text), label

assert add_unique("14_extreme", "full_sweep",
                  document(100000, "D" * 99999 + "R" * 99999 + "U" * 99999 + "DLD"))

assert add_unique("15_envelope", "no_final_newline", "6 8\nDDRRUULL", raw=True)
assert add_unique("15_envelope", "tabs_crlf", "6\t8\r\nDDRRUULL\r\n")
assert add_unique("15_envelope", "leading_zeros", "000006 000008\nDDRRUULL\n")
assert add_unique("15_envelope", "trailing_spaces", "6 8 \nDDRRUULL \n")

suite.skip("16_recursion", "the walk is iterative with fixed O(1) state, so there is no recursion to test")
suite.skip("17_memory", "the solution stores only the current position, so memory is O(1)")

assert add_unique("18_precision", "square_2_pow_32",
                  document(65536, "D" * 65535 + "R" * 65535))

suite.skip("19_collision", "no hashing is involved, the cell value is a closed-form arithmetic expression")

assert add_unique("20_heuristic_trap", "truncation_crossing",
                  document(5, "RRRR" + "DDDD" + "LLLL"))
assert add_unique("20_heuristic_trap", "border_loop",
                  document(6, "RRRRR" + "DDDDD" + "LLLLL" + "UUUUU"))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
