#!/usr/bin/env python3
import heapq
import itertools
import math
import random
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

MAX_INDEX = 10 ** 18 - 1
MAX_DIFFERENCE = 10 ** 14 - 1
MAX_MODULUS = 10 ** 9 - 1
SAMPLE = """3
1 1 235813
0
3 21 1000
2 3 1 7 1
9 119 11
2 7 1 17 1
"""


def factorize(number):
    factors = []
    divisor = 2
    while divisor * divisor <= number:
        if number % divisor == 0:
            exponent = 0
            while number % divisor == 0:
                number //= divisor
                exponent += 1
            factors.append((divisor, exponent))
        divisor += 1
    if number > 1:
        factors.append((number, 1))
    return factors


def multiply_pair(left, right):
    return (left[0] * right[0] + 2 * left[1] * right[1],
            left[1] * right[0] + left[0] * right[1])


def prime_representation(prime):
    coefficient = 1
    while 2 * coefficient * coefficient <= 2 * prime + 4:
        upper = 2 * coefficient * coefficient + prime
        root = math.isqrt(upper)
        if root * root == upper:
            return root, coefficient
        lower = 2 * coefficient * coefficient - prime
        if lower > 0:
            root = math.isqrt(lower)
            if root * root == lower:
                return root, coefficient
        coefficient += 1
    raise ValueError(prime)


def orbit_bases(factors, difference):
    choices = [(1, 1)]
    for prime, exponent in factors:
        if prime == 2:
            for _ in range(2 * exponent):
                choices = [multiply_pair(base, (0, 1)) for base in choices]
        elif prime % 8 in (3, 5):
            for _ in range(exponent):
                choices = [multiply_pair(base, (prime, 0)) for base in choices]
        else:
            first, second = prime_representation(prime)
            positive = [(1, 0)]
            negative = [(1, 0)]
            for _ in range(2 * exponent):
                positive.append(multiply_pair(positive[-1], (first, second)))
                negative.append(multiply_pair(negative[-1], (first, -second)))
            expanded = []
            for base in choices:
                for split in range(2 * exponent + 1):
                    part = multiply_pair(base, positive[split])
                    expanded.append(multiply_pair(part, negative[2 * exponent - split]))
            choices = expanded
    bases = []
    for choice in choices:
        for sign in (1, -1):
            real, imaginary = sign * choice[0], sign * choice[1]
            found = False
            for _ in range(300):
                if real > difference and imaginary > 0:
                    found = True
                    break
                real, imaginary = 3 * real + 4 * imaginary, 2 * real + 3 * imaginary
            if not found:
                continue
            for _ in range(300):
                previous_real = 3 * real - 4 * imaginary
                previous_imaginary = 3 * imaginary - 2 * real
                if previous_real > difference and previous_imaginary > 0:
                    real, imaginary = previous_real, previous_imaginary
                else:
                    break
            if (real, imaginary) not in bases:
                bases.append((real, imaginary))
    bases.sort(key=lambda pair: pair[1])
    return bases


def next_pair(pair):
    return (3 * pair[0] + 4 * pair[1], 2 * pair[0] + 3 * pair[1])


@lru_cache(maxsize=4096)
def prepare(difference, factor_key):
    factors = list(factor_key)
    bases = orbit_bases(factors, difference)
    orbit_count = len(bases)
    term_count = max(40 * orbit_count, 400)
    heap = [(base[1], base[0], index) for index, base in enumerate(bases)]
    heapq.heapify(heap)
    terms = []
    for _ in range(term_count):
        imaginary, real, index = heapq.heappop(heap)
        terms.append((real, imaginary))
        next_real, next_imaginary = next_pair((real, imaginary))
        heapq.heappush(heap, (next_imaginary, next_real, index))
    start_index = 0
    for position in range(term_count - orbit_count):
        if terms[position + orbit_count] != next_pair(terms[position]):
            start_index = position + 1
    return tuple(terms), start_index, orbit_count


def matrix_multiply(first, second, modulus):
    return [[(first[0][0] * second[0][0] + first[0][1] * second[1][0]) % modulus,
             (first[0][0] * second[0][1] + first[0][1] * second[1][1]) % modulus],
            [(first[1][0] * second[0][0] + first[1][1] * second[1][0]) % modulus,
             (first[1][0] * second[0][1] + first[1][1] * second[1][1]) % modulus]]


def matrix_power(base, exponent, modulus):
    result = [[1, 0], [0, 1]]
    while exponent > 0:
        if exponent & 1:
            result = matrix_multiply(result, base, modulus)
        base = matrix_multiply(base, base, modulus)
        exponent >>= 1
    return result


