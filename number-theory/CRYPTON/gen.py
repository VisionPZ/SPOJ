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

SIEVE_LIMIT = 10 ** 6
MAX_LIMIT = 10 ** 6


def sieve(limit):
    flags = bytearray([1]) * (limit + 1)
    flags[0:2] = b"\x00\x00"
    primes = []
    for value in range(2, limit + 1):
        if not flags[value]:
            continue
        primes.append(value)
        start = value * value
        flags[start:limit + 1:value] = b"\x00" * (((limit - start) // value) + 1)
    return primes


PRIMES = sieve(SIEVE_LIMIT)
SMALL_PRIMES = [prime for prime in PRIMES if prime < 1000]
MID_PRIMES = [prime for prime in PRIMES if 1000 <= prime < 10 ** 5]
LAST_SMALL_PRIME = 999983


def smallest_factor_below(key, limit):
    for prime in PRIMES:
        if prime >= limit:
            return None
        if key % prime == 0:
            return prime
    return None


def oracle(text):
    tokens = text.split()
    lines = []
    position = 0
    while position + 1 < len(tokens):
        key = int(tokens[position])
        limit = int(tokens[position + 1])
        position += 2
        if key == 0 and limit == 0:
            break
        factor = smallest_factor_below(key, limit)
        lines.append("GOOD" if factor is None else f"BAD {factor}")
    return "\n".join(lines) + "\n"


def is_prime(value):
    if value < 2:
        return False
    for small in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if value % small == 0:
            return value == small
    odd = value - 1
    twos = 0
    while odd % 2 == 0:
        odd //= 2
        twos += 1
    for base in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        witness = pow(base, odd, value)
        if witness in (1, value - 1):
            continue
        for _ in range(twos - 1):
            witness = witness * witness % value
            if witness == value - 1:
                break
        else:
            return False
    return True


def next_prime(value):
    if value <= 2:
        return 2
    candidate = value | 1
    while not is_prime(candidate):
        candidate += 2
    return candidate


def prime_between(rng, low, high):
    return next_prime(rng.randrange(low, high) | 1)


LARGE_PRIMES = [prime_between(random.Random(9000 + index), 10 ** 49, 10 ** 50 - 10 ** 6)
                for index in range(48)]
HUGE_PRIMES = [prime_between(random.Random(7000 + index), 10 ** 93, 10 ** 94 - 10 ** 5)
               for index in range(128)]


def document(cases):
    text = "".join(f"{key} {limit}\n" for key, limit in cases)
    return text + "0 0\n"


SAMPLE = "143 10\n143 20\n667 20\n667 30\n2573 30\n2573 40\n0 0\n"

MAX_INPUT_CASES = [(LARGE_PRIMES[index] * LARGE_PRIMES[index + 1], LAST_SMALL_PRIME)
                   for index in range(10)]
MAX_INPUT_CASES += [(LAST_SMALL_PRIME * HUGE_PRIMES[index], MAX_LIMIT) for index in range(10)]
MAX_INPUT = document(MAX_INPUT_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT_CASES = [(LAST_SMALL_PRIME * HUGE_PRIMES[10 + index], MAX_LIMIT) for index in range(20)]
MAX_OUTPUT = document(MAX_OUTPUT_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)


def random_case(rng):
    mode = rng.randrange(5)
    if mode == 0:
        key = rng.choice(SMALL_PRIMES) * rng.choice(SMALL_PRIMES)
    elif mode == 1:
        key = rng.choice(SMALL_PRIMES) * rng.choice(MID_PRIMES)
    elif mode == 2:
        key = rng.choice(MID_PRIMES) * rng.choice(MID_PRIMES)
    elif mode == 3:
        key = rng.choice(MID_PRIMES) * rng.choice(LARGE_PRIMES)
    else:
        key = rng.choice(LARGE_PRIMES) * rng.choice(LARGE_PRIMES)
    limit = rng.choice([2, 3, 5, 7, 10, 100, 1000, 10 ** 4, 10 ** 5, MAX_LIMIT,
                        rng.randint(2, MAX_LIMIT)])
    return key, limit


def random_document(rng, count):
    cases = [random_case(rng) for _ in range(rng.randint(1, min(count, 20)))]
    return document(cases)


def exhaustive_blocks():
    products = sorted({first * second for first in (2, 3, 5, 7) for second in (2, 3, 5, 7)})
    lines = [(key, limit) for key in products for limit in range(2, 9)]
    for index in range(0, len(lines), 10):
        yield f"g{index:03d}", document(lines[index:index + 10])


def extreme_cases():
    cases = [(LARGE_PRIMES[20 + index] * LARGE_PRIMES[21 + index], MAX_LIMIT)
             for index in range(10)]
    cases += [(LAST_SMALL_PRIME * HUGE_PRIMES[60 + index], MAX_LIMIT) for index in range(10)]
    return document(cases)


suite = Suite("CRYPTON", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(4, 2)]),
    document([(4, 3)]),
    document([(9, 4)]),
    document([(6, 3)]),
    document([(25, 6)]),
])
suite.add_many("03_boundary", [
    document([(4, 2), (4, 3)]),
    document([(LAST_SMALL_PRIME * HUGE_PRIMES[30], LAST_SMALL_PRIME)]),
    document([(LAST_SMALL_PRIME * HUGE_PRIMES[31], LAST_SMALL_PRIME + 1)]),
    document([(LARGE_PRIMES[2] * LARGE_PRIMES[3], MAX_LIMIT)]),
])
suite.add_many("04_structured", [
    document([(143, 2), (143, 10), (143, 20), (143, 30)]),
    document([(143, 30), (143, 20), (143, 10), (143, 2)]),
    document([(143, 12), (143, 12), (143, 12)]),
    document([(143, 20), (667, 20), (143, 30), (667, 30)]),
])
suite.add("05_adversarial", "full_scan_hit_last",
          document([(LAST_SMALL_PRIME * HUGE_PRIMES[40 + index], MAX_LIMIT)
                    for index in range(20)]))

