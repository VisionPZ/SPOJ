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

try:
    import numpy as np
except ImportError:
    np = None

CODE = "PIBO2"
MODULUS = 1111111111
PRIMES = (11, 41, 271, 9091)
MAX_INPUT_BYTES = 110028
MAX_OUTPUT_BYTES = 11


def factorials(prime):
    fact = [1] * prime
    for value in range(1, prime):
        fact[value] = fact[value - 1] * value % prime
    inverse = [1] * prime
    inverse[prime - 1] = pow(fact[prime - 1], prime - 2, prime)
    for value in range(prime - 1, 0, -1):
        inverse[value - 1] = inverse[value] * value % prime
    return fact, inverse


FACTORIALS = {prime: factorials(prime) for prime in PRIMES}


def small_binomial(above, below, prime):
    if below < 0 or below > above:
        return 0
    fact, inverse = FACTORIALS[prime]
    return fact[above] * inverse[below] % prime * inverse[above - below] % prime


def lucas(above, below, prime):
    result = 1
    while above or below:
        above_digit = above % prime
        below_digit = below % prime
        if below_digit > above_digit:
            return 0
        result = result * small_binomial(above_digit, below_digit, prime) % prime
        above //= prime
        below //= prime
    return result


def reduce_y(coefficients, prime):
    low = 0
    high = 0
    for value in reversed(coefficients):
        low, high = (high + value) % prime, (low - high) % prime
    return low, high


def multiply_y(first, second, prime):
    first_low, first_high = first
    second_low, second_high = second
    return ((first_low * second_low + first_high * second_high) % prime,
            (first_low * second_high + first_high * second_low -
             first_high * second_high) % prime)


def power_y(exponent, prime):
    result = (1, 0)
    base = (0, 1)
    while exponent > 0:
        if exponent & 1:
            result = multiply_y(result, base, prime)
        base = multiply_y(base, base, prime)
        exponent >>= 1
    return result


def fibonacci_mod(index_value, prime):
    if index_value == 0:
        return 0, 1
    earlier, later = fibonacci_mod(index_value >> 1, prime)
    doubled = earlier * ((2 * later - earlier) % prime) % prime
    squared = (earlier * earlier + later * later) % prime
    if index_value & 1:
        return squared, (doubled + squared) % prime
    return doubled, squared


def crt(residues):
    value = 0
    product = 1
    for residue, prime in zip(residues, PRIMES):
        inverse = pow(product % prime, prime - 2, prime)
        step = (residue - value) % prime * inverse % prime
        value += product * step
        product *= prime
    return value % MODULUS


def evaluate_polynomial(coefficients, argument):
    value = 0
    argument %= MODULUS
    for coefficient in reversed(coefficients):
        value = (value * argument + coefficient) % MODULUS
    return value


def sequence_values(coefficients):
    degree = len(coefficients) - 1
    count = degree + 3
    if np is not None and degree >= 64:
        points = np.arange(2, count, dtype=np.int64)
        values = np.zeros(points.shape, dtype=np.int64)
        for coefficient in reversed(coefficients):
            values = (values * points + coefficient) % MODULUS
        polynomial = [0, 0] + [int(value) for value in values]
    else:
        polynomial = [0, 0] + [evaluate_polynomial(coefficients, index)
                               for index in range(2, count)]
    sequence = [0] * count
    sequence[0] = 1
    sequence[1] = 1
    for index in range(2, count):
        sequence[index] = (sequence[index - 1] + sequence[index - 2] +
                           polynomial[index]) % MODULUS
    return sequence


def difference_edge(row):
    if np is not None and len(row) >= 4096:
        values = np.asarray(row, dtype=np.int64)
        result = np.zeros(len(row), dtype=np.int64)
        for order in range(len(row)):
            result[order] = values[0]
            if values.size == 1:
                break
            values = (values[1:] - values[:-1]) % MODULUS
        return [int(value) for value in result]
    result = []
    values = list(row)
    while True:
        result.append(values[0])
        if len(values) == 1:
            break
        values = [(values[index + 1] - values[index]) % MODULUS
                  for index in range(len(values) - 1)]
    return result


def oracle(text):
    tokens = [int(token) for token in text.split()]
    target = tokens[0]
    degree = tokens[1]
    coefficients = tokens[2:2 + degree + 1]
    sequence = sequence_values(coefficients)
    edges = difference_edge(sequence)
    residues = []
    for prime in PRIMES:
        sequence_mod = [value % prime for value in sequence]
        edge_mod = [value % prime for value in edges]
        binomials = [lucas(target, order, prime) for order in range(degree + 1)]
        homogeneous_part = 0
        for order in range(degree + 1):
            homogeneous_part = (homogeneous_part + binomials[order] * edge_mod[order]) % prime
        quotient = reduce_y(binomials, prime)
        earlier = 1 if target == 0 else fibonacci_mod(target - 1, prime)[0] % prime
        later = fibonacci_mod(target, prime)[0] % prime
        homogeneous_quotient = ((earlier + later) % prime, later)
        difference = ((homogeneous_quotient[0] - quotient[0]) % prime,
                      (homogeneous_quotient[1] - quotient[1]) % prime)
        group_order = prime * prime - 1
        inverse = power_y((group_order - (degree + 1) % group_order) % group_order, prime)
        correction = multiply_y(difference, inverse, prime)
        residue = (homogeneous_part +
                   correction[0] * edge_mod[degree + 1] +
                   correction[1] * edge_mod[degree + 2]) % prime
        residues.append(residue)
    return str(crt(residues)) + "\n"


