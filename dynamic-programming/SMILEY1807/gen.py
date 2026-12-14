#!/usr/bin/env python3
import itertools
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

DIGITS = "1807"
PATTERN = re.compile(r"1+8+0+7+")
SAMPLE = "1800777700088888000777\n"


def solve(text):
    ones = 0
    ones_eights = 0
    ones_eights_zeros = 0
    full = 0
    for character in text:
        if character == "1":
            ones += 1
        elif character == "8":
            if ones > 0 or ones_eights > 0:
                ones_eights = max(ones_eights, ones) + 1
        elif character == "0":
            if ones_eights > 0 or ones_eights_zeros > 0:
                ones_eights_zeros = max(ones_eights_zeros, ones_eights) + 1
        elif character == "7":
            if ones_eights_zeros > 0 or full > 0:
                full = max(full, ones_eights_zeros) + 1
    return full


def oracle(text):
    return f"{solve(text)}\n"


def brute(text):
    sequence = [character for character in text if character in DIGITS]
    best = 0
    for mask in range(1 << len(sequence)):
        picked = "".join(character for index, character in enumerate(sequence)
                         if mask >> index & 1)
        if PATTERN.fullmatch(picked):
            best = max(best, len(picked))
    return f"{best}\n"


for length in range(1, 7):
    for characters in itertools.product(DIGITS, repeat=length):
        text = "".join(characters)
        assert brute(text) == oracle(text), text

assert oracle(SAMPLE) == "13\n"
assert oracle("1807\n") == "4\n"
assert oracle("180\n") == "0\n"
assert oracle("8071\n") == "0\n"
assert oracle("111888000777\n") == "12\n"
assert oracle("180770\n") == "5\n"
assert oracle("1078\n") == "0\n"

generator = random.Random(20261214)
MAX_INPUT = "".join(generator.choices(DIGITS, weights=[1, 1, 1, 1], k=1000000))
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = "1" + "8" + "0" + "7" * 999997
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
MAX_INPUT_BYTES = len(MAX_INPUT) + 1

suite = Suite("SMILEY1807", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES,
              max_output_bytes=len(MAX_OUTPUT_EXPECTED))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "18070\n",
    "01807\n",
    "18077\n",
    "0001807\n",
])
suite.add_many("03_boundary", [
    "1180\n",
    "0000\n",
    "1807" * 249999 + "180\n",
    "7" * 1000000 + "\n",
])
suite.add_many("04_structured", [
    "1" * 1000 + "8" * 1000 + "0" * 1000 + "7" * 1000,
    "7" * 1000 + "0" * 1000 + "8" * 1000 + "1" * 1000,
    "1" * 10000,
    "8" * 10000,
    "0" * 10000,
    "1807" * 2500,
    "11880077" * 1000,
])
suite.add_many("05_adversarial", [
    "8" * 100000 + "1" + "0" * 100000 + "7" * 100000,
    "1" * 100000 + "7" * 100000 + "8" * 100000 + "0" * 100000,
    "1" + "0" * 100000 + "8" * 100000 + "7" * 100000,
    "1" + "8" + "0" + "7" + "1" * 100000,
    "1" + "0" * 500 + "8" * 500 + "7" * 500,
])


def random_block(rng, count):
    limit = rng.choice([50, 500, 5000, 50000, 200000])
    length = rng.randint(50, limit)
    weights = rng.choice([[1, 1, 1, 1], [4, 1, 1, 1], [1, 4, 1, 1],
                          [1, 1, 4, 1], [1, 1, 1, 4], [2, 2, 1, 1],
                          [1, 2, 2, 1]])
    return "".join(rng.choices(DIGITS, weights=weights, k=length))


suite.random_cases(random_block, seeds=32, per_seed=1)


def exhaustive_blocks():
    for length in range(1, 4):
        for characters in itertools.product(DIGITS, repeat=length):
            text = "".join(characters)
            yield f"len{length}_{text}", text
    for characters in itertools.permutations(DIGITS):
        text = "".join(characters)
        yield f"perm_{text}", text


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "random_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("08_max_input", "zeros_max", "0" * 1000000)
suite.add("09_max_output", "full_length", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1807 \n",
    "1\t8\t0\t7\n",
    "\n\n1807\n\n",
])
suite.add_many("11_state", [
    "18071807\n",
    "1807180718071807\n",
    "1188007711880077\n",
])
suite.add("12_numeric", "ones_max", "1" * 1000000)
suite.add("12_numeric", "answer_max", "1" * 2 + "8" * 2 + "0" * 2 + "7" * 999994)
suite.add("13_long_run", "periodic", "1807" * 250000)
suite.add("14_extreme", "blocks_max", "1" * 250000 + "8" * 250000 + "0" * 250000 + "7" * 250000)
suite.add("15_envelope", "no_final_newline", "18077", raw=True)
suite.add("15_envelope", "crlf", "1807\r\n")
suite.add("15_envelope", "trailing_space", "1807 \n")
suite.add("15_envelope", "tabs", "\t1807\t\n")
suite.skip("16_recursion", "the solution is an iterative scan, so recursion depth is always zero")
suite.skip("17_memory", "the input is streamed character by character and only four counters are stored")
suite.skip("18_precision", "the answer is an exact integer count no larger than the string length")
suite.skip("19_collision", "no hashing, map or keyed structure appears in the algorithm")
suite.add_many("20_heuristic_trap", [
    "1807" + "0" * 100 + "7" * 100,
    "1" * 10 + "8" + "0" * 10 + "7" + "8" * 10 + "0" * 10 + "7" * 10,
    "8" * 5 + "1" * 5 + "0" * 5 + "7" * 5 + "8" * 5 + "0" * 5 + "7" * 5,
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
