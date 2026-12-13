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

MODULUS = 1000000007
SAMPLE = "1\n2\n"


def formula(n):
    return pow(2, n - 1, MODULUS)


def brute(n):
    count = 0
    for permutation in itertools.permutations(range(1, n + 1)):
        size = len(permutation)
        good = True
        for first in range(size):
            largest = permutation[first]
            for second in range(first, size):
                largest = max(largest, permutation[second])
                if largest != permutation[first] and largest != permutation[second]:
                    good = False
                    break
            if not good:
                break
        if good:
            count += 1
    return count


for n in range(1, 8):
    assert formula(n) == brute(n), n


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        n = int(tokens[position])
        position += 1
        lines.append(str(formula(n)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "2\n"


def document(values):
    text = f"{len(values)}\n"
    for n in values:
        text += f"{n}\n"
    return text


MAX_INPUT = document([1000000000] * 10000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
max_output_values = []
candidate = 1000000000
while len(max_output_values) < 10000:
    if formula(candidate) >= 100000000:
        max_output_values.append(candidate)
    candidate -= 1
MAX_OUTPUT = document(max_output_values)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_OUTPUT_EXPECTED) == 10 * 10000

suite = Suite("YAPP", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([1, 1]),
    document([2, 1]),
    document([3]),
])
suite.add_many("03_boundary", [
    document([2, 2]),
    document([999999999]),
    document([1000000000]),
    document([1000000000, 1]),
])
suite.add_many("04_structured", [
    document(list(range(1, 101))),
    document(list(range(100, 0, -1))),
    document([123456789] * 100),
    document([1, 1000000000] * 50),
    document([7] * 64),
])
suite.add_many("05_adversarial", [
    document([536870913, 536870912, 536870911]),
    document([999999937]),
    document([1, 1, 1000000000, 1000000000]),
    document([2 ** 29, 2 ** 29 - 1, 2 ** 28]),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, 1000000000) for _ in range(rng.randint(1, 50))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(1, 101))
    for index in range(0, len(values), 10):
        yield f"g{index:03d}", document(values[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_thousand_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "nine_digit_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2 \n",
    "1\r\n2\r\n",
    "2\n1\t2\n",
    "1\n\n2\n",
])
suite.add_many("11_state", [
    document([2, 2, 2, 2]),
    document([1, 2, 1, 2]),
    document([1000000000, 1, 1000000000, 2]),
])
suite.add_many("12_numeric", [
    document([1000000000] * 3),
    document([999999999, 1000000000]),
])
suite.add("13_long_run", "half_max_repeated", document([500000000] * 10000))
suite.add("14_extreme", "alternating_maxima", document(
    [1000000000 if index % 2 == 0 else 1 for index in range(10000)]))
suite.add("15_envelope", "no_final_newline", "1\n2", raw=True)
suite.add("15_envelope", "leading_zeros", "1\n0000000002\n")
suite.add("15_envelope", "trailing_spaces", "1\n2  \n")
suite.skip("16_recursion", "binary exponentiation runs at most 30 iterations, with no recursion")
suite.skip("17_memory", "the whole state is a few 64-bit scalars, so memory is O(1)")
suite.skip("18_precision", "products are below 10^18 and exact in signed 64 bits")
suite.skip("19_collision", "no hashing or keyed lookup occurs in modular exponentiation")
suite.skip("20_heuristic_trap", "the closed form 2^(N-1) is exact, with no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
