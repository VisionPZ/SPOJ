#!/usr/bin/env python3
import itertools
import math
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

SAMPLE = "YYNYY\nYYYNNN\n*\n"


def formula(clues):
    value = 1
    for index, clue in enumerate(clues, 1):
        if clue == 'Y':
            value = math.lcm(value, index)
    for index, clue in enumerate(clues, 1):
        if clue == 'N' and value % index == 0:
            return -1
    return value


def brute(clues):
    bound = math.prod(range(2, len(clues) + 1))
    for candidate in range(1, bound + 1):
        if all(((candidate % index == 0) == (clue == 'Y'))
               for index, clue in enumerate(clues, 1)):
            return candidate
    return -1


def oracle(text):
    return "\n".join(str(formula(token)) for token in text.split() if token != '*') + "\n"


assert oracle(SAMPLE) == "20\n-1\n"

for length in range(1, 7):
    for clues in itertools.product("YN", repeat=length):
        text = ''.join(clues)
        assert formula(text) == brute(text), text


def document(strings):
    return "".join(value + "\n" for value in strings) + "*\n"


generator = random.Random(20261210)
MAX_STRINGS = [''.join(generator.choice("YN") for _ in range(20)) for _ in range(2000)]
MAX_INPUT = document(MAX_STRINGS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(["Y" * 20] * 2000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("GUESSTHE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "Y\n",
    "N\n",
    "YY\n",
    "YN\n",
])
suite.add_many("03_boundary", [
    document(["Y" * 20]),
    document(["N" + "Y" * 19]),
    document(["Y" * 19 + "N"]),
])
suite.add_many("04_structured", [
    document(["Y" * index for index in range(1, 21)]),
    document(["Y" + "N" * (index - 1) for index in range(1, 21)]),
    document(["".join("Y" if divisor % 2 else "N" for divisor in range(1, index + 1))
              for index in range(1, 21)]),
])
suite.add_many("05_adversarial", [
    document(["YN"]),
    document(["NY"]),
    document(["YYYNNN"]),
])

suite.random_cases(lambda rng, count: document(
    [''.join(rng.choice("YN") for _ in range(rng.randint(1, 20))) for _ in range(5)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    strings = [''.join(clues) for length in range(1, 7) for clues in itertools.product("YN", repeat=length)]
    for index in range(0, len(strings), 10):
        yield f"g{index:03d}", document(strings[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_thousand_strings", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_y", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " Y  Y \n * \n",
    "YY\r\n*\r\n",
])
suite.add_many("11_state", [
    document(["Y", "Y"]),
    document(["Y", "N"]),
])
suite.add("12_numeric", "full_lcm", document(["Y" * 19]))
suite.add("13_long_run", "repeated", document(["YYNYY"] * 1000))
suite.add("14_extreme", "combined_maxima", document(["Y" * 20, "YYNYYN"]))
suite.add("15_envelope", "no_final_newline", "YYNYY\n*", raw=True)
suite.add("15_envelope", "tabs", "YYNYY\t*\n")
suite.skip("16_recursion", "the lcm pass is a loop")
suite.skip("17_memory", "one 64-bit scalar is the whole state")
suite.skip("18_precision", "the lcm of 1..20 is small and exact in 64 bits")
suite.skip("19_collision", "divisors are tested directly, never hashed")
suite.skip("20_heuristic_trap", "the lcm argument is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
