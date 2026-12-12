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

SAMPLE = "10000000\n2\n3\n5\n1234567\n0\n"
MAX_X = 100000000
BLOCK = 4096


def build_counter(limit):
    size = (limit + 1) // 2
    sieve = bytearray(b"\x01") * size
    sieve[0] = 0
    prime = 3
    while prime * prime <= limit:
        if sieve[prime // 2]:
            start = prime * prime // 2
            sieve[start::prime] = b"\x00" * (((size - 1 - start) // prime) + 1)
        prime += 2
    prefix = [0]
    for start in range(0, size, BLOCK):
        prefix.append(prefix[-1] + sieve[start:start + BLOCK].count(1))

    def count_primes(value):
        index = (value - 1) // 2
        if index < 1:
            return 1
        block = index // BLOCK
        odd = prefix[block] + sieve[block * BLOCK:index + 1].count(1)
        return odd + 1

    return count_primes


COUNT = build_counter(MAX_X)


def oracle(text):
    lines = []
    for token in text.split():
        value = int(token)
        if value == 0:
            break
        exact = COUNT(value)
        estimate = value / math.log(value)
        lines.append(f"{abs(exact - estimate) / exact * 100.0:.1f}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "6.6\n188.5\n36.5\n3.6\n7.7\n", oracle(SAMPLE)


def document(values):
    return "".join(f"{value}\n" for value in values) + "0\n"


MAX_INPUT = document([MAX_X] * 1000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([2] * 1000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("CPRIME", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([2]),
    document([3]),
    document([4]),
    document([2, 2]),
])
suite.add_many("03_boundary", [
    document([MAX_X]),
    document([MAX_X - 1]),
    document([MAX_X - 2]),
    document([2, MAX_X]),
])
suite.add_many("04_structured", [
    document(list(range(1000, 1100))),
    document(list(range(1100, 1000, -1))),
    document([777777] * 500),
    document([50000000, 50000001] * 250),
])
suite.add_many("05_adversarial", [
    document([MAX_X] * 999 + [2]),
    document([99999989] * 1000),
    document(list(range(MAX_X, MAX_X - 1000, -1))),
])
suite.random_cases(lambda rng, count: document(
    [rng.randint(2, MAX_X) for _ in range(rng.randint(1, count))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(2, 302))
    for index in range(0, len(values), 25):
        yield f"b{index:03d}", document(values[index:index + 25])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_1000_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "full_1000_two", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 3 \n 0 \n",
    "2\r\n3\r\n0\r\n",
    "2\t3\t5\t0\n",
])
suite.add_many("11_state", [
    document([2, 3, 2, 3]),
    document([MAX_X, 2, MAX_X, 2]),
    document([5, 5, 5, 5]),
])
suite.add_many("12_numeric", [
    document([MAX_X, MAX_X - 1, 99999989]),
    document([2, 3, 4, 5, 6, 7]),
])
suite.add_many("13_long_run", [
    document([99999999, MAX_X] * 500),
    document([123456] * 1000),
])
suite.add_many("14_extreme", [
    document(list(range(99999001, 100000001))),
    document([MAX_X] * 500 + [2] * 500),
])
suite.add("15_envelope", "no_final_newline", "2\n3\n0", raw=True)
suite.add_many("15_envelope", [
    "00000002\n00000003\n0\n",
    "2\t3\t0\n",
    " 2 \r\n 3 \r\n 0 \r\n",
])
suite.add("17_memory", "thousand_near_max", document(list(range(99999000, 99998000, -1))))
precision = []
for candidate in range(2, 50001):
    exact = COUNT(candidate)
    error = abs(exact - candidate / math.log(candidate)) / exact * 100.0
    scaled = error * 10.0
    if abs(scaled - math.floor(scaled) - 0.5) < 0.01:
        precision.append(candidate)
        if len(precision) == 50:
            break
suite.add("18_precision", "rounding_edges", document(precision))
suite.add_many("19_collision", [
    document([2 ** power for power in range(1, 27)]),
    document([MAX_X - offset for offset in range(50)]),
])
suite.add("20_heuristic_trap", "largest_prime_gap",
          document(list(range(99999989, 100000001))))
suite.skip("16_recursion", "the solution is an iterative sieve with no recursive call")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
