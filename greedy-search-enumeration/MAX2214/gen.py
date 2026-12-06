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

NEGATIVE = -10 ** 9


def profile_oracle(rows, columns, board):
    states = {0: 0}
    for row in range(rows):
        for column in range(columns):
            following = {}
            blocked = board[row][column] == 'X'
            bar_free = (column + 4 <= columns and
                        board[row][column + 1] == '.' and board[row][column + 2] == '.' and
                        board[row][column + 3] == '.')
            square_free = (column + 1 < columns and row + 1 < rows and
                           board[row][column + 1] == '.' and board[row + 1][column] == '.' and
                           board[row + 1][column + 1] == '.')
            for mask, value in states.items():
                occupied = mask & 1
                if occupied or blocked:
                    shifted = mask >> 1
                    if shifted not in following or following[shifted] < value:
                        following[shifted] = value
                    continue
                shifted = mask >> 1
                if shifted not in following or following[shifted] < value:
                    following[shifted] = value
                if bar_free and (mask & 0b1110) == 0:
                    updated = (mask | 0b1111) >> 1
                    if updated not in following or following[updated] < value + 1:
                        following[updated] = value + 1
                square_bits = 2 | (1 << columns) | (1 << (columns + 1))
                if square_free and (mask & square_bits) == 0:
                    updated = (mask | square_bits | 1) >> 1
                    if updated not in following or following[updated] < value + 1:
                        following[updated] = value + 1
            states = following
    return states.get(0, NEGATIVE)


def oracle(text):
    tokens = text.split()
    rows = int(tokens[0])
    columns = int(tokens[1])
    board = tokens[2:2 + rows]
    return str(profile_oracle(rows, columns, board)) + "\n"


SAMPLE = """4 5
X....
X..XX
X..XX
....X
"""
SAMPLE_OUT = "3\n"
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1 1\nX\n") == "0\n"
assert oracle("2 2\n..\n..\n") == "1\n"
assert oracle("1 8\n........\n") == "2\n"
assert oracle("1 4\nXXXX\n") == "0\n"
assert oracle("2 2\n..\n..\n") == "1\n"


def board_text(rows, columns, board):
    return f"{rows} {columns}\n" + "\n".join(board) + "\n"


def random_board(rng, rows, columns, density):
    return ["".join('X' if rng.random() < density else '.' for _ in range(columns))
            for _ in range(rows)]


