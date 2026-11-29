#!/usr/bin/env python3
import random
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def digit_weights(divisor, digit_count):
    half_length = (digit_count + 1) // 2
    power = [1 % divisor]
    for _ in range(1, digit_count):
        power.append(power[-1] * 10 % divisor)
    weights = []
    for index in range(half_length):
        weight = (power[digit_count - 1 - index] + power[index]) % divisor
        if digit_count % 2 == 1 and index == half_length - 1:
            weight = power[index] % divisor
        weights.append(weight)
    return weights


def oracle(text):
    tokens = text.split()
    cursor = 0
    case_count = int(tokens[cursor])
    cursor += 1
    answers = []
    for _ in range(case_count):
        divisor = int(tokens[cursor])
        digit_count = int(tokens[cursor + 1])
        cursor += 2
        if digit_count == 0:
            answers.append("0")
            continue
        weights = digit_weights(divisor, digit_count)
        half_length = len(weights)
        cut = half_length // 2
        ranges = [range(1, 10)] + [range(10)] * (half_length - 1)
        left = {}
        for digits in product(*ranges[:cut]):
            remainder = sum(digit * weight for digit, weight
                            in zip(digits, weights[:cut])) % divisor
            left[remainder] = left.get(remainder, 0) + 1
        right = {}
        for digits in product(*ranges[cut:]):
            remainder = sum(digit * weight for digit, weight
                            in zip(digits, weights[cut:])) % divisor
            right[remainder] = right.get(remainder, 0) + 1
        total = sum(count * right.get((divisor - remainder) % divisor, 0)
                    for remainder, count in left.items())
        answers.append(str(total))
    return "\n".join(answers) + "\n"


def brute(divisor, digit_count):
    half_length = (digit_count + 1) // 2
    total = 0
    for first in range(1, 10):
        for rest in product(range(10), repeat=half_length - 1):
            prefix = (first,) + rest
            digits = prefix + (tuple(reversed(prefix[:-1]))
                               if digit_count % 2 else tuple(reversed(prefix)))
            value = 0
            for digit in digits:
                value = value * 10 + digit
            if value % divisor == 0:
                total += 1
    return total


SAMPLE_IN = "5\n3 1\n25 3\n12 4\n30 3\n81 6\n"
SAMPLE_OUT = "3\n2\n7\n0\n0\n"

assert oracle(SAMPLE_IN) == SAMPLE_OUT
assert oracle("1\n1 19\n") == "9000000000\n"
assert oracle("1\n7 4\n") == str(brute(7, 4)) + "\n"
for divisor in (2, 3, 12, 25, 81, 999):
    for digit_count in range(1, 8):
        expected = brute(divisor, digit_count)
        assert oracle(f"1\n{divisor} {digit_count}\n") == f"{expected}\n"


def write(name, cases):
    input_text = str(len(cases)) + "\n" + "".join(
        f"{divisor} {digit_count}\n" for divisor, digit_count in cases)
    (ROOT / "in" / f"{name}.txt").write_text(input_text)
    (ROOT / "out" / f"{name}.out").write_text(oracle(input_text))


def build():
    write("2_edges", [(2, 1), (9, 1), (10, 2), (11, 3), (999, 1),
                      (2, 19), (999, 19), (3, 2), (25, 3), (81, 6)])
    write("3_wide", [(2, 19), (3, 19), (499, 19), (998, 19), (999, 19),
                     (997, 18), (2, 18), (881, 17), (37, 16), (5, 15)])
    rng = random.Random(20261129)
    write("4_random", [(rng.randint(2, 998), rng.randint(1, 19))
                       for _ in range(40)])
    write("5_io", [(rng.randint(2, 998), rng.randint(1, 4))
                   for _ in range(2000)])


(ROOT / "in").mkdir(exist_ok=True)
(ROOT / "out").mkdir(exist_ok=True)
write("1_sample", [(3, 1), (25, 3), (12, 4), (30, 3), (81, 6)])
assert (ROOT / "in" / "1_sample.txt").read_text() == SAMPLE_IN
assert (ROOT / "out" / "1_sample.out").read_text() == SAMPLE_OUT
build()
