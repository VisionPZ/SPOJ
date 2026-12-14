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

MOD = 1000000007
SAMPLE = "2\n2 2 1\n1 3 2\n"


def formula(low, high, exponent):
    total = 0
    for divisor in range(1, high + 1):
        count = high // divisor - (low - 1) // divisor
        if count:
            total = (total + pow(divisor, exponent, MOD) * count) % MOD
    return total


def brute(low, high, exponent):
    total = 0
    for value in range(low, high + 1):
        for divisor in range(1, value + 1):
            if value % divisor == 0:
                total += pow(divisor, exponent, MOD)
    return total % MOD


for trial in range(120):
    generator = random.Random(4100 + trial)
    low = generator.randint(1, 40)
    high = generator.randint(low, 40)
    exponent = generator.randint(1, 12)
    assert formula(low, high, exponent) == brute(low, high, exponent), (low, high, exponent)


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        low = int(tokens[position])
        high = int(tokens[position + 1])
        exponent = int(tokens[position + 2])
        position += 3
        lines.append(str(formula(low, high, exponent)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "3\n16\n"


def document(cases):
    text = f"{len(cases)}\n"
    for low, high, exponent in cases:
        text += f"{low} {high} {exponent}\n"
    return text


MAX_INPUT = document([(100000, 100000, 100000)] * 20)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)


def long_output_case():
    exponent = 1
    while formula(1, 100000, exponent) < 100000000:
        exponent += 1
    return (1, 100000, exponent)


OUTPUT_CASE = long_output_case()
MAX_OUTPUT = document([OUTPUT_CASE] * 20)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("IITD4", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1, 1)]),
    document([(1, 2, 1)]),
    document([(1, 1, 100000)]),
    document([(2, 2, 1)]),
    document([(3, 3, 2)]),
])
suite.add_many("03_boundary", [
    document([(1, 100000, 1)]),
    document([(100000, 100000, 1)]),
    document([(1, 100000, 100000)]),
    document([(99999, 100000, 100000)]),
    document([(2, 100000, 99999)]),
])
suite.add_many("04_structured", [
    document([(index, 1000, 1) for index in range(1, 21)]),
    document([(1, 1000, index) for index in range(1, 21)]),
    document([(500, 500, index) for index in range(1, 21)]),
])
suite.add_many("05_adversarial", [
    document([(1, 100000, 2)]),
    document([(50000, 100000, 7777)]),
    document([(1, 99999, 3)]),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        low = rng.randint(1, 200)
        high = rng.randint(low, 400)
        exponent = rng.randint(1, 100000)
        cases.append((low, high, exponent))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [(low, high, exponent) for low in range(1, 4) for high in range(low, 5)
             for exponent in range(1, 3)]
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "nine_digit_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 2 2 1 \n 1  3  2 \n",
    "2\r\n2 2 1\r\n1 3 2\r\n",
])
suite.add_many("11_state", [
    document([(2, 2, 1), (2, 2, 1)]),
    document([(1, 3, 2), (3, 5, 2)]),
])
suite.add("12_numeric", "largest_exponent", document([(1, 100000, 99999)]))
suite.add("13_long_run", "max_repeated", document([(1, 100000, 12345)] * 20))
suite.add("14_extreme", "combined_maxima", document([(1, 100000, 100000)] * 20))
suite.add("15_envelope", "no_final_newline", "1\n2 2 1", raw=True)
suite.add("15_envelope", "tabs", "1\n2\t2\t1\n")
suite.skip("16_recursion", "the solution is two flat loops with no recursion at all")
suite.skip("17_memory", "the live state is a few 64-bit counters plus one input line")
suite.skip("18_precision", "every product is reduced modulo 1e9+7 inside 64-bit integers")
suite.skip("19_collision", "no hashing, maps or keyed containers appear in the algorithm")
suite.skip("20_heuristic_trap", "the divisor-count identity is exact, with no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
