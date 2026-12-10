#!/usr/bin/env python3
import random
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite


def oracle(text):
    tokens = text.split()
    cursor = 0
    case_count = int(tokens[cursor])
    cursor += 1
    answers = []
    for _ in range(case_count):
        size = int(tokens[cursor])
        query_count = int(tokens[cursor + 1])
        cursor += 2
        grid = np.zeros((size, size), dtype=np.int64)
        for row in range(size):
            line = tokens[cursor]
            cursor += 1
            for column, letter in enumerate(line):
                grid[row, column] = ord(letter) - 64
        for _ in range(query_count):
            kind = int(tokens[cursor])
            cursor += 1
            if kind == 0:
                selector = int(tokens[cursor])
                target = int(tokens[cursor + 1])
                replacement = tokens[cursor + 2]
                cursor += 3
                values = np.array([ord(letter) - 64 for letter in replacement], dtype=np.int64)
                if selector == 0:
                    grid[target, :] = values
                else:
                    grid[:, target] = values
            else:
                top = int(tokens[cursor])
                left = int(tokens[cursor + 1])
                bottom = int(tokens[cursor + 2])
                right = int(tokens[cursor + 3])
                cursor += 4
                answers.append(str(int(grid[top:bottom + 1, left:right + 1].sum())))
    return "\n".join(answers) + ("\n" if answers else "")


def brute(text):
    tokens = text.split()
    cursor = 0
    case_count = int(tokens[cursor])
    cursor += 1
    answers = []
    for _ in range(case_count):
        size = int(tokens[cursor])
        query_count = int(tokens[cursor + 1])
        cursor += 2
        grid = []
        for _row in range(size):
            grid.append([ord(letter) - 64 for letter in tokens[cursor]])
            cursor += 1
        for _ in range(query_count):
            kind = int(tokens[cursor])
            cursor += 1
            if kind == 0:
                selector = int(tokens[cursor])
                target = int(tokens[cursor + 1])
                replacement = tokens[cursor + 2]
                cursor += 3
                values = [ord(letter) - 64 for letter in replacement]
                if selector == 0:
                    grid[target] = values
                else:
                    for row in range(size):
                        grid[row][target] = values[row]
            else:
                top = int(tokens[cursor])
                left = int(tokens[cursor + 1])
                bottom = int(tokens[cursor + 2])
                right = int(tokens[cursor + 3])
                cursor += 4
                answers.append(str(sum(grid[row][column]
                                       for row in range(top, bottom + 1)
                                       for column in range(left, right + 1))))
    return "\n".join(answers) + ("\n" if answers else "")


SAMPLE = """1
4 3
ABCD
ABCD
ABCD
ABCD
1 0 0 3 3
0 0 2 PQRS
1 0 2 3 3
"""
SAMPLE_OUT = "40\n58\n"
assert oracle(SAMPLE) == SAMPLE_OUT
assert brute(SAMPLE) == SAMPLE_OUT
assert oracle("1\n1 1\nZ\n1 0 0 0 0\n") == "26\n"
assert oracle("1\n2 3\nAB\nCD\n1 0 0 1 1\n0 1 0 AB\n1 0 0 1 1\n") == "10\n9\n"
check_rng = random.Random(6001)
for _ in range(80):
    size = check_rng.randint(1, 6)
    query_count = check_rng.randint(1, 20)
    lines = [f"1\n{size} {query_count}"]
    for _row in range(size):
        lines.append("".join(chr(65 + check_rng.randrange(26)) for _ in range(size)))
    for _ in range(query_count):
        if check_rng.random() < 0.5:
            selector = check_rng.randint(0, 1)
            target = check_rng.randrange(size)
            replacement = "".join(chr(65 + check_rng.randrange(26)) for _ in range(size))
            lines.append(f"0 {selector} {target} {replacement}")
        else:
            top = check_rng.randrange(size)
            bottom = check_rng.randrange(top, size)
            left = check_rng.randrange(size)
            right = check_rng.randrange(left, size)
            lines.append(f"1 {top} {left} {bottom} {right}")
    check_text = "\n".join(lines) + "\n"
    assert oracle(check_text) == brute(check_text)


def render(cases):
    lines = [str(len(cases))]
    for size, grid, operations in cases:
        lines.append(f"{size} {len(operations)}")
        lines.extend(grid)
        lines.extend(operations)
    return "\n".join(lines) + "\n"


def random_grid(rng, size):
    return ["".join(chr(65 + rng.randrange(26)) for _ in range(size))
            for _ in range(size)]


def random_replacement(rng, size, letter=None):
    if letter is None:
        return "".join(chr(65 + rng.randrange(26)) for _ in range(size))
    return letter * size


def add_named(cls, items):
    for label, text in items:
        suite.add(cls, label, text)


