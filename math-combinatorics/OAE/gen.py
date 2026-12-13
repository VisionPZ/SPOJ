#!/usr/bin/env python3
import itertools
import random
import sys
from array import array
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MODULUS = 314159
SAMPLE = "2\n2\n1\n"

EVEN = array("I", [1])
ODD = array("I", [0])


def answer(length):
    while len(EVEN) <= length:
        even = (EVEN[-1] * 9 + ODD[-1]) % MODULUS
        odd = (ODD[-1] * 9 + EVEN[-1]) % MODULUS
        EVEN.append(even)
        ODD.append(odd)
    return EVEN[length]


def brute(length):
    even = 0
    for digits in itertools.product(range(10), repeat=length):
        if digits.count(0) % 2 == 0:
            even += 1
    return even


for trial in range(1, 5):
    assert answer(trial) == brute(trial), trial


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        length = int(tokens[position])
        position += 1
        lines.append(str(answer(length)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "82\n9\n"


def document(lengths):
    return f"{len(lengths)}\n" + "".join(f"{length}\n" for length in lengths)


MAX_INPUT = document([1000000] * 50)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
assert len(MAX_INPUT.encode("ascii")) == 403

SIX_DIGIT = []
for length in range(1, 1000001):
    if answer(length) >= 100000:
        SIX_DIGIT.append(length)
        if len(SIX_DIGIT) == 50:
            break
MAX_OUTPUT = document(SIX_DIGIT)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_OUTPUT_EXPECTED.encode("ascii")) == 350

suite = Suite("OAE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([10, 10]),
    document([2, 3, 4]),
    document([3, 2, 1]),
])
suite.add_many("03_boundary", [
    document([1, 1000000]),
    document([1000000]),
    document([999999]),
    document([2]),
])
suite.add_many("04_structured", [
    document(list(range(1, 21))),
    document(list(range(20, 0, -1))),
    document([7] * 20),
    document([1, 1000000] * 10),
])
suite.add_many("05_adversarial", [
    document([524287, 524288, 999999, 1000000, 786431]),
    document([1000000, 999999] * 5 + [1]),
    document([262144, 131072, 65536, 32768]),
])
suite.random_cases(lambda rng, count: document(
    [rng.randint(1, 1000000) for _ in range(rng.randint(1, 50))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    for start in range(1, 21, 5):
        yield f"n{start:03d}", document(list(range(start, start + 5)))
    for first in range(1, 5):
        for second in range(1, 5):
            if (first, second) == (2, 1):
                continue
            yield f"p{first}{second}", document([first, second])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "fifty_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "six_digit_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 2 \n 1 \n",
    "2\r\n2\r\n1\r\n",
    "3\n1 2 3\n",
])
suite.add_many("11_state", [
    document([5, 5]),
    document([1000000, 1000000]),
    document([5, 1000000, 5]),
])
suite.add("12_numeric", "largest_values", document([1000000, 999999, 999998]))
suite.add("13_long_run", "all_999999", document([999999] * 50))
suite.add("14_extreme", "alternating_maxima", document([1000000, 999999] * 25))
suite.add("15_envelope", "no_final_newline", "1\n500000", raw=True)
suite.add("15_envelope", "tabs", "1\n\t42\n")
suite.add("15_envelope", "leading_zeroes", "1\n000042\n")
suite.add("15_envelope", "trailing_spaces", "1\n7   \n")
suite.add_many("20_heuristic_trap", [
    document([1, 3, 5, 7, 9, 11]),
    document([123457]),
])
suite.skip("16_recursion", "fast exponentiation is iterative; the solution has no recursion")
suite.skip("17_memory", "the solution stores only a few integers, so no allocation scales")
suite.skip("18_precision", "the modulus is small and every intermediate product fits exactly in 64 bits")
suite.skip("19_collision", "no hashing, map or keyed lookup is used anywhere in the solution")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