def brute(text):
    tokens = [int(token) for token in text.split()]
    target = tokens[0]
    degree = tokens[1]
    coefficients = tokens[2:2 + degree + 1]
    if target == 0:
        return 1
    previous, current = 1, 1
    for index in range(2, target + 1):
        previous, current = current, (current + previous +
                                      evaluate_polynomial(coefficients, index)) % MODULUS
    return current


def case_text(target, coefficients):
    return f"{target} {len(coefficients) - 1}\n" + " ".join(map(str, coefficients)) + "\n"


def max_coefficients(degree, value=MODULUS - 1):
    return [value] * (degree + 1)


for target, degree, coefficients in [(10, 0, [0]), (10, 0, [1]), (100, 1, [1, 1]),
                                     (0, 0, [7]), (20, 2, [2, 3, 4]),
                                     (60, 3, [1, 2, 3, 4])]:
    text = case_text(target, coefficients)
    assert oracle(text) == str(brute(text)) + "\n"
    assert brute(text) == int(oracle(text))

assert oracle("10 0\n0\n") == "89\n"
assert oracle("10 0\n1\n") == "177\n"
assert oracle("100 1\n1 1\n") == "343742333\n"

suite = Suite(CODE, oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES)

suite.sample("10 0\n0\n")

suite.add_many("02_tiny", [
    case_text(0, [0]),
    case_text(1, [0]),
    case_text(2, [0]),
    case_text(0, [1]),
    case_text(2, [1]),
    case_text(3, [MODULUS - 1]),
])

suite.add_many("03_boundary", [
    case_text(1000000000, [0]),
    case_text(1000000000, [0, 1]),
    case_text(1000000000, [0] * 10000 + [1]),
    case_text(0, [0] * 10000 + [1]),
    case_text(1000000000, max_coefficients(9999)),
    case_text(1, [MODULUS - 1]),
])

suite.add_many("04_structured", [
    case_text(123456789, [1] * 1001),
    case_text(987654321, max_coefficients(1000)),
    case_text(555555555, [1 if index % 2 == 0 else 0 for index in range(1001)]),
    case_text(314159265, [index + 1 for index in range(1001)]),
    case_text(271828182, [1001 - index for index in range(1001)]),
])

suite.add_many("05_adversarial", [
    case_text(1000000000, [1] * 10001),
    case_text(0, [1] * 10001),
    case_text(999999999, max_coefficients(10000)),
    case_text(999999999, [1 if index % 2 == 0 else MODULUS - 2 for index in range(10000)]),
])


def random_block(rng, count):
    degree = count
    coefficients = [rng.randrange(1, MODULUS) for _ in range(degree + 1)]
    return case_text(rng.randrange(0, 1000000001), coefficients)


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_blocks():
    for target in range(6, 11):
        for degree in range(2):
            for first in range(3):
                if degree == 0:
                    text = case_text(target, [first])
                    if text != "10 0\n0\n":
                        yield f"n{target}d0c{first}", text
                else:
                    for second in range(1, 3):
                        yield f"n{target}d1c{first}{second}", case_text(target, [first, second])


suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "dense", case_text(1000000000, max_coefficients(10000)))

output_case = None
for candidate in range(1, 400):
    coefficients = [candidate * 7919 % MODULUS or 1]
    answer = int(oracle(case_text(999999937, coefficients)))
    if answer >= 1000000000:
        output_case = (999999937, coefficients)
        break
assert output_case is not None
suite.add("09_max_output", "ten_digits", case_text(*output_case))

for label, text in [
    ("blank", "10 0\n\n0\n"),
    ("spaces", "  10   0  \n  0  \n"),
    ("tab", "10\t0\n0\n"),
    ("crlf", "10 0\r\n0\r\n"),
    ("around", "\n\n10 0\n0\n\n\n"),
]:
    suite.add("10_format", label, text, raw=True)

suite.add_many("11_state", [
    case_text(123456789, ([1, 2, 3] * 134)[:400]),
    case_text(987654321, ([MODULUS - 1, 0] * 200)[:400]),
    case_text(424242424, [7] * 301),
])

suite.add_many("12_numeric", [
    case_text(1000000000, [MODULUS - 1]),
    case_text(1000000000, [MODULUS - 1, MODULUS - 1]),
    case_text(1000000000, max_coefficients(50)),
    case_text(1000000000, [0] * 10000 + [MODULUS - 1]),
])

suite.add("13_long_run", "random_dense",
         case_text(1000000000, [(index * 2654435761 + 1234567) % MODULUS or 1
                                for index in range(10001)]))
suite.add("14_extreme", "all_nines", case_text(1000000000, [999999999] * 10001))
for label, text in [
    ("no_newline", "10 0\n0"),
    ("leading_zeros", "0000000010 0000\n0000000000\n"),
    ("trailing_spaces", "10 0\n0   "),
    ("crlf_no_newline", "10 0\r\n0"),
]:
    suite.add("15_envelope", label, text, raw=True)

suite.add("17_memory", "max_table", case_text(1, [0] * 10000 + [1]))

suite.skip("16_recursion",
           "The statement fixes one closed-form index and the solution keeps flat arrays; no recursive data structure appears.")
suite.skip("18_precision",
           "All arithmetic is exact integer modulo 1111111111; the statement has no floating-point value or rounding rule.")
suite.skip("19_collision",
           "The solution scans a flat coefficient array with no hash container, so key clustering cannot change the runtime.")
suite.skip("20_heuristic_trap",
           "The method is an exact characteristic-polynomial identity with no greedy or approximate choice to trap.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
