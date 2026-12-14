#!/usr/bin/env python3
import itertools
import random
import sys
from math import gcd
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite


def enumerate_answer():
    divisible = 0
    total = 0
    for digits in itertools.permutations(range(10), 5):
        value = 0
        for digit in digits:
            value = value * 10 + digit
        total += 1
        if value % 495 == 0:
            divisible += 1
    common = gcd(divisible, total)
    return f"{divisible // common}/{total // common}\n"


ANSWER = enumerate_answer()
assert ANSWER == "1/420\n"


def oracle(text):
    return ANSWER


MAX_INPUT = " \t\r\n" * 25000
MAX_OUTPUT = ANSWER

suite = Suite("PUCMM009", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT.encode("ascii")))
suite.add("01_sample", "no_sample_in_statement", "", raw=True, expected=ANSWER)
suite.add_many("02_tiny", ["\n", " \n", "\t\n", "\n \n"])
suite.add_many("03_boundary", ["\r\n", "\n\n\n", " " * 2000])
suite.add_many("04_structured", ["\n" * 100, " \t " * 100, " \t\r\n" * 10])
suite.add_many("05_adversarial", [
    "   \r\n\t\t\n   ",
    " " * 10,
    "\n" * 10,
    "\t \r\n" * 5,
])


def random_block(generator, count):
    return "".join(generator.choice(" \t\r\n")
                   for _ in range(generator.randint(100, 200)))


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    shapes = ["\n", " \n", "\t\n", "\r\n", "\n\n", " \t\n", "\r\n\r\n"]
    for start in range(0, len(shapes), 3):
        yield f"g{start:03d}", "".join(shapes[start:start + 3])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_thousand_whitespace", MAX_INPUT)
suite.add("09_max_output", "answer_as_input", MAX_OUTPUT)
suite.add_many("10_format", [" \r\n ", "\r\n\r\n\r\n", "\t\t\t"])
suite.add_many("11_state", ["\n\r\n", "\r\n\n"])
suite.add_many("12_numeric", [
    "9223372036854775807 -2147483648\n",
    "-9223372036854775808 0\n",
])
suite.add("13_long_run", "fifty_thousand_spaces", " " * 50000 + "\n")
suite.add("14_extreme", "combined_whitespace", " \r\n\t" * 3000)
suite.add("15_envelope", "no_final_newline", "1/420", raw=True)
suite.add("15_envelope", "tabs", "\t\t")
suite.add("15_envelope", "crlf_repeat", "\r\n\r\n\r\n\r\n")
suite.skip("16_recursion", "the five nested draw loops are bounded by ten and never recurse")
suite.skip("17_memory", "the whole state is two 64-bit counters, with no allocation")
suite.skip("18_precision", "only exact integer counts and one gcd are computed, with no floating point")
suite.skip("19_collision", "digits are compared directly, with no hashing or keyed container")
suite.skip("20_heuristic_trap", "all 30240 ordered draws are enumerated exhaustively, so no greedy choice exists")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
