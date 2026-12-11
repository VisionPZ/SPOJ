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

SAMPLE = "aaaa\nabba\namanaplanacanal\nxyz\n"


def oracle_line(value):
    combined = value[::-1] + "#" + value
    failure = [0] * len(combined)
    for index in range(1, len(combined)):
        border = failure[index - 1]
        while border > 0 and combined[index] != combined[border]:
            border = failure[border - 1]
        if combined[index] == combined[border]:
            border += 1
        failure[index] = border
    length = failure[-1]
    return value + value[:len(value) - length][::-1]


def brute(value):
    for kept in range(len(value), -1, -1):
        suffix = value[len(value) - kept:]
        if suffix == suffix[::-1]:
            return value + value[:len(value) - kept][::-1]
    return value


def oracle(text):
    return "\n".join(oracle_line(token) for token in text.split()) + "\n"


assert oracle(SAMPLE) == ("aaaa\nabba\namanaplanacanalpanama\nxyzyx\n")

for length in range(1, 13):
    for characters in itertools.product("ab", repeat=length):
        value = ''.join(characters)
        assert oracle_line(value) == brute(value), value


def document(values):
    return "".join(value + "\n" for value in values)


generator = random.Random(20261210)
MAX_VALUES = [''.join(generator.choice('abcdefghij') for _ in range(generator.randint(1, 100000)))
              for _ in range(10)]
MAX_INPUT = document(MAX_VALUES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(["ab" * 50000])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("EPALIN", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "a\n",
    "ab\n",
    "aa\n",
    "aba\n",
])
suite.add_many("03_boundary", [
    "b\n",
    document(["a" * 100000]),
    document(["a" * 99999 + "b"]),
])
suite.add_many("04_structured", [
    document(["abc" * 100]),
    document(["cba" * 100]),
    document(["ab" * 1000]),
])
suite.add_many("05_adversarial", [
    document(["ab" * 50 + "a"]),
    document(["a" + "ab" * 50]),
])

suite.random_cases(lambda rng, count: document(
    [''.join(rng.choice('abc') for _ in range(rng.randint(1, 200))) for _ in range(5)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    values = [''.join(characters) for length in range(1, 6)
              for characters in itertools.product("ab", repeat=length)]
    for index in range(0, len(values), 10):
        yield f"g{index:03d}", document(values[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_max_strings", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "half_palindrome", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " aba \n xyz \n",
    "aba\r\nxyz\r\n",
])
suite.add_many("11_state", [
    "aba\naba\n",
    "aba\nxyz\n",
])
suite.add("12_numeric", "single_characters", "a\nb\nz\n")
suite.add("13_long_run", "long_case", document(["z" * 100000]))
suite.add("14_extreme", "combined_maxima", document(["z" * 99999 + "y"]))
suite.add("15_envelope", "no_final_newline", "xyz", raw=True)
suite.add("15_envelope", "tabs", "aba\txyz\n")
suite.skip("16_recursion", "the KMP table is iterative")
suite.skip("17_memory", "one combined string of twice the length")
suite.skip("18_precision", "positions are exact integers")
suite.skip("19_collision", "the failure table is indexed by position, never hashed")
suite.skip("20_heuristic_trap", "the longest palindromic suffix is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
