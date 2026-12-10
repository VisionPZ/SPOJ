#!/usr/bin/env python3
import math
import random
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
SCALE = 1000000
SLACK = 4
INF = 1 << 60

SAMPLE_INPUT = """1
4
0 0
10 0
10 10
0 10
"""
SAMPLE_OUTPUT = """4.999998
4.999998
4.999998
4.999998
"""


def scaled_points(points):
    size = len(points)
    table = [[0] * size for _ in range(size)]
    for i in range(size):
        for j in range(i + 1, size):
            delta_x = points[i][0] - points[j][0]
            delta_y = points[i][1] - points[j][1]
            raw = int(math.sqrt(delta_x * delta_x + delta_y * delta_y) * SCALE + 0.5)
            table[i][j] = table[j][i] = 2 * ((raw + 1) // 2)
    return table


def build_edges(table):
    size = len(table)
    edges = []
    for i in range(size):
        j = (i + 1) % size
        lower = table[i][j] - SLACK
        edges.append((i, size + j, -lower))
        edges.append((j, size + i, -lower))
    for i in range(size):
        for j in range(i + 2, size):
            if i == 0 and j == size - 1:
                continue
            upper = table[i][j] + SLACK
            edges.append((size + j, i, upper))
            edges.append((size + i, j, upper))
    for i in range(size):
        edges.append((i, size + i, 0))
        edges.append((size + i, i, 2 * 9999 * SCALE))
    return edges


def floyd_warshall(size, edges):
    nodes = 2 * size + 1
    matrix = np.full((nodes, nodes), INF, dtype=np.int64)
    np.fill_diagonal(matrix, 0)
    for source, target, weight in edges:
        if weight < matrix[source, target]:
            matrix[source, target] = weight
    matrix[2 * size, :] = 0
    for pivot in range(nodes):
        candidate = matrix[:, pivot][:, None] + matrix[pivot, :][None, :]
        np.minimum(matrix, candidate, out=matrix)
    return [(int(matrix[2 * size, i]) - int(matrix[2 * size, size + i])) // 2
            for i in range(size)]


def validate(points, micro, table):
    size = len(points)
    for i in range(size):
        j = (i + 1) % size
        assert micro[i] + micro[j] >= table[i][j] - 9
    for i in range(size):
        for j in range(i + 2, size):
            if i == 0 and j == size - 1:
                continue
            assert micro[i] + micro[j] <= table[i][j] + 9


def format_case(micro):
    return "\n".join(f"{value // SCALE}.{value % SCALE:06d}" for value in micro) + "\n"


def oracle(text):
    tokens = text.split()
    cursor = 0
    case_count = int(tokens[cursor])
    cursor += 1
    answer = []
    for _ in range(case_count):
        size = int(tokens[cursor])
        cursor += 1
        points = []
        for _ in range(size):
            points.append((float(tokens[cursor]), float(tokens[cursor + 1])))
            cursor += 2
        table = scaled_points(points)
        micro = floyd_warshall(size, build_edges(table))
        validate(points, micro, table)
        answer.append(format_case(micro))
    return "".join(answer)


def projection(points, iterations=5000):
    size = len(points)
    table = scaled_points(points)
    radii = [0.0] * size
    for _ in range(iterations):
        worst = 0.0
        for i in range(size):
            j = (i + 1) % size
            violation = table[i][j] - radii[i] - radii[j]
            if violation > 0:
                half = violation / 2
                radii[i] += half
                radii[j] += half
                worst = max(worst, violation)
        for i in range(size):
            for j in range(i + 2, size):
                if i == 0 and j == size - 1:
                    continue
                violation = radii[i] + radii[j] - table[i][j]
                if violation > 0:
                    half = violation / 2
                    radii[i] = max(0.0, radii[i] - half)
                    radii[j] = max(0.0, radii[j] - half)
                    worst = max(worst, violation)
        if worst <= 2.0:
            return radii
    return None


SQUARE = [(0.0, 0.0), (10.0, 0.0), (10.0, 10.0), (0.0, 10.0)]
LINE = [(0.0, 0.0), (2.0, 0.0), (4.0, 0.0), (6.0, 0.0), (8.0, 0.0)]

assert validate(SQUARE, [7 * SCALE] * 4, scaled_points(SQUARE)) is None
assert projection(LINE) is not None
assert oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT
assert projection(SQUARE) is not None


def write(name, cases):
    input_text = str(len(cases)) + "\n"
    for points in cases:
        input_text += str(len(points)) + "\n"
        input_text += "".join(f"{x:.4f} {y:.4f}\n" for x, y in points)
    (ROOT / "in" / (name + ".txt")).write_text(input_text)
    (ROOT / "out" / (name + ".out")).write_text(oracle(input_text))


def circle_case(size, seed):
    rng = random.Random(seed)
    radii = [rng.uniform(1.0, 50.0) for _ in range(size)]
    outer_radius = sum(radii) / math.pi
    gaps = [(radii[i] + radii[(i + 1) % size]) / outer_radius for i in range(size)]
    total = sum(gaps)
    gaps = [gap * 2 * math.pi / total for gap in gaps]
    points = []
    angle = 0.0
    for gap in gaps:
        points.append((outer_radius * math.cos(angle), outer_radius * math.sin(angle)))
        angle += gap
    return points


(ROOT / "in").mkdir(exist_ok=True)
(ROOT / "out").mkdir(exist_ok=True)
(ROOT / "in" / "1_sample.txt").write_text(SAMPLE_INPUT)
(ROOT / "out" / "1_sample.out").write_text(oracle(SAMPLE_INPUT))

write("2_edges", [
    [(0.0, 0.0), (7.0, 0.0)],
    [(0.0, 0.0), (1.0, 0.0), (0.0, 1.0)],
    SQUARE,
    LINE,
    circle_case(2, 22),
    circle_case(3, 33),
    circle_case(6, 66),
])

write("3_wide", [circle_case(100, 100), circle_case(99, 99)])

rng = random.Random(20261129)
write("4_random", [circle_case(rng.randint(4, 100), rng.randint(1, 1000000))
                   for _ in range(12)])

write("5_io", [circle_case(100, 5000 + index) for index in range(45)])