suite = Suite("KOPC12G", oracle, ROOT, level=2,
              max_input_bytes=1, max_output_bytes=1,
              max_total_bytes=112 * 1024 * 1024)
suite.sample(SAMPLE)

add_named("02_tiny", [
    ("one_cell", render([(1, ["A"], ["1 0 0 0 0"])])),
    ("one_replace", render([(1, ["Z"], ["0 0 0 A", "1 0 0 0 0"])])),
    ("one_column", render([(1, ["M"], ["0 1 0 B", "1 0 0 0 0"])])),
    ("no_query", render([(2, ["AB", "CD"], ["0 0 0 EF", "0 1 1 GH"])])),
])

add_named("03_boundary", [
    ("full_grid", render([(500, ["Z" * 500] * 500, ["1 0 0 499 499"])])),
    ("max_letter", render([(500, ["Z" * 500] * 500, ["1 0 0 0 0", "1 499 499 499 499"])])),
    ("min_letter", render([(500, ["A" * 500] * 500, ["1 0 0 499 499"])])),
    ("edge_replace", render([(500, random_grid(random.Random(1), 500),
                              ["0 0 0 " + "A" * 500, "0 1 499 " + "Z" * 500,
                               "1 0 0 499 499"])])),
])

structured_rng = random.Random(6101)
add_named("04_structured", [
    ("all_a", render([(100, ["A" * 100] * 100,
                       ["0 0 50 " + "Z" * 100, "0 1 50 " + "A" * 100,
                        "1 0 0 99 99"] * 10)])),
    ("all_z", render([(100, ["Z" * 100] * 100,
                       ["1 0 0 99 99", "0 0 0 " + "A" * 100, "1 0 0 99 99"])])),
    ("alternating", render([(100, ["AB" * 50 if row % 2 == 0 else "BA" * 50
                                   for row in range(100)],
                             ["1 0 0 99 99"] * 5)])),
    ("row_cycle", render([(50, random_grid(structured_rng, 50),
                           [f"0 0 {row} " + "".join(chr(65 + (row + column) % 26)
                                                    for column in range(50))
                            for row in range(50)])])),
])

adversarial = []
adversarial.append((500, ["Z" * 500] * 500,
                    ["0 0 0 " + "A" * 500, "0 1 0 " + "B" * 500] * 600 +
                    ["1 499 499 499 499", "1 0 0 499 499"] * 200))
adversarial.append((500, ["A" * 500] * 500,
                    ["1 0 0 499 499", "1 499 499 499 499"] * 1000))
add_named("05_adversarial", [(f"a{index:02d}", render([case]))
                             for index, case in enumerate(adversarial)])

random_rng = random.Random(20261204)
for seed in range(32):
    block_rng = random.Random(770000 + seed * 7919)
    size = block_rng.randint(1, 30)
    query_count = block_rng.randint(20, 200)
    operations = []
    for _ in range(query_count):
        if block_rng.random() < 0.45:
            selector = block_rng.randint(0, 1)
            target = block_rng.randrange(size)
            operations.append(f"0 {selector} {target} " +
                              random_replacement(block_rng, size))
        else:
            top = block_rng.randrange(size)
            bottom = block_rng.randrange(top, size)
            left = block_rng.randrange(size)
            right = block_rng.randrange(left, size)
            operations.append(f"1 {top} {left} {bottom} {right}")
    suite.add("06_random", f"s{seed:02d}",
              render([(size, random_grid(block_rng, size), operations)]), seed=seed)


def exhaustive_blocks():
    cases = []
    for size in (1, 2, 3):
        for selector in (0, 1):
            for target in range(size):
                for letter in ("A", "M", "Z"):
                    operations = [f"0 {selector} {target} " + letter * size,
                                  f"1 0 0 {size - 1} {size - 1}",
                                  f"1 {target} 0 {target} {size - 1}"]
                    cases.append((size,
                                  ["".join(chr(65 + (row + column) % 26)
                                           for column in range(size))
                                   for row in range(size)],
                                  operations))
    for start in range(0, len(cases), 10):
        yield f"chunk{start // 10:02d}", render(cases[start:start + 10])


suite.exhaustive_cases(exhaustive_blocks)

max_rng = random.Random(780001)
max_operations = []
for index in range(10000):
    selector = index % 2
    target = max_rng.randrange(500)
    max_operations.append(f"0 {selector} {target} " +
                          "".join(chr(65 + max_rng.randrange(26)) for _ in range(500)))
max_input_text = render([(500, random_grid(max_rng, 500), max_operations)])
suite.add("08_max_input", "ten_thousand_replaces", max_input_text,
          expected=oracle(max_input_text))

output_operations = []
for index in range(10000):
    top = max_rng.randrange(500)
    bottom = max_rng.randrange(top, 500)
    left = max_rng.randrange(500)
    right = max_rng.randrange(left, 500)
    output_operations.append(f"1 {top} {left} {bottom} {right}")
