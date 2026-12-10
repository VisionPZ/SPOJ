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

MODULUS = 1000000001
MAX_N = 100000
MAX_T = 500
SAMPLE_INPUT = "5\n3\n1\n10\n20\n39\n"
SAMPLE_OUTPUT = "5\n2\n198\n43776\n971827200\n"

COLUMN_MASKS = [[mask for mask in range(1 << height) if not (mask & (mask >> 1))]
                for height in range(18)]


def count_shape_columns(rows):
    if not rows:
        return 1
    states = {0: 1}
    for column_index in range(rows[0]):
        height = 0
        for width in rows:
            if width > column_index:
                height += 1
            else:
                break
        allowed = COLUMN_MASKS[height]
        next_states = {}
        for previous, ways in states.items():
            for current in allowed:
                if previous & current == 0:
                    next_states[current] = next_states.get(current, 0) + ways
        states = next_states
    return sum(states.values())


def build_answers():
    core_total = MAX_N - MAX_N // 2 - MAX_N // 3 + MAX_N // 6
    tree_size = 1
    while tree_size < core_total:
        tree_size <<= 1
    tree = [1] * (2 * tree_size)
    leaf_of_core = {}
    rows_of_core = {}
    shape_counts = {(): 1}
    answers = [1] * (MAX_N + 1)
    next_leaf = 0
    for value in range(1, MAX_N + 1):
        core = value
        row = 0
        column = 0
        while core % 2 == 0:
            core //= 2
            row += 1
        while core % 3 == 0:
            core //= 3
            column += 1
        rows = rows_of_core.get(core)
        if rows is None:
            rows = []
            rows_of_core[core] = rows
            leaf_of_core[core] = next_leaf
            next_leaf += 1
        while len(rows) <= row:
            rows.append(0)
        rows[row] = column + 1
        shape = tuple(rows)
        count = shape_counts.get(shape)
        if count is None:
            count = count_shape_columns(rows)
            shape_counts[shape] = count
        position = tree_size + leaf_of_core[core]
        tree[position] = count % MODULUS
        position >>= 1
        while position:
            tree[position] = tree[position << 1] * tree[position << 1 | 1] % MODULUS
            position >>= 1
        answers[value] = tree[1]
    return answers


ANSWERS = build_answers()


def oracle(text):
    tokens = text.split()
    case_count = int(tokens[0])
    return "\n".join(str(ANSWERS[int(token)]) for token in tokens[1:1 + case_count]) + "\n"


def brute_count(n):
    total = 0
    for mask in range(1 << n):
        valid = True
        for value in range(1, n + 1):
            if not (mask >> (value - 1)) & 1:
                continue
            if 2 * value <= n and (mask >> (2 * value - 1)) & 1:
                valid = False
                break
            if 3 * value <= n and (mask >> (3 * value - 1)) & 1:
                valid = False
                break
        if valid:
            total += 1
    return total


assert oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT
assert ANSWERS[1] == 2
assert ANSWERS[10] == 198
assert ANSWERS[20] == 43776
assert ANSWERS[39] == 971827200
assert ANSWERS[100000] == 964986022
for small_value in range(1, 19):
    assert brute_count(small_value) == ANSWERS[small_value]


def case_block(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


rng = random.Random(20261203)
spread = [1 + index * 199 for index in range(MAX_T - 1)] + [MAX_N]
random_wide = [rng.randint(1, MAX_N) for _ in range(MAX_T - 1)] + [MAX_N]
near_max = [MAX_N] + list(range(99501, 100000))
ranked_output = sorted(range(1, MAX_N + 1), key=lambda value: ANSWERS[value],
                       reverse=True)[:MAX_T]

MAX_INPUT_TEXT = case_block([MAX_N] * MAX_T)
MAX_OUTPUT_TEXT = case_block(ranked_output)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT_TEXT)

