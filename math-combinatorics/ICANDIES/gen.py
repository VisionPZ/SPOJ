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

MAX_N = 1000000
MAX_T = 50
SAMPLE = "3\n8\n9\n20\n"


def formula(candies):
    residue = (2 * candies) % 3
    fives = 3 if residue == 0 else residue
    sara = candies - 5 * fives
    return sara if sara > 0 else -1


def brute(candies):
    for sara in range(candies - 1, 0, -1):
        if sara % 3 == 0 and (candies - sara) % 5 == 0:
            return sara
    return -1


for value in range(1, 5001):
    assert formula(value) == brute(value), value
for trial in range(200):
    generator = random.Random(3100 + trial)
    value = generator.randint(1, MAX_N)
    assert formula(value) == brute(value), value


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    position = 1
    lines = []
    for index in range(count):
        value = int(tokens[position])
        position += 1
        lines.append(f"Case {index + 1}: {formula(value)}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "Case 1: 3\nCase 2: -1\nCase 3: 15\n"


def document(cases):
    return f"{len(cases)}\n" + "".join(f"{value}\n" for value in cases)


MAX_INPUT = document([MAX_N] * MAX_T)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([999998] * MAX_T)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ICANDIES", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([3]),
    document([4]),
    document([5]),
    document([6]),
    document([7]),
])
suite.add_many("03_boundary", [
    document([8]),
    document([9]),
    document([10]),
    document([14]),
    document([15]),
    document([16]),
    document([MAX_N]),
    document([MAX_N - 1]),
])
suite.add_many("04_structured", [
    document(list(range(500, 550))),
    document(list(range(549, 499, -1))),
    document([7] * MAX_T),
    document([index % 5 + 1 for index in range(MAX_T)]),
    document([MAX_N - index for index in range(MAX_T)]),
])
suite.add_many("05_adversarial", [
    document([9] * MAX_T),
    document([15] * MAX_T),
    document([6] * MAX_T),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, MAX_N) for _ in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(1, 201))
    for index in range(0, len(values), MAX_T):
        yield f"e{index:03d}", document(values[index:index + MAX_T])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "all_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_six_digits", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 8 \n 9 \n 20 \n",
    "3\r\n8\r\n9\r\n20\r\n",
    "3\t8\t9\t20\n",
    "\n3\n\n8\n9\n20\n\n",
])
suite.add_many("11_state", [
    document([8, 8, 8]),
    document([8, 9, 20, 8, 9, 20]),
    document([9, 9, 9, 8, 8, 8]),
])
suite.add("12_numeric", "top_values", document([MAX_N, MAX_N - 1, MAX_N - 2, MAX_N - 3, MAX_N - 4]))
suite.add("13_long_run", "max_repeated", document([999999] * MAX_T))
suite.add("14_extreme", "mixed_maxima", document(
    [MAX_N if index % 2 == 0 else index + 1 for index in range(MAX_T)]))
suite.add("15_envelope", "no_final_newline", "3\n8\n9\n20", raw=True)
suite.add("15_envelope", "leading_zeros", "3\n000008\n000009\n000020\n")
suite.add("15_envelope", "trailing_spaces", "3 \n8 \n9 \n20 \n")
suite.add("15_envelope", "tabs_and_crlf", "3\r\n8\t\r\n9\r\n20\r\n")
suite.skip("16_recursion", "the solution is a closed-form arithmetic check with no recursion")
suite.skip("17_memory", "the solution keeps one integer per case, so no large allocation exists")
suite.skip("18_precision", "candies stay below 10^6, so every value is exact in 32-bit integers")
suite.skip("19_collision", "no hashing or keyed container appears anywhere in the solution")
suite.add("20_heuristic_trap", "largest_multiple_of_three_fails",
          document([8, 11, 14, 17, 23, 26]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