def main():
    cases = []

    def add(cls, label, text, expected=None, seed="", raw=False):
        cases.append((cls, label, text, expected, seed, raw))

    add("01_sample", "sample", SAMPLE, SAMPLE_OUT, raw=True)
    add("02_tiny", "one_blocked", board_text(1, 1, ["X"]))
    add("02_tiny", "one_free", board_text(1, 1, ["."]))
    add("02_tiny", "two_by_two", board_text(2, 2, ["..", ".."]))
    add("02_tiny", "one_row_four", board_text(1, 4, ["...."]))
    add("02_tiny", "all_blocked", board_text(3, 3, ["XXX", "XXX", "XXX"]))

    add("03_boundary", "max_rows_small", board_text(52, 1, ["."] * 52))
    add("03_boundary", "max_columns_small", board_text(1, 22, ["." * 22]))
    add("03_boundary", "min_board", board_text(2, 1, [".", "."]))
    add("03_boundary", "almost_full", board_text(4, 4, ["....", "....", "....", "...X"]))
    add("03_boundary", "bar_edges", board_text(2, 8, ["........", "........"]))

    add("04_structured", "empty_six", board_text(6, 7, ["." * 7] * 6))
    add("04_structured", "checker", board_text(6, 6, ["".join('.' if (r + c) % 2 == 0 else 'X' for c in range(6)) for r in range(6)]))
    add("04_structured", "stripes", board_text(6, 8, ["........" if r % 2 == 0 else "XXXXXXXX" for r in range(6)]))
    add("04_structured", "single_column", board_text(8, 1, ["."] * 8))
    add("04_structured", "single_row", board_text(1, 12, ["." * 12]))

    add("05_adversarial", "dense_eight", board_text(8, 8, ["." * 8] * 8))
    add("05_adversarial", "sparse_holes", board_text(8, 8, ["." * 8 if r % 3 else ".X.X.X.X" for r in range(8)]))
    add("05_adversarial", "bar_heavy", board_text(4, 22, ["." * 22] * 4))
    add("05_adversarial", "square_heavy", board_text(10, 10, ["." * 10] * 10))

    for seed in range(32):
        rng = random.Random(20260000 + seed * 7919)
        rows = rng.randint(4, 10)
        columns = rng.randint(4, 10)
        density = rng.choice([0.05, 0.1, 0.2, 0.35])
        text = board_text(rows, columns, random_board(rng, rows, columns, density))
        while any(text == existing for _, _, existing, _, _, _ in cases):
            rows = rng.randint(4, 10)
            columns = rng.randint(4, 10)
            density = rng.choice([0.05, 0.1, 0.2, 0.35])
            text = board_text(rows, columns, random_board(rng, rows, columns, density))
        add("06_random", f"s{seed:02d}", text, seed=seed)

    index = 0
    for rows, columns in [(2, 3)]:
        for bits in range(1 << (rows * columns)):
            board = ["".join('X' if (bits >> (r * columns + c)) & 1 else '.' for c in range(columns))
                     for r in range(rows)]
            add("07_exhaustive", f"c{index:03d}", board_text(rows, columns, board))
            index += 1

    add("08_max_input", "empty_full", board_text(52, 22, ["." * 22] * 52), expected="286\n")
    add("09_max_output", "empty_51", board_text(51, 22, ["." * 22] * 51), expected="280\n")
    add("10_format", "blank_lines", "\n4 5\nX....\nX..XX\nX..XX\n....X\n\n", raw=True)
    add("10_format", "spaces", "4 5\n  X....  \n X..XX\n X..XX\n ....X\n", raw=True)
    add("10_format", "crlf", "4 5\r\nX....\r\nX..XX\r\nX..XX\r\n....X\r\n", raw=True)
    add("11_state", "repeat_shape", board_text(5, 6, ["......", ".XXXX.", ".XXXX.", ".XXXX.", "......"]))
    add("11_state", "mixed", board_text(5, 6, ["......", ".X..X.", "..XX..", ".X..X.", "......"]))
    add("12_numeric", "max_blocks", "052 022\n" + "\n".join(["." * 22] * 52) + "\n", expected="286\n")
    add("12_numeric", "one_hole", board_text(52, 22, ["X" + "." * 21] + ["." * 22] * 51), expected="285\n")
    add("13_long_run", "blocked_row", board_text(52, 22, ["X" * 22] + ["." * 22] * 51), expected="280\n")
    add("14_extreme", "blocked_edges", board_text(52, 22, ["X" * 22] + ["." * 22] * 50 + ["X" * 22]), expected="275\n")
    add("15_envelope", "no_newline", "4 5\nX....\nX..XX\nX..XX\n....X", raw=True)
    add("15_envelope", "tabs", "4\t5\nX....\nX..XX\nX..XX\n....X\n", raw=True)
    add("15_envelope", "leading_zeros", "04 05\nX....\nX..XX\nX..XX\n....X\n", raw=True)
    add("15_envelope", "crlf", "3 4\r\n....\r\n.X..\r\n....\r\n", raw=True)
    add("17_memory", "thousand_cells", board_text(50, 22, ["." * 22] * 50), expected="275\n")

    expected_outputs = []
    for cls, label, text, expected, seed, raw in cases:
        if expected is None:
            expected = oracle(text)
        expected_outputs.append(expected)
    max_input = max(len(text.encode("utf-8")) for (cls, _, text, _, _, _), value in zip(cases, expected_outputs) if cls == "08_max_input")
    max_output = max(len(value.encode("utf-8")) for (cls, _, _, _, _, _), value in zip(cases, expected_outputs) if cls == "09_max_output")

    suite = Suite("MAX2214", oracle, ROOT, level=2,
                  max_input_bytes=max_input, max_output_bytes=max_output)
    for (cls, label, text, expected, seed, raw), computed in zip(cases, expected_outputs):
        suite.add(cls, label, text, seed=seed,
                  expected=expected if expected is not None else computed, raw=raw)
    suite.skip("16_recursion", "The statement caps the board at 52x22, so the deepest recursion is 22 columns.")
    suite.skip("18_precision", "All block counts are integers; the statement has no floating point.")
    suite.skip("19_collision", "The solution uses integer bitmasks and no hash container.")
    suite.skip("20_heuristic_trap", "The profile dynamic program is exact; no greedy choice is made.")

    report = suite.write()
    print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")


if __name__ == "__main__":
    main()
