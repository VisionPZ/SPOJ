#!/usr/bin/env python3
import os
import random
from math import comb

BITS = 32


def count_up_to(value, ones):
    if value < 0:
        return 0
    result = 0
    remaining = ones
    for bit in range(BITS - 1, -1, -1):
        if (value >> bit) & 1:
            if remaining <= bit:
                result += comb(bit, remaining)
            remaining -= 1
            if remaining < 0:
                break
    if remaining == 0:
        result += 1
    return result


def count_in_range(low, high, ones):
    if low > high:
        return 0
    return count_up_to(high, ones) - (count_up_to(low - 1, ones) if low > 0 else 0)


def kth(low, high, rank):
    if low < 0 and high == 0:
        if rank == 1:
            return 0
        high = -1
        rank -= 1
    low_u = low & 0xFFFFFFFF
    high_u = high & 0xFFFFFFFF
    remaining = rank
    for ones in range(BITS + 1):
        block = count_in_range(low_u, high_u, ones)
        if remaining > block:
            remaining -= block
            continue
        target = (count_up_to(low_u - 1, ones) if low_u > 0 else 0) + remaining
        left, right = low_u, high_u
        while left < right:
            middle = (left + right) // 2
            if count_up_to(middle, ones) >= target:
                right = middle
            else:
                left = middle + 1
        value = left
        if value >= 1 << 31:
            value -= 1 << 32
        return value
    return 0


def brute(low, high, rank):
    values = list(range(low, high + 1))
    values.sort(key=lambda value: (bin(value & 0xFFFFFFFF).count("1"), value & 0xFFFFFFFF))
    return values[rank - 1]


def render(cases):
    lines = [str(len(cases))]
    answers = []
    for low, high, rank in cases:
        lines.append(f"{low} {high} {rank}")
        answers.append(str(kth(low, high, rank)))
    return "\n".join(lines) + "\n", "\n".join(answers) + "\n"


def emit(name, cases):
    input_text, output_text = render(cases)
    with open(f"in/{name}.txt", "w", encoding="ascii") as input_file:
        input_file.write(input_text)
    with open(f"out/{name}.out", "w", encoding="ascii") as output_file:
        output_file.write(output_text)


def main():
    os.makedirs("in", exist_ok=True)
    os.makedirs("out", exist_ok=True)

    emit("1_sample", [(0, 5, 3), (-5, -2, 2)])

    edge_cases = [
        (0, 0, 1),
        (-1, -1, 1),
        (1, 1, 1),
        (-2147483648, -2147483648, 1),
        (2147483647, 2147483647, 1),
        (0, 0, 1),
        (-5, -2, 1),
        (-5, -2, 4),
        (0, 5, 1),
        (0, 5, 6),
        (0, 1, 2),
        (-1, 0, 1),
        (-1, 0, 2),
        (-5, 0, 1),
        (-5, 0, 2),
        (-5, 0, 5),
        (-5, 0, 6),
        (-2147483648, 2147483647, 1),
        (-2147483648, 2147483647, 2147483648),
    ]
    emit("2_edges", edge_cases)

    rng = random.Random(20261202)
    wide_cases = [
        (-2147483648, -1, 1),
        (-2147483648, -1, 1073741824),
        (0, 2147483647, 1),
        (0, 2147483647, 1073741824),
        (0, 2147483647, 2147483648),
        (-1000000, 1000000, 1000000),
        (-123456789, 987654321, 500000000),
    ]
    emit("3_wide", wide_cases)

    random_cases = []
    for _ in range(1000):
        mode = rng.randrange(3)
        if mode == 0:
            low = rng.randint(-100000, 100000)
            high = low + rng.randint(0, 500)
        elif mode == 1:
            low = 0
            high = rng.randint(0, 100000)
        else:
            high = 0
            low = -rng.randint(0, 100000)
        rank = rng.randint(1, high - low + 1) if high >= low else 1
        random_cases.append((low, high, rank))
    emit("4_random", random_cases)

    io_cases = []
    for index in range(1000):
        low = -1000000000 + index * 1000
        high = low + 999
        rank = (index * 37) % (high - low + 1) + 1
        io_cases.append((low, high, rank))
    emit("5_io", io_cases)


if __name__ == "__main__":
    main()