max_output_text = render([(500, random_grid(max_rng, 500), output_operations)])
max_output_expected = oracle(max_output_text)
suite.add("09_max_output", "ten_thousand_counts", max_output_text,
          expected=max_output_expected)

format_base = "1\n2 2\nAB\nCD\n1 0 0 1 1\n0 0 0 ZZ\n"
suite.add("10_format", "crlf", format_base.replace("\n", "\r\n"), raw=True)
suite.add("10_format", "tabs", format_base.replace(" ", "\t"), raw=True)
suite.add("10_format", "no_final_newline", format_base.rstrip("\n"), raw=True)
suite.add("10_format", "blank_runs", "\n\n" + format_base.replace("\n", "\n\n"), raw=True)
suite.add("10_format", "leading_zeros",
          "0001\n0002 0002\nAB\nCD\n0001 0000 0000 0001 0001\n0000 0000 0000 ZZ\n",
          raw=True)

suite.add("11_state", "repeat_block", render(
    [(10, random_grid(random.Random(2), 10),
      ["0 0 3 " + "A" * 10, "1 0 0 9 9", "0 1 7 " + "Z" * 10, "1 0 0 9 9"] * 25)]))
suite.add("11_state", "mixed_sizes", render(
    [(size, random_grid(random.Random(size), size),
      ["0 0 0 " + "M" * size, "1 0 0 %d %d" % (size - 1, size - 1)] * 10)
     for size in (2, 5, 10, 20)]))
suite.add("11_state", "same_replacement", render(
    [(20, ["A" * 20] * 20, ["0 0 0 " + "Z" * 20, "1 0 0 19 19"] * 30)]))

add_named("12_numeric", [
    ("max_total", render([(500, ["Z" * 500] * 500, ["1 0 0 499 499"] * 5)])),
    ("min_total", render([(500, ["A" * 500] * 500, ["1 0 0 499 499"] * 5)])),
    ("single_cells", render([(500, random_grid(random.Random(3), 500),
                              [f"1 {index} {index} {index} {index}" for index in range(0, 500, 7)])])),
])

long_rng = random.Random(790001)
long_operations = []
for index in range(10000):
    if index % 2 == 0:
        selector = index % 4 // 2
        target = long_rng.randrange(500)
        long_operations.append(f"0 {selector} {target} " +
                               "".join(chr(65 + long_rng.randrange(26)) for _ in range(500)))
    else:
        top = long_rng.randrange(500)
        bottom = long_rng.randrange(top, 500)
        left = long_rng.randrange(500)
        right = long_rng.randrange(left, 500)
        long_operations.append(f"1 {top} {left} {bottom} {right}")
long_text = render([(500, random_grid(long_rng, 500), long_operations)])
suite.add("13_long_run", "max_mixed", long_text, expected=oracle(long_text))

extreme_rng = random.Random(790002)
extreme_operations = ["1 0 0 499 499"]
for index in range(9999):
    if index % 3 == 0:
        selector = index % 2
        target = extreme_rng.randrange(500)
        extreme_operations.append(f"0 {selector} {target} " + "Z" * 500)
    else:
        extreme_operations.append("1 0 0 499 499")
extreme_text = render([(500, ["Z" * 500] * 500, extreme_operations)])
suite.add("14_extreme", "max_full_queries", extreme_text, expected=oracle(extreme_text))

suite.add("15_envelope", "crlf_no_newline",
          "1\r\n2 1\r\nAB\r\nCD\r\n1 0 0 1 1", raw=True)
suite.add("15_envelope", "leading_zeros",
          "0001\n0002 0002\nAB\nCD\n0001 0000 0000 0001 0001\n0000 0001 0000 ZZ\n",
          raw=True)
suite.add("15_envelope", "tabs_and_blank_lines",
          "\n\n\t1\n\t2 1\nAB\nCD\n\t1 0 0 1 1\n\n", raw=True)

suite.skip("16_recursion", "The grid is scanned with flat row and column loops; no recursion, tree or chain appears in the statement.")
suite.skip("17_memory", "The largest allocation is a 501 by 501 prefix table and a 500 by 500 grid, about 500 thousand integers, well inside the limit.")
suite.skip("18_precision", "Every cell weight and rectangle total is an exact integer bounded by 26 times 500 times 500; no floating point is used.")
suite.skip("19_collision", "The program stores dense arrays indexed by row and column; there is no hash container or key set to collide.")
suite.skip("20_heuristic_trap", "Every count operation sums the exact rectangle and every replacement writes the exact line; no heuristic is used.")

suite.max_input_bytes = len(max_input_text.encode("utf-8"))
suite.max_output_bytes = len(max_output_expected.encode("utf-8"))
report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
