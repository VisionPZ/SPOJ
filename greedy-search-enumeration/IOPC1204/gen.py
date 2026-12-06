#!/usr/bin/env python3
import math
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

MAX_X = 10 ** 12
MAX_T = 1000
SMALL_PRIMES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
GAP_THRESHOLDS = (
    1000000011418, 1000000016650, 999999993078,
    1000000016860, 1000000017948, 1000000018780,
)
STRONG_PSEUDOPRIME_THRESHOLDS = (559, 1103, 1727, 2463, 2819, 6599, 8909)


def is_probable_prime(value):
    if value < 2:
        return False
    for prime in SMALL_PRIMES:
        if value % prime == 0:
            return value == prime
    odd_part = value - 1
    power_of_two = 0
    while odd_part % 2 == 0:
        odd_part //= 2
        power_of_two += 1
    for base in SMALL_PRIMES:
        residue = pow(base, odd_part, value)
        if residue == 1 or residue == value - 1:
            continue
        for _ in range(power_of_two - 1):
            residue = residue * residue % value
            if residue == value - 1:
                break
        else:
            return False
    return True


def find_factor(value):
    if value % 2 == 0:
        return 2
    if value % 3 == 0:
        return 3
    multiplier = 1
    while True:
        first = 2
        second = 2
        divisor = 1
        while divisor == 1:
            first = (first * first + multiplier) % value
            second = (second * second + multiplier) % value
            second = (second * second + multiplier) % value
            divisor = math.gcd(abs(first - second), value)
        if divisor != value:
            return divisor
        multiplier += 1


