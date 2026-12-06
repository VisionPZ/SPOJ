#!/usr/bin/env python3
import os
import random
from fractions import Fraction


def solve(text):
    digits = text[2:-3]
    length = len(digits)
    best = None
    for prefix_length in range(length):
        prefix_text = digits[:prefix_length]
        repeat_text = digits[prefix_length:]
        repeat_length = length - prefix_length
        prefix_value = Fraction(int(prefix_text), 10**prefix_length) if prefix_length else Fraction(0, 1)
        repeat_value = Fraction(int(repeat_text), 10**repeat_length - 1) / (10**prefix_length)
        value = prefix_value + repeat_value
        candidate = (value.denominator, value.numerator)
        if best is None or candidate < best:
            best = candidate
    return f"{best[1]}/{best[0]}"


def render(texts):
    input_text = "\n".join(texts + ["0"]) + "\n"
    output_text = "\n".join(solve(text) for text in texts) + "\n"
    return input_text, output_text


def emit(name, texts):
    input_text, output_text = render(texts)
    with open(f"in/{name}.txt", "w", encoding="ascii") as input_file:
        input_file.write(input_text)
    with open(f"out/{name}.out", "w", encoding="ascii") as output_file:
        output_file.write(output_text)


def main():
    os.makedirs("in", exist_ok=True)
    os.makedirs("out", exist_ok=True)

    emit("1_sample", ["0.2...", "0.20...", "0.474612399..."])

    edge_texts = [
        "0.1...",
        "0.9...",
        "0.01...",
        "0.10...",
        "0.09...",
        "0.99...",
        "0.999999999999999999...",
        "0.000000000000000001...",
        "0.100000000000000000...",
        "0.142857142857142857...",
        "0.333333333333333333...",
        "0.166666666666666666...",
        "0.125000000000000000...",
        "0.058823529411764705...",
        "0.123456789012345678...",
        "0.987654321098765432...",
        "0.500000000000000000...",
        "0.499999999999999999...",
        "0.010101010101010101...",
        "0.001001001001001001...",
    ]
    emit("2_edges", edge_texts)

    wide_texts = []
    for length in range(1, 19):
        for value in (1, 10 ** (length - 1), 10**length - 1):
            wide_texts.append("0." + str(value).zfill(length) + "...")
    emit("3_wide", wide_texts)

    rng = random.Random(20261202)
    random_texts = []
    for _ in range(2000):
        length = rng.randint(1, 18)
        value = rng.randint(1, 10**length - 1)
        random_texts.append("0." + str(value).zfill(length) + "...")
    emit("4_random", random_texts)

    io_texts = []
    for index in range(10000):
        value = 10**18 - 1 - (index * 999983) % (10**18 - 1)
        io_texts.append("0." + str(value).zfill(18) + "...")
    emit("5_io", io_texts)


if __name__ == "__main__":
    main()
