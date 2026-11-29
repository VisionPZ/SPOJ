#!/usr/bin/env python3
import os
import random

BOUND = 10 ** 1888

SAMPLE_INPUT = (
    "1\n2\n321\n1111111111111\n"
    "111111111111111111111111111111111111111111111111111111111111\n"
)
SAMPLE_OUTPUT = "1\n2\n25\n261\n1296\n"


def collatz(text):
    value = int(text)
    steps = 1
    peak = value
    while value != 1:
        if value % 2 == 0:
            value //= 2
        else:
            value = value * 3 + 1
        if value > peak:
            peak = value
        steps += 1
    return steps, peak


def oracle(text):
    return "".join(str(collatz(line)[0]) + "\n" for line in text.split())


def checked(number):
    steps, peak = collatz(str(number))
    assert peak <= BOUND
    return str(number)


def write(name, numbers):
    input_text = "".join(str(number) + "\n" for number in numbers)
    with open("in/" + name + ".txt", "w") as handle:
        handle.write(input_text)
    with open("out/" + name + ".out", "w") as handle:
        handle.write(oracle(input_text))


assert oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT
assert collatz("1") == (1, 1)
assert collatz("2") == (2, 2)
assert collatz("321")[0] == 25
assert all(collatz(str(2 ** power))[0] == power + 1 for power in range(20))

os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)
with open("in/1_sample.txt", "w") as handle:
    handle.write(SAMPLE_INPUT)
with open("out/1_sample.out", "w") as handle:
    handle.write(SAMPLE_OUTPUT)

write("2_edges", [1, 2, 3, 4, 5, 2 ** 30, checked(10 ** 1887), checked(10 ** 100 - 1), checked(10 ** 50 + 1)])
write("3_wide", [checked(10 ** 300 + 7), checked(10 ** 500 - 3), checked(10 ** 900 + 11), checked(10 ** 1887 + 1)])
rng = random.Random(20261129)
random_numbers = []
for _ in range(24):
    length = rng.randint(1, 180)
    candidate = rng.randrange(10 ** (length - 1), 10 ** length)
    _, peak = collatz(str(candidate))
    if peak <= BOUND:
        random_numbers.append(candidate)
write("4_random", random_numbers)
write("5_io", [checked(rng.randrange(10 ** 19, 10 ** 20)) for _ in range(200)])
