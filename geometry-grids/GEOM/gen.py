#!/usr/bin/env python3
import os
import random
from fractions import Fraction


def line_through(point, direction):
    return point, direction


def intersection(first_point, first_direction, second_point, second_direction):
    px, py = first_point
    dx, dy = first_direction
    qx, qy = second_point
    ex, ey = second_direction
    denominator = dx * ey - dy * ex
    if denominator == 0:
        return None
    t = Fraction((qx - px) * ey - (qy - py) * ex, denominator)
    return (px + t * dx, py + t * dy)


def on_line(point, line_point, line_direction):
    dx = point[0] - line_point[0]
    dy = point[1] - line_point[1]
    return dx * line_direction[1] - dy * line_direction[0] == 0


def solve(center_x, center_y, side, point_x, point_y):
    half = Fraction(side, 2)
    a = (Fraction(center_x) - half, Fraction(center_y) + half)
    b = (Fraction(center_x) + half, Fraction(center_y) + half)
    c = (Fraction(center_x) + half, Fraction(center_y) - half)
    d = (Fraction(center_x) - half, Fraction(center_y) - half)
    p = (Fraction(point_x), Fraction(point_y))
    first = line_through(a, (-(p[1] - b[1]), p[0] - b[0]))
    second = line_through(b, (-(p[1] - c[1]), p[0] - c[0]))
    third = line_through(c, (-(p[1] - d[1]), p[0] - d[0]))
    fourth = line_through(d, (-(p[1] - a[1]), p[0] - a[0]))
    point = (Fraction(center_x) - (p[1] - Fraction(center_y)),
             Fraction(center_y) + (p[0] - Fraction(center_x)))
    if not on_line(point, first[0], first[1]):
        return None
    if not on_line(point, second[0], second[1]):
        return None
    if not on_line(point, third[0], third[1]):
        return None
    if not on_line(point, fourth[0], fourth[1]):
        return None
    return point


def render(cases):
    input_lines = []
    output_lines = []
    for center_x, center_y, side, point_x, point_y in cases:
        input_lines.extend([f"{center_x} {center_y}", str(side), f"{point_x} {point_y}"])
        point = solve(center_x, center_y, side, point_x, point_y)
        if point is None:
            output_lines.append("NO")
        else:
            output_lines.append("YES")
            output_lines.append(f"{float(point[0]):.1f} {float(point[1]):.1f}")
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

    emit("1_sample", [(10, 10, 20, 5, 12)])

    edge_cases = [
        (0, 0, 2, 1, 0),
        (0, 0, 2, 0, 1),
        (0, 0, 2, -1, 0),
        (0, 0, 2, 0, -1),
        (0, 0, 2, 3, 4),
        (-100, -100, 200, 100, 100),
        (100, 100, 200, -100, -100),
        (0, 0, 1, 5, 7),
        (7, -3, 11, -9, 13),
        (-5, 8, 17, 12, -4),
    ]
    emit("2_edges", edge_cases)

    rng = random.Random(20261202)
    random_cases = []
    for _ in range(500):
        center_x = rng.randint(-100, 100)
        center_y = rng.randint(-100, 100)
        side = rng.randint(1, 200)
        point_x = rng.randint(-100, 100)
        point_y = rng.randint(-100, 100)
        random_cases.append((center_x, center_y, side, point_x, point_y))
    emit("3_wide", random_cases)

    wide_cases = []
    for index in range(2000):
        center_x = -100 + (index * 37) % 201
        center_y = -100 + (index * 53) % 201
        side = 1 + (index * 97) % 200
        point_x = -100 + (index * 71) % 201
        point_y = -100 + (index * 89) % 201
        wide_cases.append((center_x, center_y, side, point_x, point_y))
    emit("4_random", wide_cases)

    io_cases = wide_cases[:4000]
    emit("5_io", io_cases)


if __name__ == "__main__":
    main()
