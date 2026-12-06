#!/usr/bin/env python3
import functools
import itertools
import random
import sys
from math import gcd
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MAX_ROWS = 40
MAX_COLS = 40
MAX_CASES = 1000
INFINITY = 10 ** 9


def parse(text):
    lines = [line for line in text.splitlines() if line.strip()]
    position = 0
    case_count = int(lines[position])
    position += 1
    cases = []
    for _ in range(case_count):
        row_count, col_count = (int(value) for value in lines[position].split())
        position += 1
        matrix = []
        for _ in range(row_count):
            digits = [int(value) for value in lines[position].split() if value in ("0", "1")]
            if len(digits) < col_count:
                digits = [int(value) for value in lines[position] if value in "01"]
            position += 1
            matrix.append(digits[:col_count])
        cases.append((row_count, col_count, matrix))
    return cases


def uniform(matrix):
    row_count = len(matrix)
    col_count = len(matrix[0])
    row_sums = [sum(row) for row in matrix]
    col_sums = [sum(matrix[row][column] for row in range(row_count))
                for column in range(col_count)]
    return len(set(row_sums)) == 1 and len(set(col_sums)) == 1


def brute_case(matrix):
    row_count = len(matrix)
    col_count = len(matrix[0])
    answer = INFINITY
    for row_target in range(col_count + 1):
        if (row_count * row_target) % col_count:
            continue
        col_target = row_count * row_target // col_count
        patterns = [pattern for pattern in itertools.product((0, 1), repeat=col_count)
                    if sum(pattern) == row_target]

        @functools.lru_cache(maxsize=None)
        def search(row_index, columns):
            if row_index == row_count:
                return 0 if all(value == col_target for value in columns) else INFINITY
            best = INFINITY
            for pattern in patterns:
                updated = tuple(columns[index] + pattern[index] for index in range(col_count))
                if any(value > col_target for value in updated):
                    continue
                cost = sum(matrix[row_index][index] != pattern[index] for index in range(col_count))
                best = min(best, cost + search(row_index + 1, updated))
            return best

        answer = min(answer, search(0, (0,) * col_count))
    return -1 if answer >= INFINITY else answer


def oracle(text):
    answers = []
    for case_index, (row_count, col_count, matrix) in enumerate(parse(text), 1):
        if uniform(matrix):
            answer = 0
        else:
            if row_count * col_count > 36 or col_count > 8:
                raise ValueError("non-uniform case needs a brute-force oracle")
            answer = brute_case(matrix)
        answers.append(f"Case {case_index}: {answer}")
    return "\n".join(answers) + "\n"