suite.random_cases(random_document, seeds=32, per_seed=20)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_max_keys", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "twenty_bad_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "\n\n  143   12 \n\n 0  0 \n\n",
    "143 12\r\n0 0\r\n",
    "143\t12\n0\t0\n",
])
suite.add_many("11_state", [
    document([(143, 12), (143, 20), (143, 12)]),
    document([(667, 30), (143, 20), (667, 30)]),
])
suite.add_many("12_numeric", [
    document([(2 * HUGE_PRIMES[100], 2)]),
    document([(LAST_SMALL_PRIME * HUGE_PRIMES[101], LAST_SMALL_PRIME)]),
    document([(LAST_SMALL_PRIME * HUGE_PRIMES[102], MAX_LIMIT)]),
])
suite.add("13_long_run", "twenty_identical",
          document([(LAST_SMALL_PRIME * HUGE_PRIMES[103], MAX_LIMIT)] * 20))
suite.add("14_extreme", "combined_maxima", extreme_cases())
suite.add("15_envelope", "no_final_newline", "143 12\n0 0", raw=True)
suite.add("15_envelope", "leading_zeros", "000000143 12\n0 0\n")
suite.add("15_envelope", "trailing_spaces", "143 12   \n0 0   \n")
suite.skip("16_recursion", "trial division is a flat loop over a sieve; no recursion or deep chain exists")
suite.skip("17_memory", "the solution keeps a 12-limb integer and a 10^6 boolean sieve, far below the limit")
suite.skip("18_precision", "every operation is exact integer modular reduction in 64-bit arithmetic")
suite.skip("19_collision", "no hashing is used; divisibility by exact primes decides each case")
suite.add_many("20_heuristic_trap", [
    document([(143, 11)]),
    document([(143, 12)]),
    document([(LAST_SMALL_PRIME * LAST_SMALL_PRIME, LAST_SMALL_PRIME)]),
    document([(LAST_SMALL_PRIME * LAST_SMALL_PRIME, LAST_SMALL_PRIME + 1)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
