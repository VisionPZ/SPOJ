#!/usr/bin/env python3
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

SAMPLE = "3\n8\n16\n32\n"
MAX_N = 1 << 60


def special_count(limit):
    total = 0
    for value in range(1, limit + 1):
        bits = value.bit_length()
        if bits % 2 == 0 and value.bit_count() * 2 == bits:
            total += 1
    return total


def formula(limit):
    if limit <= 0:
        return 0
    length = limit.bit_length()
    total = 0
    for bits in range(2, length, 2):
        total += math.comb(bits - 1, bits // 2 - 1)
    if length % 2 == 0:
        needed = length // 2 - 1
        ones = 0
        rest = limit ^ (1 << (length - 1))
        for bit in range(length - 2, -1, -1):
            if (rest >> bit) & 1:
                missing = needed - ones
                if 0 <= missing <= bit:
                    total += math.comb(bit, missing)
                ones += 1
        if ones == needed:
            total += 1
    return total


for value in range(0, 5000):
    assert formula(value) == special_count(value), value
for power in range(1, 21):
    assert formula(1 << power) == special_count(1 << power), power


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        limit = int(tokens[position])
        position += 1
        lines.append(str(formula(limit)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "1\n4\n4\n"


def document(cases):
    return f"{len(cases)}\n" + "".join(f"{case}\n" for case in cases)


generator = random.Random(20261213)
MAX_INPUT = document([MAX_N] * 100)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = "100\n" + " ".join([str(MAX_N)] * 100) + "\n"
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == MAX_INPUT_EXPECTED

suite = Suite("NOVICE63", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([2]),
    document([4]),
    document([8]),
    document([2, 4]),
    document([2, 2]),
])
suite.add_many("03_boundary", [
    document([MAX_N]),
    document([MAX_N >> 1]),
    document([2, MAX_N]),
    document([MAX_N, 2]),
])
suite.add_many("04_structured", [
    document([1 << power for power in range(1, 11)]),
    document([1 << power for power in range(10, 0, -1)]),
    document([1 << 20] * 10),
])
suite.add_many("05_adversarial", [
    document([MAX_N, 2] * 50),
])
suite.random_cases(lambda rng, count: document(
    [1 << rng.randint(1, 60) for _ in range(rng.randint(1, count))]),
    seeds=32, per_seed=100)


def exhaustive_blocks():
    powers = [1 << power for power in range(1, 13)]
    for index in range(0, len(powers), 4):
        yield f"g{index:03d}", document(powers[index:index + 4])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_max_one_line", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 8  16  32 \n",
    "3\r\n8\r\n16\r\n32\r\n",
    "3\n\n8\n\n\n16\n32\n",
    "3\n0008\n0016\n0032\n",
])
suite.add_many("11_state", [
    document([8, 8, 8]),
    document([MAX_N, 8, MAX_N, 8]),
])
suite.add_many("12_numeric", [
    document([MAX_N, MAX_N, MAX_N]),
    document([2, MAX_N, 2]),
])
suite.add("13_long_run", "hundred_near_max", document([MAX_N >> 1] * 100))
suite.add("14_extreme", "max_with_min", document([MAX_N] * 99 + [2]))
suite.add("15_envelope", "no_final_newline", "3\n8\n16\n32", raw=True)
suite.add("15_envelope", "tabs", "3\n8\t16\t32\n")
suite.add("15_envelope", "trailing_spaces", "3\n8  \n16 \n32\t\n")
suite.skip("16_recursion", "counting is an iterative bit scan over a binomial table")
suite.skip("17_memory", "the whole state is one 64-bit value plus a 64x64 table")
suite.skip("18_precision", "all counts are exact integers below 2^59 in 64 bits")
suite.skip("19_collision", "no hashing, sorting or dictionary keys are used")
suite.skip("20_heuristic_trap", "the digit scan is exact, there is no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
