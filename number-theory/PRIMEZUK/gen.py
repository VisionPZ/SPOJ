#!/usr/bin/env python3
import itertools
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

SAMPLE = "2\n3\n2 3 5\n4\n2 7 5 11\n"
SAMPLE_OUTPUT = "Case #1: 31\nCase #2: 257\n"
VALUE_LIMIT = 1 << 32

SIEVE_LIMIT = 1 << 16
sieve = bytearray([1]) * (SIEVE_LIMIT + 1)
sieve[0] = 0
sieve[1] = 0
for value in range(2, int(SIEVE_LIMIT ** 0.5) + 1):
    if sieve[value]:
        sieve[value * value::value] = b"\x00" * len(
            range(value * value, SIEVE_LIMIT + 1, value))
SMALL_PRIMES = [value for value in range(2, SIEVE_LIMIT + 1) if sieve[value]]


def is_prime(value):
    if value < 2:
        return False
    for prime in SMALL_PRIMES:
        if prime * prime > value:
            return True
        if value % prime == 0:
            return value == prime
    return True


def largest_prime_factor(value):
    largest = 1
    for prime in SMALL_PRIMES:
        if prime * prime > value:
            break
        while value % prime == 0:
            largest = prime
            value //= prime
    if value > 1:
        largest = value
    return largest


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for case_index in range(1, int(tokens[0]) + 1):
        count = int(tokens[position])
        position += 1
        product = 1
        for offset in range(count):
            product *= int(tokens[position + offset])
        position += count
        lines.append(f"Case #{case_index}: {largest_prime_factor(product + 1)}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == SAMPLE_OUTPUT
assert largest_prime_factor(771) == 257
assert largest_prime_factor(30031) == 509
assert largest_prime_factor(2 ** 32 - 1) == 65537
assert is_prime(4294967291)


def document(cases):
    text = f"{len(cases)}\n"
    for values in cases:
        text += f"{len(values)}\n" + " ".join(map(str, values)) + "\n"
    return text


def product_of(values):
    result = 1
    for value in values:
        result *= value
    return result


PRIME_POOL = [prime for prime in SMALL_PRIMES if prime <= 1000]
MID_PRIMES = [value for value in range(2147483647, 2147483000, -1) if is_prime(value)]
HIGH_PRIMES = [value for value in range(4294967291, 4294966800, -1) if is_prime(value)]
LARGE_PRIMES = MID_PRIMES + HIGH_PRIMES
assert len(MID_PRIMES) >= 20


def legal_set(rng, count, pool):
    available = sorted(set(pool))
    chosen = []
    product = 1
    while len(chosen) < count:
        remaining = count - len(chosen) - 1
        options = []
        for candidate in available:
            others = [prime for prime in available if prime != candidate]
            reserve = 1
            for prime in others[:remaining]:
                reserve *= prime
            if product * candidate * reserve < VALUE_LIMIT:
                options.append(candidate)
        if not options:
            options = [available[0]]
        pick = rng.choice(options)
        chosen.append(pick)
        available.remove(pick)
        product *= pick
    return sorted(chosen)


def random_case(rng):
    count = rng.randint(1, 9)
    if count == 1 and rng.random() < 0.5:
        return [rng.choice(LARGE_PRIMES)]
    return legal_set(rng, count, PRIME_POOL)


def best_digit_set():
    pool = [prime for prime in SMALL_PRIMES if prime <= 47]
    best = None
    best_score = -1
    for combination in itertools.combinations(pool, 9):
        if product_of(combination) >= VALUE_LIMIT:
            continue
        score = sum(len(str(prime)) for prime in combination)
        if score > best_score:
            best_score = score
            best = combination
    return list(best)


def best_product_set():
    pool = [prime for prime in SMALL_PRIMES if prime <= 53]
    best = None
    best_product = 0
    for combination in itertools.combinations(pool, 9):
        product = product_of(combination)
        if product < VALUE_LIMIT and product > best_product:
            best_product = product
            best = combination
    return list(best)


def big_prime_pairs(count):
    pairs = []
    candidate = 2147483647
    while len(pairs) < count and candidate > 2147000000:
        if is_prime(candidate) and is_prime(2 * candidate + 1):
            pairs.append(candidate)
        candidate -= 2
    return pairs


MAX_DIGITS = best_digit_set()
MAX_PRODUCT = best_product_set()
if MAX_PRODUCT == MAX_DIGITS:
    for replacement in SMALL_PRIMES:
        trial = sorted(MAX_PRODUCT[:-1] + [replacement])
        if len(set(trial)) == 9 and product_of(trial) < VALUE_LIMIT:
            MAX_PRODUCT = trial
            break
assert MAX_PRODUCT != MAX_DIGITS

MAX_INPUT = document([MAX_DIGITS] * 10)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
BIG_PAIRS = big_prime_pairs(10)
MAX_OUTPUT = document([[2, prime] for prime in BIG_PAIRS])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("PRIMEZUK", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[2]]),
    document([[3]]),
    document([[5]]),
    document([[2, 3]]),
    document([[2, 5]]),
])
suite.add_many("03_boundary", [
    document([[2, 3, 5, 7, 11, 13, 17, 19, 23]]),
    document([[LARGE_PRIMES[0]]]),
    document([[LARGE_PRIMES[-1]]]),
    document([[65521, 65519]]),
])
suite.add_many("04_structured", [
    document([[2, 3, 5, 7, 11, 13, 17, 19, 29]]),
    document([[29, 19, 17, 13, 11, 7, 5, 3, 2]]),
    document([[2, 3, 5]]),
    document([[2, 11, 3, 13, 5, 17, 7, 19, 23]]),
])
suite.add_many("05_adversarial", [
    document([[2, BIG_PAIRS[0]]]),
    document([[BIG_PAIRS[1]]]),
    document([[2, 3, 5, 7, 11, 13, 19]]),
    document([[3, 5, 7, 11, 13, 17, 19, 23, 29]]),
])


