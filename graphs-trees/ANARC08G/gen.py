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

SAMPLE = ("4\n  0  50 100   0\n150   0  20   0\n  0   0   0  30\n 30   0   0   0\n0\n")


def parse(text):
    tokens = text.split()
    position = 0
    cases = []
    while position < len(tokens):
        count = int(tokens[position])
        position += 1
        if count == 0:
            break
        matrix = []
        for _ in range(count):
            matrix.append([int(tokens[position + offset]) for offset in range(count)])
            position += count
        cases.append(matrix)
    return cases


def greedy(matrix):
    count = len(matrix)
    net = [0] * count
    for row in range(count):
        for column in range(count):
            net[row] -= matrix[row][column]
            net[column] += matrix[row][column]
    debtors = [(index, -net[index]) for index in range(count) if net[index] < 0]
    creditors = [(index, net[index]) for index in range(count) if net[index] > 0]
    transferred = 0
    first = 0
    second = 0
    while first < len(debtors) and second < len(creditors):
        debtor, debt = debtors[first]
        creditor, credit = creditors[second]
        amount = min(debt, credit)
        transferred += amount
        debt -= amount
        credit -= amount
        debtors[first] = (debtor, debt)
        creditors[second] = (creditor, credit)
        if debt == 0:
            first += 1
        if credit == 0:
            second += 1
    return transferred


def oracle(text):
    lines = []
    for index, matrix in enumerate(parse(text), 1):
        total = sum(sum(row) for row in matrix)
        net = [0] * len(matrix)
        for row in range(len(matrix)):
            for column in range(len(matrix)):
                net[row] -= matrix[row][column]
                net[column] += matrix[row][column]
        needed = sum(value for value in net if value > 0)
        lines.append(f"{index}. {total} {needed}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "1. 380 120\n"

for trial in range(120):
    generator = random.Random(8800 + trial)
    size = generator.randint(2, 6)
    matrix = [[0] * size for _ in range(size)]
    for first in range(size):
        for second in range(size):
            if first != second:
                matrix[first][second] = generator.randint(0, 50)
    net = [0] * size
    for row in range(size):
        for column in range(size):
            net[row] -= matrix[row][column]
            net[column] += matrix[row][column]
    assert greedy(matrix) == sum(value for value in net if value > 0), matrix


def document(matrices):
    text = ""
    for matrix in matrices:
        text += f"{len(matrix)}\n"
        text += "".join(" ".join(map(str, row)) + "\n" for row in matrix)
    return text + "0\n"


generator = random.Random(20261210)
MAX_CASES = []
for _ in range(5):
    size = generator.randint(100, 999)
    MAX_CASES.append([[0 if row == column else generator.randint(0, 999)
                       for column in range(size)] for row in range(size)])
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[[0 if row == column else 999 for column in range(100)]
                       for row in range(100)]])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ANARC08G", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[[0]]]),
    document([[[0, 5], [0, 0]]]),
    document([[[0, 5], [5, 0]]]),
    document([[[0, 1, 2], [3, 0, 4], [5, 6, 0]]]),
])
suite.add_many("03_boundary", [
    document([[[0 if row == column else 999 for column in range(999)]
               for row in range(999)]]),
    document([[[0 if row == column else 1 for column in range(999)]
               for row in range(999)]]),
])
suite.add_many("04_structured", [
    document([[[0 if row == column else (row + column) % 1000 for column in range(50)]
               for row in range(50)]]),
    document([[[0 if row == column else 1 for column in range(50)] for row in range(50)]]),
])
suite.add_many("05_adversarial", [
    document([[[0, 100], [100, 0]]]),
    document([[[0, 0], [100, 0]]]),
    document([[[0, 1], [1, 0]]]),
])

def random_block(rng, count):
    size = rng.randint(2, 10)
    matrix = [[0 if row == column else rng.randint(0, 20) for column in range(size)]
              for row in range(size)]
    return document([matrix])


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    import itertools
    cases = []
    for first in itertools.product((0, 1, 2), repeat=3):
        cases.append([[0, first[0], first[1]], [first[2], 0, 0], [0, 0, 0]])
    for index in range(0, len(cases), 6):
        yield f"g{index:03d}", document(cases[index:index + 6])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "five_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_banks", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 0  5 \n 0  0 \n 0 \n",
    "2\r\n0 5\r\n0 0\r\n0\r\n",
])
suite.add_many("11_state", [
    document([[[0, 5], [0, 0]], [[0, 5], [0, 0]]]),
    document([[[0, 5], [0, 0]], [[0, 0], [5, 0]]]),
])
suite.add("12_numeric", "large_amounts",
          document([[[0, 999], [999, 0]]]))
suite.add("13_long_run", "thousand_banks",
          document([[[0 if row == column else (row * column) % 1000 for column in range(200)]
                     for row in range(200)]]))
suite.add("14_extreme", "combined_maxima",
          document([[[0 if row == column else 999 for column in range(500)]
                     for row in range(500)]]))
suite.add("15_envelope", "no_final_newline", "2\n0 5\n0 0\n0", raw=True)
suite.add("15_envelope", "tabs", "2\n0\t5\n0\t0\n0\n")
suite.skip("16_recursion", "the net balance pass is a double loop")
suite.skip("17_memory", "an array of a thousand 64-bit balances")
suite.skip("18_precision", "totals reach about 10^9 and are kept in 64 bits")
suite.skip("19_collision", "banks are indexed directly by number")
suite.skip("20_heuristic_trap", "the positive-balance sum is the proven minimum")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
