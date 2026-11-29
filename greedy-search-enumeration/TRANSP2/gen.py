#!/usr/bin/env python3
import random
from math import gcd
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MODULUS = 1000003
TOP = 1000000
STATE = {}


def build_tables():
    phi = list(range(TOP + 1))
    spf = [0] * (TOP + 1)
    for candidate in range(2, TOP + 1):
        if spf[candidate] == 0:
            spf[candidate] = candidate
            phi[candidate] = candidate - 1
            for multiple in range(2 * candidate, TOP + 1, candidate):
                if spf[multiple] == 0:
                    spf[multiple] = candidate
                phi[multiple] = phi[multiple] // candidate * (candidate - 1)
    powers = [1] * (TOP + 1)
    for exponent in range(1, TOP + 1):
        powers[exponent] = powers[exponent - 1] * 2 % MODULUS
    inverses = [0] * (TOP + 1)
    inverses[1] = 1
    for value in range(2, TOP + 1):
        inverses[value] = MODULUS - (MODULUS // value) * \
            inverses[MODULUS % value] % MODULUS
    STATE["phi"] = phi
    STATE["spf"] = spf
    STATE["powers"] = powers
    STATE["inverses"] = inverses


def divisors_of(number, spf):
    result = [1]
    remainder = number
    while remainder > 1:
        factor = spf[remainder]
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


def oracle(text):
    if not STATE:
        build_tables()
    phi = STATE["phi"]
    spf = STATE["spf"]
    powers = STATE["powers"]
    inverses = STATE["inverses"]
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
        total = 0
        for divisor in divisors_of(order, spf):
            total = (total + phi[divisor] * powers[exponent_sum // divisor]) % MODULUS
        cycles = total * inverses[order] % MODULUS
        answers.append(str((powers[exponent_sum] - cycles) % MODULUS))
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


build_tables()
assert oracle("3\n1 1\n2 2\n5 7\n") == "1\n6\n3744\n"
assert oracle("1\n0 0\n").strip() == "0"
assert oracle("1\n0 1000000\n").strip() == "0"
for first in range(7):
    for second in range(7):
        if first + second <= 10:
            assert int(oracle(f"1\n{first} {second}\n")) == \
                brute_swaps(first, second)

(ROOT / "in").mkdir(exist_ok=True)
(ROOT / "out").mkdir(exist_ok=True)

write("1_sample", [(1, 1), (2, 2), (5, 7)])
write("2_edges", [(0, 0), (0, 1), (1, 0), (0, 1000000),
                  (1000000, 0), (1, 999999), (500000, 500000)])
write("3_wide", [(500000, 500000), (1, 999999), (999999, 1),
                 (246813, 246813), (800000, 200000), (1000000, 0)])

random.seed(20261129)


def random_pair():
    exponent_sum = random.randint(0, TOP)
    row_exponent = random.randint(0, exponent_sum)
    return row_exponent, exponent_sum - row_exponent


write("4_random", [random_pair() for _ in range(80000)])
write("5_io", [random_pair() for _ in range(120000)])

stress = [random_pair() for _ in range(400000)]
Path("/tmp/TRANSP2_big.txt").write_text(
    str(len(stress)) + "\n" + "".join(
        f"{first} {second}\n" for first, second in stress))
