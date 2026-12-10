#!/usr/bin/env python3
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

TAIL_LIMIT = 1000000
MAX_CASES = 999
DIGITS = 100


def is_prime(value):
    if value < 2:
        return False
    for small in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if value % small == 0:
            return value == small
    remainder = value - 1
    power = 0
    while remainder % 2 == 0:
        remainder //= 2
        power += 1
    for witness in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        current = pow(witness, remainder, value)
        if current in (1, value - 1):
            continue
        for _ in range(power - 1):
            current = current * current % value
            if current == value - 1:
                break
        else:
            return False
    return True


def previous_prime(value):
    if value % 2 == 0:
        value -= 1
    while value > 2 and not is_prime(value):
        value -= 2
    return value


def small_primes(limit):
    flags = bytearray([1]) * (limit + 1)
    flags[0] = flags[1] = 0
    prime_list = []
    for value in range(2, limit + 1):
        if flags[value]:
            prime_list.append(value)
            flags[value * value::value] = bytearray(len(flags[value * value::value]))
    return prime_list


SMALL_PRIMES = small_primes(1000000)


def hundred_digit_primes(count):
    base = 10 ** DIGITS - 1
    window = 1500000
    composite = bytearray(window + 1)
    for small in SMALL_PRIMES:
        start = base % small
        if start == 0:
            start = small
        if start > window:
            continue
        composite[start::small] = bytearray(len(range(start, window + 1, small)))
    found = []
    for offset in range(1, window + 1):
        if composite[offset]:
            continue
        candidate = base - offset
        if len(str(candidate)) < DIGITS:
            break
        if is_prime(candidate):
            found.append(candidate)
            if len(found) == count:
                break
    if len(found) < count:
        raise SystemExit(f"only {len(found)} primes found")
    return found


BIG_PRIMES = hundred_digit_primes(MAX_CASES)

FACTORIAL_CACHE = {}


def tail_factorial(tail):
    if tail not in FACTORIAL_CACHE:
        FACTORIAL_CACHE[tail] = math.factorial(tail)
    return FACTORIAL_CACHE[tail]


def oracle_case(numerator, modulus):
    if numerator >= modulus:
        return 0
    tail = modulus - 1 - numerator
    if tail >= TAIL_LIMIT:
        raise ValueError("tail outside the statement bound")
    product = tail_factorial(tail) % modulus
    inverse = pow(product, modulus - 2, modulus)
    if tail % 2 == 0:
        return (modulus - inverse) % modulus
    return inverse


def oracle(text):
    tokens = [int(value) for value in text.split()]
    case_count = tokens[0]
    answers = []
    position = 1
    for _ in range(case_count):
        answers.append(str(oracle_case(tokens[position], tokens[position + 1])))
        position += 2
    return "\n".join(answers) + "\n"


