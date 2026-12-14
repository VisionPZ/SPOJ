#!/usr/bin/env python3
import math
import random
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "2\n3 5 4 5\n1 3 4 8\n"


def probability(values):
    x1, y1, x2, y2 = values
    if x1 + y1 == 0:
        return Fraction(0, 1)
    return Fraction(x1 * (x2 + 1) + y1 * (y2 + 1),
                    (x1 + y1) * (x2 + y2 + 1))


def formula(values):
    chance = probability(values)
    return "0" if chance == 0 else f"{chance.numerator}/{chance.denominator}"


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    lines = []
    for index in range(1, case_count + 1):
        values = [int(tokens[position + offset]) for offset in range(4)]
        position += 4
        lines.append(f"Case {index}: {formula(values)}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "Case 1: 9/16\nCase 2: 8/13\n"


def brute(values):
    x1, y1, x2, y2 = values
    if x1 + y1 == 0:
        return "0"
    ben = [0] * x1 + [1] * y1
    wins = 0
    total = 0
    for chocolate in ben:
        gwen = [0] * (x2 + (chocolate == 0)) + [1] * (y2 + (chocolate == 1))
        total += len(gwen)
        wins += sum(1 for other in gwen if other == chocolate)
    divisor = math.gcd(wins, total)
    return f"{wins // divisor}/{total // divisor}"


for trial in range(200):
    generator = random.Random(7300 + trial)
    values = [generator.randint(0, 6) for _ in range(4)]
    assert formula(values) == brute(values), values


def document(cases):
    text = f"{len(cases)}\n"
    for values in cases:
        text += " ".join(map(str, values)) + "\n"
    return text


MAX_CASES = [[1000000, 1000000, 1000000, 1000000] for _ in range(100)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

OUTPUT_CANDIDATES = [
    [999999, 1000000, 999999, 1000000],
    [1000000, 999999, 1000000, 999999],
    [999999, 999999, 999999, 1000000],
    [1000000, 1000000, 999999, 999999],
    [999983, 1000000, 999983, 1000000],
]
worst = max(OUTPUT_CANDIDATES,
            key=lambda values: len(oracle(document([values]))))
MAX_OUTPUT = document([worst] * 100)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("NAJGC", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[0, 0, 0, 0]]),
    document([[0, 0, 5, 5]]),
    document([[0, 5, 0, 5]]),
    document([[5, 0, 5, 0]]),
    document([[1, 0, 0, 1]]),
    document([[0, 1, 1, 0]]),
])
suite.add_many("03_boundary", [
    document([[1000000, 1000000, 1000000, 1000000]]),
    document([[1000000, 0, 0, 0]]),
    document([[0, 1000000, 0, 0]]),
    document([[0, 0, 1000000, 1000000]]),
    document([[1, 1, 0, 0]]),
])
suite.add_many("04_structured", [
    document([[0, 1, 2, 3]]),
    document([[3, 2, 1, 0]]),
    document([[5, 5, 5, 5]]),
    document([[1, 2, 1, 2]]),
    document([[4, 4, 4, 4]]),
])
suite.add_many("05_adversarial", [
    document([[1000000, 1000000, 1000000, 0]]),
    document([[1000000, 1000000, 0, 0]]),
    document([[3, 3, 3, 3]]),
    document([[0, 0, 7, 7]]),
    document([[7, 7, 0, 0]]),
])

suite.random_cases(lambda rng, count: document(
    [[rng.randint(0, 1000000) for _ in range(4)] for _ in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [[a, b, c, d] for a in range(0, 3) for b in range(0, 3)
             for c in range(0, 3) for d in range(0, 3)]
    for index in range(0, len(cases), 20):
        yield f"g{index:03d}", document(cases[index:index + 20])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "longest_fraction", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 3  5  4  5 \n 1 3 4 8 \n",
    "2\r\n3 5 4 5\r\n1 3 4 8\r\n",
    "2\n\n3 5 4 5\n\n1 3 4 8\n\n",
])
suite.add_many("11_state", [
    document([[3, 5, 4, 5], [3, 5, 4, 5]]),
    document([[1, 3, 4, 8], [8, 4, 3, 1]]),
    document([[0, 0, 1, 1], [1, 1, 0, 0]]),
])
suite.add_many("12_numeric", [
    document([[1000000, 1000000, 999999, 999999]]),
    document([[999999, 1000000, 1000000, 999999]]),
    document([[1000000, 999999, 999999, 1000000]]),
])
suite.add("13_long_run", "hundred_large",
          document([[999999, 999999, 999999, 999998]] * 100))
suite.add("14_extreme", "maxima_and_zero",
          document([[1000000, 1000000, 1000000, 1000000]] * 99
                   + [[0, 0, 0, 0]]))
suite.add("15_envelope", "no_final_newline", "2\n3 5 4 5\n1 3 4 8", raw=True)
suite.add("15_envelope", "tabs", "2\n3\t5\t4\t5\n1\t3\t4\t8\n")
suite.add("15_envelope", "leading_zeros",
          "2\n0003 0005 0004 0005\n0001 0003 0004 0008\n")
suite.add("15_envelope", "trailing_spaces",
          "2\n3 5 4 5   \n1 3 4 8   \n")
suite.skip("16_recursion",
           "the solution is a closed-form arithmetic loop with no recursion")
suite.skip("17_memory",
           "the solution keeps only a handful of 64-bit scalars, no arrays")
suite.skip("18_precision",
           "all products are integers below 4.1e12, exact in 64-bit arithmetic")
suite.skip("19_collision",
           "no hashing, maps or sets appear anywhere in the solution")
suite.skip("20_heuristic_trap",
           "the probability comes from an exact closed formula, not a heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
