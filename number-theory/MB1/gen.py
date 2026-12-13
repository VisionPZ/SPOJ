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

SAMPLE = "3\n1\n5\n2\n"
PP_LIMIT = 113


def sieve(limit):
    flags = bytearray([1]) * (limit + 1)
    flags[0] = flags[1] = 0
    for value in range(2, int(limit ** 0.5) + 1):
        if flags[value]:
            span = len(flags[value * value::value])
            flags[value * value::value] = bytearray(span)
    return [value for value in range(limit + 1) if flags[value]]


SMALL = sieve(100000)


def is_prime(value):
    if value < 2:
        return False
    for prime in SMALL:
        if prime * prime > value:
            return True
        if value % prime == 0:
            return value == prime
    return True


def pp_numbers(count):
    values = [2, 3, 5, 7, 11]
    length = 3
    while len(values) < count:
        half = (length + 1) // 2
        for head in range(10 ** (half - 1), 10 ** half):
            text = str(head)
            palindrome = int(text + text[-2::-1])
            if is_prime(palindrome):
                values.append(palindrome)
            if len(values) >= count:
                break
        length += 2
    return values[:count]


def first_primes(count):
    limit = 100
    while True:
        values = sieve(limit)
        if len(values) >= count:
            return values
        limit *= 2


PP = pp_numbers(PP_LIMIT)
M_VALUES = []
for pp_value in PP:
    product = 1
    for digit in str(pp_value):
        if digit != "0":
            product *= int(digit)
    M_VALUES.append(product)
PRIMES = first_primes(max(M_VALUES))


def oracle(text):
    tokens = text.split()
    cases = int(tokens[0])
    lines = []
    position = 1
    for _ in range(cases):
        n = int(tokens[position])
        position += 1
        lines.append(f"{PP[n - 1]} {PRIMES[M_VALUES[n - 1] - 1]}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "2 3\n11 2\n3 5\n"


def document(cases):
    text = f"{len(cases)}\n"
    for n in cases:
        text += f"{n}\n"
    return text


MAX_INPUT = document([113] * 1000)
MAX_OUTPUT_EXPECTED = oracle(MAX_INPUT)

suite = Suite("MB1", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([3]),
    document([4]),
])
suite.add_many("03_boundary", [
    document([113]),
    document([112]),
    document([1, 113]),
    document([113, 1]),
])
suite.add_many("04_structured", [
    document(list(range(1, 21))),
    document(list(range(20, 0, -1))),
    document([7] * 20),
    document([94, 94, 95, 95]),
    document([1, 113, 1, 113]),
])
suite.add_many("05_adversarial", [
    document([94] * 1000),
    document([90, 91, 92, 93, 94]),
    document([5, 6, 94]),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, PP_LIMIT) for _ in range(rng.randint(2, 12))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(1, PP_LIMIT + 1))
    for index in range(0, len(values), 10):
        yield f"g{index:03d}", document(values[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thousand_max_cases", MAX_INPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add("09_max_output", "spaced_header", "1000 \n" + "113\n" * 1000,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n 1  2  3 \n",
    "1\r\n3\r\n1 2 3\r\n",
    "3\n1\t5\t2\n",
    "2\n  113\t 1\n",
])
suite.add_many("11_state", [
    document([1, 2, 1, 2]),
    document([113, 1, 113, 1]),
    document([94, 94, 94]),
])
suite.add("12_numeric", "largest_values", document([113, 113, 113]))
suite.add("13_long_run", "thousand_near_max", document([112] * 1000))
suite.add("14_extreme", "combined_maxima", document([113] * 500 + [94] * 500))
suite.add("15_envelope", "no_final_newline", "1\n113", raw=True)
suite.add("15_envelope", "leading_zeros", "1\n0113\n")
suite.add("15_envelope", "trailing_spaces", "1\n113 \n")
suite.skip("16_recursion", "the solution has no recursion; it iterates palindrome lengths")
suite.skip("17_memory", "the tables stay under a megabyte, so memory is never a constraint")
suite.skip("18_precision", "all arithmetic is exact integer arithmetic, with no floating point")
suite.skip("19_collision", "no hashing or keyed lookup is used anywhere in the solution")
suite.add("20_heuristic_trap", "max_digit_product", document([94]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
