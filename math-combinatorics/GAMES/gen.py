#!/usr/bin/env python3
import random
import sys
from fractions import Fraction
from math import gcd
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "3\n5\n5.5\n30.25\n"


def parse(text):
    tokens = text.split()
    return tokens[1:1 + int(tokens[0])]


def oracle(text):
    lines = []
    for token in parse(text):
        lines.append(str(Fraction(token).denominator))
    return "\n".join(lines) + "\n"


def brute(token):
    value = Fraction(token)
    games = 1
    while (value * games).denominator != 1:
        games += 1
    return games


assert oracle(SAMPLE) == "1\n2\n4\n"

for trial in range(200):
    generator = random.Random(8800 + trial)
    token = f"{generator.randint(1, 100)}.{generator.randint(0, 9999):04d}"
    assert Fraction(token).denominator == brute(token), token


def document(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


generator = random.Random(20261210)
MAX_VALUES = [f"{generator.randint(1, 1000000)}.{generator.randint(0, 9999):04d}"
              for _ in range(1000)]
MAX_INPUT = document(MAX_VALUES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(["1000000.0625"] * 1000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("GAMES", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(["1"]),
    document(["2"]),
    document(["1.5"]),
    document(["0.5"]),
])
suite.add_many("03_boundary", [
    document(["1000000"]),
    document(["4"]),
    document(["1000000.0625"]),
    document(["999999.9999"]),
])
suite.add_many("04_structured", [
    document([f"{value}.5" for value in range(1, 21)]),
    document([f"{value}.25" for value in range(1, 21)]),
    document([f"{value}.0" for value in range(1, 21)]),
])
suite.add_many("05_adversarial", [
    document(["5.5000", "5.5", "5.50"]),
    document(["0.0001", "0.0002", "0.0005"]),
    document(["1.0625", "2.0625", "3.0625"]),
])

suite.random_cases(lambda rng, count: document(
    [f"{rng.randint(1, 1000000)}.{rng.randint(0, 9999):04d}" for _ in range(5)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    values = [f"{whole}.{fraction:04d}" for whole in (1, 2)
              for fraction in (0, 1, 5, 25, 125, 250, 500, 625, 1000, 2000, 5000, 7500, 9999)]
    for start in range(0, len(values), 8):
        yield f"g{start:03d}", document(values[start:start + 8])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thousand_values", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "repeated_denominator", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 5.5000 \n",
    "1\r\n5.5000\r\n",
])
suite.add("12_numeric", "maximum_value", document(["1000000.0000", "1000000.9999"]))
suite.add("13_long_run", "many_values", document(["1000000.0625"] * 500))
suite.add("14_extreme", "combined_maxima", document(["999999.9999"] * 500))
suite.add("15_envelope", "no_final_newline", "1\n5.5", raw=True)
suite.add("15_envelope", "tabs", "1\t5.5\n")
suite.skip("11_state", "each value is reduced independently")
suite.skip("16_recursion", "Euclid's gcd is iterative")
suite.skip("17_memory", "a few 64-bit scalars")
suite.skip("18_precision", "scaling by 10^4 keeps the decimal exact")
suite.skip("19_collision", "no hashing is used, only exact arithmetic")
suite.skip("20_heuristic_trap", "the reduced denominator is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
