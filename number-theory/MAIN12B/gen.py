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

SAMPLE = "1\n8\n1 2 3 4 5 6 7 8\n"
LIMIT = 10 ** 12

_FACTOR_CACHE = {}


def is_prime(value):
    if value < 2:
        return False
    for prime in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if value % prime == 0:
            return value == prime
    odd = value - 1
    twos = 0
    while odd % 2 == 0:
        odd //= 2
        twos += 1
    for base in (2, 325, 9375, 28178, 450775, 9780504, 1795265022):
        base %= value
        if base == 0:
            continue
        current = pow(base, odd, value)
        if current in (1, value - 1):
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
    constant = 1
    while True:
        slow = 2
        fast = 2
        divisor = 1
        while divisor == 1:
            slow = (slow * slow + constant) % value
            fast = (fast * fast + constant) % value
            fast = (fast * fast + constant) % value
            divisor = math.gcd(abs(slow - fast), value)
        if divisor != value:
            return divisor
        constant += 1


def _split(value, out):
    if value == 1:
        return
    if is_prime(value):
        out.add(value)
        return
    divisor = pollard(value)
    _split(divisor, out)
    _split(value // divisor, out)


def prime_divisors(value):
    if value not in _FACTOR_CACHE:
        result = set()
        _split(value, result)
        _FACTOR_CACHE[value] = frozenset(result)
    return _FACTOR_CACHE[value]


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for case_index in range(1, int(tokens[0]) + 1):
        count = int(tokens[position])
        position += 1
        primes = set()
        for offset in range(count):
            primes |= prime_divisors(int(tokens[position + offset]))
        position += count
        ordered = sorted(primes)
        lines.append(f"Case #{case_index}: {len(ordered)}")
        lines.extend(str(prime) for prime in ordered)
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "Case #1: 4\n2\n3\n5\n7\n"


def document(cases):
    text = f"{len(cases)}\n"
    for values in cases:
        text += f"{len(values)}\n" + " ".join(map(str, values)) + "\n"
    return text


def descending_primes(count):
    values = []
    candidate = LIMIT - 1
    while len(values) < count:
        if is_prime(candidate):
            values.append(candidate)
        candidate -= 1
    return values


generator = random.Random(20261214)
MAX_INPUT = document([[LIMIT] * 100 for _ in range(100)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
LARGE_PRIMES = descending_primes(100)
MAX_OUTPUT = document([LARGE_PRIMES] * 100)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

P1 = 999983
P2 = 999979
P3 = 999961

suite = Suite("MAIN12B", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[1]]),
    document([[2]]),
    document([[1], [1]]),
    document([[LIMIT]]),
])
suite.add_many("03_boundary", [
    document([[LIMIT] * 100]),
    document([[1] * 100]),
    document([[2] * 100]),
    document([[999999999989]]),
    document([[LIMIT - 1]]),
])
suite.add_many("04_structured", [
    document([list(range(1, 101))]),
    document([list(range(100, 0, -1))]),
    document([[42] * 100]),
    document([[6, 12, 18, 24], [6, 12, 18, 24]]),
    document([[LIMIT, 1, LIMIT, 1, LIMIT]]),
])
suite.add_many("05_adversarial", [
    document([[P1 * P2] * 100]),
    document([[P1 * P3, P2 * P3]]),
    document([[P1 * P1]]),
    document([[2 ** 39]]),
    document([[2 ** 19 * 3 ** 6 * 5 ** 3]]),
])

suite.random_cases(lambda rng, count: document(
    [[rng.randint(1, LIMIT) for _ in range(rng.randint(1, 20))]
     for _ in range(rng.randint(1, 5))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [[a, b] for a in range(1, 5) for b in range(1, 5)]
    cases += [[a, b, c] for a in range(1, 3) for b in range(1, 3) for c in range(1, 3)]
    for index in range(0, len(cases), 8):
        yield f"g{index:03d}", document(cases[index:index + 8])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "large_primes", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n 1  2  3 \n",
    "2\r\n1\r\n6\r\n2\r\n10 15\r\n",
    " 1 \n 2 \n1000000000000  999999999989 \n",
])
suite.add_many("11_state", [
    document([[2, 4], [9, 25], [2, 4]]),
    document([[LIMIT], [1], [LIMIT]]),
])
suite.add_many("12_numeric", [
    document([[999999999989] * 2]),
    document([[2 ** 39, 3 ** 24]]),
    document([[999999999999, 1000000000000]]),
])
suite.add("13_long_run", "hundred_equal_cases", document([[999999999989] * 100] * 100))
suite.add("14_extreme", "mixed_maxima", document(
    [[LIMIT, 999999999989, 1, 2 ** 39, P1 * P2] * 20 for _ in range(100)]))
suite.add("15_envelope", "no_final_newline", "1\n3\n7 11 13", raw=True)
suite.add_many("15_envelope", [
    "1\n3\n7\t11\t13\n",
    "1\r\n3\r\n7 11 13\r\n",
    "1 \n3 \n7 11 13 \n",
])
suite.add("16_recursion", "power_chain", document([[2 ** 39] * 100]))
suite.skip("17_memory", "each value is at most 10^12, so the solver stores only a few hundred small prime values")
suite.skip("18_precision", "all values are integers below 10^12 and the solver uses exact 64-bit integer arithmetic")
suite.skip("19_collision", "the solver uses no hash container; prime divisors go into a vector that is sorted")
suite.add_many("20_heuristic_trap", [
    document([[561, 1105, 1729, 2465, 2821, 6601, 8911, 41041]]),
    document([[3215031751]]),
    document([[232250619601]]),
    document([[2047, 1373653, 25326001]]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
