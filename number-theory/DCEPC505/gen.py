#!/usr/bin/env python3
import random
import sys
from array import array
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "4\n2\n3\n5\n7\n"
TABLE_LIMIT = 11000000
_table = None


def table():
    global _table
    if _table is not None:
        return _table
    limit = TABLE_LIMIT
    sieve = bytearray([1]) * (limit + 1)
    sieve[0] = sieve[1] = 0
    for prime in range(2, int(limit ** 0.5) + 1):
        if sieve[prime]:
            sieve[prime * prime::prime] = b"\x00" * len(range(prime * prime, limit + 1, prime))
    primes = [value for value in range(2, limit // 2 + 1) if sieve[value]]
    marked = bytearray(limit + 1)
    for index, first in enumerate(primes):
        if first * first > limit:
            break
        bound = limit // first
        second_index = index + 1
        while second_index < len(primes) and primes[second_index] <= bound:
            marked[first * primes[second_index]] = 1
            second_index += 1
    answers = array("i")
    for value in range(6, limit + 1):
        if marked[value]:
            answers.append(value)
    _table = answers
    return _table


def is_product_of_two_distinct_primes(value):
    factors = []
    remaining = value
    divisor = 2
    while divisor * divisor <= remaining:
        if remaining % divisor == 0:
            factors.append(divisor)
            remaining //= divisor
            if remaining % divisor == 0:
                return False
        divisor += 1
    if remaining > 1:
        factors.append(remaining)
    return len(factors) == 2


def oracle(text):
    tokens = text.split()
    position = 0
    count = int(tokens[position])
    position += 1
    answers = table()
    lines = []
    for _ in range(count):
        k = int(tokens[position])
        position += 1
        lines.append(str(answers[k - 1]))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "10\n14\n21\n26\n"
BRUTE = [value for value in range(6, 2000) if is_product_of_two_distinct_primes(value)][:100]
assert list(table()[:100]) == BRUTE
assert len(table()) >= 2000000


def document(cases):
    text = f"{len(cases)}\n"
    for values in cases:
        text += "".join(f"{value}\n" for value in values)
    return text


MAX_INPUT = document([[2000000]] * 1000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[2000000]] * 999 + [[1999999]])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_INPUT_EXPECTED) == len(MAX_OUTPUT_EXPECTED) == 9000

suite = Suite("DCEPC505", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[1]]),
    document([[2]]),
    document([[3]]),
])
suite.add_many("03_boundary", [
    document([[2000000]]),
    document([[1999999]]),
    document([[1], [2000000]]),
])
suite.add_many("04_structured", [
    document([list(range(1, 101))]),
    document([list(range(100, 0, -1))]),
    document([[7] * 50]),
])
suite.add_many("05_adversarial", [
    document([[2] * 500]),
    document([[1000000, 2000000, 1999999, 1500000]]),
    document([[2000000] * 3]),
])

suite.random_cases(lambda rng, count: document(
    [[rng.randint(1, 2000000) for _ in range(rng.randint(1, 50))]]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(1, 101))
    for index in range(0, len(values), 10):
        yield f"g{index:03d}", document([values[index:index + 10]])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thousand_max_queries", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "thousand_max_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2000000 \n",
    "1\r\n2000000\r\n",
    "2\t1\t2000000\n",
])
suite.add_many("11_state", [
    document([[5, 5, 5, 5]]),
    document([[5, 6, 5, 6]]),
])
suite.add_many("12_numeric", [
    document([[2000000, 1999999, 1999998]]),
    document([[1, 2]]),
])
suite.add("13_long_run", "thousand_near_max", document([[1999999] * 1000]))
suite.add("14_extreme", "combined_maxima", document([[2000000] * 998 + [1999999, 1999998]]))
suite.add("15_envelope", "no_final_newline", "1\n2000000", raw=True)
suite.add("15_envelope", "leading_zeros", "1\n0002000000\n")
suite.add("15_envelope", "trailing_spaces", "1 \n2000000 \n")
suite.skip("16_recursion", "the sieve is iterative, with no recursion anywhere")
suite.add("17_memory", "thousand_large_table_lookups", document([[1999998] * 1000]))
suite.skip("18_precision", "all answers are exact integers, with no floating point arithmetic")
suite.skip("19_collision", "the sieve uses direct array indexing, with no hashing")
suite.add("20_heuristic_trap", "density_estimate_edges", document([[2000000, 2, 3]]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
