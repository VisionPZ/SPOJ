#!/usr/bin/env python3
import random
import sys
from math import isqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "3\n4\n24\n100\n"

SIEVE_LIMIT = 1000000
_small = bytearray(b"\x01") * (SIEVE_LIMIT + 1)
_small[0] = _small[1] = 0
for _p in range(2, isqrt(SIEVE_LIMIT) + 1):
    if _small[_p]:
        _small[_p * _p::_p] = b"\x00" * len(range(_p * _p, SIEVE_LIMIT + 1, _p))


def is_prime(value):
    if value < 2:
        return False
    if value <= SIEVE_LIMIT:
        return bool(_small[value])
    for base in (2, 3, 5, 7, 11, 13, 17):
        if value % base == 0:
            return value == base
    odd_part = value - 1
    shifts = 0
    while odd_part % 2 == 0:
        odd_part //= 2
        shifts += 1
    for base in (2, 3, 5, 7, 11, 13, 17):
        power = pow(base, odd_part, value)
        if power == 1 or power == value - 1:
            continue
        for _ in range(shifts - 1):
            power = power * power % value
            if power == value - 1:
                break
        else:
            return False
    return True


def divisors_of(m):
    twos = 0
    odd = m
    while odd % 2 == 0:
        odd //= 2
        twos += 1
    pairs = []
    for x in range(1, isqrt(odd) + 1):
        if odd % x == 0:
            pairs.append(x)
            if x != odd // x:
                pairs.append(odd // x)
    result = list(pairs)
    power = 1
    for _ in range(twos):
        power *= 2
        result.extend(d * power for d in pairs)
    return result


def oracle_line(n):
    if n <= 0 or n % 2:
        return "0"
    values = sorted(d for d in divisors_of(n // 2) if not is_prime(d))
    if not values:
        return "0"
    return " ".join(map(str, [len(values)] + values))


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        n = int(tokens[position])
        position += 1
        lines.append(oracle_line(n))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "1 1\n4 1 4 6 12\n4 1 10 25 50\n"
assert oracle("1\n2\n") == "1 1\n"
assert oracle("1\n1\n") == "0\n"
assert oracle("1\n24\n") == "4 1 4 6 12\n"


def document(cases):
    text = f"{len(cases)}\n"
    for n in cases:
        text += f"{n}\n"
    return text


def most_divisors(limit):
    factor_primes = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47]
    best = (1, 1)

    def search(index, max_exponent, value, count):
        nonlocal best
        if count > best[0] or (count == best[0] and value < best[1]):
            best = (count, value)
        if index == len(factor_primes):
            return
        prime = factor_primes[index]
        for exponent in range(1, max_exponent + 1):
            value *= prime
            if value > limit:
                break
            search(index + 1, exponent, value, count * (exponent + 1))

    search(0, 40, 1, 1)
    return best


DIVISOR_COUNT, MAX_M = most_divisors(10**12 // 2)
MAX_N = 2 * MAX_M
MAX_INPUT = document([10**12] * 100)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([MAX_N] * 100)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("IITKWPCF", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([3, 4]),
    document([6]),
    document([0]),
])
suite.add_many("03_boundary", [
    document([10**12]),
    document([10**12 - 1]),
    document([10**12 - 2]),
    document([2, 10**12]),
    document([4]),
])
suite.add_many("04_structured", [
    document([2**k for k in range(1, 40)]),
    document(sorted(random.Random(11).randint(1, 10**12) for _ in range(100))),
    document([24] * 100),
    document(list(range(2, 202, 2))),
    document([720720] * 50),
])
suite.add_many("05_adversarial", [
    document([MAX_N]),
    document([2 * 963460800]),
    document([2 * 73513440]),
    document([2 * 999999937]),
    document([10**12, MAX_N]),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(0, 10**12) for _ in range(rng.randint(1, 3))]
    + [rng.randint(0, 10**6) for _ in range(rng.randint(0, 4))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    for start in range(0, 200, 100):
        yield f"g{start:03d}", document(list(range(start, start + 100)))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "all_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "most_divisors", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 4 \n 24 \n 100 \n",
    "3\r\n4\r\n24\r\n100\r\n",
    "3\n004\n00024\n0100\n",
])
suite.add_many("11_state", [
    document([4, 24, 4, 24]),
    document([24, 4, 100, 4]),
])
suite.add_many("12_numeric", [
    document([10**12, 10**12 - 2]),
    document([999999999999, 1]),
    document([2, 0]),
    document([MAX_N - 2, MAX_N]),
])
suite.add("13_long_run", "high_divisor_repeated", document([1926921600] * 100))
suite.add("14_extreme", "combined_maxima",
          document([10**12, MAX_N, 1926921600, 999999999998] * 25))
suite.add_many("15_envelope", [
    ("no_final_newline", "1\n24", ""),
    ("tabs", "2\n\t4\n24\t\n", ""),
    ("trailing_spaces", "2 \n4 \n24 \n", ""),
])
suite.add("17_memory", "max_even_repeated", document([999999999998] * 100))
suite.add("18_precision", "perfect_squares",
          document([2 * k * k for k in (1, 2, 3, 10, 1000, 707105, 707106)]))
suite.skip("16_recursion", "the program is iterative, with no recursive chain anywhere")
suite.skip("19_collision", "no hash container is used; divisors live in a sorted flat array")
suite.skip("20_heuristic_trap", "the divisor enumeration is exact, so no greedy choice exists")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
