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

SAMPLE = "4\n10 10\n3 3\n5 5\n3 6\n"


def formula(m, n):
    short, long = min(m, n), max(m, n)
    return max(long * ((short + 1) // 2), short * ((long + 1) // 2))


def matching(m, n):
    cells = [(row, column) for row in range(m) for column in range(n)]
    left = [cell for cell in cells if cell[0] % 2 == 0]
    right = {cell: index for index, cell in enumerate(
        cell for cell in cells if cell[0] % 2 == 1)}
    adjacency = [[] for _ in left]
    for index, (row, column) in enumerate(left):
        for delta_row, delta_column in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            neighbor = (row + delta_row, column + delta_column)
            if neighbor in right:
                adjacency[index].append(right[neighbor])
    match = [-1] * len(right)

    def augment(vertex, seen):
        for target in adjacency[vertex]:
            if seen[target]:
                continue
            seen[target] = True
            if match[target] == -1 or augment(match[target], seen):
                match[target] = vertex
                return True
        return False

    size = 0
    for vertex in range(len(left)):
        if augment(vertex, [False] * len(right)):
            size += 1
    return m * n - size


for small_m in range(1, 13):
    for small_n in range(1, 13):
        assert formula(small_m, small_n) == matching(small_m, small_n), (small_m, small_n)


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        m = int(tokens[position])
        n = int(tokens[position + 1])
        position += 2
        lines.append(str(formula(m, n)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "50\n6\n15\n12\n"


def document(cases):
    text = f"{len(cases)}\n"
    for m, n in cases:
        text += f"{m} {n}\n"
    return text


generator = random.Random(20261213)
MAX_INPUT = document([(10 ** 30, 10 ** 30)] * 100)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(10 ** 30 - 1, 10 ** 30)] * 100)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("SOLDIERS", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1)]),
    document([(1, 2)]),
    document([(2, 1)]),
    document([(2, 2)]),
    document([(1, 3)]),
])
suite.add_many("03_boundary", [
    document([(10 ** 30, 1)]),
    document([(1, 10 ** 30)]),
    document([(10 ** 30, 10 ** 30)]),
    document([(10 ** 30 - 1, 10 ** 30 - 1)]),
])
suite.add_many("04_structured", [
    document([(1, 100), (100, 1), (7, 7), (7, 7)]),
    document([(100, 1), (1, 100)]),
    document([(side, side) for side in range(1, 10)]),
    document([(side, 10 ** 30 - side) for side in range(1, 10)]),
])
suite.add_many("05_adversarial", [
    document([(4, 5), (2, 3), (6, 7), (8, 9), (10, 11), (2, 5)]),
])
def random_block(rng, count):
    cases = []
    for _ in range(count):
        limit = rng.choice([5, 50, 500, 5000, 10 ** 6, 10 ** 9, 10 ** 18, 10 ** 30])
        cases.append((rng.randint(1, limit), rng.randint(1, limit)))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [(m, n) for m in range(1, 9) for n in range(1, 9)]
    for index in range(0, len(cases), 8):
        yield f"g{index:03d}", document(cases[index:index + 8])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_maximums", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_long_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3  6 \n",
    "1\r\n3 6\r\n",
    "2\n1 2\n\n2 1\n",
])
suite.add_many("11_state", [
    document([(3, 6), (3, 6)]),
    document([(3, 6), (6, 3)]),
    document([(6, 3), (3, 6)]),
])
suite.add_many("12_numeric", [
    document([(10 ** 30, 10 ** 30 - 1)]),
    document([(10 ** 30 - 1, 10 ** 30)]),
])
suite.add("13_long_run", "same_case_hundred_times",
          document([(123456789, 987654321)] * 100))
suite.add("14_extreme", "combined_maxima",
          document([(10 ** 30, 10 ** 30), (1, 10 ** 30), (10 ** 30, 1),
                    (10 ** 30 - 1, 10 ** 30 - 1)] * 25))
suite.add("15_envelope", "no_final_newline", "1\n3 6", raw=True)
suite.add("15_envelope", "tabs", "1\n3\t6\n")
suite.add("15_envelope", "crlf", "2\r\n3 6\r\n6 3\r\n")
suite.add("15_envelope", "leading_zeros", "1\n000000000000000000000000000003 000006\n")
suite.skip("16_recursion", "the algorithm is closed-form arithmetic with no recursion of any kind")
suite.skip("17_memory", "the largest live data is two decimal strings of at most 31 digits")
suite.add("18_precision", "carry_boundary", document([
    (10 ** 30 - 1, 10 ** 30 - 1),
    (999999999999999999999999999998, 999999999999999999999999999999),
]))
suite.skip("19_collision", "no hashing, maps or keyed containers are used in this arithmetic")
suite.add("20_heuristic_trap", "orientation_matters",
          document([(4, 5), (6, 7), (8, 9), (10, 11)]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
