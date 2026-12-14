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

SAMPLE = "4 3 3\nCED\nCEB\nCBC\nDDA\n"
ALPHABET = [chr(65 + index) for index in range(26)]


def count(board, k):
    rows = len(board)
    cols = len(board[0])
    total = 0
    for top in range(rows):
        masks = [0] * cols
        for bottom in range(top, rows):
            row = board[bottom]
            for col in range(cols):
                masks[col] |= 1 << row[col]
            segments = []
            for right in range(cols):
                merged = [(masks[right], 1)]
                for value, amount in segments:
                    combined = value | masks[right]
                    if merged[-1][0] == combined:
                        merged[-1] = (combined, merged[-1][1] + amount)
                    else:
                        merged.append((combined, amount))
                segments = merged
                for value, amount in segments:
                    if bin(value).count("1") == k:
                        total += amount
    return total


def brute(board, k):
    rows = len(board)
    cols = len(board[0])
    total = 0
    for top in range(rows):
        for bottom in range(top, rows):
            for left in range(cols):
                seen = set()
                for right in range(left, cols):
                    for row in range(top, bottom + 1):
                        seen.add(board[row][right])
                    if len(seen) == k:
                        total += 1
    return total


for trial in range(300):
    generator = random.Random(4700 + trial)
    rows = generator.randint(1, 5)
    cols = generator.randint(1, 5)
    letters = generator.randint(1, 4)
    board = [[generator.randrange(letters) for _ in range(cols)]
             for _ in range(rows)]
    k = generator.randint(1, letters + 1)
    assert count(board, k) == brute(board, k), (board, k)


def oracle(text):
    tokens = text.split()
    rows, cols, k = int(tokens[0]), int(tokens[1]), int(tokens[2])
    flat = "".join(tokens[3:])
    board = [[ord(flat[row * cols + col]) - 65 for col in range(cols)]
             for row in range(rows)]
    return f"{count(board, k)}\n"


assert oracle(SAMPLE) == "12\n"


def document(rows, k):
    return f"{len(rows)} {len(rows[0])} {k}\n" + "".join(f"{row}\n" for row in rows)


def letters(numbers):
    return ["".join(ALPHABET[value] for value in row) for row in numbers]


generator = random.Random(20261214)
MAX_BOARD = [[generator.randrange(26) for _ in range(100)] for _ in range(100)]
MAX_INPUT = document(letters(MAX_BOARD), 26)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(["A" * 100 for _ in range(100)], 1)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "25502500\n"

suite = Suite("KRECT", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))

SEEN = set()


def add_unique(cls, label, text, expected=None, raw=False, seed=""):
    body = text if raw else (text if text.endswith("\n") else text + "\n")
    key = body.encode("utf-8")
    if key in SEEN:
        return False
    SEEN.add(key)
    if expected is None:
        suite.add(cls, label, body, seed=seed, raw=raw)
    else:
        suite.add(cls, label, body, seed=seed, expected=expected, raw=raw)
    return True


CYCLE_ROW = "".join(ALPHABET[index % 26] for index in range(100))

add_unique("01_sample", "sample", SAMPLE)

for label, text in [
    ("one_cell", document(["A"], 1)),
    ("one_cell_missing", document(["A"], 2)),
    ("two_cells_same", document(["AA"], 1)),
    ("two_cells_distinct", document(["AB"], 2)),
    ("square_two", document(["AB", "BA"], 2)),
    ("square_same", document(["AA", "AA"], 1)),
]:
    assert add_unique("02_tiny", label, text), label

for label, text in [
    ("one_by_max_same", document(["A" * 100], 1)),
    ("one_by_max_cycle", document([CYCLE_ROW], 26)),
    ("max_by_one_cycle", document([ALPHABET[index % 26] for index in range(100)], 13)),
    ("single_max_k", document(["Z"], 26)),
    ("all_same_missing_k", document(["A" * 100 for _ in range(100)], 26)),
    ("alphabet_column", document(ALPHABET, 26)),
]:
    assert add_unique("03_boundary", label, text), label

