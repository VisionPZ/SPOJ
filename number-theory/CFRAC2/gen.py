#!/usr/bin/env python3
import os
import random
from fractions import Fraction


def center(text, width):
    if len(text) >= width:
        return text
    left = (width - len(text)) // 2
    right = width - len(text) - left
    return "." * left + text + "." * right


def build_block(integer_part, numerator, child_lines):
    child_width = len(child_lines[0]) if child_lines else 0
    prefix = f"{integer_part}.+."
    top = "." * len(prefix) + center(str(numerator), child_width)
    bar = prefix + "-" * child_width
    lines = [top, bar] + ["." * len(prefix) + line for line in child_lines]
    return lines


def build_diagram(terms, terminal):
    child = [str(terminal)]
    for integer_part, numerator in reversed(terms):
        child = build_block(integer_part, numerator, child)
    return child


def value_of(terms, terminal):
    value = Fraction(terminal, 1)
    for integer_part, numerator in reversed(terms):
        value = Fraction(integer_part, 1) + Fraction(numerator, 1) / value
    return value


def random_case(rng, maximum_terms, maximum_value):
    while True:
        term_count = rng.randint(1, maximum_terms)
        terms = []
        for _ in range(term_count):
            terms.append((rng.randint(1, maximum_value), 1))
        terminal = rng.randint(1, maximum_value)
        value = value_of(terms, terminal)
        if value.numerator < 10**20 and value.denominator > 0:
            return terms, terminal


def render(cases):
    input_lines = []
    output_lines = []
    for terms, terminal in cases:
        diagram = build_diagram(terms, terminal)
        input_lines.append(f"{len(diagram)} {len(diagram[0])}")
        input_lines.extend(diagram)
        value = value_of(terms, terminal)
        output_lines.append(f"{value.numerator} {value.denominator}")
    input_lines.append("0 0")
    return "\n".join(input_lines) + "\n", "\n".join(output_lines) + "\n"


def emit(name, cases):
    input_text, output_text = render(cases)
    with open(f"in/{name}.txt", "w", encoding="ascii") as input_file:
        input_file.write(input_text)
    with open(f"out/{name}.out", "w", encoding="ascii") as output_file:
        output_file.write(output_text)


def main():
    os.makedirs("in", exist_ok=True)
    os.makedirs("out", exist_ok=True)

    sample_cases = [
        ([(2, 1), (4, 1), (1, 1), (5, 1)], 1),
        ([(1, 1), (11, 1)], 1),
    ]
    emit("1_sample", sample_cases)

    edge_cases = [
        ([(1, 1)], 1),
        ([(1, 1)], 2),
        ([(2, 1)], 1),
        ([(1, 1), (2, 1)], 1),
        ([(1, 1), (1, 1), (1, 1), (1, 1)], 1),
        ([(1000000, 1)], 1000000),
        ([(1, 1), (1, 1), (1, 1), (1, 1), (1, 1)], 1),
        ([(999999999, 1)], 1),
    ]
    emit("2_edges", edge_cases)

    rng = random.Random(20261202)
    random_cases = [random_case(rng, 6, 1000) for _ in range(200)]
    emit("3_wide", random_cases)

    larger_cases = [random_case(rng, 12, 1000000) for _ in range(100)]
    emit("4_random", larger_cases)

    io_cases = [random_case(rng, 10, 100000) for _ in range(400)]
    emit("5_io", io_cases)


if __name__ == "__main__":
    main()
