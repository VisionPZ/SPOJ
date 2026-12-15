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

MOD = 1000000007
SIEVE_LIMIT = 44722
HIGHLY_COMPOSITE = 232792560
MAX_VALUE = 1999999973

SAMPLE = "2 \n1 2 \n3 \n1 3 9 \n4 \n1 2 3 6 \n"


def sieve(limit):
    flags = bytearray([1]) * (limit + 1)
    flags[0:2] = b"\x00\x00"
    for value in range(2, math.isqrt(limit) + 1):
        if flags[value]:
            start = value * value
            flags[start:limit + 1:value] = b"\x00" * (((limit - start) // value) + 1)
    return [value for value in range(2, limit + 1) if flags[value]]


PRIMES = sieve(SIEVE_LIMIT)


def is_prime(number):
    if number < 2:
        return False
    for prime in (2, 3, 5, 7):
        if number % prime == 0:
            return number == prime
    odd = number - 1
    shifts = 0
    while odd % 2 == 0:
        odd //= 2
        shifts += 1
    for witness in (2, 3, 5, 7):
        if witness >= number:
            continue
        current = pow(witness, odd, number)
        if current == 1 or current == number - 1:
            continue
        for _ in range(shifts - 1):
            current = current * current % number
            if current == number - 1:
                break
        else:
            return False
    return True


def descending_primes(high, count):
    found = []
    candidate = high - 1 if high % 2 == 0 else high
    while len(found) < count:
        if is_prime(candidate):
            found.append(candidate)
        candidate -= 2
    return found


LARGE_PRIMES = descending_primes(MAX_VALUE, 1800)


def totient(number):
    if number == 1:
        return 1
    if is_prime(number):
        return number - 1
    result = number
    rest = number
    for prime in PRIMES:
        if prime * prime > rest:
            break
        if rest % prime:
            continue
        result -= result // prime
        while rest % prime == 0:
            rest //= prime
    if rest > 1:
        result -= result // rest
    return result


def divisor_set(number):
    divisors = set()
    for value in range(1, math.isqrt(number) + 1):
        if number % value == 0:
            divisors.add(value)
            divisors.add(number // value)
    return sorted(divisors)


def closure(values):
    result = set()
    for value in values:
        result.update(divisor_set(value))
    return sorted(result)


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    while position < len(tokens):
        count = int(tokens[position])
        position += 1
        product = 1
        for offset in range(count):
            product = product * totient(int(tokens[position + offset])) % MOD
        position += count
        lines.append(str(product))
    return "\n".join(lines) + "\n"


def determinant(matrix):
    size = len(matrix)
    data = [row[:] for row in matrix]
    sign = 1
    previous = 1
    for column in range(size - 1):
        pivot = None
        for row in range(column, size):
            if data[row][column]:
                pivot = row
                break
        if pivot is None:
            return 0
        if pivot != column:
            data[column], data[pivot] = data[pivot], data[column]
            sign = -sign
        for row in range(column + 1, size):
            for other in range(column + 1, size):
                data[row][other] = (data[row][other] * data[column][column]
                                    - data[row][column] * data[column][other]) // previous
        previous = data[column][column]
        for row in range(column + 1, size):
            data[row][column] = 0
    return sign * data[size - 1][size - 1]


for trial in range(200):
    generator = random.Random(9100 + trial)
    base = generator.choice([12, 18, 20, 24, 30, 36, 60, 72, 84, 90, 120, 180, 210, 360, 720])
    chosen = [value for value in divisor_set(base) if generator.random() < 0.6]
    values = closure(chosen) or [1]
    matrix = [[math.gcd(a, b) for b in values] for a in values]
    expected = 1
    for value in values:
        expected = expected * totient(value) % MOD
    assert determinant(matrix) % MOD == expected, values


assert oracle(SAMPLE) == "1\n12\n4\n"


def document(cases):
    text = ""
    for values in cases:
        text += f"{len(values)}\n" + " ".join(map(str, values)) + "\n"
    return text


BIG_SET = divisor_set(HIGHLY_COMPOSITE)
assert len(BIG_SET) == 960

MAX_INPUT = document([sorted(set(BIG_SET) | {LARGE_PRIMES[index]}) for index in range(60)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[1, LARGE_PRIMES[index]] for index in range(600)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("MSE08H", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[1]]),
    document([[1, 2]]),
    document([[1, 2, 4]]),
    document([[1, 3, 9]]),
])
suite.add_many("03_boundary", [
    document([BIG_SET]),
    document([[1, MAX_VALUE]]),
    document([divisor_set(1073741824)]),
    document([[1, 999999937]]),
])
suite.add_many("04_structured", [
    document([BIG_SET[::-1]]),
    document([divisor_set(720720)]),
    document([divisor_set(536870912)]),
    document([divisor_set(999999999)]),
])
TRAP = [prime for prime in descending_primes(45000, 40) if prime < 45000]
TRAP_PAIR = None
for first in TRAP:
    for second in TRAP:
        if first != second and first * second < 2000000000:
            TRAP_PAIR = (first, second)
            break
    if TRAP_PAIR:
        break
assert TRAP_PAIR
suite.add_many("05_adversarial", [
    document([[1] + LARGE_PRIMES[60:60 + 998]]),
    document([[1, MAX_VALUE - 1]]),
])


def random_document(generator, count):
    cases = []
    for _ in range(generator.randint(2, min(5, count))):
        values = divisor_set(generator.randint(2, 100000000))
        if generator.random() < 0.25:
            values = sorted(set(values) | {LARGE_PRIMES[generator.randrange(len(LARGE_PRIMES))]})
        assert len(values) <= 999
        cases.append(values)
    return document(cases)


suite.random_cases(random_document, seeds=32, per_seed=20)


def exhaustive_blocks():
    divisors = divisor_set(60)
    subsets = []
    for mask in range(1, 1 << len(divisors)):
        chosen = {divisors[index] for index in range(len(divisors)) if mask >> index & 1}
        if all(divisor in chosen for value in chosen for divisor in divisor_set(value)):
            subsets.append(sorted(chosen))
    for index in range(0, len(subsets), 8):
        yield f"g{index:03d}", document(subsets[index:index + 8])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "sixty_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "six_hundred_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 1  2 \n",
    "2\r\n1 2\r\n",
    "\t2\t1\t2\t\n",
])
suite.add_many("11_state", [
    document([[1, 2], [1, 2]]),
    document([[1, 2], [2, 1]]),
])
suite.add_many("12_numeric", [
    document([[1, 1000000007]]),
    document([[1, 1000000009]]),
    document([[1, 2, 1000000007]]),
])
suite.add("13_long_run", "hundred_max_cases", document([BIG_SET] * 100))
suite.add("14_extreme", "combined_maxima", document([sorted(set(BIG_SET) | {MAX_VALUE})]))
suite.add("15_envelope", "no_final_newline", "2\n1 2", raw=True)
suite.add_many("15_envelope", [
    ("tabs_between", "3\n1\t2\t4\n", ""),
    ("leading_zeros", "3\n01 002 004\n", ""),
])
suite.skip("16_recursion", "the algorithm is fully iterative, with no recursive call")
suite.skip("17_memory", "the only allocation is a 44722-entry sieve and its primes")
suite.add("18_precision", "long_chain", document([[1, 1000000007]] * 300))
suite.skip("19_collision", "no hashing or keyed container is used in this arithmetic")
suite.add("20_heuristic_trap", "semiprime_pair",
          document([[1, TRAP_PAIR[0], TRAP_PAIR[1], TRAP_PAIR[0] * TRAP_PAIR[1]]]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