def random_block(rng, count):
    return document([random_case(rng) for _ in range(rng.randint(1, 10))])


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    singles = [2, 3, 5, 7, 11, 13]
    cases = [[prime] for prime in singles]
    cases += [[first, second] for first in singles for second in singles
              if first < second]
    cases += [[2, 3, third] for third in (5, 7, 11)]
    for index in range(0, len(cases), 8):
        yield f"g{index:03d}", document(cases[index:index + 8])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "ten_large_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n 2  3  5 \n",
    "1\r\n3\r\n2 3 5\r\n",
    "2\n1\n2\n\n1\n3\n",
    "1\n2\n2 3   \n",
    "01\n01\n00003\n",
])
suite.add_many("11_state", [
    "3\n1\n2\n2\n2 3\n1\n5\n",
    "2\n2\n2 3\n2\n2 3\n",
    "2\n2\n3 2\n2\n2 3\n",
])
suite.add_many("12_numeric", [
    document([[2, LARGE_PRIMES[0]]]),
    document([[2, LARGE_PRIMES[1]]]),
    document([[LARGE_PRIMES[1]]]),
])
suite.add("13_long_run", "ten_trial_division_cases",
          document([[2, prime] for prime in MID_PRIMES[10:20]]))
suite.add("14_extreme", "ten_max_product_cases", document([MAX_PRODUCT] * 10))
suite.add("15_envelope", "no_final_newline", "1\n2\n2 3", raw=True)
suite.add_many("15_envelope", [
    "1\n3\n2\t3\t5\n",
    "1\n1\n2   \n\n",
    "1\n1\n0000000002\n",
    "1\n1\n" + "0" * 100 + "2\n",
])
suite.add("15_envelope", "crlf_no_final_newline", "1\r\n2\r\n2 3", raw=True)
suite.skip("16_recursion", "trial division is an iterative loop; the program never calls itself")
suite.skip("17_memory", "n is at most 9 and m fits in 32 bits, so only a few scalars are held")
suite.skip("18_precision", "every value is an exact integer; no floating point appears")
suite.skip("19_collision", "no hash table or associative container is used anywhere")
suite.add_many("20_heuristic_trap", [
    document([[2, 3, 5, 7, 11, 13]]),
    document([[2, 3, 5, 7, 11, 13, 17]]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
