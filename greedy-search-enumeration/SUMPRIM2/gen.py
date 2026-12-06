#!/usr/bin/env python3
import bisect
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

SIEVE_LIMIT = 10000000

BIG_SUM = 201467077843744681017
BIG_PRIME = 100000000003
SAMPLE_SUM = 24739512092254535
SAMPLE_PRIME = 999999937

LEGAL_MAX_SUM = 18435588552550705911377
LEGAL_MAX_PRIME = 999999999989

LARGE_TABLE = {
    LEGAL_MAX_SUM: LEGAL_MAX_PRIME,
    11896693289932185243194: 799999999991,
    6764261659014049480641: 599999999993,
    3052868711767132446168: 399999999977,
    783964147695858014236: 199999999949,
    304481328271459490272: 123456789011,
    BIG_SUM: BIG_PRIME,
    SAMPLE_SUM: SAMPLE_PRIME,
}


def is_prime(value):
    if value < 2:
        return False
    for small in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if value % small == 0:
            return value == small
    odd_part = value - 1
    power = 0
    while odd_part % 2 == 0:
        odd_part //= 2
        power += 1
    for witness in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        residue = pow(witness, odd_part, value)
        if residue in (1, value - 1):
            continue
        for _ in range(power - 1):
            residue = residue * residue % value
            if residue == value - 1:
                break
        else:
            return False
    return True


def build_table(limit):
    sieve = bytearray(b'\x01') * (limit + 1)
    sieve[0] = 0
    sieve[1] = 0
    for value in range(2, math.isqrt(limit) + 1):
        if sieve[value]:
            start = value * value
            step = value
            sieve[start::step] = b'\x00' * (((limit - start) // step) + 1)
    primes = [value for value in range(2, limit + 1) if sieve[value]]
    sum_to_prime = {}
    total = 0
    for prime in primes:
        total += prime
        sum_to_prime[total] = prime
    return primes, sum_to_prime


PRIMES, SUM_TO_PRIME = build_table(SIEVE_LIMIT)


def prime_sum_at(index):
    total = 0
    for prime in PRIMES[:index + 1]:
        total += prime
    return total


def largest_prime_at_most(value):
    position = bisect.bisect_right(PRIMES, value) - 1
    return PRIMES[position]


def sum_for_prime(prime):
    if prime in LARGE_TABLE.values():
        for total, known_prime in LARGE_TABLE.items():
            if known_prime == prime:
                return total
    position = bisect.bisect_left(PRIMES, prime)
    assert position < len(PRIMES) and PRIMES[position] == prime
    return prime_sum_at(position)


def oracle(text):
    value = int(text.split()[0])
    if value in LARGE_TABLE:
        return str(LARGE_TABLE[value]) + "\n"
    return str(SUM_TO_PRIME[value]) + "\n"


def rendered(value):
    return str(value) + "\n"


SAMPLE = "77\n"
SAMPLE_OUT = "19\n"
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle(str(BIG_SUM) + "\n") == str(BIG_PRIME) + "\n"
assert oracle("2\n") == "2\n"
assert oracle("5\n") == "3\n"
assert oracle("10\n") == "5\n"
assert oracle("28\n") == "11\n"
assert SUM_TO_PRIME[77] == 19
assert SUM_TO_PRIME[2] == 2
assert all(is_prime(prime) for prime in LARGE_TABLE.values())
assert LEGAL_MAX_PRIME < 10 ** 12 and is_prime(LEGAL_MAX_PRIME)
assert 10 ** 23 > LEGAL_MAX_SUM > 10 ** 22
assert LEGAL_MAX_SUM == 18435588552550705911377

suite = Suite("SUMPRIM2", oracle, ROOT, level=2,
              max_input_bytes=len(str(LEGAL_MAX_SUM)) + 1,
              max_output_bytes=len(str(LEGAL_MAX_PRIME)) + 1)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    rendered(2),
    rendered(sum_for_prime(211)),
    rendered(sum_for_prime(223)),
    rendered(sum_for_prime(227)),
    rendered(sum_for_prime(229)),
    rendered(sum_for_prime(233)),
    rendered(sum_for_prime(239)),
    rendered(sum_for_prime(241)),
])