def one_difference_term(index, modulus):
    power = matrix_power([[3, 4], [2, 3]], index - 1, 2 * modulus)
    real = (power[0][0] * 7 + power[0][1] * 5) % (2 * modulus)
    imaginary = (power[1][0] * 7 + power[1][1] * 5) % (2 * modulus)
    first_leg = ((real - 1) % (2 * modulus)) // 2
    return first_leg % modulus, (first_leg + 1) % modulus, imaginary % modulus


def oracle_case(index, difference, modulus, factors):
    factor_key = tuple((int(prime), int(exponent)) for prime, exponent in factors)
    product = 1
    for prime, exponent in factor_key:
        product *= prime ** exponent
    if product != difference:
        raise ValueError("factorization does not match the difference")
    if difference == 1:
        return one_difference_term(index, modulus)
    terms, start_index, orbit_count = prepare(difference, factor_key)
    term_count = len(terms)
    target_index = index - 1
    double_modulus = 2 * modulus
    if target_index < term_count:
        real, imaginary = terms[target_index]
        real_modulus = real % double_modulus
        imaginary_modulus = imaginary % modulus
    else:
        offset = (target_index - start_index) % orbit_count
        block = (target_index - start_index) // orbit_count
        real, imaginary = terms[start_index + offset]
        power = matrix_power([[3, 4], [2, 3]], block, double_modulus)
        real_modulus = (power[0][0] * (real % double_modulus)
                        + power[0][1] * (imaginary % double_modulus)) % double_modulus
        imaginary_modulus = (power[1][0] * (real % double_modulus)
                             + power[1][1] * (imaginary % double_modulus)) % modulus
    first_leg = ((real_modulus - difference) % double_modulus) // 2
    return first_mod(first_leg, modulus), (first_leg + difference) % modulus, imaginary_modulus


def first_mod(value, modulus):
    return value % modulus


def oracle(text):
    tokens = [int(value) for value in text.split()]
    cursor = 0
    case_count = tokens[cursor]
    cursor += 1
    answers = []
    for _ in range(case_count):
        index = tokens[cursor]
        difference = tokens[cursor + 1]
        modulus = tokens[cursor + 2]
        factor_count = tokens[cursor + 3]
        cursor += 4
        factors = []
        for _ in range(factor_count):
            factors.append((tokens[cursor], tokens[cursor + 1]))
            cursor += 2
        if difference != 1:
            assert factorize(difference) == factors
        answer = oracle_case(index, difference, modulus, factors)
        answers.append(f"{answer[0]} {answer[1]} {answer[2]}")
    return "\n".join(answers) + "\n"


def render(cases):
    lines = [str(len(cases))]
    for index, difference, modulus in cases:
        factors = factorize(difference)
        lines.append(f"{index} {difference} {modulus}")
        lines.append(str(len(factors)) + " "
                     + " ".join(f"{prime} {exponent}" for prime, exponent in factors))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "3 4 5\n63 84 105\n5 3 1\n"
assert oracle("1\n1 7 1000\n1 7 1\n") == "5 12 13\n"
assert oracle("1\n6 21 1000\n2 3 1 7 1\n") == "420 441 609\n"
assert oracle("1\n1 1 100\n0\n") == "3 4 5\n"
assert factorize(119) == [(7, 1), (17, 1)]

d1_rng = random.Random(13001)
max_input_cases = []
for _ in range(10000):
    index = d1_rng.randint(1, MAX_INDEX)
    modulus = d1_rng.randint(2, MAX_MODULUS)
    max_input_cases.append((index, 1, modulus))
max_input_text = render(max_input_cases)
max_input_answers = oracle(max_input_text)

max_output_cases = []
for _ in range(10000):
    index = d1_rng.randint(1, MAX_INDEX)
    modulus = d1_rng.randint(2, MAX_MODULUS)
    max_output_cases.append((index, 2, modulus))
max_output_text = render(max_output_cases)
max_output_answers = oracle(max_output_text)

