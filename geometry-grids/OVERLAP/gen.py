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

MAX_WORDS = 300000
MAX_GRID = 100000


def oracle(text):
    tokens = [int(value) for value in text.split()]
    count = tokens[0]
    words = []
    cursor = 2
    for _ in range(count):
        words.append((tokens[cursor], tokens[cursor + 1],
                      tokens[cursor + 2], tokens[cursor + 3]))
        cursor += 4
    answers = [0] * count
    for index, (first_row, first_col, last_row, last_col) in enumerate(words):
        total = 0
        for other_index, (other_row_start, other_col_start,
                          other_row_end, other_col_end) in enumerate(words):
            if index == other_index:
                continue
            if first_row == last_row and other_row_start == other_row_end:
                if first_row == other_row_start and max(first_col, other_col_start) <= min(last_col, other_col_end):
                    total += 1
            elif first_col == last_col and other_col_start == other_col_end:
                if first_col == other_col_start and max(first_row, other_row_start) <= min(last_row, other_row_end):
                    total += 1
            elif first_row == last_row and other_col_start == other_col_end:
                if other_row_start <= first_row <= other_row_end and first_col <= other_col_start <= last_col:
                    total += 1
            elif first_col == last_col and other_row_start == other_row_end:
                if first_row <= other_row_start <= last_row and other_col_start <= first_col <= other_col_end:
                    total += 1
        answers[index] = total
    return "".join(f"{value}\n" for value in answers)


SAMPLE = """5
4
2 1 2 4
2 1 2 4
4 1 4 3
1 3 3 3
2 3 4 3
"""
SAMPLE_OUT = "3\n3\n1\n3\n4\n"
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1\n2\n1 1 1 2\n") == "0\n"
assert oracle("2\n2\n1 1 1 2\n1 1 1 2\n") == "1\n1\n"
assert oracle("3\n5\n1 2 1 4\n2 3 4 3\n3 3 3 3\n") == "0\n1\n1\n"
assert oracle("4\n3\n1 1 1 1\n2 1 2 1\n1 1 3 1\n3 2 3 2\n") == "1\n1\n2\n0\n"


def words_text(grid, words):
    lines = [str(len(words)), str(grid)]
    lines.extend(f"{r1} {c1} {r2} {c2}" for r1, c1, r2, c2 in words)
    return "\n".join(lines) + "\n"


def repeated_answer(count, value):
    return "".join(f"{value}\n" for _ in range(count))


def disjoint_grid_text(count, grid):
    words = []
    row = 1
    used = 0
    while len(words) < count:
        column = grid - used
        words.append((row, column, row, column))
        used = (used + 1) % 3
        if used == 0:
            row += 1
        if row > grid:
            row = 1
    return words_text(grid, words)


def identical_horizontal_text(count, grid, row):
    return words_text(grid, [(row, 1, row, grid)] * count)


def identical_vertical_text(count, grid, column):
    return words_text(grid, [(1, column, grid, column)] * count)


def nested_right_text(count, grid):
    return words_text(grid, [(1, 1 + (index % (grid - 1)), 1, grid)
                             for index in range(count)])


def nested_left_text(count, grid):
    return words_text(grid, [(1, 1, 1, grid - (index % (grid - 1)))
                             for index in range(count)])


def crosshatch_text(horizontal_count, vertical_count, grid):
    words = [(row, 1, row, grid) for row in range(1, horizontal_count + 1)]
    words += [(1, column, grid, column)
              for column in range(1, vertical_count + 1)]
    return words_text(grid, words)


def crosshatch_answer(horizontal_count, vertical_count):
    lines = [str(vertical_count)] * horizontal_count
    lines += [str(horizontal_count)] * vertical_count
    return "".join(line + "\n" for line in lines)


def exhaustive_cases():
    grid = 3
    horizontal_words = [(row, first, row, second)
                        for row in range(1, grid + 1)
                        for first in range(1, grid + 1)
                        for second in range(first, grid + 1)]
    vertical_words = [(first, column, second, column)
                      for column in range(1, grid + 1)
                      for first in range(1, grid + 1)
                      for second in range(first, grid + 1)]
    singles = []
    seen_words = set()
    for word in horizontal_words + vertical_words:
        if word not in seen_words:
            seen_words.add(word)
            singles.append(word)
    emitted = set()
    for index, word in enumerate(singles):
        text = words_text(grid, [word])
        emitted.add(text)
        yield f"s{index:03d}", text
    small_set = [horizontal_words[0], horizontal_words[5],
                 vertical_words[0], vertical_words[5]]
    for first in range(len(small_set)):
        for second in range(len(small_set)):
            text = words_text(grid, [small_set[first], small_set[second]])
            if text in emitted:
                continue
            emitted.add(text)
            yield f"p{first}{second}", text


def random_block(rng, count):
    grid = rng.randint(4, 12)
    words = []
    for _ in range(count):
        row = rng.randint(1, grid)
        column = rng.randint(1, grid)
        if rng.random() < 0.5:
            other = rng.randint(column, grid)
            words.append((row, column, row, other))
        else:
            other = rng.randint(row, grid)
            words.append((row, column, other, column))
    return words_text(grid, words)


small_rng = random.Random(20261204)

