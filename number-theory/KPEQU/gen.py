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

MAX_N = 10000
MAX_LINES = 30


def primes_up_to(limit):
    sieve = [True] * (limit + 1)
    sieve[0] = sieve[1] = False
    result = []
    for value in range(2, limit + 1):
        if sieve[value]:
            result.append(value)
            for multiple in range(value * value, limit + 1, value):
                sieve[multiple] = False
    return result


PRIMES = primes_up_to(MAX_N)


def divisor_count(n):
    total = 1
    for prime in PRIMES:
        if prime > n:
            break
        exponent = 0
        power = prime
        while power <= n:
            exponent += n // power
            power *= prime
        total *= 2 * exponent + 1
    return total


def oracle(text):
    lines = []
    for token in text.split():
        value = int(token)
        if value == 0:
            break
        lines.append(str(divisor_count(value)))
    return "\n".join(lines) + "\n"


def document(values):
    return "\n".join(str(value) for value in values) + "\n0\n"


SAMPLE = "1\n2\n0\n"
assert oracle(SAMPLE) == "1\n3\n"
assert divisor_count(1) == 1
assert divisor_count(2) == 3
assert divisor_count(3) == 9
assert divisor_count(6) == 135

MAX_INPUT = document([MAX_N] * MAX_LINES)
MAX_OUTPUT_EXPECTED = oracle(MAX_INPUT)

suite = Suite("KPEQU", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([3]),
    document([4]),
    document([1, 2, 3]),
    document([10]),
])
suite.add_many("03_boundary", [
    document([MAX_N - 2]),
    document([MAX_N - 1]),
    document([1, MAX_N]),
])
suite.add_many("04_structured", [
    document(list(range(1, 31))),
    document(list(range(30, 0, -1))),
    document([2 ** power for power in range(1, 14)]),
    document([3 ** power for power in range(1, 9)]),
    document([prime for prime in PRIMES[:20]]),
])
suite.add_many("05_adversarial", [
    document([9999] * MAX_LINES),
    document([MAX_N - index for index in range(MAX_LINES)]),
    document([index + 31 for index in range(MAX_LINES)]),
])


def random_block(generator, count):
    return document([generator.randint(1, MAX_N) for _ in range(count)])


suite.random_cases(random_block, seeds=32, per_seed=MAX_LINES)


def exhaustive_blocks():
    for start in range(301, 601, 30):
        yield f"g{start:03d}", document(list(range(start, start + 30)))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thirty_max", MAX_INPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add("09_max_output", "one_max", document([MAX_N]))
suite.add_many("10_format", [
    " 1 \n 2 \n 0 \n",
    "1\r\n2\r\n0\r\n",
    "\n\n1\n\n2\n\n0\n\n",
    "1\t2\t0\t",
])
suite.add_many("11_state", [
    document([100] * MAX_LINES),
    document([100, 200] * 15),
    document([MAX_N, 1] * 15),
])
suite.add_many("12_numeric", [
    document([MAX_N, MAX_N - 1, 1]),
    document([9998, 9999]),
    document([2, 10000, 3]),
])
suite.add("13_long_run", "mixed_30",
          document([(index * 313) % MAX_N + 1 for index in range(MAX_LINES)]))
suite.add("14_extreme", "prime_heavy", document(PRIMES[-MAX_LINES:]))
suite.add("15_envelope", "no_terminator", "1\n2\n", raw=True)
suite.add("15_envelope", "no_final_newline", "1\n2", raw=True)
suite.add("15_envelope", "tabs", "\t1\n\t2\n\t0\n")
suite.skip("16_recursion",
           "the product is a flat loop over primes with big-integer limbs, no recursion")
suite.skip("17_memory",
           "the answer has about a thousand digits, three hundred 32-bit limbs, far below the limit")
suite.skip("18_precision",
           "all arithmetic is exact integer limb multiplication, with no floating point")
suite.skip("19_collision", "limbs are stored in a contiguous vector, not a hash container")
suite.skip("20_heuristic_trap",
           "the divisor product is computed exactly, so there is no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
