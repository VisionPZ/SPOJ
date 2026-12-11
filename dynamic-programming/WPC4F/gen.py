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

SAMPLE = ("2\n3\n0 1 2\n1 4 8\n9 2 5\n4\n10 10 10\n2 4 9\n12 7 10\n6 6 6\n")
MAX_ROWS = 20
MAX_CASES = 5


def solve_case(rows):
    if not rows:
        return 0
    dp = list(rows[0])
    for row in rows[1:]:
        dp = [row[column] + min(dp[previous] for previous in range(3)
                               if previous != column) for column in range(3)]
    return min(dp)


def brute(rows):
    if not rows:
        return 0
    best = None
    for assignment in itertools.product(range(3), repeat=len(rows)):
        if any(assignment[index] == assignment[index + 1]
               for index in range(len(rows) - 1)):
            continue
        total = sum(rows[index][assignment[index]] for index in range(len(rows)))
        if best is None or total < best:
            best = total
    return best


for trial in range(300):
    generator = random.Random(4100 + trial)
    rows = [tuple(generator.randint(0, 9) for _ in range(3))
            for _ in range(generator.randint(1, 9))]
    assert solve_case(rows) == brute(rows), rows


def parse(text):
    tokens = text.split()
    position = 1
    cases = []
    for _ in range(int(tokens[0])):
        row_count = int(tokens[position])
        position += 1
        rows = []
        for _ in range(row_count):
            rows.append(tuple(int(tokens[position + offset]) for offset in range(3)))
            position += 3
        cases.append(rows)
    return cases


def oracle(text):
    return "\n".join(str(solve_case(rows)) for rows in parse(text)) + "\n"


assert oracle(SAMPLE) == "4\n25\n"


def document(cases):
    text = f"{len(cases)}\n"
    for rows in cases:
        text += f"{len(rows)}\n"
        for row in rows:
            text += " ".join(map(str, row)) + "\n"
    return text


def chunks(items, size):
    for start in range(0, len(items), size):
        yield items[start:start + size]


def uniform(row_count, row):
    return [row] * row_count


MAX_CASE = uniform(MAX_ROWS, (1000, 1000, 1000))
MAX_INPUT = document([MAX_CASE] * MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([uniform(MAX_ROWS, (1000, 0, 1000))] * MAX_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("WPC4F", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[(0, 0, 0)]]),
    document([[(7, 1, 2)]]),
    document([[(0, 1, 2), (1, 0, 4)]]),
    document([[(5, 5, 5), (5, 5, 5), (5, 5, 5)]]),
    document([[(1000, 999, 998)]]),
])
suite.add_many("03_boundary", [
    document([uniform(MAX_ROWS, (1000, 1000, 1000))]),
    document([uniform(MAX_ROWS, (0, 0, 0))]),
    document([uniform(MAX_ROWS, (0, 1000, 0))]),
    document([uniform(MAX_ROWS, (999, 1000, 999))]),
    document([uniform(MAX_ROWS, (1000, 0, 1000))]),
])
suite.add_many("04_structured", [
    document([[(value, value, value) for value in range(MAX_ROWS)]]),
    document([[(value, MAX_ROWS - 1 - value, value % 3) for value in range(MAX_ROWS)]]),
    document([[(index % 2 * 1000, (index + 1) % 2 * 1000, index * 50)
               for index in range(MAX_ROWS)]]),
    document([uniform(10, (3, 3, 3))]),
])
suite.add_many("05_adversarial", [
    document([[(0, 1, 2), (0, 100, 100)]]),
    document([[(0, 5, 6), (5, 100, 100)]]),
    document([[(0, 10, 10), (10, 0, 10), (10, 10, 0), (0, 100, 100)]]),
    document([[(1, 2, 0), (2, 0, 1), (0, 1, 2)]]),
])


def random_block(rng, count):
    cases = []
    for _ in range(rng.randint(1, MAX_CASES)):
        cases.append([tuple(rng.randint(0, 1000) for _ in range(3))
                      for _ in range(rng.randint(1, MAX_ROWS))])
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    singles = [[(a, b, c)] for a, b, c in itertools.product(range(2), repeat=3)]
    yield "n1", document(singles)
    pairs = [[(a, b, c), (d, e, f)]
             for a, b, c in itertools.product(range(2), repeat=3)
             for d, e, f in itertools.product(range(2), repeat=3)]
    for index, chunk in enumerate(chunks(pairs, 10)):
        yield f"n2_{index:02d}", document(chunk)
    triples = [[list(first), list(second), list(third)]
               for first in itertools.product(range(2), repeat=3)
               for second in itertools.product(range(2), repeat=3)
               for third in itertools.product(range(2), repeat=3)]
    for index, chunk in enumerate(chunks(triples, 10)):
        yield f"n3_{index:02d}", document(chunk)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "five_full_grids", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "five_large_sums", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 1 \n 0  1  2 \n 2 \n 1 2 3 \n 4 5 6 \n",
    "2\n\n1\n\n0 1 2\n\n2\n1 2 3\n4 5 6\n",
])
REPEAT = [(0, 4, 8), (8, 0, 4), (4, 8, 0)]
suite.add_many("11_state", [
    document([REPEAT, REPEAT]),
    document([REPEAT, [(1, 1, 1)], REPEAT]),
    document([uniform(MAX_ROWS, (9, 9, 9)), [(1, 2, 3)], uniform(MAX_ROWS, (9, 9, 9))]),
])
suite.add_many("12_numeric", [
    document([uniform(MAX_ROWS, (1000, 1000, 1000)), uniform(MAX_ROWS, (0, 0, 0))]),
    document([uniform(MAX_ROWS, (0, 0, 1))]),
    document([uniform(MAX_ROWS, (1, 0, 0))]),
    document([uniform(MAX_ROWS, (1000, 1000, 999))]),
])
LONG_CASES = [[((value * 3) % 1000, (value * 7) % 1000, (value * 13) % 1000)
               for value in range(MAX_ROWS)] for _ in range(MAX_CASES)]
suite.add("13_long_run", "five_by_twenty", document(LONG_CASES))
EXTREME_CASES = [[(1000 if (index + case) % 2 == 0 else 0,
                   0 if (index + case) % 2 == 0 else 1000, 500)
                  for index in range(MAX_ROWS)] for case in range(MAX_CASES)]
suite.add("14_extreme", "alternating_maxima", document(EXTREME_CASES))
suite.add("15_envelope", "no_final_newline",
          document([[(1, 2, 3), (3, 2, 1)]]).rstrip("\n"), raw=True)
suite.add("15_envelope", "tabs", "2\n1\n0\t1\t2\n2\n1 2 3\n4 5 6\n")
suite.add("15_envelope", "crlf",
          document([[(2, 1, 0), (0, 1, 2)]]).replace("\n", "\r\n"), raw=True)
suite.skip("16_recursion", "at most twenty rows are processed by an iterative loop")
suite.skip("17_memory", "three running costs hold the whole dynamic state")
suite.skip("18_precision", "the answer is at most 20000 and exact in 32-bit integers")
suite.skip("19_collision", "no hashing or keyed lookup appears in the solution")
suite.add_many("20_heuristic_trap", [
    document([[(0, 2, 2), (2, 0, 2), (2, 2, 0), (0, 50, 50), (50, 50, 0)]]),
    document([[(1, 0, 1), (0, 1, 1), (1, 1, 0), (0, 9, 9)]]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
