#!/usr/bin/env python3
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

SAMPLE = "0011\n"
MAX_PATTERN = "0" * 100


def answer(pattern):
    size = len(pattern)
    empty = pattern.count("0")
    loaded = size - empty
    loaded_after_empty = sum(
        1 for index, chamber in enumerate(pattern)
        if chamber == "0" and pattern[(index + 1) % size] == "1")
    immediate = loaded_after_empty * size
    rotated = loaded * empty
    if immediate < rotated:
        return "SHOOT"
    if immediate > rotated:
        return "ROTATE"
    return "EQUAL"


def brute(pattern):
    size = len(pattern)
    clicks = [index for index in range(size) if pattern[index] == "0"]
    shots = sum(1 for index in clicks if pattern[(index + 1) % size] == "1")
    immediate = Fraction(shots, len(clicks))
    rotated = Fraction(pattern.count("1"), size)
    if immediate < rotated:
        return "SHOOT"
    if immediate > rotated:
        return "ROTATE"
    return "EQUAL"


def oracle(text):
    return answer(text.split()[0]) + "\n"


assert oracle(SAMPLE) == "EQUAL\n"
assert oracle("0111\n") == "ROTATE\n"
assert oracle("000111\n") == "SHOOT\n"
assert oracle("0" * 100 + "\n") == "EQUAL\n"
for length in range(2, 9):
    for value in range(1 << length):
        pattern = format(value, f"0{length}b")
        if "0" in pattern:
            assert answer(pattern) == brute(pattern), pattern

suite = Suite("HEADSHOT", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_PATTERN + "\n"),
              max_output_bytes=len("ROTATE\n"))

suite.sample(SAMPLE)
suite.add("01_sample", "rotate", "0111\n")
suite.add("01_sample", "shoot", "000111\n")

suite.add_many("02_tiny", [
    "00\n",
    "01\n",
    "10\n",
])

suite.add_many("03_boundary", [
    "1" + "0" * 99 + "\n",
    "00" + "1" * 98 + "\n",
    "1" * 98 + "00\n",
    "0" * 49 + "1" * 50 + "\n",
])

suite.add_many("04_structured", [
    "0" * 50 + "1" * 50 + "\n",
    "1" * 50 + "0" * 50 + "\n",
    "0011" * 25 + "\n",
    "01" * 50 + "\n",
    "000111" * 16 + "0001\n",
    "0" * 25 + "1" * 25 + "0" * 25 + "1" * 25 + "\n",
])

suite.add_many("05_adversarial", [
    "0110" * 25 + "\n",
    "010" * 33 + "1\n",
    "0101010\n",
    "0000001\n",
    "0111111\n",
])


def random_document(rng, count):
    length = rng.randint(8, 100)
    pattern = "".join(rng.choice("01") for _ in range(length))
    if "0" not in pattern:
        pattern = "0" + pattern[1:]
    return pattern


suite.random_cases(random_document, seeds=32, per_seed=1)


def exhaustive_blocks():
    reserved = {"0011", "0111", "000111"}
    for length in range(3, 7):
        for value in range(1 << length):
            pattern = format(value, f"0{length}b")
            if "0" in pattern and pattern not in reserved:
                yield f"b{length}_{value:0{length}b}", pattern


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "alternating", "10" * 50 + "\n")
suite.add("09_max_output", "single_empty", "0" + "1" * 99 + "\n")
suite.add_many("10_format", [
    " 0011 \n",
    "0011\r\n",
    "\t0011\n",
    "0011\t\n",
])
suite.skip("11_state", "the input is a single line, so no state can leak between cases")
suite.add("12_numeric", "many_empty", "0" * 99 + "1\n")
suite.add("13_long_run", "all_empty", MAX_PATTERN + "\n")
suite.add("14_extreme", "combined_maxima", "1" * 99 + "0\n")
suite.add("15_envelope", "no_final_newline", "0111", raw=True)
suite.add_many("15_envelope", [
    "0011   \n",
    "00000000000000000011\n",
    "001\t1\n",
])
suite.skip("16_recursion", "the solution is a single linear scan with no recursion")
suite.skip("17_memory", "the solution stores one 100 byte string and a few integers")
suite.skip("18_precision", "all arithmetic is exact integer products below ten thousand")
suite.skip("19_collision", "no hashing or keyed lookup is used anywhere in the solution")
suite.add_many("20_heuristic_trap", [
    "0011001\n",
    "0111011\n",
    "1100110\n",
    "0010001\n",
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