suite = Suite("DELTACA2", oracle, ROOT, level=2,
              max_input_bytes=len(max_input_text.encode()),
              max_output_bytes=len(max_output_answers.encode()))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    render([(2, 1, 2)]),
    render([(2, 1, 3)]),
    render([(1, 7, 1000)]),
    render([(1, 2, 2)]),
    render([(4, 3, 7)]),
])
suite.add_many("03_boundary", [
    render([(3, 1, 2)]),
    render([(MAX_INDEX, 1, MAX_MODULUS)]),
    render([(1, MAX_DIFFERENCE, 2)]),
    render([(MAX_INDEX, MAX_DIFFERENCE, MAX_MODULUS)]),
    render([(1, 99999999999973, 999999999)]),
])
suite.add_many("04_structured", [
    render([(1, 2 ** 10, 1000), (5, 2 ** 10, 1000), (50, 2 ** 10, 1000)]),
    render([(1, 30030, 1000000000), (7, 30030, 1000000000), (21, 30030, 999999937)]),
    render([(1, 255255, 1000), (9, 255255, 1000), (81, 255255, 1000)]),
    render([(1000, 1234567, 999999937)]),
])
suite.add_many("05_adversarial", [
    render([(10, 510510, 1000000000)]),
    render([(40, 79373, 1000000000)]),
    render([(100, 999983, 1000000000)]),
    render([(1000, 30030, 999999999)]),
])
suite.random_cases(
    lambda rng, per_seed: render([
        (rng.randint(1, 200), rng.choice([1, 2, 3, 7, 21, 35, 119, 221, 30030]),
         rng.randint(2, MAX_MODULUS))
        for _ in range(max(1, per_seed // 50))]),
    seeds=32, per_seed=200)


def exhaustive_blocks():
    counter = 0
    for difference in range(1, 11):
        for index in range(1, 6):
            yield f"d{counter:03d}", render([(index, difference, 97)])
            counter += 1


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_thousand_cases", max_input_text,
          expected=max_input_answers)
suite.add("09_max_output", "ten_thousand_answers", max_output_text,
          expected=max_output_answers)

format_rng = random.Random(13002)
format_cases = [(7, 21, 1000), (5, 119, 11)]
format_text = render(format_cases)
format_answer = oracle(format_text)
suite.add("10_format", "extra_spaces", format_text.replace(" ", "   "),
          expected=format_answer)
suite.add("10_format", "blank_lines", format_text.replace("\n", "\n\n"),
          expected=format_answer)
suite.add("10_format", "crlf", format_text.replace("\n", "\r\n"),
          expected=format_answer)
suite.add("10_format", "tabs", format_text.replace(" ", "\t"),
          expected=format_answer)
suite.add("10_format", "leading_zeros",
          "0002\n0007 00021 0001000\n0002 0003 0001 0007 0001\n"
          "0005 00119 00011\n0002 0007 0001 0017 0001\n", raw=True,
          expected=format_answer)

state_rng = random.Random(13003)
state_case = (13, 119, 999999937)
state_answer = oracle(render([state_case]))
suite.add("11_state", "repeated_cases",
          render([state_case] * 4 + [(1, 1, 1000)] + [state_case] * 3),
          expected=state_answer * 4 + oracle(render([(1, 1, 1000)]))
                   + state_answer * 3)

suite.add_many("12_numeric", [
    render([(MAX_INDEX, 1, 2)]),
    render([(MAX_INDEX, 2, 999999999)]),
    render([(MAX_INDEX, 30030, 1000000000)]),
    render([(999999999999999999, 99999999999973, 999999999)]),
])

long_cases = []
for _ in range(3000):
    long_cases.append((d1_rng.randint(1, MAX_INDEX), 1, d1_rng.randint(2, MAX_MODULUS)))
long_text = render(long_cases)
suite.add("13_long_run", "three_thousand_cases", long_text,
          expected=oracle(long_text))

extreme_rng = random.Random(13004)
extreme_cases = []
for index in range(800):
    difference = extreme_rng.choice([1, 2, 3, 30030, 255255, 79373, 1234567])
    extreme_cases.append((extreme_rng.randint(1, MAX_INDEX), difference,
                          extreme_rng.randint(2, MAX_MODULUS)))
extreme_text = render(extreme_cases)
suite.add("14_extreme", "mixed_maximums", extreme_text,
          expected=oracle(extreme_text))

envelope_case = (9, 119, 11)
envelope_text = render([envelope_case])
envelope_answer = oracle(envelope_text)
suite.add("15_envelope", "no_newline", envelope_text.rstrip("\n"), raw=True,
          expected=envelope_answer)
suite.add("15_envelope", "blank_only", "\n\n" + envelope_text + "\n\n", raw=True,
          expected=envelope_answer)

suite.add("17_memory", "many_orbits",
          render([(MAX_INDEX, 79373, MAX_MODULUS)]),
          expected=oracle(render([(MAX_INDEX, 79373, MAX_MODULUS)])))

suite.skip("16_recursion", "The orbit merge and matrix power are iterative; the statement has no recursive structure.")
suite.skip("18_precision", "All values are exact integers modulo the requested modulus; the statement has no floating-point data.")
suite.skip("19_collision", "Orbit bases are compared as exact integer pairs, never through a hash table, so no key set collides.")
suite.skip("20_heuristic_trap", "The nth term is selected by an exact periodic merge and matrix power, with no greedy shortcut.")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