for label, text in [
    ("equal_block", document(["Q" * 50 for _ in range(50)], 1)),
    ("ascending", document(["".join(ALPHABET[(row + col) % 26] for col in range(100))
                           for row in range(100)], 7)),
    ("descending", document(["".join(ALPHABET[(25 - row - col) % 26] for col in range(100))
                             for row in range(100)], 9)),
    ("checkerboard", document(["".join("AB"[(row + col) % 2] for col in range(100))
                              for row in range(100)], 2)),
    ("row_stripes", document(["A" * 100 if row % 2 == 0 else "B" * 100
                              for row in range(100)], 1)),
    ("repeated_row", document(["AB" * 50] * 100, 2)),
    ("column_blocks", document(["".join(ALPHABET[(col // 10) % 26] for col in range(100))
                                for _ in range(100)], 3)),
]:
    assert add_unique("04_structured", label, text), label

RARE = ["A" * 100 for _ in range(100)]
RARE[99] = "A" * 99 + "Z"

for label, text in [
    ("dense_alphabet", document([CYCLE_ROW] * 100, 26)),
    ("rare_corner", document(RARE, 2)),
    ("thin_k", document(letters(MAX_BOARD), 25)),
    ("all_same_k_two", document(["A" * 100 for _ in range(100)], 2)),
    ("one_row_alphabet", document([CYCLE_ROW], 13)),
]:
    assert add_unique("05_adversarial", label, text), label


def random_case(rng, count_hint):
    bucket = rng.random()
    if bucket < 0.5:
        rows = rng.randint(1, 8)
        cols = rng.randint(1, 8)
        kinds = rng.randint(1, 5)
    elif bucket < 0.8:
        rows = rng.randint(9, 30)
        cols = rng.randint(9, 30)
        kinds = rng.randint(2, 12)
    else:
        rows = rng.randint(50, 100)
        cols = rng.randint(50, 100)
        kinds = rng.randint(5, 26)
    board = [[rng.randrange(kinds) for _ in range(cols)] for _ in range(rows)]
    k = rng.randint(1, kinds + 1)
    return document(letters(board), k)


for seed in range(32):
    rng = random.Random(20260000 + seed * 7919)
    label = f"s{seed:02d}"
    while not add_unique("06_random", label, random_case(rng, 20), seed=label):
        pass


def exhaustive_blocks():
    for width in (1, 2, 3):
        for values in itertools.product("AB", repeat=width):
            row = "".join(values)
            for k in (1, 2):
                yield f"row{width}_{row}_k{k}", document([row], k)
    for cells in itertools.product("AB", repeat=4):
        rows = ["".join(cells[0:2]), "".join(cells[2:4])]
        for k in (1, 2, 3):
            yield f"square_{rows[0]}_{rows[1]}_k{k}", document(rows, k)


for label, text in exhaustive_blocks():
    add_unique("07_exhaustive", label, text)
suite.add("08_max_input", "full_random", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_same", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)

for label, text in [
    ("spaces", " 4  3   3 \nCED\nCEB\nCBC\nDDA\n"),
    ("crlf", "4 3 3\r\nCED\r\nCEB\r\nCBC\r\nDDA\r\n"),
    ("tabs", "4\t3\t3\nCED\nCEB\nCBC\nDDA\n"),
    ("blank_line", "4 3 3\n\nCED\nCEB\nCBC\nDDA\n"),
    ("leading_zeros", "004 003 003\nCED\nCEB\nCBC\nDDA\n"),
    ("trailing_spaces", "4 3 3 \nCED \nCEB \nCBC \nDDA \n"),
]:
    assert add_unique("10_format", label, text), label

suite.skip("11_state", "the statement defines one board per judge file, so no case state can leak")

for label, text in [
    ("near_int_limit", document(["A" * 100 for _ in range(99)], 1)),
    ("k_upper_reversed", document(["".join(reversed(CYCLE_ROW))] * 100, 26)),
    ("one_letter_z", document(["Z"], 1)),
    ("max_one_letter", document(["B" * 100 for _ in range(100)], 1)),
]:
    assert add_unique("12_numeric", label, text), label

for label, text in [
    ("alternating_columns", document(["".join("AABB"[col % 4] for col in range(100))] * 100, 2)),
    ("alternating_rows", document(["A" * 100 if row % 2 == 0 else "B" * 100
                                   for row in range(100)], 2)),
    ("block_run", document(["".join(ALPHABET[(col // 4) % 26] for col in range(100))
                            for _ in range(100)], 6)),
]:
    assert add_unique("13_long_run", label, text), label

for label, text in [
    ("full_alphabet_mid_k", document([CYCLE_ROW] * 100, 13)),
    ("full_random_mid_k", document(letters(MAX_BOARD), 13)),
    ("full_random_one", document(letters(MAX_BOARD), 1)),
]:
    assert add_unique("14_extreme", label, text), label

assert add_unique("15_envelope", "no_final_newline", "4 3 3\nCED\nCEB\nCBC\nDDA", raw=True)
assert add_unique("15_envelope", "tabs_crlf", "4\t3\t3\r\nCED\r\nCEB\r\nCBC\r\nDDA\r\n")
assert add_unique("15_envelope", "zeros_and_spaces", " 004  003  003 \nCED \nCEB\nCBC\nDDA\n")

suite.skip("16_recursion", "the search is iterative over row pairs and columns, with no recursion")

assert add_unique("17_memory", "full_grid", document(["".join(reversed(row)) for row in [CYCLE_ROW] * 100], 2))

suite.skip("18_precision", "the count is an exact integer below 2^31, so there is no rounding boundary")
suite.skip("19_collision", "no hashing is used, rectangles are counted through bit masks")

for label, text in [
    ("window_shift", document(["AABBAA", "ABABAB", "BBAAAB", "AABABB"], 2)),
    ("staircase", document(["".join(ALPHABET[min(row, col) % 26] for col in range(26))
                            for row in range(26)], 3)),
]:
    assert add_unique("20_heuristic_trap", label, text), label

report = suite.write()
assert report["max_input_bytes"] == len(MAX_INPUT.encode("ascii"))
assert report["max_output_bytes"] == len(MAX_OUTPUT_EXPECTED.encode("ascii"))
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