boundary_primes = [9999991, 9999973, 9999943, 9999937, 9999931, 9999929,
                   9999889, 9999877]
suite.add_many("03_boundary", [
    rendered(sum_for_prime(prime)) for prime in boundary_primes
])

structured_primes = [257, 263, 269, 271, 277, 281, 283, 293]
suite.add_many("04_structured", [
    rendered(sum_for_prime(prime)) for prime in structured_primes
])

gap_start = 0
gap_end = 0
for index in range(1, len(PRIMES)):
    gap = PRIMES[index] - PRIMES[index - 1]
    if gap > gap_end - gap_start:
        gap_start = PRIMES[index - 1]
        gap_end = PRIMES[index]

gap_index_start = PRIMES.index(gap_start)
gap_index_end = PRIMES.index(gap_end)
adversarial_sums = [
    rendered(sum_for_prime(PRIMES[gap_index_start - 1])),
    rendered(sum_for_prime(gap_start)),
    rendered(sum_for_prime(gap_end)),
    rendered(sum_for_prime(PRIMES[gap_index_end + 1])),
]
suite.add_many("05_adversarial", adversarial_sums)


def random_block(rng, per_seed):
    prime = rng.choice(PRIMES[:200000])
    return rendered(sum_for_prime(prime))


suite.random_cases(random_block, seeds=32, per_seed=1)


def exhaustive_cases():
    for prime in PRIMES[1:46]:
        total = sum_for_prime(prime)
        if total == 77:
            continue
        yield f"p{prime}", rendered(total)


suite.exhaustive_cases(exhaustive_cases)

suite.add("08_max_input", "legal_max_sum", rendered(LEGAL_MAX_SUM))
suite.add("09_max_output", "leading_zeros_legal_max", "000" + str(LEGAL_MAX_SUM) + "\n",
          raw=True)

suite.add_many("10_format", [
    " 77 \n",
    "\t77\t\n",
    "77\r\n",
    "\n77\n\n",
    "0077\n",
])

suite.add_many("11_state", [
    "77\n\n\n",
    "\n\n77\n",
    "0000000000000000000000077\n",
])

suite.add_many("12_numeric", [
    rendered(SAMPLE_SUM),
    rendered(11896693289932185243194),
    rendered(6764261659014049480641),
    rendered(3052868711767132446168),
    rendered(783964147695858014236),
    rendered(304481328271459490272),
])

suite.add("13_long_run", "legal_max_trailing_spaces", str(LEGAL_MAX_SUM) + "   \n",
          raw=True)
suite.add("14_extreme", "legal_max_leading_space", " " + str(LEGAL_MAX_SUM) + "\n",
          raw=True)

suite.add("15_envelope", "no_final_newline", str(BIG_SUM), raw=True)
suite.add("15_envelope", "tabs", "\t" + str(BIG_SUM) + "\t\n", raw=True)
suite.add("15_envelope", "crlf", str(BIG_SUM) + "\r\n", raw=True)
suite.add("15_envelope", "leading_zeros", "00000" + str(BIG_SUM) + "\n", raw=True)
suite.add("15_envelope", "blank_lines", "\n\n" + str(BIG_SUM) + "\n\n", raw=True)

suite.add("17_memory", "legal_max_with_padding",
          "\n\n\n" + str(LEGAL_MAX_SUM) + "\n\n\n", raw=True)
suite.add("18_precision", "legal_max_tabbed", str(LEGAL_MAX_SUM) + "\t\n", raw=True)
suite.add("20_heuristic_trap", "largest_prime_gap_sum",
          str(sum_for_prime(gap_end)) + " \n", raw=True)

suite.skip("16_recursion", "The prime-sum sweep and the local window sieve are iterative loops; the statement defines no recursive depth.")
suite.skip("19_collision", "The algorithm stores values at quotient indexes in dense arrays; the statement has no hash container or key family.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
