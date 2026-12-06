#!/usr/bin/env python3
import os
import random
from math import gcd


def brute(points):
    if len(points) <= 1:
        return 0
    best = 2
    for i in range(len(points)):
        x1, y1 = points[i]
        for j in range(i + 1, len(points)):
            x2, y2 = points[j]
            count = 0
            for x, y in points:
                if (x2 - x1) * (y - y1) == (y2 - y1) * (x - x1):
                    count += 1
            if count > best:
                best = count
    return best - 1


def fast(points):
    if len(points) <= 1:
        return 0
    best = 2
    for i in range(len(points)):
        counts = {}
        x1, y1 = points[i]
        for j in range(len(points)):
            if i == j:
                continue
            dx = points[j][0] - x1
            dy = points[j][1] - y1
            divisor = gcd(abs(dx), abs(dy))
            dx //= divisor
            dy //= divisor
            if dx < 0 or (dx == 0 and dy < 0):
                dx = -dx
                dy = -dy
            key = (dx, dy)
            counts[key] = counts.get(key, 0) + 1
        if counts:
            best = max(best, max(counts.values()) + 1)
    return best - 1


def render(cases):
    lines = [str(len(cases))]
    answers = []
    for points in cases:
        lines.append(str(len(points)))
        lines.extend(f"{x} {y}" for x, y in points)
        answers.append(str(fast(points) if len(points) > 40 else brute(points)))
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

    emit("1_sample", [
        [(0, 0), (1, 1), (2, 2), (4, 8), (2, 75)],
        [(0, 0), (1, 2), (3, 4)],
    ])

    edge_cases = [
        [(0, 0)],
        [(0, 0), (1, 0)],
        [(0, 0), (1, 0), (2, 0), (3, 0)],
        [(0, 0), (0, 1), (0, 2), (0, 3)],
        [(0, 0), (1, 1), (2, 2), (3, 3), (4, 4)],
        [(-5, -5), (-4, -4), (-3, -3), (-2, -2), (-1, -1)],
        [(0, 0), (1, 0), (0, 1), (1, 1)],
    ]
    emit("2_edges", edge_cases)

    rng = random.Random(20261202)
    wide_points = [(rng.randint(-1000000, 1000000), rng.randint(-1000000, 1000000)) for _ in range(2200)]
    emit("3_wide", [wide_points])

    random_cases = []
    for _ in range(30):
        count = rng.randint(1, 100)
        points = set()
        while len(points) < count:
            points.add((rng.randint(-1000, 1000), rng.randint(-1000, 1000)))
        random_cases.append(list(points))
    emit("4_random", random_cases)

    collinear_cases = []
    for _ in range(10):
        dx = rng.randint(1, 100)
        dy = rng.randint(1, 100)
        start_x = rng.randint(-1000, 1000)
        start_y = rng.randint(-1000, 1000)
        points = [(start_x + step * dx, start_y + step * dy) for step in range(500)]
        collinear_cases.append(points)
    emit("5_io", collinear_cases)


if __name__ == "__main__":
    main()