def prime_divisors(value):
    divisors = set()
    pending = [value]
    while pending:
        current = pending.pop()
        if current == 1:
            continue
        if is_probable_prime(current):
            divisors.add(current)
            continue
        divisor = find_factor(current)
        pending.append(divisor)
        pending.append(current // divisor)
    return divisors


@lru_cache(maxsize=None)
def absolute_function(value):
    product = 1
    for prime in prime_divisors(value):
        product *= prime - 1
    return product


def signed_function(value):
    if value == 1:
        return 1
    product = 1
    for prime in prime_divisors(value):
        product *= 1 - prime
    return product


@lru_cache(maxsize=None)
def answer(threshold):
    if threshold == 0:
        return 1
    candidate = threshold + 1
    while absolute_function(candidate) <= threshold:
        candidate += 1
    return candidate


def next_prime_after(value):
    candidate = value + 1
    if candidate % 2 == 0:
        candidate += 1
    while not is_probable_prime(candidate):
        candidate += 2
    return candidate


def mobius_sieve(limit):
    mobius = [1] * (limit + 1)
    prime_flags = [True] * (limit + 1)
    prime_flags[0] = prime_flags[1] = False
    for value in range(2, limit + 1):
        if prime_flags[value]:
            for multiple in range(value, limit + 1, value):
                mobius[multiple] = -mobius[multiple]
                if multiple != value:
                    prime_flags[multiple] = False
            square = value * value
            if square <= limit:
                for multiple in range(square, limit + 1, square):
                    mobius[multiple] = 0
    mobius[0] = 0
    return mobius


def divisor_sum(value, mobius):
    total = 0
    for divisor in range(1, value + 1):
        if value % divisor == 0:
            total += divisor * mobius[divisor]
    return total


def brute_answers(limit):
    answers = [0] * (limit + 1)
    best = 0
    filled = 0
    candidate = 1
    while filled <= limit:
        value = absolute_function(candidate)
        if value > best:
            for threshold in range(best, min(value, limit + 1)):
                answers[threshold] = candidate
                filled = threshold + 1
            best = value
        candidate += 1
    return answers


def oracle(text):
    tokens = [int(token) for token in text.split()]
    count = tokens[0]
    answers = [str(answer(value)) for value in tokens[1:1 + count]]
    return "".join(value + "\n" for value in answers)


def input_block(values):
    return str(len(values)) + "\n" + "".join(str(value) + "\n" for value in values)


def random_block(rng, count):
    if rng.random() < 0.5:
        values = [rng.randint(0, 10 ** 6) for _ in range(count)]
    else:
        values = [rng.randint(0, MAX_X) for _ in range(count)]
    return input_block(values)


def exhaustive_blocks():
    for start in range(0, 256, 32):
        yield f"x{start:03d}", input_block(list(range(start, start + 32)))


mobius = mobius_sieve(2000)
assert mobius[:8] == [0, 1, -1, -1, 0, -1, 1, -1]
assert all(divisor_sum(value, mobius) == signed_function(value)
           for value in range(1, 2001))
assert all(absolute_function(value) == abs(signed_function(value))
           for value in range(1, 2001))
assert answer(0) == 1
assert answer(1) == 3
assert answer(2) == 5
assert answer(10) == 13
assert answer(10 ** 6) == 1000003
assert answer(MAX_X) == 1000000000039
brute = brute_answers(3000)
assert all(answer(threshold) == brute[threshold] for threshold in range(3001))
assert all(answer(threshold) == next_prime_after(threshold + 1)
           for threshold in range(1, 3001))

suite = Suite("IOPC1204", oracle, ROOT)
suite.sample("""2
1
2
""")
suite.add_many("02_tiny", [
    input_block([0]),
    input_block([1]),
    input_block([2]),
    input_block([3]),
    input_block([0, 1]),
    input_block([0, 0, 0]),
    input_block([1, 1, 1]),
    input_block([0, 1, 2, 3]),
])
suite.add_many("03_boundary", [
    input_block([MAX_X]),
    input_block([MAX_X - 1]),
    input_block([MAX_X - 2]),
    input_block([0, MAX_X]),
    input_block([1, MAX_X - 1]),
    input_block([2, MAX_X - 2]),
    input_block([10 ** 9, 10 ** 9 + 1]),
    input_block([10 ** 6 - 1, 10 ** 6]),
])
suite.add_many("04_structured", [
    ("ascending", input_block(list(range(0, 500, 10))), "sorted"),
    ("descending", input_block(list(range(490, -10, -10))), "reverse"),
    ("all_equal", input_block([123456789] * 50), "equal"),
    ("alternating", input_block([0, MAX_X] * 25), "alternating"),
    ("clustered", input_block([MAX_X - step for step in range(50)]), "clustered"),
])
suite.add_many("05_adversarial", [
    ("zeros", input_block([0] * MAX_T), "zero"),
    ("zero_max", input_block([0, MAX_X] * (MAX_T // 2)), "mix"),
    ("prime_gap", input_block(list(GAP_THRESHOLDS) * (MAX_T // 6)), "gap"),
    ("one_gap", input_block([GAP_THRESHOLDS[0]] * MAX_T), "gap"),
    ("pseudoprime", input_block([3215031749] * MAX_T), "pseudo"),
])
suite.random_cases(random_block, seeds=16, per_seed=50)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_t", input_block([MAX_X] * MAX_T))
last_gap_values = [999999999989 + step for step in range(12)]
suite.add("09_max_output", "wide",
          input_block((last_gap_values * 84)[:MAX_T]))
suite.add_many("10_format", [
    ("crlf", "2\r\n1\r\n2\r\n", "crlf"),
    ("no_final_newline", "3\n5\n0\n1", "eof"),
    ("spaces", "3\n 0 \n 1 \n 2 \n", "space"),
    ("blank_lines", "3\n\n1\n\n2\n\n0\n\n", "blank"),
    ("repeated", "3\n2\n2\n2\n", "repeat"),
])
suite.add_many("11_state", [
    ("repeat_max", input_block([MAX_X] * 200), "repeat"),
    ("repeat_zero", input_block([0] * 200), "repeat"),
    ("mixed", input_block([0, MAX_X, 1, MAX_X - 1] * 50), "mixed"),
    ("blocks", input_block(([7] * 20 + [10 ** 9] * 20) * 5), "blocks"),
])
suite.add_many("12_numeric", [
    ("max_edges", input_block([MAX_X, MAX_X - 1, MAX_X - 2, MAX_X - 3]), "max"),
    ("pseudoprime", input_block([3215031749, 3215031750, 3215031751, 3215031752]),
     "pseudo"),
    ("carmichael", input_block(list(STRONG_PSEUDOPRIME_THRESHOLDS)), "carmichael"),
    ("powers", input_block([2 ** 39, 2 ** 39 - 1, 2 ** 40 - 1, 10 ** 11 + 1,
                            MAX_X - 10 ** 6]), "power"),
    ("sign_mix", input_block([0, 1, 2, MAX_X, 999999999999]), "mix"),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
