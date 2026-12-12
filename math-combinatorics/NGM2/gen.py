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

SAMPLE = "10 3\n2 4 5\n"


def document(limit, values):
    return f"{limit} {len(values)}\n" + " ".join(map(str, values)) + "\n"


def oracle(text):
    tokens = text.split()
    limit = int(tokens[0])
    declared = int(tokens[1])
    values = [int(tokens[2 + index]) for index in range(declared)]
    cancelled = 0
    for mask in range(1, 1 << declared):
        lcm = 1
        bits = 0
        for index in range(declared):
            if mask >> index & 1:
                bits += 1
                lcm = lcm * values[index] // math.gcd(lcm, values[index])
        term = limit // lcm
        cancelled += term if bits % 2 else -term
    return f"{limit - cancelled}\n"


def brute(limit, values):
    cancelled = [False] * (limit + 1)
    for value in values:
        for multiple in range(value, limit + 1, value):
            cancelled[multiple] = True
    return sum(1 for number in range(1, limit + 1) if not cancelled[number])


for trial in range(300):
    generator = random.Random(4100 + trial)
    limit = generator.randint(1, 60)
    values = [generator.randint(1, 12) for _ in range(generator.randint(1, 5))]
    assert oracle(document(limit, values)) == f"{brute(limit, values)}\n", (limit, values)


assert oracle(SAMPLE) == "4\n"

MAX_INPUT = document(10**9, [100, 99, 98, 97, 96, 95, 94, 93, 92, 91, 90, 89, 88, 87, 86])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(10**9, [100])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "990000000\n"

PRIMES_NEAR_100 = [97, 89, 83, 79, 73, 71, 67, 61, 59, 53, 47, 43, 41, 37, 31]

suite = Suite("NGM2", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(1, [1]),
    document(1, [2]),
    document(2, [2]),
    document(3, [2, 3]),
])
suite.add_many("03_boundary", [
    document(10**9, [98]),
    document(10**9, [99]),
    document(2, [100]),
    document(10**9, [1, 100]),
])
suite.add_many("04_structured", [
    document(1000, list(range(1, 16))),
    document(1000, list(range(15, 0, -1))),
    document(10**9, [7] * 15),
    document(1000, [2, 3] * 7 + [2]),
    document(10**6, [2, 4, 8, 16, 32, 64]),
])
suite.add_many("05_adversarial", [
    document(10**9, PRIMES_NEAR_100),
    document(10**9, list(range(2, 17))),
    document(10**9, [100] * 15),
])
suite.add_many("10_format", [
    " 10   3 \n 2  4   5 \n",
    "10\t3\n2\t4\t5\n",
    "10 3\r\n2 4 5\r\n",
])
suite.add_many("11_state", [
    document(11, [2, 4, 5]),
    document(11, [5, 4, 2]),
    document(10**9, [2]),
    document(10**9, [2, 2]),
])
suite.add_many("12_numeric", [
    document(10**9, [64, 81, 25, 49]),
    document(9699689, [2, 3, 5, 7, 11, 13, 17, 19]),
    document(10**9, [97, 89, 83, 79, 73]),
])
suite.add("13_long_run", "half_century", document(10**9, list(range(50, 65))))
suite.add("14_extreme", "everything_cancelled", document(10**9, [1] + PRIMES_NEAR_100[:14]))
suite.add("15_envelope", "no_final_newline", "10 3\n2 4 5", raw=True)
suite.add("15_envelope", "leading_zeros", "0000000010 3 \n002 04 5 ", raw=True)
suite.add_many("20_heuristic_trap", [
    document(100, [2, 4]),
    document(100, [2, 3, 6]),
])

suite.random_cases(lambda rng, count: document(
    rng.randint(1, 10**9),
    [rng.randint(1, 100) for _ in range(rng.randint(1, 15))]),
    seeds=32, per_seed=1)


def exhaustive_blocks():
    cases = [document(36, [a, b]) for a in range(1, 7) for b in range(a + 1, 7)]
    cases += [document(24, [a, b, c])
              for a in range(1, 5) for b in range(a + 1, 5) for c in range(b + 1, 5)]
    for index, case in enumerate(cases):
        yield f"g{index:03d}", case


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_document", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "single_value_100", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.skip("16_recursion", "the algorithm is a flat loop over at most 2^15 masks with no recursion")
suite.skip("17_memory", "the whole state is a 15 element array and one 64-bit accumulator")
suite.skip("18_precision", "all arithmetic is exact integers with the LCM capped at N")
suite.skip("19_collision", "no hashing or keyed lookup appears anywhere in the solution")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