suite = Suite("OVERLAP", oracle, ROOT, level=2,
              max_input_bytes=7400000, max_output_bytes=2100000)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    words_text(2, [(1, 1, 1, 2)]),
    words_text(2, [(1, 1, 1, 1)]),
    words_text(2, [(1, 1, 1, 2), (1, 1, 1, 2)]),
    words_text(4, [(1, 1, 1, 1), (2, 2, 2, 2), (3, 3, 3, 3), (4, 4, 4, 4)]),
    words_text(4, [(1, 1, 4, 1), (1, 2, 4, 2), (1, 3, 4, 3), (1, 4, 4, 4)]),
    words_text(4, [(1, 1, 1, 4), (2, 2, 4, 2), (3, 3, 3, 3)]),
])
suite.add_many("03_boundary", [
    words_text(MAX_GRID, [(1, 1, 1, MAX_GRID)]),
    words_text(MAX_GRID, [(1, MAX_GRID, MAX_GRID, MAX_GRID)]),
    words_text(MAX_GRID, [(1, 1, MAX_GRID, 1)]),
    words_text(MAX_GRID, [(1, 1, 1, MAX_GRID), (MAX_GRID, 1, MAX_GRID, MAX_GRID)]),
])
suite.add_many("04_structured", [
    words_text(20, [(index + 1, 1, index + 1, 20) for index in range(20)]),
    words_text(20, [(1, index + 1, 20, index + 1) for index in range(20)]),
    words_text(20, [(1, 1, 1, 20)] * 20),
    words_text(20, [(1, 1, 20, 1)] * 20),
    words_text(6, [(1, 1, 1, 6), (2, 2, 2, 2), (3, 1, 3, 3),
                   (1, 3, 6, 3), (4, 4, 4, 6), (5, 5, 6, 5)]),
    words_text(9, [(row, column, row, column)
                   for row in range(1, 4) for column in range(1, 4)]),
])
suite.add("05_adversarial", "one_row",
          words_text(2000, [(1, 1 + (index % 99), 1, 100) for index in range(2000)]),
          expected=repeated_answer(2000, 1999))
suite.add("05_adversarial", "many_rows",
          words_text(2000, [(row, 1, row, 100) for row in range(1, 2000)]),
          expected=repeated_answer(1999, 0))
suite.add("05_adversarial", "identical",
          words_text(2000, [(1, 1, 1, 100)] * 2000),
          expected=repeated_answer(2000, 1999))
suite.add("05_adversarial", "cycled_rows",
          words_text(2000, [(index % 100 + 1, 1, index % 100 + 1, 100)
                            for index in range(2000)]),
          expected=repeated_answer(2000, 19))
suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_cases)
suite.add("08_max_input", "full", disjoint_grid_text(MAX_WORDS, MAX_GRID),
          expected=repeated_answer(MAX_WORDS, 0))
suite.add("09_max_output", "full",
          identical_horizontal_text(MAX_WORDS, MAX_GRID, MAX_GRID),
          expected=repeated_answer(MAX_WORDS, MAX_WORDS - 1))
suite.add_many("10_format", [
    "1\n4\n1 1 1 2\n",
    "1\n4\n1\t1\t1\t2\n",
    "1\r\n4\r\n1 1 1 2\r\n",
    " 3 \n 5 \n1 1 1 5\n5 2 5 5\n1 3 5 3\n",
    "\n3\n5\n1 1 1 5\n5 2 5 5\n1 3 5 3\n",
])
suite.add_many("11_state", [
    words_text(30, [(1, 1, 1, 30)] * 10 + [(2, 1, 2, 30)] * 10 + [(3, 1, 3, 30)] * 10),
    words_text(30, [(index + 1, 1, index + 1, 30) for index in range(30)]),
    words_text(30, [(1, index + 1, 30, index + 1) for index in range(30)]),
])
suite.add_many("12_numeric", [
    words_text(MAX_GRID, [(1, 1, 1, MAX_GRID), (1, 1, 1, MAX_GRID)]),
    words_text(MAX_GRID, [(1, MAX_GRID, MAX_GRID, MAX_GRID), (MAX_GRID, 1, MAX_GRID, MAX_GRID)]),
    words_text(MAX_GRID, [(1, 1, 1, 1), (1, 1, 1, 1), (MAX_GRID, MAX_GRID, MAX_GRID, MAX_GRID),
                          (MAX_GRID, MAX_GRID, MAX_GRID, MAX_GRID)]),
])
suite.add("13_long_run", "full", nested_left_text(MAX_WORDS, MAX_GRID),
          expected=repeated_answer(MAX_WORDS, MAX_WORDS - 1))
suite.add("14_extreme", "full",
          identical_vertical_text(MAX_WORDS, MAX_GRID, MAX_GRID),
          expected=repeated_answer(MAX_WORDS, MAX_WORDS - 1))
suite.add_many("15_envelope", [
    "2\r\n5\r\n1 1 1 5\r\n5 5 5 5",
    "\r\n\r\n2\t\n5\n1\t1\t1\t5\n5 5 5 5\n",
    "002\n005\n0001 0001 0001 0005\n0005 0005 0005 0005\n",
    "2\n5\n1 1 1 5\n5 5 5 5\n\n\n",
])
suite.add("17_memory", "full", nested_right_text(MAX_WORDS, MAX_GRID),
          expected=repeated_answer(MAX_WORDS, MAX_WORDS - 1))
suite.skip("16_recursion",
            "the input is a flat list of straight segments, so the statement defines no nested or chain-shaped recursion")
suite.skip("18_precision",
            "all coordinates and counts are integers and the statement uses no floating-point arithmetic")
suite.skip("19_collision",
            "the statement has no hash container or string keys, only integer coordinates and sorted arrays")
suite.skip("20_heuristic_trap",
            "the overlap count is exact and the statement offers no greedy or approximate choice")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
