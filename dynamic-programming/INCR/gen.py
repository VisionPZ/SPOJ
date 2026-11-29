#!/usr/bin/env python3
import random
from functools import lru_cache
from itertools import permutations
from math import factorial
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MODULUS = 1000000000
TABLE = {}


def parts_of(number, largest):
    if number == 0:
        yield ()
        return
    for first in range(min(number, largest), 0, -1):
        for rest in parts_of(number - first, min(first, largest)):
            yield (first,) + rest


@lru_cache(maxsize=None)
def standard_tableaux(shape):
    total = sum(shape)
    conjugate = [sum(1 for row in shape if row > column)
                 for column in range(shape[0])]
    hooks = 1
    for row_index, row in enumerate(shape):
        for column in range(row):
            hooks *= (row - column) + (conjugate[column] - row_index - 1)
    return factorial(total) // hooks


def oracle(text):
    tokens = text.split()
    cursor = 0
    case_count = int(tokens[cursor])
    cursor += 1
    answers = []
    for _ in range(case_count):
        size = int(tokens[cursor])
        degree = int(tokens[cursor + 1])
        cursor += 2
        key = (size, degree)
        if key not in TABLE:
            total = 0
            for shape in parts_of(size, size):
                if shape and shape[0] == degree:
                    ways = standard_tableaux(shape)
                    total = (total + ways * ways) % MODULUS
            TABLE[key] = total
        answers.append(str(TABLE[key]))
    return "\n".join(answers) + "\n"


def longest_increasing(sequence):
    lengths = [1] * len(sequence)
    for index in range(len(sequence)):
        for before in range(index):
            if sequence[before] < sequence[index]:
                lengths[index] = max(lengths[index], lengths[before] + 1)
    return max(lengths)


def brute_count(size, degree):
    count = 0
    for sequence in permutations(range(1, size + 1)):
        if longest_increasing(sequence) == degree:
            count += 1
    return count


def write(name, cases):
    input_text = str(len(cases)) + "\n" + "".join(
        f"{size} {degree}\n" for size, degree in cases)
    (ROOT / "in" / f"{name}.txt").write_text(input_text)
    (ROOT / "out" / f"{name}.out").write_text(oracle(input_text))


assert oracle("1\n3 2\n") == "4\n"
assert oracle("4\n1 1\n2 1\n2 2\n3 3\n") == "1\n1\n1\n1\n"
for size in range(1, 8):
    for degree in range(1, size + 1):
        assert oracle(f"1\n{size} {degree}\n").strip() == str(
            brute_count(size, degree))

(ROOT / "in").mkdir(exist_ok=True)
(ROOT / "out").mkdir(exist_ok=True)

write("1_sample", [(3, 2)])
write("2_edges", [(1, 1), (1, 5), (2, 1), (2, 2), (3, 3), (40, 1),
                  (40, 5), (39, 5), (40, 4)])
write("3_wide", [(size, degree) for size in (39, 40)
                 for degree in range(1, 6)])

random.seed(20261129)
write("4_random", [(random.randint(1, 40), random.randint(1, 5))
                   for _ in range(60)])
write("5_io", [(random.randint(1, 40), random.randint(1, 5))
               for _ in range(60)])
