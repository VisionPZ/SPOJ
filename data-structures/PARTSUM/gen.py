#!/usr/bin/env python3
import os
import random


def brute(values, minimum_value, modulus):
    best = modulus
    for start in range(len(values)):
        total = 0
        for end in range(start, len(values)):
            total = (total + values[end]) % modulus
            if total >= minimum_value and total < best:
                best = total
    return best


def render(cases):
    lines = [str(len(cases))]
    answers = []
    for values, minimum_value, modulus, expected in cases:
        lines.append(f"{len(values)} {minimum_value} {modulus}")
        lines.extend(str(value) for value in values)
        answers.append(str(expected))
    return "\n".join(lines) + "\n", "\n".join(answers) + "\n"


def emit(name, cases):
    input_text, output_text = render(cases)
    with open(f"in/{name}.txt", "w", encoding="ascii") as input_file:
        input_file.write(input_text)
    with open(f"out/{name}.out", "w", encoding="ascii") as output_file:
        output_file.write(output_text)


def brute_case(values, minimum_value, modulus):
    return (values, minimum_value, modulus, brute(values, minimum_value, modulus))


def main():
    os.makedirs("in", exist_ok=True)
    os.makedirs("out", exist_ok=True)

    sample_values = [12, 13, 15, 11, 16, 26, 11]
    emit("1_sample", [(sample_values, 2, 17, 2)])

    edge_cases = [
        brute_case([1], 0, 2),
        brute_case([1], 1, 2),
        brute_case([5], 0, 7),
        brute_case([1, 2, 3], 0, 10),
        brute_case([1, 2, 3], 4, 10),
        brute_case([2, 2, 2], 1, 3),
        brute_case([7, 7, 7], 1, 7),
        brute_case([1, 1, 1, 1], 2, 5),
        brute_case([10, 20, 30], 5, 11),
        brute_case([1000000000, 1000000000], 0, 1000000007),
    ]
    emit("2_edges", edge_cases)

    rng = random.Random(20261202)
    random_cases = []
    for _ in range(40):
        length = rng.randint(1, 500)
        modulus = rng.randint(2, 100000)
        minimum_value = rng.randint(0, modulus - 1)
        values = [rng.randint(1, modulus - 1) for _ in range(length)]
        random_cases.append(brute_case(values, minimum_value, modulus))
    emit("3_wide", random_cases)

    wide_cases = []
    for index in range(10):
        length = 100000
        modulus = 1000000007
        minimum_value = (index * 7919) % 100000
        values = [1] * length
        expected = 1 if minimum_value == 0 else minimum_value
        wide_cases.append((values, minimum_value, modulus, expected))
    emit("4_random", wide_cases)

    io_cases = []
    for index in range(20):
        length = 100000
        modulus = 200003
        minimum_value = (index * 3571) % modulus
        values = [1] * length
        expected = 1 if minimum_value == 0 else minimum_value
        io_cases.append((values, minimum_value, modulus, expected))
    emit("5_io", io_cases)


if __name__ == "__main__":
    main()
