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

SAMPLE = "3 4\n"
NAMES = ("Ameen", "Atef", "Sameh", "Shafeek")


def solve(n, turns):
    matrix = [[row * n + col + 1 for col in range(n)] for row in range(n)]
    for _ in range(turns % 4):
        matrix = [[matrix[n - 1 - col][row] for col in range(n)] for row in range(n)]
    sides = [
        sum(matrix[0]),
        sum(matrix[n - 1]),
        sum(matrix[row][0] for row in range(n)),
        sum(matrix[row][n - 1] for row in range(n)),
    ]
    winner = NAMES[0]
    best = sides[0]
    for name, total in zip(NAMES[1:], sides[1:]):
        if total > best:
            winner = name
            best = total
    lines = [winner]
    lines.extend(" ".join(map(str, row)) for row in matrix)
    return "\n".join(lines) + "\n"


def oracle(text):
    tokens = text.split()
    return "".join(solve(int(tokens[index]), int(tokens[index + 1]))
                   for index in range(0, len(tokens) - 1, 2))


assert oracle(SAMPLE) == "Atef\n1 2 3\n4 5 6\n7 8 9\n"
assert oracle("4 3\n") == ("Shafeek\n4 8 12 16\n3 7 11 15\n"
                           "2 6 10 14\n1 5 9 13\n")


def document(n, turns):
    return f"{n} {turns}\n"


MAX_INPUT_TEXT = document(25, 1000000000)
MAX_OUTPUT_TEXT = document(25, 999999999)
MAX_OUTPUT = oracle(MAX_OUTPUT_TEXT)

suite = Suite("GR", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT_TEXT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(3, 1),
    document(3, 2),
    document(3, 3),
    document(3, 5),
    document(3, 6),
    document(3, 7),
])
suite.add_many("03_boundary", [
    document(3, 1000000000),
    document(25, 1),
    document(25, 4),
    document(25, 7),
    document(4, 999999999),
    document(5, 1000000000),
])
suite.add_many("04_structured", [
    document(4, 3),
    document(4, 1),
    document(4, 2),
    document(4, 4),
    document(10, 1),
    document(10, 2),
    document(10, 3),
    document(10, 4),
])
suite.add_many("05_adversarial", [
    document(3, 9),
    document(3, 10),
    document(3, 11),
    document(3, 12),
    document(5, 999999999),
    document(25, 2),
    document(25, 3),
])

suite.random_cases(lambda rng, count: document(rng.randint(3, 25),
                                               rng.randint(1, 1000000000)),
                   seeds=32, per_seed=20)


def exhaustive_blocks():
    for n in range(6, 10):
        for turns in range(1, 9):
            yield f"n{n}t{turns}", document(n, turns)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_n_max_turns", MAX_INPUT_TEXT)
suite.add("09_max_output", "longest_name", MAX_OUTPUT_TEXT)
suite.add_many("10_format", [
    " 3  4 \n",
    "3\t5\n",
    "3\r\n4\r\n",
    " 25 999999999\n",
    "3 04\n",
])
suite.add_many("11_state", [
    document(3, 13),
    document(3, 17),
    document(25, 8),
    document(25, 12),
])
suite.add_many("12_numeric", [
    document(25, 500000000),
    document(25, 999999996),
    document(3, 999999999),
])
suite.add("13_long_run", "max_n_huge_turns", document(25, 999999998))
suite.add("14_extreme", "max_n_huge_turns_odd_phase", document(25, 999999997))
suite.add("15_envelope", "no_final_newline", "3 4", raw=True)
suite.add("15_envelope", "crlf", "3 4\r\n")
suite.add("15_envelope", "leading_zeros", "03 0004\n")
suite.add("15_envelope", "trailing_spaces", "3 4   \n")
suite.add("15_envelope", "tabs", "3\t4\n")
suite.skip("16_recursion", "every loop is bounded by 25 rows, 25 columns or 4 rotations")
suite.skip("17_memory", "the matrix holds at most 625 integers, under three kilobytes")
suite.skip("18_precision", "each side sum stays below 16000 and is exact in 64-bit integers")
suite.skip("19_collision", "no hashing or keyed container appears anywhere in the solution")
suite.skip("20_heuristic_trap", "all four side sums are compared directly with no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
