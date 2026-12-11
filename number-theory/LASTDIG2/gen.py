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

SAMPLE = "3\n3 10\n6 2\n150 53\n"


def brute(base, exponent):
    result = 1
    for _ in range(exponent):
        result = result * (base % 10) % 10
    return result


for base in range(0, 21):
    for exponent in range(0, 21):
        assert pow(base % 10, exponent, 10) == brute(base, exponent)


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        base = int(tokens[position])
        exponent = int(tokens[position + 1])
        position += 2
        lines.append(str(pow(base % 10, exponent, 10)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "9\n6\n0\n"


def document(cases):
    text = f"{len(cases)}\n"
    for base, exponent in cases:
        text += f"{base} {exponent}\n"
    return text


generator = random.Random(20261210)


def long_base():
    return int(str(generator.randint(1, 9)) +
               "".join(generator.choice("0123456789") for _ in range(999)))


MAX_INPUT = document([(long_base(), generator.randint(0, 922000000000000000))
                      for _ in range(30)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(9, generator.randint(1, 922000000000000000))
                       for _ in range(30)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("LASTDIG2", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(0, 0)]),
    document([(0, 1)]),
    document([(1, 0)]),
    document([(1, 1)]),
    document([(2, 0)]),
])
suite.add_many("03_boundary", [
    document([(10 ** 999, 0)]),
    document([(10 ** 999, 1)]),
    document([(922337203685477580, 922000000000000000)]),
    document([(0, 922000000000000000)]),
])
suite.add_many("04_structured", [
    document([(base, exponent) for base in range(1, 10)
              for exponent in range(1, 5)]),
    document([(9 - index, index) for index in range(9)]),
    document([(5, 1000), (6, 1000), (0, 1000), (1, 1000)]),
])
suite.add_many("05_adversarial", [
    document([(2, 1), (2, 2), (2, 3), (2, 4), (2, 5)]),
    document([(4, 1), (4, 2), (4, 3), (4, 4), (4, 5)]),
    document([(8, 399999999999999997), (7, 399999999999999997)]),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        digits = rng.randint(1, 30)
        base = int(str(rng.randint(1, 9)) +
                   "".join(rng.choice("0123456789") for _ in range(digits - 1)))
        cases.append((base, rng.randint(0, 922000000000000000)))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [(base, exponent) for base in range(0, 6)
             for exponent in range(0, 8)]
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thirty_long_bases", MAX_INPUT,
          expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "thirty_results", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 3  10 \n 6 2 \n 150\t53 \n",
    SAMPLE.replace("\n", "\r\n"),
    "1\n0000012 3\n",
])
suite.add_many("11_state", [
    document([(3, 10), (3, 10)]),
    document([(3, 10), (10, 3)]),
])
suite.add_many("12_numeric", [
    document([(999999999, 922000000000000000)]),
    document([(1000000000, 4)]),
    document([(0, 0), (0, 2)]),
])
suite.add("13_long_run", "thirty_cycles",
          document([(2, value) for value in range(1, 31)]))
suite.add("14_extreme", "alternating", document(
    [(long_base(), 922000000000000000)] * 10 +
    [(long_base(), 1)] * 10 + [(long_base(), 0)] * 10))
suite.add_many("15_envelope", [
    " 1 \n 12 \t 3 \n",
    "1\n12 3",
])
suite.skip("16_recursion", "a fixed four-step loop replaces recursion")
suite.skip("17_memory", "one thousand-character buffer is the whole state")
suite.add_many("18_precision", [
    document([(2, 4), (2, 8), (2, 12)]),
    document([(3, 4), (3, 8), (3, 12)]),
])
suite.skip("19_collision", "no hashing or keyed lookup is used")
suite.add_many("20_heuristic_trap", [
    document([(2, 5)]),
    document([(3, 5)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
