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

LIMIT = 1000000


def self_numbers():
    generated = bytearray(LIMIT)
    for n in range(1, LIMIT):
        total = n
        digits = n
        while digits:
            total += digits % 10
            digits //= 10
        if total < LIMIT:
            generated[total] = 1
    return [n for n in range(1, LIMIT) if not generated[n]]


NUMBERS = self_numbers()
assert len(NUMBERS) == 97785
assert NUMBERS[:13] == [1, 3, 5, 7, 9, 20, 31, 42, 53, 64, 75, 86, 97]
assert NUMBERS[-1] == 999989
ANSWER = "".join(f"{n}\n" for n in NUMBERS)


def oracle(text):
    return ANSWER


def junk(rng, length):
    pieces = []
    for _ in range(length):
        roll = rng.random()
        if roll < 0.3:
            pieces.append(rng.choice("0123456789"))
        elif roll < 0.6:
            pieces.append(rng.choice("abcdefghijklmnopqrstuvwxyz"))
        elif roll < 0.8:
            pieces.append(rng.choice(" \n\t\r"))
        else:
            pieces.append(rng.choice("-+."))
    return "".join(pieces)


def random_block(rng, count):
    return junk(rng, rng.randint(1, count * 3))


MAX_INPUT = "\n".join(f"{index} {index * 7 % 1000} {index * 13 % 1000}"
                     for index in range(40000)) + "\n"

suite = Suite("MCUR98", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(ANSWER.encode("ascii")))
suite.sample("")
suite.add_many("02_tiny", ["\n", " ", "\r\n", "0", "2\n"])
suite.add_many("03_boundary", [
    "1", "100", "999999999999999999999999", "-1 -2 -3", "100 100 100\n",
])
suite.add_many("04_structured", [
    "".join(f"{value}\n" for value in range(1, 101)),
    "a b c d\na b c d\n", "1\n2\n3\n4\n5\n",
])
suite.add_many("05_adversarial", [
    "a" * 100000,
    "9" * 100000,
    ("0 " * 50000),
])
suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_blocks():
    words = []
    for length in range(0, 6):
        for value in range(2 ** length):
            digits = []
            current = value
            for _ in range(length):
                digits.append("a" if current % 2 == 0 else "0")
                current //= 2
            words.append("".join(reversed(digits)))
    for start in range(0, len(words), 20):
        yield f"g{start:03d}", "\n".join(words[start:start + 20]) + "\n"


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "table_columns", MAX_INPUT)
suite.add("09_max_output", "fixed_answer", "x")
suite.add_many("10_format", [
    "\r\n\r\n123\r\n456\r\n",
    "   1   2   3   \n",
    "\t\t\t",
])
suite.add_many("11_state", [
    "0 0 0\n" * 1000,
    ("1 2 3\n4 5 6\n" * 500),
])
suite.add_many("12_numeric", [
    "2147483647 2147483648 4294967296\n",
    "-2147483648 9223372036854775807\n",
])
suite.add("13_long_run", "repeated_lines", "100 100 100\n" * 60000)
suite.add("14_extreme", "combined", ("".join(f"{value} {value ** 2} {value ** 3}\n"
                                            for value in range(1, 1001))))
suite.add("15_envelope", "no_final_newline", "junk without newline", raw=True)
suite.add("15_envelope", "huge_single_token", "a" * 500000, raw=True)
suite.add("15_envelope", "tabs_crlf", "1\t2\t3\r\n4\t5\t6\r\n", raw=True)
suite.skip("16_recursion",
           "the program is two flat passes over one million integers, with no recursion")
suite.skip("17_memory",
           "the only allocation is a fixed one megabyte mark array; the statement sends no input to size it")
suite.skip("18_precision",
           "all arithmetic is exact integer digit sums, with no floating point anywhere")
suite.skip("19_collision",
           "the marks are a direct addressed byte array indexed by value, not a hash container")
suite.skip("20_heuristic_trap",
           "the sieve marks every generator exactly, so no greedy choice is made")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
