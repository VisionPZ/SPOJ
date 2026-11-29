#!/usr/bin/env python3
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LIMIT = 1000000
STEP = 108


def build_number_theory_tables():
    smallest_factor = list(range(LIMIT + 1))
    for factor in range(2, 1001):
        if smallest_factor[factor] == factor:
            for multiple in range(factor * factor, LIMIT + 1, factor):
                if smallest_factor[multiple] == multiple:
                    smallest_factor[multiple] = factor
    divisor_counts = [1] * (LIMIT + 1)
    for number in range(2, LIMIT + 1):
        remainder = number
        count = 1
        while remainder > 1:
            factor = smallest_factor[remainder]
            exponent = 0
            while remainder % factor == 0:
                remainder //= factor
                exponent += 1
            count *= exponent + 1
        divisor_counts[number] = count
    return smallest_factor, divisor_counts


def divisors_of(number, smallest_factor):
    result = [1]
    remainder = number
    while remainder > 1:
        factor = smallest_factor[remainder]
        exponent = 0
        while remainder % factor == 0:
            remainder //= factor
            exponent += 1
        old_length = len(result)
        multiplier = 1
        for _ in range(exponent):
            multiplier *= factor
            for index in range(old_length):
                result.append(result[index] * multiplier)
    return result


def oracle(_input_text):
    smallest_factor, divisor_counts = build_number_theory_tables()
    accepted = []
    for number in range(1, LIMIT + 1):
        total = divisor_counts[number]
        if total <= 3:
            continue
        if all(total % divisor_counts[divisor] == 0
               for divisor in divisors_of(number, smallest_factor)):
            accepted.append(number)
    return "".join(f"{number}\n" for number in accepted[STEP - 1::STEP])


def independent_small_check():
    accepted = []
    for number in range(1, 3001):
        square_free = True
        distinct = 0
        factor = 2
        remainder = number
        while factor * factor <= remainder:
            if remainder % factor == 0:
                distinct += 1
                if remainder % (factor * factor) == 0:
                    square_free = False
                while remainder % factor == 0:
                    remainder //= factor
            factor += 1
        if remainder > 1:
            distinct += 1
        if square_free and distinct >= 2:
            accepted.append(number)
    smallest_factor, divisor_counts = build_number_theory_tables()
    verified = []
    for number in range(1, 3001):
        total = divisor_counts[number]
        if total > 3 and all(total % divisor_counts[divisor] == 0
                             for divisor in divisors_of(number, smallest_factor)):
            verified.append(number)
    assert accepted == verified


independent_small_check()
RESULT = oracle("")
assert RESULT.startswith("267\n511\n753\n985\n1214\n1435\n")
assert RESULT.endswith("998986\n999186\n999386\n999579\n999781\n999977\n")
assert RESULT.count("\n") == 4902
assert RESULT.split("\n")[0] == "267"

(ROOT / "in").mkdir(exist_ok=True)
(ROOT / "out").mkdir(exist_ok=True)
for name in ("1_sample", "2_edges", "3_wide", "4_random", "5_io"):
    (ROOT / "in" / f"{name}.txt").write_text("")
    (ROOT / "out" / f"{name}.out").write_text(RESULT)
