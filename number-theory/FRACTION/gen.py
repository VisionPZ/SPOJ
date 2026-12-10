#!/usr/bin/env python3
import random
from fractions import Fraction
from math import gcd
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def stern_brocot(order):
    yield (0, 1)
    stack = [("I", 0, 1, 1, 1)]
    while stack:
        item = stack.pop()
        if item[0] == "E":
            yield (item[1], item[2])
            continue
        _, left_num, left_den, right_num, right_den = item
        if left_den + right_den <= order:
            mid_num = left_num + right_num
            mid_den = left_den + right_den
            stack.append(("I", mid_num, mid_den, right_num, right_den))
            stack.append(("E", mid_num, mid_den))
            stack.append(("I", left_num, left_den, mid_num, mid_den))
    yield (1, 1)


def brute_sequence(order):
    values = []
    for denominator in range(1, order + 1):
        for numerator in range(0, denominator + 1):
            if gcd(numerator, denominator) == 1:
                values.append(Fraction(numerator, denominator))
    return [(value.numerator, value.denominator) for value in sorted(values)]


def sequence_size(order):
    phi = list(range(order + 1))
    for prime in range(2, order + 1):
        if phi[prime] == prime:
            for multiple in range(prime, order + 1, prime):
                phi[multiple] -= phi[multiple] // prime
    return 1 + sum(phi)


def oracle(text):
    tokens = text.split()
    cursor = 0
    case_count = int(tokens[cursor]); cursor += 1
    answers = []
    for _ in range(case_count):
        order = int(tokens[cursor]); cursor += 1
        query_count = int(tokens[cursor]); cursor += 1
        queries = [int(tokens[cursor + offset]) for offset in range(query_count)]
        cursor += query_count
        wanted = {}
        for slot, index in enumerate(queries):
            wanted.setdefault(index, []).append(slot)
        slot_answers = [""] * query_count
        rank = 0
        for numerator, denominator in stern_brocot(order):
            rank += 1
            slots = wanted.get(rank)
            if slots:
                answer = f"{numerator}/{denominator}"
                for slot in slots:
                    slot_answers[slot] = answer
        answers.extend(slot_answers)
    return "\n".join(answers) + "\n"


def write(name, cases):
    lines = [str(len(cases))]
    for order, queries in cases:
        lines.append(f"{order} {len(queries)}")
        lines.extend(str(index) for index in queries)
    input_text = "\n".join(lines) + "\n"
    (ROOT / "in" / f"{name}.txt").write_text(input_text)
    (ROOT / "out" / f"{name}.out").write_text(oracle(input_text))


SAMPLE_IN = "1\n5 4\n1\n3\n5\n8\n"
SAMPLE_OUT = "0/1\n1/4\n2/5\n2/3\n"

assert list(stern_brocot(5)) == brute_sequence(5)
assert list(stern_brocot(1)) == [(0, 1), (1, 1)]
assert list(stern_brocot(9)) == brute_sequence(9)
assert oracle(SAMPLE_IN) == SAMPLE_OUT
assert sequence_size(5) == len(brute_sequence(5))

(ROOT / "in").mkdir(exist_ok=True)
(ROOT / "out").mkdir(exist_ok=True)
(ROOT / "in" / "1_sample.txt").write_text(SAMPLE_IN)
(ROOT / "out" / "1_sample.out").write_text(SAMPLE_OUT)

write("2_edges", [
    (1, [1, 2]),
    (2, [1, 2, 3]),
    (3, [1, 2, 3, 4, 5]),
    (5, [1, 2, 3, 5, 8, 10, 11]),
    (5000, [1, 2, 3, sequence_size(5000) - 1, sequence_size(5000)]),
])

rng = random.Random(20261129)
wide_order = 5000
wide_size = sequence_size(wide_order)
write("3_wide", [
    (wide_order, [1, 2, wide_size - 1, wide_size] +
     [rng.randint(1, wide_size) for _ in range(9996)]),
    (1, [1, 2]),
])

random_cases = []
for _ in range(6):
    order = rng.randint(1, 1200)
    limit = sequence_size(order)
    random_cases.append((order, [rng.randint(1, limit) for _ in range(1200)]))
write("4_random", random_cases)

io_cases = []
for case_index in range(15):
    order = 5000 if case_index < 5 else rng.randint(2000, 5000)
    limit = sequence_size(order)
    io_cases.append((order, [rng.randint(1, limit) for _ in range(10000)]))
write("5_io", io_cases)

print("generated", len(io_cases), "output cases")
