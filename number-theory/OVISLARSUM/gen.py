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

MOD = 10**9 + 7
LIMIT = 10**18
SAMPLE = "4 5 6\n"


def prefix_sum(limit, modulus):
    blocks, remainder = divmod(limit, modulus)
    return blocks * (modulus * (modulus - 1) // 2) + remainder * (remainder + 1) // 2


def answer(left, right, modulus):
    return (prefix_sum(right, modulus) - prefix_sum(left - 1, modulus)) % MOD


def brute(left, right, modulus):
    return sum(value % modulus for value in range(left, right + 1)) % MOD


def oracle(text):
    tokens = text.split()
    lines = []
    for start in range(0, len(tokens) - 2, 3):
        left, right, modulus = (int(tokens[start + offset]) for offset in range(3))
        lines.append(str(answer(left, right, modulus)))
    return "\n".join(lines) + "\n"


for trial in range(500):
    generator = random.Random(4100 + trial)
    left = generator.randint(1, 60)
    right = generator.randint(left, 90)
    modulus = generator.randint(1, 40)
    assert answer(left, right, modulus) == brute(left, right, modulus), (left, right, modulus)

assert oracle(SAMPLE) == "9\n"
assert oracle("4 10 9\n") == "31\n"


def document(left, right, modulus):
    return f"{left} {right} {modulus}\n"


MAX_INPUT = document(LIMIT, LIMIT, LIMIT)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(1, 2000000012, 2)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_INPUT.encode("ascii")) == 60
assert MAX_OUTPUT_EXPECTED == "1000000006\n"

suite = Suite("OVISLARSUM", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add("01_sample", "second", "4 10 9\n")
suite.add_many("02_tiny", [
    document(1, 1, 1),
    document(1, 1, 2),
    document(1, 2, 3),
    document(5, 5, 7),
])
suite.add_many("03_boundary", [
    document(1, 10, 1),
    document(1, 10, 2),
    document(1, 10, 3),
    document(2, 2, 10),
    document(1, 1, LIMIT),
    document(LIMIT - 1, LIMIT - 1, LIMIT),
])
suite.add_many("04_structured", [
    document(10**9, 2 * 10**9 - 1, 10**9),
    document(1, 10**9, 10**9),
    document(10**9 + 1, 2 * 10**9, 10**9),
    document(5, 5, 10),
    document(7, 9, 7),
])
suite.add_many("05_adversarial", [
    document(1, LIMIT, 3),
    document(1, LIMIT, 999999937),
    document(1, LIMIT, LIMIT - 2),
    document(2, LIMIT - 1, LIMIT),
])


def random_case(generator):
    shape = generator.randrange(4)
    modulus = generator.randint(1, LIMIT)
    left = generator.randint(1, LIMIT)
    if shape == 0:
        right = generator.randint(left, LIMIT)
    elif shape == 1:
        modulus = generator.randint(1, 1000)
        right = generator.randint(left, LIMIT)
    elif shape == 2:
        right = min(LIMIT, left + generator.randint(0, 10**6))
    else:
        modulus = generator.choice([1, 2, 3, 10, 10**9, 10**9 + 7, LIMIT])
        right = generator.randint(left, LIMIT)
    return document(left, right, modulus)


for seed in range(32):
    generator = random.Random(20260000 + seed * 7919)
    for index in range(3):
        suite.add("06_random", f"s{seed:02d}_{index}", random_case(generator), seed=seed)


def exhaustive_blocks():
    index = 0
    for left in range(2, 6):
        for right in range(left, 6):
            for modulus in range(1, 4):
                yield f"e{index:03d}", document(left, right, modulus)
                index += 1


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "triple_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "max_residue", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "  4   5 6  \n",
    "4\t5\t6\n",
    "0004 0005 0006\n",
    "4 5 6\r\n",
])
suite.add_many("12_numeric", [
    document(LIMIT, LIMIT, LIMIT - 1),
    document(1, LIMIT, 10**9 + 7),
    document(LIMIT, LIMIT, 1),
    document(1, LIMIT, 10**9 + 6),
])
suite.add("13_long_run", "billion_periods", document(1, LIMIT, 10**9))
suite.add("14_extreme", "combined_maxima", document(1, LIMIT, LIMIT))
suite.add("15_envelope", "no_final_newline", "4 10 9", raw=True)
suite.add("15_envelope", "tabs", "4\t10\t9\n")
suite.add("15_envelope", "trailing_spaces", "4 10 9   \n")
suite.add("15_envelope", "crlf", "4 10 9\r\n")
suite.add("15_envelope", "leading_zeros",
          "0000000000000000004 0000000000000000010 0000000000000000009\n")
suite.skip("11_state", "the judge sends exactly one case per file, so nothing can leak between runs")
suite.skip("16_recursion", "the sum is closed-form arithmetic with no recursion or deep chain")
suite.skip("17_memory", "the solution keeps three 64-bit integers and allocates nothing")
suite.add_many("18_precision", [
    document(500000000000000000, LIMIT, LIMIT),
    document(1, LIMIT - 1, LIMIT),
])
suite.skip("19_collision", "no hashing, sets or keyed lookup exist in this arithmetic solution")
suite.add_many("20_heuristic_trap", [
    document(8, 12, 10),
    document(4, 11, 9),
    document(6, 9, 4),
    document(2, 12, 5),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
