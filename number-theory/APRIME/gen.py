#!/usr/bin/env python3
import itertools
import os
import random
import sys

sys.setrecursionlimit(10000)

SAMPLE_INPUT = "1 10 2\n1 10 3\n1 10 5\n40 60 7\n0 0 0\n"
SAMPLE_OUTPUT = (
    "1,3,5,4,2,6,9,7,8,10\n"
    "1,3,5,4,6,2,10,8,7,9\n"
    "No anti-prime sequence exists.\n"
    "40,41,43,42,44,46,45,47,48,50,55,53,52,60,56,49,51,59,58,57,54\n"
)


def is_prime(value):
    if value < 2:
        return False
    if value % 2 == 0:
        return value == 2
    divisor = 3
    while divisor * divisor <= value:
        if value % divisor == 0:
            return False
        divisor += 2
    return True


def brute_sequence(low, high, degree):
    for arrangement in itertools.permutations(range(low, high + 1)):
        if all(not is_prime(sum(arrangement[index:index + length]))
               for length in range(2, degree + 1)
               for index in range(len(arrangement) - length + 1)):
            return list(arrangement)
    return None


def find_sequence(low, high, degree):
    values = list(range(low, high + 1))
    used = [False] * (high + 1)
    chosen = []

    def explore():
        if len(chosen) == len(values):
            return True
        depth = min(degree - 1, len(chosen))
        for value in values:
            if used[value]:
                continue
            valid = True
            for back in range(1, depth + 1):
                if is_prime(sum(chosen[len(chosen) - back:]) + value):
                    valid = False
                    break
            if not valid:
                continue
            used[value] = True
            chosen.append(value)
            if explore():
                return True
            chosen.pop()
            used[value] = False
        return False

    return chosen[:] if explore() else None


def oracle(text):
    tokens = text.split()
    cursor = 0
    answers = []
    while True:
        low = int(tokens[cursor])
        high = int(tokens[cursor + 1])
        degree = int(tokens[cursor + 2])
        cursor += 3
        if low == high == degree == 0:
            break
        sequence = find_sequence(low, high, degree)
        if sequence is None:
            answers.append("No anti-prime sequence exists.")
        else:
            answers.append(",".join(str(value) for value in sequence))
    return "".join(answer + "\n" for answer in answers)


def write(name, cases):
    input_text = "".join(f"{low} {high} {degree}\n" for low, high, degree in cases) + "0 0 0\n"
    with open("in/" + name + ".txt", "w") as handle:
        handle.write(input_text)
    with open("out/" + name + ".out", "w") as handle:
        handle.write(oracle(input_text))


assert oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT
assert find_sequence(1, 10, 2) == [1, 3, 5, 4, 2, 6, 9, 7, 8, 10]
assert find_sequence(1, 10, 5) is None
assert is_prime(9973) and not is_prime(10000)
for low, high, degree in ((1, 4, 2), (1, 5, 2), (1, 6, 3), (2, 7, 3), (3, 8, 4), (1, 8, 4)):
    assert find_sequence(low, high, degree) == brute_sequence(low, high, degree)

os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)
with open("in/1_sample.txt", "w") as handle:
    handle.write(SAMPLE_INPUT)
with open("out/1_sample.out", "w") as handle:
    handle.write(SAMPLE_OUTPUT)

write("2_edges", [
    (1, 2, 2), (1, 3, 2), (1, 4, 2), (1, 5, 2), (1, 6, 3), (2, 7, 3),
    (1, 10, 2), (1, 10, 3), (1, 10, 5), (40, 60, 7), (3, 8, 4), (1, 8, 4),
])
write("3_wide", [(1, 100, 2), (1, 120, 5), (100, 200, 7), (500, 560, 10), (1, 1000, 2)])
rng = random.Random(20261129)
random_cases = []
for _ in range(12):
    low = rng.randint(1, 900)
    width = rng.randint(1, 60)
    random_cases.append((low, min(1000, low + width), rng.randint(2, 10)))
write("4_random", random_cases)
write("5_io", [(low, low + 8, 3) for low in range(1, 890, 10)])
