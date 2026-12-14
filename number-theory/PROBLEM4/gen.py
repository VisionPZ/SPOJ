#!/usr/bin/env python3
import random
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "3\n6\n7\n9\n"


def is_prime(value):
    if value < 2:
        return False
    divisor = 2
    while divisor * divisor <= value:
        if value % divisor == 0:
            return False
        divisor += 1
    return True


def distinct_prime_factors(value):
    factors = []
    divisor = 2
    while divisor * divisor <= value:
        if value % divisor == 0:
            factors.append(divisor)
            while value % divisor == 0:
                value //= divisor
        divisor += 1
    if value > 1:
        factors.append(value)
    return factors


@lru_cache(maxsize=None)
def primitive_root_product(prime):
    if prime == 2:
        return 1
    factors = distinct_prime_factors(prime - 1)
    product = 1
    for candidate in range(1, prime):
        if all(pow(candidate, (prime - 1) // factor, prime) != 1
               for factor in factors):
            product = product * candidate % prime
    return product


CHECKED_PRIMES = [prime for prime in range(3, 2000) if is_prime(prime)]
CHECKED_PRIMES += [9941, 9967, 9973]
for prime in CHECKED_PRIMES:
    assert primitive_root_product(prime) == (2 if prime == 3 else 1), prime


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    position = 1
    lines = []
    for index in range(1, count + 1):
        value = int(tokens[position])
        position += 1
        if is_prime(value):
            lines.append(f"{index}:{primitive_root_product(value)}")
        else:
            lines.append(f"{index}:NOTPRIME")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "1:NOTPRIME\n2:1\n3:NOTPRIME\n"


def document(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


MAX_INPUT = document([10000] * 100)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([9999] + [10000] * 99)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("PROBLEM4", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([3]),
    document([4]),
    document([10000]),
    document([9999]),
    document([3, 4]),
])
suite.add_many("03_boundary", [
    document([3, 4, 10000]),
    document([9973]),
    document([9991]),
    document([9999, 10000]),
    document([5, 7, 11]),
])
suite.add_many("04_structured", [
    document(list(range(3, 103))),
    document(list(range(102, 2, -1))),
    document([7] * 10),
    document([7, 8] * 5),
    document([10000] * 10),
])
suite.add_many("05_adversarial", [
    document([9973] * 100),
    document([9, 49, 121, 169, 289, 361, 529, 841, 961, 1369]),
    document([4, 6, 8, 9, 10, 12, 14, 15, 16, 18]),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(3, 10000) for _ in range(rng.randint(1, 100))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(3, 103))
    for index in range(0, len(values), 10):
        yield f"g{index:03d}", document(values[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_max_values", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_notprime_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 3 \n 7 \n",
    "2\r\n3\r\n7\r\n",
    "2\n3 7\n",
    "2\n\n3\n\n7\n\n",
])
suite.add_many("11_state", [
    document([3, 7, 3, 7]),
    document([7, 3]),
    document([10000, 3, 10000, 3]),
])
suite.add_many("12_numeric", [
    document([9973, 9991, 10000]),
    document([10000, 9999, 9998]),
    document([9991, 9993, 9995, 9997]),
])
suite.add("13_long_run", "alternating_max", document([10000, 9999] * 50))
suite.add("14_extreme", "hundred_nines", document([9999] * 100))
suite.add("15_envelope", "no_final_newline", "2\n3\n7", raw=True)
suite.add("15_envelope", "tabs", "2\n3\t7\n")
suite.add("15_envelope", "leading_zeros", "2\n0003\n0007\n")
suite.skip("16_recursion",
           "n is at most 10000, so primality is trial division to 100 with no recursion")
suite.skip("17_memory",
           "the whole state is two integers, no array grows with the input size")
suite.skip("18_precision",
           "every value is an exact small integer below 10001 with no rounding")
suite.skip("19_collision",
           "the solution uses no hashing, only trial division and a closed-form product")
suite.add("20_heuristic_trap", "fermat_liars",
          document([341, 561, 645, 1105, 1729, 2047, 2465, 2821, 3277, 4033,
                    4681, 6601, 8321, 8911]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
