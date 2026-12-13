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

LIMIT = 2 ** 32
SAMPLE = "3\n5 \n10\n17\n"


def base_primes():
    sieve = [True] * 65537
    sieve[0] = sieve[1] = False
    for value in range(2, 257):
        if sieve[value]:
            for multiple in range(value * value, 65537, value):
                sieve[multiple] = False
    return [value for value in range(2, 65537) if sieve[value]]


PRIMES = base_primes()


@lru_cache(maxsize=None)
def previous_prime(value):
    candidate = value - 1
    if candidate > 2 and candidate % 2 == 0:
        candidate -= 1
    while candidate > 2:
        prime = True
        for divisor in PRIMES:
            if divisor * divisor > candidate:
                break
            if candidate % divisor == 0:
                prime = False
                break
        if prime:
            return candidate
        candidate -= 2
    return candidate


assert previous_prime(3) == 2
assert previous_prime(10) == 7
assert previous_prime(17) == 13
assert previous_prime(LIMIT) == 4294967291


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    return "".join(f"{previous_prime(int(tokens[index + 1]))}\n" for index in range(count))


assert oracle(SAMPLE) == "3\n7\n13\n"


def document(values):
    text = f"{len(values)}\n"
    for value in values:
        text += f"{value}\n"
    return text


generator = random.Random(20261213)
MAX_INPUT = document([LIMIT - (index % 89) for index in range(10000)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([LIMIT] * 10000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("PAGAIN", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([3]),
    document([4]),
    document([5, 6]),
    document([3, 3, 3]),
])
suite.add_many("03_boundary", [
    document([3, 4, 5, 6, 7, 8, 9]),
    document([65535, 65536, 65537]),
    document([2 ** 31 - 1, 2 ** 31, 2 ** 31 + 1]),
    document([LIMIT - 2, LIMIT - 1, LIMIT]),
])
suite.add_many("04_structured", [
    document(list(range(3, 1003))),
    document(list(range(1002, 2, -1))),
    document([1000000] * 500),
    document([17, 17, 100, 100, 100, 17]),
    document([3 if index % 2 == 0 else LIMIT for index in range(200)]),
])
suite.add_many("05_adversarial", [
    document([3842611109]),
    document([436273010]),
    document([1294268492]),
    document([2300942550]),
    document([LIMIT]),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(3, LIMIT) for _ in range(count)]),
    seeds=32, per_seed=50)


def exhaustive_blocks():
    values = list(range(3, 103))
    for index in range(0, len(values), 10):
        yield f"g{index:03d}", document(values[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_thousand_ten_digit", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "ten_digit_results", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "  3 \n 5 \n\n10\n17\n",
    "3\n5    \n10\t\n17\n",
])
suite.add("10_format", "crlf", "3\r\n5 \r\n10\r\n17\r\n", raw=True)
suite.add_many("11_state", [
    document([LIMIT, 3, LIMIT, 3, 17]),
    document([17, 3, 17, LIMIT, 17]),
])
suite.add("12_numeric", "top_range",
          document([4294967291, 4294967292, 4294967293, 4294967294, 4294967295, 4294967296]))
suite.add("13_long_run", "same_top_value", document([4294967290] * 10000))
suite.add("14_extreme", "alternating_extremes",
          document([LIMIT if index % 2 == 0 else 3 for index in range(10000)]))
suite.add("15_envelope", "no_final_newline", "3\n5\n10\n17", raw=True)
suite.add("15_envelope", "leading_zeros", "3\n0005\n010\n0017\n")
suite.add("15_envelope", "tabs", "3\n5\t\n10\n17\t\n")
suite.skip("16_recursion", "the algorithm is an iterative sieve and trial division")
suite.skip("17_memory", "one 64 KiB sieve and the base prime list are the whole state")
suite.skip("18_precision", "all arithmetic is exact integer modulo, with no rounding")
suite.skip("19_collision", "no hashing or string keys anywhere in the algorithm")
suite.add("20_heuristic_trap", "dense_composites", document([10, 26, 50, 122]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
