#!/usr/bin/env python3
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MOD = 109546051211
FACTOR_SMALL = 186583
FACTOR_LARGE = 587117
LIMIT = 10000000
SAMPLE = "5\n"


def slow(n):
    factorial = 1
    product = 1
    for value in range(1, n + 1):
        factorial = factorial * value % MOD
        product = product * factorial % MOD
    return product


def oracle(text):
    n = int(text)
    if n >= FACTOR_LARGE:
        return "0\n"
    return f"{slow(n)}\n"


assert oracle(SAMPLE) == "34560\n"
for n in range(1, 40):
    product = 1
    for value in range(1, n + 1):
        product = product * math.factorial(value) % MOD
    assert slow(n) == product, n


def product_mod(n, modulus):
    factorial = 1
    product = 1
    for value in range(1, n + 1):
        factorial = factorial * value % modulus
        product = product * factorial % modulus
    return product


assert FACTOR_SMALL * FACTOR_LARGE == MOD
assert product_mod(FACTOR_SMALL, FACTOR_SMALL) == 0
assert product_mod(FACTOR_LARGE - 1, FACTOR_LARGE) != 0
assert product_mod(FACTOR_LARGE, FACTOR_LARGE) == 0
assert oracle(f"{FACTOR_LARGE}\n") == "0\n"


def output_extreme(reserved):
    factorial = 1
    product = 1
    best_digits = 0
    best_value = 1
    for value in range(1, FACTOR_LARGE):
        factorial = factorial * value % MOD
        product = product * factorial % MOD
        digits = len(str(product))
        if digits >= best_digits and value not in reserved:
            best_digits = digits
            best_value = value
    return best_digits, best_value


def document(value):
    return f"{value}\n"


CURATED = {1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 100, 1000, 10000, 100000,
           186582, 186583, 186584, 587114, 587115, 587116, 587117,
           200000, 587000, 50000, 1000000, 9999999, LIMIT}
EXTREME_DIGITS, EXTREME_N = output_extreme(CURATED)
assert EXTREME_DIGITS == 12
assert len(oracle(document(EXTREME_N))) == EXTREME_DIGITS + 1

suite = Suite("FACTMUL", oracle, ROOT, level=2,
              max_input_bytes=len(document(LIMIT)),
              max_output_bytes=EXTREME_DIGITS + 1)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [document(1), document(2), document(3)])
suite.add_many("03_boundary", [
    document(4),
    document(186582),
    document(186583),
    document(587116),
    document(587117),
])
suite.add_many("04_structured", [
    document(10),
    document(100),
    document(1000),
    document(10000),
    document(100000),
])
suite.add_many("05_adversarial", [document(587115), document(186584)])


def random_block(rng, count):
    if rng.random() < 0.5:
        return document(rng.randint(1, FACTOR_LARGE - 1))
    return document(rng.randint(FACTOR_LARGE, LIMIT))


suite.random_cases(random_block, seeds=32, per_seed=1)
suite.exhaustive_cases(
    lambda: ((f"n{value:03d}", document(value)) for value in range(11, 31)))
suite.add("08_max_input", "maximum", document(LIMIT))
suite.add("09_max_output", "widest", document(EXTREME_N))
suite.add_many("10_format", [
    " 5 \n",
    "5\r\n",
    "005\n",
    "\t7\n",
    "8\t\n",
])
suite.skip("11_state", "one integer per run leaves no state a later case could leak")
suite.add_many("12_numeric", [document(9999999), document(1000000)])
suite.add("13_long_run", "below_threshold", document(587114))
suite.add("14_extreme", "maximum_at_eof", str(LIMIT), raw=True)
suite.add("15_envelope", "eof", "5", raw=True)
suite.add("15_envelope", "crlf", "7\r", raw=True)
suite.add("15_envelope", "trailing_space", "9 ", raw=True)
suite.skip("16_recursion", "the input is a single integer, so there is no recursion or chain")
suite.skip("17_memory", "the solution holds two scalars and never allocates memory")
suite.add_many("18_precision", [document(200000), document(587000)])
suite.skip("19_collision", "no hashing or keyed structure is used anywhere in this arithmetic")
suite.add("20_heuristic_trap", "64_bit_overflow", document(50000))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
