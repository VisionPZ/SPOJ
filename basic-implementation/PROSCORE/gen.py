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

SAMPLE = "1\n2 3\n1 1 1\n0 0 0\n"


def score(matrix, problem_count):
    team_count = len(matrix)
    solved_per_team = [sum(row) for row in matrix]
    solved_per_problem = [sum(matrix[team][problem] for team in range(team_count))
                          for problem in range(problem_count)]
    first = all(count >= 1 for count in solved_per_problem)
    second = all(count >= 1 for count in solved_per_team)
    third = all(count < problem_count for count in solved_per_team)
    return 4 * int(first) + 2 * int(second) + int(third)


def brute(matrix, problem_count):
    team_count = len(matrix)
    first = True
    for problem in range(problem_count):
        seen = 0
        for team in range(team_count):
            seen += matrix[team][problem]
        if seen == 0:
            first = False
    second = True
    third = True
    for team in range(team_count):
        solved = 0
        for problem in range(problem_count):
            solved += matrix[team][problem]
        if solved == 0:
            second = False
        if solved == problem_count:
            third = False
    return 4 * int(first) + 2 * int(second) + int(third)


for trial in range(500):
    generator = random.Random(9100 + trial)
    team_count = generator.randint(1, 10)
    problem_count = generator.randint(1, 10)
    matrix = [[generator.randint(0, 1) for _ in range(problem_count)]
              for _ in range(team_count)]
    assert score(matrix, problem_count) == brute(matrix, problem_count), matrix


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    lines = []
    for case_index in range(1, case_count + 1):
        team_count = int(tokens[position])
        problem_count = int(tokens[position + 1])
        position += 2
        matrix = []
        for _ in range(team_count):
            matrix.append([int(value) for value in tokens[position:position + problem_count]])
            position += problem_count
        lines.append(f"Case {case_index}: {score(matrix, problem_count)}")
    return "\n".join(lines) + ("\n" if lines else "")


assert oracle(SAMPLE) == "Case 1: 4\n"


def document(cases):
    text = f"{len(cases)}\n"
    for matrix in cases:
        text += f"{len(matrix)} {len(matrix[0])}\n"
        for row in matrix:
            text += " ".join(map(str, row)) + "\n"
    return text


generator = random.Random(20261213)
MAX_INPUT_CASES = []
for _ in range(20000):
    MAX_INPUT_CASES.append([[generator.randint(0, 1) for _ in range(10)]
                            for _ in range(10)])
MAX_INPUT = document(MAX_INPUT_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[[1] * 10 for _ in range(10)]] * 20000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("PROSCORE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[[1]]]),
    document([[[0]]]),
    document([[[1, 0]]]),
    document([[[1], [0]]]),
])
suite.add_many("03_boundary", [
    document([[[1] * 10 for _ in range(10)]]),
    document([[[0] * 10 for _ in range(10)]]),
    document([[[1 if team == problem else 0 for problem in range(10)]
               for team in range(10)]]),
    document([[[1 if team == 0 and problem == 0 else 0 for problem in range(10)]
               for team in range(10)]]),
])
suite.add_many("04_structured", [
    document([[[1 if problem >= team else 0 for problem in range(10)]
               for team in range(10)]]),
    document([[[1 if problem <= team else 0 for problem in range(10)]
               for team in range(10)]]),
    document([[[1, 0] * 5 for _ in range(10)]]),
])
suite.add_many("05_adversarial", [
    document([[[0 if problem == 0 else 1 for problem in range(10)]
               for _ in range(10)]]),
    document([[[0] * 10 if team == 0 else [1] * 10 for team in range(10)]]),
    document([[[1] * 10 if team == 0 else [0] * 10 for team in range(10)]]),
    document([[[1 if team < 9 else 0] for team in range(10)]]),
    document([[[1 if problem < 9 else 0 for problem in range(10)]]]),
])

def random_document(rng, count):
    cases = []
    for _ in range(count):
        team_count = rng.randint(1, 10)
        problem_count = rng.randint(1, 10)
        density = rng.choice([0, 2, 5, 8, 10])
        cases.append([[1 if rng.randint(0, 9) < density else 0
                       for _ in range(problem_count)]
                      for _ in range(team_count)])
    return document(cases)


suite.random_cases(random_document, seeds=32, per_seed=6)


def exhaustive_blocks():
    cases = []
    for team_count, problem_count in ((1, 1), (1, 2), (2, 1), (2, 2)):
        for bits in itertools.product((0, 1), repeat=team_count * problem_count):
            cases.append([list(bits[index * problem_count:(index + 1) * problem_count])
                          for index in range(team_count)])
    for index in range(0, len(cases), 9):
        yield f"g{index:03d}", document(cases[index:index + 9])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_thousand_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_ones", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 3 \n 1  1  1 \n 0 0 0 \n 1 0 1 \n",
    "2\n1 1\n1\n\n1 1\n0\n",
])
suite.add_many("11_state", [
    document([[[1] * 10 for _ in range(10)], [[1]]]),
    document([[[1] * 10 for _ in range(10)], [[0]]]),
])
suite.add("12_numeric", "largest_counts",
          document([[[1] * 10 for _ in range(10)], [[0] * 10 for _ in range(10)]]))
suite.add("13_long_run", "repeated_max",
          document([[[1 if (team + problem) % 2 == 0 else 0 for problem in range(10)]
                    for team in range(10)]] * 5000))
suite.add("14_extreme", "combined_maxima",
          document([[[0 if team == 9 and problem == 9 else 1 for problem in range(10)]
                    for team in range(10)]]))
suite.add("15_envelope", "no_final_newline", "1\n2 2\n1 0\n0 1", raw=True)
suite.add("15_envelope", "tabs", "1\n2 2\n1\t0\n0\t1\n")
suite.add("15_envelope", "crlf", "1\r\n2 2\r\n1 0\r\n0 1\r\n")
suite.skip("16_recursion", "the matrix scan is iterative, with no recursion anywhere in the solution")
suite.skip("17_memory", "the whole state is two ten-element counters, far below any memory bound")
suite.skip("18_precision", "all counts are small integers, so no rounding or precision issue exists")
suite.skip("19_collision", "no hashing or keyed lookup is used; only direct array indexing")
suite.skip("20_heuristic_trap", "the three conditions are checked literally for every row and column")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
