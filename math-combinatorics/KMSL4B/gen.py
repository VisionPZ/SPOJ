#!/usr/bin/env python3
import os
import random

import numpy as np

SAMPLE_INPUT = "2\n2\n1 2 1\n2\n0.5 1 1\n"
SAMPLE_OUTPUT = "0\n1\n"


def oracle(text):
    tokens = text.split()
    cursor = 0
    case_count = int(tokens[cursor])
    cursor += 1
    answers = []
    for _ in range(case_count):
        degree = int(tokens[cursor])
        cursor += 1
        coefficients = [float(tokens[cursor + index]) for index in range(degree + 1)]
        cursor += degree + 1
        if degree == 0:
            answers.append("1")
            continue
        roots = np.roots(coefficients[::-1])
        largest = max(abs(root) for root in roots)
        answers.append("1" if largest < 1 - 1e-7 else "0")
    return "".join(answer + "\n" for answer in answers)


def polynomial_from_roots(roots):
    coefficients = np.poly(roots)
    return [float(np.real(value)) for value in coefficients[::-1]]


def format_case(coefficients):
    degree = len(coefficients) - 1
    body = " ".join(format(value, ".12g") for value in coefficients)
    return f"{degree}\n{body}\n"


def write(name, polynomials):
    input_text = str(len(polynomials)) + "\n" + "".join(format_case(poly) for poly in polynomials)
    with open("in/" + name + ".txt", "w") as handle:
        handle.write(input_text)
    with open("out/" + name + ".out", "w") as handle:
        handle.write(oracle(input_text))


assert oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT
assert oracle("1\n0\n7\n") == "1\n"
assert oracle("1\n" + format_case(polynomial_from_roots([0.5, 0.25j + 0.25, 0.25 - 0.25j]))) == "1\n"
assert oracle("1\n" + format_case(polynomial_from_roots([1.4, -0.6]))) == "0\n"

SAMPLE_POLYS = [[1, 2, 1], [0.5, 1, 1]]
os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)
with open("in/1_sample.txt", "w") as handle:
    handle.write(SAMPLE_INPUT)
with open("out/1_sample.out", "w") as handle:
    handle.write(SAMPLE_OUTPUT)

inside = polynomial_from_roots([0.2, -0.3, 0.1 + 0.45j, 0.1 - 0.45j])
outside = polynomial_from_roots([1.3, -1.1, 0.2 + 1.2j, 0.2 - 1.2j])
write("2_edges", [
    [7], [0.3], [2, 1], [0, 1], [1, 2, 1], [0.5, 1, 1],
    inside, outside, polynomial_from_roots([0.99]), polynomial_from_roots([1.01]),
])

rng = random.Random(20261129)


def random_root(radius):
    angle = rng.uniform(0, 6.283185307179586)
    return complex(radius * np.cos(angle), radius * np.sin(angle))


def random_polynomial(max_degree):
    degree = rng.randint(1, max_degree)
    pair_count = rng.randint(0, degree // 2)
    roots = []
    for _ in range(pair_count):
        root = random_root(rng.choice([rng.uniform(0.1, 0.7), rng.uniform(1.2, 1.9)]))
        roots.append(root)
        roots.append(root.conjugate())
    while len(roots) < degree:
        radius = rng.choice([rng.uniform(0.1, 0.7), rng.uniform(1.2, 1.9)])
        roots.append(complex(rng.choice([-1, 1]) * radius, 0))
    return polynomial_from_roots(roots)


write("3_wide", [random_polynomial(20) for _ in range(12)])
write("4_random", [random_polynomial(8) for _ in range(40)])
write("5_io", [random_polynomial(20) for _ in range(300)])
