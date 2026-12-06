#!/usr/bin/env python3
import os
import random
from collections import deque


def distances(rows, columns, start):
    distance = [[-1] * columns for _ in range(rows)]
    queue = deque([start])
    distance[start[0]][start[1]] = 0
    while queue:
        row, column = queue.popleft()
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = row + dr, column + dc
            if 0 <= nr < rows and 0 <= nc < columns and distance[nr][nc] < 0:
                distance[nr][nc] = distance[row][column] + 1
                queue.append((nr, nc))
    return distance


def escapes(rows, columns, mouse, first_cat, second_cat):
    mouse_distance = distances(rows, columns, mouse)
    first_distance = distances(rows, columns, first_cat)
    second_distance = distances(rows, columns, second_cat)
    for row in range(rows):
        for column in range(columns):
            if row not in (0, rows - 1) and column not in (0, columns - 1):
                continue
            if (mouse_distance[row][column] < first_distance[row][column] and
                    mouse_distance[row][column] < second_distance[row][column]):
                return True
    return False


def render(rows, columns, cases):
    lines = [f"{rows} {columns}", str(len(cases))]
    answers = []
    for mouse, first_cat, second_cat in cases:
        lines.append(" ".join(str(value + 1) for value in mouse + first_cat + second_cat))
        answers.append("YES" if escapes(rows, columns, mouse, first_cat, second_cat) else "NO")
    return "\n".join(lines) + "\n", "\n".join(answers) + "\n"


def emit(name, rows, columns, cases):
    input_text, output_text = render(rows, columns, cases)
    with open(f"in/{name}.txt", "w", encoding="ascii") as input_file:
        input_file.write(input_text)
    with open(f"out/{name}.out", "w", encoding="ascii") as output_file:
        output_file.write(output_text)


def main():
    os.makedirs("in", exist_ok=True)
    os.makedirs("out", exist_ok=True)

    sample_cases = [
        ((1, 1), (0, 0), (2, 2)),
        ((1, 2), (0, 2), (4, 1)),
        ((2, 1), (0, 1), (3, 2)),
    ]
    emit("1_sample", 5, 3, sample_cases)

    edge_cases = []
    for rows, columns in ((2, 2), (2, 3), (3, 2), (3, 3), (4, 4)):
        positions = [(r, c) for r in range(rows) for c in range(columns)]
        for _ in range(20):
            mouse, first_cat, second_cat = random.Random(
                rows * 10000 + columns * 100 + len(edge_cases)).sample(positions, 3)
            edge_cases.append((mouse, first_cat, second_cat))
    emit("2_edges", 4, 4, edge_cases[:10])

    random_cases = []
    rng = random.Random(20261202)
    for _ in range(10):
        mouse = (rng.randrange(50), rng.randrange(50))
        first_cat = (rng.randrange(50), rng.randrange(50))
        second_cat = (rng.randrange(50), rng.randrange(50))
        random_cases.append((mouse, first_cat, second_cat))
    emit("3_wide", 50, 50, random_cases)

    wide_cases = []
    for _ in range(10):
        mouse = (rng.randrange(100), rng.randrange(100))
        first_cat = (rng.randrange(100), rng.randrange(100))
        second_cat = (rng.randrange(100), rng.randrange(100))
        wide_cases.append((mouse, first_cat, second_cat))
    emit("4_random", 100, 100, wide_cases)

    io_cases = []
    for index in range(10):
        mouse = (index % 100, 0)
        first_cat = ((index * 37) % 100, 99)
        second_cat = (99, (index * 53) % 100)
        io_cases.append((mouse, first_cat, second_cat))
    emit("5_io", 100, 100, io_cases)


if __name__ == "__main__":
    main()
