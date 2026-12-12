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

SAMPLE = "1\n2\n4\n8\n"
LIMIT = 10000000


def primes_upto(bound):
    flags = [True] * (bound + 1)
    flags[0] = flags[1] = False
    for value in range(2, int(bound ** 0.5) + 1):
        if flags[value]:
            for multiple in range(value * value, bound + 1, value):
                flags[multiple] = False
    return [value for value in range(2, bound + 1) if flags[value]]


PRIMES = primes_upto(3163)


def factorize(value):
    factors = []
    for prime in PRIMES:
        if prime * prime > value:
            break
        while value % prime == 0:
            factors.append(prime)
            value //= prime
    if value > 1:
        factors.append(value)
    return factors


assert factorize(8) == [2, 2, 2]
assert factorize(8388608) == [2] * 23
for value in range(1, 2000):
    product = 1
    for factor in factorize(value):
        product *= factor
    assert product == value


def line(value):
    return "1" + "".join(f" x {factor}" for factor in factorize(value))


def document(values):
    return "".join(f"{value}\n" for value in values)


def oracle(text):
    return "".join(line(int(token)) + "\n" for token in text.split())


assert oracle(SAMPLE) == "1\n1 x 2\n1 x 2 x 2\n1 x 2 x 2 x 2\n"

generator = random.Random(20261215)
MAX_INPUT = document([generator.randint(1, LIMIT) for _ in range(200000)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([8388608] * 100000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("FACTCG2", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([3]),
    document([4, 1, 2]),
])
suite.add_many("03_boundary", [
    document([LIMIT]),
    document([LIMIT - 1]),
    document([9999991]),
    document([3162, 3163, 3164]),
    document([1, LIMIT]),
])
suite.add_many("04_structured", [
    document([2 ** power for power in range(1, 24)]),
    document([3628800]),
    document(list(range(1000, 0, -1))),
    document([7207200] * 5),
])
suite.add_many("05_adversarial", [
    document([9999991, 9999973]),
    document([9999973, 9999991]),
    document([LIMIT - 3, 9999991]),
    document([2 * 4999999, 4999999]),
])
suite.random_cases(lambda rng, count: document(
    [rng.randint(1, LIMIT) for _ in range(count)]), seeds=32, per_seed=20)


def exhaustive_blocks():
    yield "small_all", document(list(range(1, 501)))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_hundred_thousand", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "power_of_two", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2 \n 4 \n",
    "1\r\n2\r\n4\r\n",
    "1\n2\t4\n",
])
suite.add_many("11_state", [
    document([12, 12]),
    document([12, 18]),
    document([18, 12]),
])
suite.add_many("12_numeric", [
    document([LIMIT, 2 ** 23, 1]),
    document([9999999, 9999998]),
])
suite.add("13_long_run", "highly_composite", document([7207200] * 200000))
suite.add("14_extreme", "max_lines_max_value", document([9999990] * 200000))
suite.add("15_envelope", "no_final_newline", "8", raw=True)
suite.add("15_envelope", "leading_zeros", "0000008\n0000001\n")
suite.add("15_envelope", "blank_lines", "\n\n8\n\n1\n\n")
suite.skip("16_recursion", "factorization is an iterative loop, with no recursion at all")
suite.skip("17_memory", "the largest allocation is the fixed sieve, exercised by 08_max_input")
suite.skip("18_precision", "all values are integers below 10^7, with no floating point")
suite.skip("19_collision", "no hash container or keyed lookup is used anywhere")
suite.skip("20_heuristic_trap", "the smallest-prime-factor walk is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
