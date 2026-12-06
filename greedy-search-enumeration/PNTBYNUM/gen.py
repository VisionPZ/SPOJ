#!/usr/bin/env python3
import os
import random


def clues(line):
    result = []
    run = 0
    for value in line:
        if value:
            run += 1
        elif run:
            result.append(run)
            run = 0
    if run:
        result.append(run)
    return result


def encode_case(grid):
    rows = len(grid)
    columns = len(grid[0])
    row_clues = [clues(row) for row in grid]
    column_clues = [clues([grid[row][column] for row in range(rows)]) for column in range(columns)]
    lines = [str(rows), str(columns)]
    for clue in row_clues:
        lines.append(" ".join(str(value) for value in clue) + " 0" if clue else "0")
    for clue in column_clues:
        lines.append(" ".join(str(value) for value in clue) + " 0" if clue else "0")
    return "\n".join(lines)


def emit(name, grids):
    input_lines = [str(len(grids))]
    output_lines = []
    for grid in grids:
        input_lines.append(encode_case(grid))
        output_lines.extend("".join("*" if value else "." for value in row) for row in grid)
        output_lines.append("")
    with open(f"in/{name}.txt", "w", encoding="ascii") as input_file:
        input_file.write("\n".join(input_lines) + "\n")
    with open(f"out/{name}.out", "w", encoding="ascii") as output_file:
        output_file.write("\n".join(output_lines) + "\n")


def random_grid(rng, rows, columns, density):
    return [[1 if rng.random() < density else 0 for _ in range(columns)] for _ in range(rows)]


def stripes(rows, columns, width, vertical):
    grid = []
    for row in range(rows):
        line = []
        for column in range(columns):
            coordinate = column if vertical else row
            line.append(1 if (coordinate // width) % 2 == 0 else 0)
        grid.append(line)
    return grid


def block_checker(rows, columns, size):
    return [[1 if ((row // size) + (column // size)) % 2 == 0 else 0 for column in range(columns)]
            for row in range(rows)]


def frame(rows, columns, thickness):
    return [[1 if row < thickness or row >= rows - thickness or column < thickness or column >= columns - thickness else 0
             for column in range(columns)] for row in range(rows)]


def main():
    os.makedirs("in", exist_ok=True)
    os.makedirs("out", exist_ok=True)

    sample_grids = [
        [
            [1, 1, 0, 0, 1, 1, 0],
            [0, 0, 1, 1, 1, 1, 1],
            [0, 0, 1, 1, 1, 1, 1],
            [1, 1, 0, 0, 1, 1, 0],
        ],
        [
            [1, 1, 0, 1],
            [1, 1, 1, 0],
            [1, 1, 1, 0],
            [1, 0, 1, 0],
        ],
    ]
    emit("1_sample", sample_grids)

    rng = random.Random(20261202)
    edge_grids = [
        [[1]],
        [[0]],
        [[1, 1, 1, 1, 1]],
        [[1], [1], [1], [1], [1]],
        [[1, 0, 1, 0, 1], [0, 0, 0, 0, 0], [1, 0, 1, 0, 1]],
        [[1] * 8 for _ in range(8)],
        [[0] * 8 for _ in range(8)],
        random_grid(rng, 2, 2, 0.5),
        random_grid(rng, 3, 3, 0.5),
        random_grid(rng, 4, 4, 0.4),
    ]
    emit("2_edges", edge_grids)

    wide_grids = [
        stripes(32, 32, 1, True),
        stripes(32, 32, 2, True),
        stripes(32, 32, 3, True),
        stripes(32, 32, 1, False),
        stripes(32, 32, 2, False),
        block_checker(32, 32, 2),
        block_checker(32, 32, 3),
        frame(32, 32, 1),
        frame(32, 32, 2),
        random_grid(rng, 32, 32, 0.08),
    ]
    emit("3_wide", wide_grids)

    random_grids = []
    for _ in range(20):
        rows = rng.randint(1, 10)
        columns = rng.randint(1, 10)
        random_grids.append(random_grid(rng, rows, columns, rng.choice([0.2, 0.35, 0.5, 0.65])))
    emit("4_random", random_grids)

    io_grids = []
    for _ in range(10):
        io_grids.append(stripes(32, 32, 2, True))
    emit("5_io", io_grids)


if __name__ == "__main__":
    main()
