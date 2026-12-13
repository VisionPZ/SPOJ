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

SAMPLE = "24\n23\n0\n"


def prime_list(limit):
    flags = [True] * (limit + 1)
    flags[0] = flags[1] = False
    for value in range(2, int(limit ** 0.5) + 1):
        if flags[value]:
            for multiple in range(value * value, limit + 1, value):
                flags[multiple] = False
    return [value for value in range(2, limit + 1) if flags[value]]


PRIMES = prime_list(4000)


def factor(value):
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


def formula(value):
    factors = factor(value)
    counts = {}
    for prime in factors:
        counts[prime] = counts.get(prime, 0) + 1
    divisors = 1
    for exponent in counts.values():
        divisors *= exponent + 1
    product = " * ".join(str(prime) for prime in factors)
    rectangles = (divisors + 1) // 2
    return (f"{value} = {product}\n"
            f"With {value} marbles, {rectangles} different rectangles "
            f"can be constructed.\n")


def oracle(text):
    lines = []
    for token in text.split():
        value = int(token)
        if value == 0:
            break
        lines.append(formula(value))
    return "".join(lines)


assert oracle(SAMPLE) == (
    "24 = 2 * 2 * 2 * 3\n"
    "With 24 marbles, 4 different rectangles can be constructed.\n"
    "23 = 23\n"
    "With 23 marbles, 1 different rectangles can be constructed.\n"
)
assert oracle("25\n26\n0\n") == (
    "25 = 5 * 5\n"
    "With 25 marbles, 2 different rectangles can be constructed.\n"
    "26 = 2 * 13\n"
    "With 26 marbles, 2 different rectangles can be constructed.\n"
)


def document(values):
    return "".join(f"{value}\n" for value in values) + "0\n"


generator = random.Random(20261210)
MAX_INPUT = document([generator.randint(2, 10000000) for _ in range(100000)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([8388608] * 100000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("TUTMRBL", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([2, 3, 4]),
    document([5, 6, 7]),
    document([8, 9, 10, 11, 12]),
])
suite.add_many("03_boundary", [
    document([2]),
    document([3]),
    document([10000000]),
    document([10000001]),
    document([10004569]),
    document([9999991]),
])
suite.add_many("04_structured", [
    document(list(range(2, 202))),
    document(list(range(201, 1, -1))),
    document([720720] * 10),
    document([2, 2, 3, 3, 4, 4, 5, 5, 6, 6]),
    document([2, 9999991] * 20),
])
suite.add_many("05_adversarial", [
    document([8388608, 8388608]),
    document([9999991, 9999991]),
    document([9999991, 2]),
    document([10004569, 10004569]),
    document([8388608, 9999991]),
])
suite.random_cases(lambda rng, count: document(
    [rng.randint(2, 10000000) for _ in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(2, 152))
    for index in range(0, len(values), 25):
        yield f"g{index:03d}", document(values[index:index + 25])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "random_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "many_factors", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 24 \n 23 \n 0 \n",
    "24\r\n23\r\n0\r\n",
    "\n\n24\n\n23\n\n0\n\n",
    "0024\n0023\n0\n",
])
suite.add_many("11_state", [
    document([24, 24]),
    document([24, 23, 24]),
    document([8388608, 2, 8388608]),
])
suite.add_many("12_numeric", [
    document([10000000, 9999999, 9999998]),
    document([8648640, 720720]),
    document([2, 4, 8, 16, 32, 64, 128, 256, 512, 1024]),
])
suite.add("13_long_run", "prime_repeated", document([9999991] * 3000))
suite.add("14_extreme", "combined_maxima",
          document([10000000, 10004569, 8388608, 9999991, 8648640] * 500))
suite.add("15_envelope", "no_final_newline", "24\n23\n0", raw=True)
suite.add("15_envelope", "tabs", "24\t23\t0\n")
suite.add("15_envelope", "trailing_spaces", "24 \n23 \n0 \n")
suite.skip("16_recursion", "the factorization loop is iterative, so no input builds a recursion chain")
suite.add("17_memory", "sieve_maxima", document([10004569] * 1000))
suite.add("18_precision", "square_rounding",
          document([16, 36, 100, 1024, 9998244, 10004569, 720720, 8648640]))
suite.add("19_collision", "clustered_keys", document(list(range(9999000, 9999100))))
suite.skip("20_heuristic_trap", "factorization and divisor counting are exact, with no greedy choice to trap")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
