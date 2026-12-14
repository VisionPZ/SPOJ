#!/usr/bin/env python3
import random
import sys
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SIDE = 8
CELL_COUNT = SIDE * SIDE
NEIGHBOURS = ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))
STATEMENT_ON = (
    "10110100",
    "11100101",
    "10011100",
    "00011100",
    "11101011",
    "11000110",
    "11111111",
    "11011011",
)
STATEMENT_OFF = tuple(1 - int(ch) for row in STATEMENT_ON for ch in row)


def document(off):
    lines = []
    for row in range(SIDE):
        lines.append("".join(str(off[row * SIDE + column]) for column in range(SIDE)))
    return "\n".join(lines) + "\n"


def toggle_mask(press):
    off = [0] * CELL_COUNT
    for index in range(CELL_COUNT):
        if not press[index]:
            continue
        row, column = divmod(index, SIDE)
        for row_step, column_step in NEIGHBOURS:
            neighbour_row = row + row_step
            neighbour_column = column + column_step
            if 0 <= neighbour_row < SIDE and 0 <= neighbour_column < SIDE:
                off[neighbour_row * SIDE + neighbour_column] ^= 1
    return off


def sole_press(index):
    press = [0] * CELL_COUNT
    press[index] = 1
    return press


def solve_board(off):
    equations = []
    for row in range(SIDE):
        for column in range(SIDE):
            mask = 0
            for row_step, column_step in NEIGHBOURS:
                neighbour_row = row + row_step
                neighbour_column = column + column_step
                if 0 <= neighbour_row < SIDE and 0 <= neighbour_column < SIDE:
                    mask ^= 1 << (neighbour_row * SIDE + neighbour_column)
            equations.append([mask, off[row * SIDE + column]])
    pivot_count = 0
    pivot_of = {}
    for column in range(CELL_COUNT):
        selected = None
        for index in range(pivot_count, CELL_COUNT):
            if (equations[index][0] >> column) & 1:
                selected = index
                break
        if selected is None:
            continue
        equations[pivot_count], equations[selected] = equations[selected], equations[pivot_count]
        for index in range(CELL_COUNT):
            if index != pivot_count and ((equations[index][0] >> column) & 1):
                equations[index][0] ^= equations[pivot_count][0]
                equations[index][1] ^= equations[pivot_count][1]
        pivot_of[column] = pivot_count
        pivot_count += 1
    free_columns = [column for column in range(CELL_COUNT) if column not in pivot_of]
    best = None
    for assignment in product((0, 1), repeat=len(free_columns)):
        press = [0] * CELL_COUNT
        for column, value in zip(free_columns, assignment):
            press[column] = value
        for column in range(CELL_COUNT - 1, -1, -1):
            if column not in pivot_of:
                continue
            mask, rhs = equations[pivot_of[column]]
            value = rhs
            remaining = mask & ~(1 << column)
            while remaining:
                bit = remaining & -remaining
                value ^= press[bit.bit_length() - 1]
                remaining ^= bit
            press[column] = value
        clicks = sum(press)
        score = sum((index % SIDE + 1) * (index // SIDE + 1)
                    for index in range(CELL_COUNT) if press[index])
        candidate = (clicks, score)
        if best is None or candidate < best:
            best = candidate
    return best[1]


def parse_board(text):
    digits = [int(ch) for ch in text if ch == "0" or ch == "1"]
    if len(digits) >= CELL_COUNT:
        return digits[:CELL_COUNT]
    return list(STATEMENT_OFF)


def oracle(text):
    return f"{solve_board(parse_board(text))}\n"


ALL_PRESS = [1] * CELL_COUNT
MAX_INPUT_BOARD = toggle_mask(sole_press(19))
MAX_INPUT = "\r\n".join(
    " ".join(str(MAX_INPUT_BOARD[row * SIDE + column]) for column in range(SIDE)) + "  "
    for row in range(SIDE)) + "\r\n"
MAX_OUTPUT = document(toggle_mask(ALL_PRESS))

assert oracle("") == "680\n"
assert oracle(document([0] * CELL_COUNT)) == "0\n"
assert oracle(MAX_OUTPUT) == "1296\n"
assert len(MAX_INPUT.encode("ascii")) == 152

suite = Suite("TURNLT", oracle, ROOT, level=2,
              max_input_bytes=152, max_output_bytes=5)
suite.sample("")
suite.add_many("02_tiny", [
    document([0] * CELL_COUNT),
    document(toggle_mask(sole_press(0))),
    document(toggle_mask(sole_press(27))),
    document(toggle_mask(sole_press(63))),
])
border = [index for index in range(CELL_COUNT)
          if index % SIDE in (0, SIDE - 1) or index // SIDE in (0, SIDE - 1)]
suite.add_many("03_boundary", [
    document([1] * CELL_COUNT),
    document([1 if index in (0, 7, 56, 63) else 0 for index in range(CELL_COUNT)]),
    document([1 if index in border else 0 for index in range(CELL_COUNT)]),
    document([1 if index in (0, 63) else 0 for index in range(CELL_COUNT)]),
    document([1 if index in (7, 56) else 0 for index in range(CELL_COUNT)]),
])
suite.add_many("04_structured", [
    document([(row + column) % 2 for row in range(SIDE) for column in range(SIDE)]),
    document([column % 2 for row in range(SIDE) for column in range(SIDE)]),
    document([row % 2 for row in range(SIDE) for column in range(SIDE)]),
    document([1 if row == column else 0 for row in range(SIDE) for column in range(SIDE)]),
    document([1 if row + column == SIDE - 1 else 0 for row in range(SIDE) for column in range(SIDE)]),
    document([1 if row < SIDE // 2 else 0 for row in range(SIDE) for column in range(SIDE)]),
])
near_max = [1] * CELL_COUNT
near_max[0] = 0
almost_max = [1] * CELL_COUNT
almost_max[63] = 0
suite.add_many("05_adversarial", [
    document(near_max),
    document(almost_max),
    document(toggle_mask([1 if (index * 37) % 5 < 3 else 0 for index in range(CELL_COUNT)])),
])


def random_block(rng, count):
    return document([rng.randint(0, 1) for _ in range(CELL_COUNT)])


suite.random_cases(random_block, seeds=32, per_seed=1)


def exhaustive_blocks():
    for index in range(CELL_COUNT):
        board = [0] * CELL_COUNT
        board[index] = 1
        yield f"single_off_{index:02d}", document(board)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "crlf_board", MAX_INPUT)
suite.add("09_max_output", "all_pressed", MAX_OUTPUT)

spaced_lines = []
for row in range(SIDE):
    spaced_lines.append(" ".join(str(STATEMENT_OFF[row * SIDE + column]) for column in range(SIDE)))
suite.add_many("10_format", [
    " \n".join(spaced_lines) + " \n",
    "\t".join(str(value) for value in STATEMENT_OFF) + "\n",
    "\n\n" + document(STATEMENT_OFF),
    "\r\n".join(spaced_lines) + "\r\n",
    "prefix text\n" + document(STATEMENT_OFF) + "suffix text\n",
])
repeated = document(toggle_mask(sole_press(9)))
suite.add_many("11_state", [
    repeated + document(toggle_mask(sole_press(9))),
    repeated + document(toggle_mask(sole_press(40))),
    document(toggle_mask(sole_press(40))) + repeated,
])
suite.add_many("12_numeric", [
    " ".join(str(value) for value in toggle_mask(ALL_PRESS)) + "\n",
    " ".join("0" for _ in range(CELL_COUNT)) + "\n",
])
suite.add("13_long_run", "sixty_three_presses",
           document(toggle_mask([1 if index != 63 else 0 for index in range(CELL_COUNT)])))
ALL_PRESS_OFF = toggle_mask(ALL_PRESS)
extreme_lines = []
for row in range(SIDE):
    extreme_lines.append(" ".join(str(ALL_PRESS_OFF[row * SIDE + column])
                                 for column in range(SIDE)) + "  ")
suite.add("14_extreme", "spaced_maximum", "\r\n".join(extreme_lines) + "\r\n")
suite.add("15_envelope", "no_final_newline", document(STATEMENT_OFF).rstrip("\n"), raw=True)
suite.add("15_envelope", "whitespace_only", "\n \n\t\n")
suite.add("15_envelope", "junk_around", "abc" + document(STATEMENT_OFF) + "xyz")
suite.skip("16_recursion", "the solver has no recursion: it tries 256 first-row masks in a flat loop")
suite.skip("17_memory", "the whole state is one 8 by 8 bit board, far below any memory limit")
suite.skip("18_precision", "every operation is an integer XOR on bits, so no rounding exists")
suite.skip("19_collision", "no hash table or associative container appears in the solver")
suite.skip("20_heuristic_trap", "the 256-mask search is exhaustive, so there is no greedy choice to trap")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