SAMPLE = """3
2 5
5 11
21 71
"""
SAMPLE_OUT = """2
10
6
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1\n4 5\n") == "4\n"
assert oracle("1\n5 5\n") == "0\n"
assert oracle("1\n6 5\n") == "0\n"
assert oracle("1\n1 2\n") == "1\n"
assert oracle("1\n3 5\n") == "1\n"
assert oracle("1\n2 7\n") == "2\n"


def brute_case(numerator, modulus):
    if numerator >= modulus:
        return 0
    factorial = 1
    for value in range(2, numerator + 1):
        factorial = factorial * value % modulus
    return factorial


rng = random.Random(20261204)
for _ in range(60):
    prime = previous_prime(rng.randint(3, 300))
    numerator = rng.randint(1, prime + 1)
    assert oracle_case(numerator, prime) == brute_case(numerator, prime)


def encode(cases):
    return str(len(cases)) + "\n" + "".join(
        f"{numerator} {modulus}\n" for numerator, modulus in cases)


def big_prime(seed, digits=DIGITS):
    candidate = random.Random(seed).randrange(10 ** (digits - 1), 10 ** digits)
    return previous_prime(candidate)


BIG_PRIME_SMALL = [big_prime(seed) for seed in range(1, 40)]


def tail_case(prime, tail):
    return (prime - 1 - tail, prime)


def heavy_cases(tail, prime_offset, count=MAX_CASES):
    return [tail_case(BIG_PRIMES[(index + prime_offset) % len(BIG_PRIMES)], tail) for index in range(count)]


def random_block(rng, item_limit):
    cases = []
    for _ in range(item_limit):
        prime = previous_prime(rng.randint(3, 10 ** rng.choice([1, 2, 3, 4])))
        style = rng.random()
        if style < 0.6:
            tail = rng.randint(0, min(prime - 2, 2000))
            cases.append(tail_case(prime, tail))
        elif style < 0.8:
            cases.append((rng.randint(1, prime), prime))
        else:
            cases.append((rng.randint(1, prime + 2), prime))
    return encode(cases)


MAX_INPUT_CASES = heavy_cases(999998, 0)
MAX_INPUT_TEXT = encode(MAX_INPUT_CASES)
MAX_OUTPUT_CASES = heavy_cases(999990, 0)
MAX_OUTPUT_TEXT = encode(MAX_OUTPUT_CASES)
MAX_OUTPUT_ANSWERS = oracle(MAX_OUTPUT_TEXT)
LONG_CASES = heavy_cases(999980, 0)
LONG_TEXT = encode(LONG_CASES)
LONG_ANSWERS = oracle(LONG_TEXT)
EXTREME_CASES = heavy_cases(999970, 0)
EXTREME_TEXT = encode(EXTREME_CASES)
EXTREME_ANSWERS = oracle(EXTREME_TEXT)

suite = Suite("BORING2", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT_TEXT), max_output_bytes=len(MAX_OUTPUT_ANSWERS))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    encode([(3, 11)]),
    encode([(4, 13)]),
    encode([(5, 17)]),
    encode([(7, 11)]),
    encode([(10, 11)]),
    encode([(12, 13)]),
    encode([(3, 11), (4, 13), (5, 17)]),
])
suite.add_many("03_boundary", [
    encode([(1, 101)]),
    encode([(2, 101)]),
    encode([(101, 101), (102, 101)]),
    encode([tail_case(BIG_PRIME_SMALL[0], 0)]),
    encode([tail_case(BIG_PRIME_SMALL[1], 1)]),
    encode([tail_case(BIG_PRIME_SMALL[2], 2)]),
    encode([(BIG_PRIME_SMALL[3], BIG_PRIME_SMALL[3])]),
    encode([(BIG_PRIME_SMALL[4] + 1, BIG_PRIME_SMALL[4])]),
])
suite.add_many("04_structured", [
    encode([(3, 5), (5, 7), (11, 13), (17, 19), (29, 31)]),
    encode([tail_case(prime, index) for index, prime in enumerate(BIG_PRIME_SMALL[:10])]),
    encode([(prime - 1, prime) for prime in BIG_PRIME_SMALL[:10]]),
    encode([(prime - 2, prime) for prime in BIG_PRIME_SMALL[:10]]),
    encode([tail_case(BIG_PRIME_SMALL[0], 5)] * 20),
])
suite.add_many("05_adversarial", [
    encode([tail_case(BIG_PRIME_SMALL[5], 999998), tail_case(BIG_PRIME_SMALL[6], 999997),
            tail_case(BIG_PRIME_SMALL[7], 999996)]),
    encode([(BIG_PRIME_SMALL[8], BIG_PRIME_SMALL[8]), (BIG_PRIME_SMALL[9] + 5, BIG_PRIME_SMALL[9])]),
    encode([tail_case(BIG_PRIME_SMALL[10], 500000), tail_case(BIG_PRIME_SMALL[11], 499999)]),
])
suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_cases():
    items = []
    label = 0
    for prime in (2, 3, 5, 7):
        for numerator in range(1, prime + 2):
            items.append((f"c{label:03d}", encode([(numerator, prime)])))
            label += 1
    return items


suite.exhaustive_cases(exhaustive_cases)
suite.add("08_max_input", "full", MAX_INPUT_TEXT)
suite.add("09_max_output", "full", MAX_OUTPUT_TEXT, expected=MAX_OUTPUT_ANSWERS)
suite.add_many("10_format", [
    SAMPLE.replace("\n", "\r\n"),
    "\n\n3\n\n2 5\n\n5 11\n\n21 71\n\n",
    "3\n 2  5 \n5\t11\n21 71\n",
    "2\n0002 0005\n0005 0011\n",
])
suite.add_many("11_state", [
    encode([(2, 5)] * 100),
    encode([(2, 5), (5, 11), (10, 11)] * 30),
    encode([tail_case(BIG_PRIME_SMALL[12], 100)] * 50),
])
suite.add_many("12_numeric", [
    encode([tail_case(BIG_PRIME_SMALL[13], 999998)]),
    encode([tail_case(BIG_PRIME_SMALL[14], 0)]),
    encode([(BIG_PRIME_SMALL[15] + 1, BIG_PRIME_SMALL[15])]),
    encode([tail_case(BIG_PRIME_SMALL[16], 999000)]),
    encode([tail_case(BIG_PRIME_SMALL[17], 123456)]),
])
suite.add("13_long_run", "many_cases", LONG_TEXT, expected=LONG_ANSWERS)
suite.add("14_extreme", "combined", EXTREME_TEXT, expected=EXTREME_ANSWERS)
for envelope_label, envelope_text in [
    ("no_final_newline", "3\n2 5\n5 11\n21 71"),
    ("tabs", "2\t\n2\t5\n5\t11\n"),
    ("leading_zeros", "2\n00002 00005\n00005 00011\n"),
    ("crlf", "2\r\n2 5\r\n5 11\r\n"),
]:
    suite.add("15_envelope", envelope_label, envelope_text, raw=True)
suite.skip("16_recursion", "Wilson's tail product and the binary inverse are flat loops; the statement defines no recursion.")
suite.add("17_memory", "max_cases", encode(
    [tail_case(BIG_PRIME_SMALL[index % 25], 600 + index) for index in range(MAX_CASES)]))
suite.skip("18_precision", "Every value is an exact integer residue modulo a prime; the statement has no floating point.")
suite.skip("19_collision", "The tail product is accumulated in base-2^64 limbs, with no hash container or key set.")
suite.skip("20_heuristic_trap", "Wilson's theorem and the modular inverse are exact; the statement offers no greedy or approximate choice.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