SAMPLE = """3
2 3
111
111
3 3
011
011
011
2 3
001
000
"""
SAMPLE_OUT = """Case 1: 0
Case 2: 3
Case 3: 1
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1\n1 1\n0\n") == "Case 1: 0\n"
assert oracle("1\n2 2\n10\n01\n") == "Case 1: 0\n"
assert oracle("1\n2 2\n11\n00\n") == "Case 1: 2\n"
assert oracle("1\n2 3\n001\n000\n") == "Case 1: 1\n"
assert oracle("1\n3 3\n111\n111\n111\n") == "Case 1: 0\n"
assert gcd(4, 6) == 2


def case_text(cases):
    parts = [str(len(cases))]
    for row_count, col_count, matrix in cases:
        parts.append(f"{row_count} {col_count}")
        for row in matrix:
            parts.append("".join(str(value) for value in row))
    return "\n".join(parts) + "\n"


def balanced_case(rng, row_count, col_count):
    if col_count == 1:
        value = rng.randint(0, 1)
        return (row_count, col_count, [[value] for _ in range(row_count)])
    row_target = col_count // 2
    if row_count * row_target % col_count != 0:
        row_target = 1 if col_count % row_count == 0 else col_count
    matrix = [[0] * col_count for _ in range(row_count)]
    for row in range(row_count):
        for offset in range(row_target):
            matrix[row][(row + offset) % col_count] = 1
    column_order = list(range(col_count))
    rng.shuffle(column_order)
    matrix = [[row[column] for column in column_order] for row in matrix]
    return (row_count, col_count, matrix)


suite = Suite("BNMT", oracle, ROOT, level=2,
              max_input_bytes=1650000, max_output_bytes=11800)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    case_text([(1, 1, [[0]]), (1, 1, [[1]])]),
    case_text([(1, 2, [[0, 1]]), (2, 1, [[0], [1]])]),
    case_text([(2, 2, [[0, 0], [0, 0]]), (2, 2, [[1, 1], [1, 1]])]),
    case_text([(2, 2, [[1, 0], [0, 1]]), (2, 2, [[0, 1], [1, 0]])]),
    case_text([(3, 3, [[1, 0, 1], [0, 1, 0], [1, 0, 1]])]),
])

suite.add_many("03_boundary", [
    case_text([(3, 3, [[0] * 3 for _ in range(3)]), (2, 2, [[1, 0], [0, 1]])]),
    case_text([(1, 40, [[0] * 40]), (40, 1, [[1] for _ in range(40)])]),
    case_text([(40, 40, [[1] * 40 for _ in range(40)])]),
    case_text([(40, 40, [[0] * 40 for _ in range(40)])]),
    case_text([(40, 39, [[0] * 39 for _ in range(40)])]),
    case_text([(39, 40, [[0] * 40 for _ in range(39)])]),
])

suite.add_many("04_structured", [
    case_text([(2, 3, [[1, 1, 1], [1, 1, 1]]),
               (3, 3, [[0, 1, 1], [0, 1, 1], [0, 1, 1]]),
               (4, 4, [[1, 0, 1, 0], [0, 1, 0, 1], [1, 0, 1, 0], [0, 1, 0, 1]])]),
    case_text([(3, 3, [[1, 1, 1], [0, 0, 0], [1, 1, 1]])]),
    case_text([(4, 4, [[1, 1, 0, 0], [1, 1, 0, 0], [0, 0, 1, 1], [0, 0, 1, 1]])]),
    case_text([(4, 4, [[0, 1, 1, 0], [1, 0, 0, 1], [1, 0, 0, 1], [0, 1, 1, 0]])]),
    case_text([(3, 4, [[1, 0, 1, 0], [0, 1, 0, 1], [1, 1, 0, 0]])]),
])

suite.add_many("05_adversarial", [
    case_text([(4, 4, [[1, 1, 1, 0], [1, 1, 0, 1], [1, 0, 1, 1], [0, 1, 1, 1]])]),
    case_text([(5, 5, [[1, 0, 1, 0, 1], [0, 1, 0, 1, 0], [1, 0, 1, 0, 1],
                       [0, 1, 0, 1, 0], [1, 0, 1, 0, 1]])]),
    case_text([(5, 4, [[1, 1, 1, 1], [1, 1, 1, 0], [1, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 0]])]),
    case_text([(4, 5, [[1, 1, 1, 1, 1], [1, 1, 1, 0, 0], [1, 0, 0, 0, 0], [0, 0, 0, 0, 0]])]),
    case_text([(6, 6, [[1, 1, 1, 0, 0, 0], [1, 1, 0, 1, 0, 0], [1, 0, 1, 0, 1, 0],
                       [0, 1, 0, 1, 0, 1], [0, 0, 1, 0, 1, 1], [0, 0, 0, 1, 1, 1]])]),
])


def random_block(rng, per_seed):
    cases = []
    for _ in range(per_seed):
        row_count = rng.randint(1, 4)
        col_count = rng.randint(1, 4)
        matrix = [[rng.randint(0, 1) for _ in range(col_count)] for _ in range(row_count)]
        cases.append((row_count, col_count, matrix))
    return case_text(cases)


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_cases():
    index = 0
    for row_count in (1, 2, 3):
        for col_count in (1, 2, 3):
            cell_count = row_count * col_count
            if cell_count > 6:
                continue
            for bits in itertools.product((0, 1), repeat=cell_count):
                matrix = [list(bits[row * col_count:(row + 1) * col_count])
                          for row in range(row_count)]
                yield f"x{row_count}_{col_count}_{index:03d}", case_text([(row_count, col_count, matrix)])
                index += 1


suite.exhaustive_cases(exhaustive_cases)


def wide_balanced(seed, case_count, row_count=MAX_ROWS, col_count=MAX_COLS):
    rng = random.Random(seed)
    cases = []
    for _ in range(case_count):
        cases.append(balanced_case(rng, row_count, col_count))
    return cases


suite.add("08_max_input", "thousand_max", case_text(wide_balanced(801, MAX_CASES)))
suite.add("09_max_output", "thousand_lines", case_text(wide_balanced(802, MAX_CASES, 4, 4)))
suite.add_many("10_format", [
    "3\n2 3\n1 1 1\n1 1 1\n3 3\n0 1 1\n0 1 1\n0 1 1\n2 3\n0 0 1\n0 0 0\n",
    SAMPLE.replace("\n", "\r\n"),
    "\n\n" + SAMPLE + "\n",
])
suite.add("10_format", "no_trailing_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add_many("11_state", [
    case_text([(3, 3, [[0, 1, 1], [0, 1, 1], [0, 1, 1]])] * 20),
    case_text([(2, 3, [[1, 1, 1], [1, 1, 1]]),
               (3, 3, [[0, 1, 1], [0, 1, 1], [0, 1, 1]]),
               (2, 3, [[0, 0, 1], [0, 0, 0]])] * 10),
])
suite.add_many("12_numeric", [
    case_text([(40, 40, [[(row + column) % 2 for column in range(40)] for row in range(40)])]),
    case_text([(40, 40, [[1 if column == row else 0 for column in range(40)] for row in range(40)])]),
    case_text([(1, 40, [[1] * 40]), (40, 1, [[0] for _ in range(40)])]),
])
suite.add("13_long_run", "thousand_max_again", case_text(wide_balanced(803, MAX_CASES)))
suite.add("14_extreme", "thousand_max_third", case_text(wide_balanced(804, MAX_CASES)))

suite.add_many("15_envelope", [
    "1\n4 4\n0 1 0 1\n1 0 1 0\n0 1 0 1\n1 0 1 0",
    "1\r\n1 1\r\n1\r\n",
    "01\n01 01\n0\n",
    "\n\n1\n\n1 1\n\n1\n\n",
])
suite.add("15_envelope", "tabs", "2\n1 1\n1\n2 2\n0\t1\n1\t0\n", raw=True)

suite.add("17_memory", "max_matrix", case_text(wide_balanced(805, MAX_CASES)))
suite.add("20_heuristic_trap", "greedy_rows", case_text([(3, 3, [[1, 1, 1], [1, 0, 0], [1, 0, 0]])]))

suite.skip("16_recursion", "The target search and cheapest-path flow are iterative; the statement has no recursion.")
suite.skip("18_precision", "Every bit, count and answer is an integer; the statement has no floating point.")
suite.skip("19_collision", "The statement supplies fixed bit matrices and no attacker-chosen hash keys.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
