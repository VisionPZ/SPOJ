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

MAX_SIZE = 200
MAX_MODULUS = 1000000000
MAX_ENTRY = 1000000000
SAMPLE = """1 10
-528261590
2 2
595698392 -398355861
603279964 -232703411
3 4
-840419217 -895520213 -303215897
537496093 181887787 -957451145
-305184545 584351123 -257712188
"""


def bareiss_determinant(matrix):
    size = len(matrix)
    if size == 0:
        return 1
    work = [row[:] for row in matrix]
    sign = 1
    previous = 1
    for column in range(size - 1):
        if work[column][column] == 0:
            swap_row = None
            for row in range(column + 1, size):
                if work[row][column] != 0:
                    swap_row = row
                    break
            if swap_row is None:
                return 0
            work[column], work[swap_row] = work[swap_row], work[column]
            sign = -sign
        pivot = work[column][column]
        for row in range(column + 1, size):
            entry = work[row][column]
            for index in range(column + 1, size):
                work[row][index] = (work[row][index] * pivot
                                    - entry * work[column][index]) // previous
        previous = pivot
    return sign * work[size - 1][size - 1]


def oracle(text):
    tokens = [int(value) for value in text.split()]
    cursor = 0
    answers = []
    while cursor < len(tokens):
        size = tokens[cursor]
        modulus = tokens[cursor + 1]
        cursor += 2
        matrix = []
        for _ in range(size):
            matrix.append(tokens[cursor:cursor + size])
            cursor += size
        answers.append(str(bareiss_determinant(matrix) % modulus))
    return "\n".join(answers) + "\n"


def render(cases):
    chunks = []
    for size, modulus, matrix in cases:
        chunks.append(f"{size} {modulus}\n")
        chunks.append("".join(" ".join(str(value) for value in row) + "\n"
                              for row in matrix))
    return "".join(chunks)


def random_matrix(size, rng, low, high):
    return [[rng.randint(low, high) for _ in range(size)] for _ in range(size)]


def identity_matrix(size, factor=1):
    return [[factor if row == column else 0 for column in range(size)]
            for row in range(size)]


assert oracle(SAMPLE) == "0\n0\n2\n"
assert oracle("1 10\n-528261590\n") == "0\n"
assert oracle("2 5\n1 2\n3 4\n") == "3\n"
assert oracle("3 7\n1 0 0\n0 1 0\n0 0 1\n") == "1\n"
assert oracle("2 1000000000\n1000000000 0\n0 1000000000\n") == "0\n"

big_rng = random.Random(9001)
big_cases = []
for _ in range(25):
    size = MAX_SIZE
    modulus = big_rng.choice([2, 1000, 999999937, MAX_MODULUS, 999999999])
    big_cases.append((size, modulus, random_matrix(size, big_rng, -10, 10)))
max_input_text = render(big_cases)
max_input_answers = oracle(max_input_text)

output_cases = [(1, MAX_MODULUS, [[999999999 - index]])
                for index in range(20)]
max_output_text = render(output_cases)
max_output_answers = oracle(max_output_text)

