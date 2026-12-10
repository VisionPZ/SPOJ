#!/usr/bin/env python3
import random
from math import gcd
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MODULUS = 1000003


def phi_value(number):
    result = number
    factor = 2
    while factor * factor <= number:
        if number % factor == 0:
            while number % factor == 0:
                number //= factor
            result = result // factor * (factor - 1)
        factor += 1
    if number > 1:
        result = result // number * (number - 1)
    return result


def divisors_of(number):
    result = []
    for candidate in range(1, int(number ** 0.5) + 1):
        if number % candidate == 0:
            result.append(candidate)
            paired = number // candidate
            if paired != candidate:
                result.append(paired)
    return result


def oracle(text):
    tokens = text.split()
    cursor = 0
    case_count = int(tokens[cursor])
    cursor += 1
    answers = []
    for _ in range(case_count):
        row_exponent = int(tokens[cursor])
        column_exponent = int(tokens[cursor + 1])
        cursor += 2
        exponent_sum = row_exponent + column_exponent
        if exponent_sum == 0:
            answers.append("0")
            continue
        step = gcd(row_exponent, exponent_sum)
        order = exponent_sum // step
        total = sum(phi_value(divisor) * pow(2, exponent_sum // divisor)
                    for divisor in divisors_of(order))
        cycles = total // order
        answers.append(str((pow(2, exponent_sum) - cycles) % MODULUS))
    return "\n".join(answers) + "\n"


def brute_swaps(row_exponent, column_exponent):
    exponent_sum = row_exponent + column_exponent
    cell_count = 1 << exponent_sum
    permutation = [0] * cell_count
    for index in range(cell_count):
        row = index >> column_exponent
        column = index & ((1 << column_exponent) - 1)
        permutation[index] = (column << row_exponent) | row
    visited = [False] * cell_count
    cycles = 0
    for index in range(cell_count):
        if not visited[index]:
            cycles += 1
            current = index
            while not visited[current]:
                visited[current] = True
                current = permutation[current]
    return cell_count - cycles


def write(name, cases):
    input_text = str(len(cases)) + "\n" + "".join(
        f"{first} {second}\n" for first, second in cases)
    (ROOT / "in" / f"{name}.txt").write_text(input_text)
    (ROOT / "out" / f"{name}.out").write_text(oracle(input_text))


assert oracle("3\n1 1\n2 2\n5 7\n") == "1\n6\n3744\n"
for first in range(7):
    for second in range(7):
        if first + second <= 10:
            text = f"1\n{first} {second}\n"
            assert int(oracle(text)) == brute_swaps(first, second)
assert oracle("1\n0 0\n").strip() == "0"
assert oracle("1\n0 5\n").strip() == "0"

(ROOT / "in").mkdir(exist_ok=True)
(ROOT / "out").mkdir(exist_ok=True)

write("1_sample", [(1, 1), (2, 2), (5, 7)])
write("2_edges", [(0, 0), (0, 1), (1, 0), (0, 500000), (500000, 0),
                  (1, 499999), (250000, 250000), (0, 2), (2, 0)])
write("3_wide", [(250000, 250000), (1, 499999), (499999, 1),
                 (123456, 123456), (300000, 200000), (500000, 0)])

random.seed(20261129)


def random_pair():
    exponent_sum = random.randint(0, 500000)
    row_exponent = random.randint(0, exponent_sum)
    return row_exponent, exponent_sum - row_exponent


write("4_random", [random_pair() for _ in range(100)])
write("5_io", [random_pair() for _ in range(100)])
