#!/usr/bin/env python3
import os
import random


def brute(matrix, lower, upper):
    rows = len(matrix)
    columns = len(matrix[0])
    prefix = [[0] * (columns + 1) for _ in range(rows + 1)]
    for row in range(rows):
        for column in range(columns):
            prefix[row + 1][column + 1] = (prefix[row][column + 1] + prefix[row + 1][column]
                                           - prefix[row][column] + matrix[row][column])
    answer = 0
    for top in range(rows):
        for bottom in range(top + 1, rows + 1):
            for left in range(columns):
                for right in range(left + 1, columns + 1):
                    total = (prefix[bottom][right] - prefix[top][right]
                             - prefix[bottom][left] + prefix[top][left])
                    if lower <= total <= upper:
                        answer += 1
    return answer


def all_ones(rows, columns, lower, upper):
    answer = 0
    for height in range(1, rows + 1):
        for width in range(1, columns + 1):
            if lower <= height * width <= upper:
                answer += (rows - height + 1) * (columns - width + 1)
    return answer


def single_one(rows, columns, position, lower, upper):
    row, column = position
    containing = (row + 1) * (rows - row) * (column + 1) * (columns - column)
    total = rows * (rows + 1) // 2 * columns * (columns + 1) // 2
    zero_ok = lower <= 0 <= upper
    one_ok = lower <= 1 <= upper
    if zero_ok and one_ok:
        return total
    if one_ok:
        return containing
    if zero_ok:
        return total - containing
    return 0


def render(matrix, lower, upper):
    lines = [f"{len(matrix)} {len(matrix[0])}"]
    lines.extend(" ".join(str(value) for value in row) for row in matrix)
    lines.append(f"{lower} {upper}")
    return "\n".join(lines) + "\n"


def emit(name, matrix, lower, upper, answer):
    with open(f"in/{name}.txt", "w", encoding="ascii") as input_file:
        input_file.write(render(matrix, lower, upper))
    with open(f"out/{name}.out", "w", encoding="ascii") as output_file:
        output_file.write(str(answer) + "\n")


def main():
    os.makedirs("in", exist_ok=True)
    os.makedirs("out", exist_ok=True)

    sample = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
    emit("1_sample", sample, 1, 3, brute(sample, 1, 3))

    edge_cases = [
        ([[5]], 5, 5),
        ([[5]], 1, 4),
        ([[-3]], -3, -3),
        ([[0]], 0, 0),
        ([[-1, -1], [-1, -1]], -4, -1),
        ([[1, -1], [-1, 1]], 0, 0),
    ]
    for index, (matrix, lower, upper) in enumerate(edge_cases):
        emit(f"2_edges_{index}", matrix, lower, upper, brute(matrix, lower, upper))

    emit("3_wide", [[1] * 250 for _ in range(250)], 1000, 5000,
         all_ones(250, 250, 1000, 5000))

    rng = random.Random(20261202)
    random_matrix = [[rng.randint(-20, 20) for _ in range(30)] for _ in range(30)]
    emit("4_random", random_matrix, -50, 50, brute(random_matrix, -50, 50))

    emit("5_io", [[1] * 250 for _ in range(250)], 0, 62500,
         all_ones(250, 250, 0, 62500))


if __name__ == "__main__":
    main()