suite = Suite("DETER3", oracle, ROOT, level=2,
              max_input_bytes=len(max_input_text.encode()),
              max_output_bytes=len(max_output_answers.encode()))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    render([(1, 2, [[1]])]),
    render([(1, 2, [[2]])]),
    render([(1, 1000000000, [[0]])]),
    render([(1, 7, [[-6]])]),
    render([(2, 5, [[1, 0], [0, 1]])]),
    render([(2, 1000, [[0, 0], [0, 0]])]),
    render([(2, 5, [[5, 0], [0, 5]])]),
])
suite.add_many("03_boundary", [
    render([(1, 2, [[MAX_ENTRY]]), (1, MAX_MODULUS, [[-MAX_ENTRY]]),
            (1, 2, [[-MAX_ENTRY]]), (2, 2, [[1, 2], [3, 4]])]),
    render([(2, MAX_MODULUS, [[MAX_ENTRY, -MAX_ENTRY], [-MAX_ENTRY, MAX_ENTRY]])]),
    render([(3, 2, [[1, 1, 1], [1, 1, 1], [1, 1, 1]])]),
    render([(2, 999999937, [[MAX_ENTRY, 0], [0, MAX_ENTRY]])]),
])
suite.add_many("04_structured", [
    render([(6, 1000000000, identity_matrix(6))]),
    render([(6, 1000000000, identity_matrix(6, -1))]),
    render([(6, 97, [[1 if row <= column else 0 for column in range(6)]
                     for row in range(6)])]),
    render([(6, 97, [[1 if row >= column else 0 for column in range(6)]
                     for row in range(6)])]),
    render([(6, 1000, [[1] * 6 for _ in range(6)])]),
    render([(6, 999999937, [[row * 6 + column for column in range(6)]
                            for row in range(6)])]),
    render([(5, 8, [[2, 0, 0, 0, 0], [0, 2, 0, 0, 0], [0, 0, 2, 0, 0],
                    [0, 0, 0, 2, 0], [0, 0, 0, 0, 2]])]),
])
suite.add_many("05_adversarial", [
    render([(8, 1024, [[0 if row != column else 2 ** (row % 4) for column in range(8)]
                       for row in range(8)])]),
    render([(8, 1024, [[0 if row != column else 1 for column in range(8)]
                       for row in range(8)])]),
    render([(8, 1000, [[0] * 8] + [[1 if column == row else 0 for column in range(8)]
                                    for row in range(1, 8)])]),
    render([(8, 59049, [[3 if row == column else 0 for column in range(8)]
                        for row in range(8)])]),
    render([(8, 999999937, [[1 if column == (row + 1) % 8 else 0
                             for column in range(8)] for row in range(8)])]),
])
def random_block(rng, per_seed):
    cases = []
    for _ in range(max(1, per_seed // 100)):
        size = rng.randint(1, 7)
        modulus = rng.choice([2, 4, 8, 9, 1000, 999999937, MAX_MODULUS])
        cases.append((size, modulus, random_matrix(size, rng, -1000, 1000)))
    return render(cases)


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_blocks():
    counter = 0
    for modulus in (2, 3, 97):
        for values in itertools.product((0, 1, -1), repeat=4):
            matrix = [[values[0], values[1]], [values[2], values[3]]]
            yield f"m{counter:03d}", render([(2, modulus, matrix)])
            counter += 1


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "many_matrices", max_input_text,
          expected=max_input_answers)
suite.add("09_max_output", "wide_answer", max_output_text,
          expected=max_output_answers)

format_rng = random.Random(9002)
format_cases = [(3, 97, random_matrix(3, format_rng, -20, 20)),
                (4, 1000, random_matrix(4, format_rng, -20, 20))]
format_text = render(format_cases)
format_answer = oracle(format_text)
suite.add("10_format", "extra_spaces", format_text.replace(" ", "   "),
          expected=format_answer)
suite.add("10_format", "blank_lines", format_text.replace("\n", "\n\n"),
          expected=format_answer)
suite.add("10_format", "crlf", format_text.replace("\n", "\r\n"),
          expected=format_answer)
suite.add("10_format", "tabs", format_text.replace(" ", "\t"),
          expected=format_answer)
suite.add("10_format", "leading_zeros",
          "0003 000097\n0001 000002 000003\n0004 000005 000006\n"
          "0007 000008 000009\n", raw=True,
          expected="0\n")

state_rng = random.Random(9003)
state_matrix = random_matrix(4, state_rng, -50, 50)
state_text = render([(4, 1000, state_matrix)] * 3
                    + [(3, 97, random_matrix(3, state_rng, -9, 9))]
                    + [(4, 1000, state_matrix)] * 2)
suite.add("11_state", "repeated_matrices", state_text)

numeric_rng = random.Random(9004)
suite.add_many("12_numeric", [
    render([(10, MAX_MODULUS, [[MAX_ENTRY if row == column else 0
                                 for column in range(10)] for row in range(10)])]),
    render([(10, MAX_MODULUS, [[-MAX_ENTRY if row == column else 0
                                 for column in range(10)] for row in range(10)])]),
    render([(6, 999999937, [[MAX_ENTRY, -MAX_ENTRY, 0, 0, 0, 0],
                            [-MAX_ENTRY, MAX_ENTRY, 0, 0, 0, 0],
                            [0, 0, MAX_ENTRY, -MAX_ENTRY, 0, 0],
                            [0, 0, -MAX_ENTRY, MAX_ENTRY, 0, 0],
                            [0, 0, 0, 0, MAX_ENTRY, 0],
                            [0, 0, 0, 0, 0, -MAX_ENTRY]])]),
    render([(5, 2 ** 30, [[2 ** 29, 0, 0, 0, 0], [0, 2 ** 29, 0, 0, 0],
                          [0, 0, 2 ** 29, 0, 0], [0, 0, 0, 2 ** 29, 0],
                          [0, 0, 0, 0, 2 ** 29]])]),
])

long_rng = random.Random(9005)
long_cases = [(MAX_SIZE, long_rng.choice([2, 1000, 999999937, MAX_MODULUS]),
               random_matrix(MAX_SIZE, long_rng, -10, 10)) for _ in range(8)]
suite.add("13_long_run", "eight_matrices", render(long_cases),
          expected=oracle(render(long_cases)))

extreme_rng = random.Random(9006)
extreme_cases = [(MAX_SIZE, MAX_MODULUS,
                  random_matrix(MAX_SIZE, extreme_rng, -MAX_ENTRY, MAX_ENTRY)),
                 (MAX_SIZE, 999999937, random_matrix(MAX_SIZE, extreme_rng, -1000, 1000)),
                 (MAX_SIZE, 999999999, random_matrix(MAX_SIZE, extreme_rng, -1000, 1000))]
suite.add("14_extreme", "max_entries", render(extreme_cases),
          expected=oracle(render(extreme_cases)))

envelope_rng = random.Random(9007)
envelope_case = [(4, 1000, random_matrix(4, envelope_rng, -30, 30))]
envelope_text = render(envelope_case)
envelope_answer = oracle(envelope_text)
suite.add("15_envelope", "no_newline", envelope_text.rstrip("\n"), raw=True,
          expected=envelope_answer)
suite.add("15_envelope", "blank_only", "\n\n" + envelope_text + "\n", raw=True,
          expected=envelope_answer)

memory_rng = random.Random(9008)
memory_text = render([(MAX_SIZE, 999999937,
                       random_matrix(MAX_SIZE, memory_rng, -1000, 1000))])
suite.add("17_memory", "max_matrix", memory_text, expected=oracle(memory_text))

suite.skip("16_recursion", "The determinant is computed by iterative row elimination; the statement has no recursive structure.")
suite.skip("18_precision", "Every matrix entry and modular product is an exact integer; the statement has no floating-point value.")
suite.skip("19_collision", "The algorithm factors the modulus and indexes dense arrays; it uses no hash table whose keys could collide.")
suite.skip("20_heuristic_trap", "The Gaussian-elimination determinant is an exact algebraic result; the program never picks a greedy shortcut.")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