suite = Suite("TFSETS", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT_TEXT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE_INPUT)
suite.add_many("02_tiny", [
    case_block([1]),
    case_block([2]),
    case_block([3]),
    case_block([1, 1, 1]),
    case_block([1, 2, 3, 4, 5]),
    case_block([6, 7, 8, 9, 10]),
    case_block([1] * MAX_T),
    case_block([2] * MAX_T),
    case_block([1, 2] * 250),
])
suite.add_many("03_boundary", [
    case_block([MAX_N]),
    case_block([MAX_N, 1]),
    case_block([1, MAX_N]),
    case_block([MAX_N - 1, MAX_N, MAX_N - 2]),
    case_block([1, 2, 3, MAX_N]),
    case_block([65535, 65536, 65537, 59048, 59049, 59050]),
    case_block([MAX_N, 1] * 250),
    case_block([2, 3, 4]),
    case_block([MAX_N - 1, MAX_N - 2, MAX_N - 3, MAX_N - 4]),
])
suite.add_many("04_structured", [
    case_block(list(range(1, 101))),
    case_block(list(range(100, 0, -1))),
    case_block([77777] * 300),
    case_block([7] * 100 + [8] * 100 + [9] * 100),
    case_block(list(range(1, 1000, 2))),
    case_block(list(range(99901, 100001))),
    case_block(list(range(500, 0, -2))),
    case_block([12345] * 250 + [12346] * 250),
    case_block([1, 2, MAX_N, MAX_N - 1] * 125),
])
suite.add_many("05_adversarial", [
    case_block(near_max),
    case_block(spread),
    case_block(random_wide),
    case_block([MAX_N] * 499 + [MAX_N - 1]),
    case_block(list(range(1, 251)) + [MAX_N] * 250),
])


def random_block(generator, count):
    values = []
    for _ in range(count):
        roll = generator.random()
        if roll < 0.45:
            values.append(generator.randint(MAX_N - 1000, MAX_N))
        elif roll < 0.75:
            values.append(generator.randint(1, 1000))
        else:
            values.append(generator.randint(1, MAX_N))
    return case_block(values)


suite.random_cases(random_block, seeds=32, per_seed=100)


def exhaustive_blocks():
    for start in range(1, 501, 50):
        values = list(range(start, min(start + 50, 501)))
        yield f"n{start:03d}", case_block(values)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_cases", MAX_INPUT_TEXT)
suite.add("09_max_output", "top_answers", MAX_OUTPUT_TEXT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "5\n  3\n1  \n\t10\n20\n39\n",
    "5\n3\r\n1\r\n10\r\n20\r\n39\r\n",
    "\n\n5\n\n3\n\n1\n\n10\n\n20\n\n39\n\n",
    "5 3 1 10 20 39\n",
    "7\n3\n3\n3\n1\n1\n10\n10\n",
])
suite.add_many("11_state", [
    case_block([99999, 1, 50000, 2] * 125),
    case_block([1, MAX_N] * 250),
    case_block([MAX_N] * 100 + [1] * 100 + [50000] * 100 + [99999] * 100 + [2] * 100),
    case_block([12345, 67890, 1, 100000] * 125),
])
suite.add_many("12_numeric", [
    case_block([MAX_N, MAX_N - 1, 65536, 59049, 32768, 19683]),
    case_block([99991, 99989, 99971, 99961, 99929]),
    case_block([50000, 50001, 50002, 74999, 75000, 75001]),
    case_block([value * value for value in range(1, 32)] + [MAX_N]),
    case_block(list(range(99990, 100001))),
])

suite.add("13_long_run", "many_max", case_block([MAX_N - (index % 7) for index in range(MAX_T)]))
suite.add("14_extreme", "combined_maximum",
          case_block([MAX_N - 1 - (index % 3) for index in range(MAX_T)]))
suite.add("15_envelope", "no_final_newline", "3\n1\n10\n100", raw=True)
suite.add("15_envelope", "crlf", "3\r\n1\r\n10\r\n100\r\n", raw=True)
suite.add("15_envelope", "tabs_spaces", " 3 \n\t1\t\n 10 \n 100\n")
suite.add("15_envelope", "leading_zeros", "3\n00001\n00010\n00100\n")
suite.skip("16_recursion",
           "the per-shape count is a row-by-row mask dynamic program with no recursion")
suite.skip("17_memory",
           "the tables are one megabyte of mask lists and a hundred shape counts, far below the limit")
suite.skip("18_precision",
           "all arithmetic is exact modular multiplication and exponentiation of integers")
suite.skip("19_collision",
           "shapes are keys of an ordered map compared element by element, not a hash container")
suite.skip("20_heuristic_trap",
           "the staircase count enumerates every valid mask row by row, so no greedy choice exists")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
