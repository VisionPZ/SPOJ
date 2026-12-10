#!/usr/bin/env python3
import os
import random
from fractions import Fraction


def determinant(matrix):
    size = len(matrix)
    values = [[Fraction(value) for value in row] for row in matrix]
    result = Fraction(1)
    for column in range(size):
        pivot = None
        for row in range(column, size):
            if values[row][column] != 0:
                pivot = row
                break
        if pivot is None:
            return 0
        if pivot != column:
            values[column], values[pivot] = values[pivot], values[column]
            result = -result
        result *= values[column][column]
        for row in range(column + 1, size):
            if values[row][column] == 0:
                continue
            factor = values[row][column] / values[column][column]
            for current in range(column, size):
                values[row][current] -= factor * values[column][current]
    return result


def count_trees(width, height, walls):
    plates = width * height
    laplacian = [[0] * plates for _ in range(plates)]
    wall_set = set()
    for row1, column1, row2, column2 in walls:
        wall_set.add((min(row1, row2), min(column1, column2), max(row1, row2), max(column1, column2)))
    for row in range(height):
        for column in range(width):
            plate = row * width + column
            if column + 1 < width and (row + 1, column + 1, row + 1, column + 2) not in wall_set:
                neighbour = plate + 1
                laplacian[plate][plate] += 1
                laplacian[neighbour][neighbour] += 1
                laplacian[plate][neighbour] -= 1
                laplacian[neighbour][plate] -= 1
            if row + 1 < height and (row + 1, column + 1, row + 2, column + 1) not in wall_set:
                neighbour = plate + width
                laplacian[plate][plate] += 1
                laplacian[neighbour][neighbour] += 1
                laplacian[plate][neighbour] -= 1
                laplacian[neighbour][plate] -= 1
    reduced = [row[:-1] for row in laplacian[:-1]]
    return int(determinant(reduced))


def all_walls(width, height):
    walls = []
    for row in range(1, height + 1):
        for column in range(1, width + 1):
            if column < width:
                walls.append((row, column, row, column + 1))
            if row < height:
                walls.append((row, column, row + 1, column))
    return walls


def render(width, height, walls):
    lines = [f"{width} {height}", str(len(walls))]
    lines.extend(" ".join(str(value) for value in wall) for wall in walls)
    return "\n".join(lines) + "\n"


def emit(name, width, height, walls):
    answer = count_trees(width, height, walls)
    with open(f"in/{name}.txt", "w", encoding="ascii") as input_file:
        input_file.write(render(width, height, walls))
    with open(f"out/{name}.out", "w", encoding="ascii") as output_file:
        output_file.write(str(answer) + "\n")


def main():
    os.makedirs("in", exist_ok=True)
    os.makedirs("out", exist_ok=True)

    emit("1_sample", 2, 2, [])

    edge_cases = [
        (1, 1, []),
        (1, 5, []),
        (5, 1, []),
        (2, 2, [(1, 1, 1, 2)]),
        (2, 2, [(1, 1, 2, 1)]),
        (2, 2, [(1, 1, 1, 2), (2, 1, 2, 2)]),
        (3, 3, [(3, 1, 3, 2), (2, 2, 2, 3), (2, 3, 3, 3)]),
        (3, 3, [(3, 1, 3, 2), (2, 2, 2, 3), (2, 3, 3, 3), (2, 2, 2, 1), (1, 2, 2, 2)]),
        (5, 5, []),
        (2, 3, all_walls(2, 3)),
    ]
    for index, (width, height, walls) in enumerate(edge_cases):
        emit(f"2_edges_{index}", width, height, walls)

    rng = random.Random(20261202)
    random_index = 0
    for width, height in ((2, 2), (2, 3), (3, 3), (3, 4), (4, 4), (5, 5)):
        for _ in range(5):
            walls = []
            for row in range(1, height + 1):
                for column in range(1, width + 1):
                    if column < width and rng.random() < 0.3:
                        walls.append((row, column, row, column + 1))
                    if row < height and rng.random() < 0.3:
                        walls.append((row, column, row + 1, column))
            emit(f"3_wide_{random_index}", width, height, walls)
            random_index += 1

    emit("4_random", 5, 5, [])
    emit("5_io", 5, 5, [])


if __name__ == "__main__":
    main()
