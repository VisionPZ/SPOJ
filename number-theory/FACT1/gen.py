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

SAMPLE = "3111989\n13091989\n2432902008176640000\n77145199750673\n0\n"
SAMPLE_EXPECTED = ("317^1 9817^1\n17^2 89^1 509^1\n"
                   "2^18 3^8 5^4 7^2 11^1 13^1 17^1 19^1\n"
                   "328439^1 234884407^1\n")

LIMIT = 10 ** 20
U64 = 1 << 64
WITNESSES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)


def is_prime(value):
    if value < 2:
        return False
    for prime in WITNESSES:
        if value % prime == 0:
            return value == prime
    odd = value - 1
    twos = 0
    while odd % 2 == 0:
        odd //= 2
        twos += 1
    for base in WITNESSES:
        current = pow(base, odd, value)
        if current == 1 or current == value - 1:
            continue
        for _ in range(twos - 1):
            current = current * current % value
            if current == value - 1:
                break
        else:
            return False
    return True


def pollard(value):
    if value % 2 == 0:
        return 2
    if value % 3 == 0:
        return 3
    attempt = 0
    while True:
        attempt += 1
        generator = random.Random(value * 1000003 + attempt)
        constant = generator.randrange(1, value)
        x = generator.randrange(0, value)
        y = x
        divisor = 1
        steps = 0
        while divisor == 1 and steps < 400000:
            x = (x * x + constant) % value
            y = (y * y + constant) % value
            y = (y * y + constant) % value
            divisor = math.gcd(x - y if x > y else y - x, value)
            steps += 1
        if 1 < divisor < value:
            return divisor


_CACHE = {}


def factor_list(value):
    if value in _CACHE:
        return list(_CACHE[value])
    result = []
    stack = [value]
    while stack:
        current = stack.pop()
        if current == 1:
            continue
        if is_prime(current):
            result.append(current)
            continue
        divisor = pollard(current)
        stack.append(divisor)
        stack.append(current // divisor)
    result.sort()
    _CACHE[value] = result
    return list(result)


def format_factors(value):
    if value == 1:
        return ""
    factors = factor_list(value)
    parts = []
    index = 0
    while index < len(factors):
        end = index
        while end < len(factors) and factors[end] == factors[index]:
            end += 1
        parts.append(f"{factors[index]}^{end - index}")
        index = end
    return " ".join(parts)


def oracle(text):
    lines = []
    for token in text.split():
        value = int(token)
        if value == 0:
            break
        lines.append(format_factors(value))
    return "".join(line + "\n" for line in lines)


assert oracle(SAMPLE) == SAMPLE_EXPECTED


def document(values):
    return "".join(f"{value}\n" for value in values) + "0\n"


def primes_below(start, count):
    found = []
    value = start
    while len(found) < count:
        if is_prime(value):
            found.append(value)
        value -= 1
    return found


BIG_PRIMES = primes_below(10 ** 10 - 1, 20)
BIG_SEMIPRIMES = [BIG_PRIMES[index] * BIG_PRIMES[index + 1]
                  for index in range(0, 20, 2)]
assert all(value < LIMIT for value in BIG_SEMIPRIMES)
SMALL_PRIMES = primes_below((1 << 32) - 1, 20)
HARD_SEMIPRIMES = [SMALL_PRIMES[index] * SMALL_PRIMES[index + 1]
                   for index in range(0, 20, 2)]
assert all(value < U64 for value in HARD_SEMIPRIMES)
MID_PRIMES = primes_below((1 << 31) - 1, 4)
MID_SEMIPRIME = MID_PRIMES[0] * MID_PRIMES[1]
assert MID_SEMIPRIME * 2 < U64
RICH = 32589158477190044730

MAX_INPUT = document(BIG_SEMIPRIMES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([RICH] * 10)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("FACT1", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([4]),
    document([6]),
    document([12]),
])
suite.add_many("03_boundary", [
    document([LIMIT - 1]),
    document([LIMIT - 2]),
    document([U64]),
    document([U64 - 1]),
    document([10 ** 19]),
])
suite.add_many("04_structured", [
    document([1 << 66]),
    document([3 ** 40]),
    document([2432902008176640000]),
    document([RICH]),
    document([(10 ** 9 + 7) ** 2]),
])
suite.add_many("05_adversarial", [
    document([BIG_SEMIPRIMES[0]]),
    document([HARD_SEMIPRIMES[0]]),
    document([MID_SEMIPRIME * 2]),
    document([2147483647]),
])
suite.random_cases(lambda rng, count: document(
    [rng.randrange(1, LIMIT) for _ in range(rng.randint(1, 3))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(1, 101))
    for index in range(0, len(values), 10):
        yield f"g{index:03d}", document(values[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_hard_semiprimes", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "rich_number_repeated", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3111989 \n 13091989 \n 0 \n",
    "3111989\r\n13091989\r\n0\r\n",
    "0003111989\n00013091989\n0000\n",
    "3111989  \n13091989\t\n0\n",
])
suite.add_many("11_state", [
    document([BIG_SEMIPRIMES[0], BIG_SEMIPRIMES[0]]),
    document([BIG_SEMIPRIMES[0], BIG_SEMIPRIMES[1]]),
    document([BIG_SEMIPRIMES[1], BIG_SEMIPRIMES[0]]),
])
suite.add_many("12_numeric", [
    document([LIMIT - 1, LIMIT - 2]),
    document([U64 - 1, U64, U64 + 1]),
    document([9999999999999999999]),
])
suite.add("13_long_run", "same_hard_number", document([BIG_SEMIPRIMES[0]] * 10))
suite.add("14_extreme", "combined_maxima",
          document([LIMIT - 1, BIG_SEMIPRIMES[2], LIMIT - 3, BIG_SEMIPRIMES[3],
                    U64, BIG_SEMIPRIMES[4], 10 ** 19]))
suite.add("15_envelope", "no_final_newline", "3111989\n13091989\n0", raw=True)
suite.add("15_envelope", "tabs", "3111989\t13091989\n0\n")
suite.skip("16_recursion", "the factor tree depth is at most 67 prime leaves")
suite.skip("17_memory", "a small factor vector is the only allocation")
suite.skip("18_precision", "all arithmetic is exact integer modular arithmetic")
suite.skip("19_collision", "Pollard rho is gcd driven and uses no hashing")
suite.skip("20_heuristic_trap", "Miller-Rabin and full factorization are exact")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
