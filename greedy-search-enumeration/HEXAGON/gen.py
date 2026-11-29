#!/usr/bin/env python3
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CELLS = [(x, y, -x - y) for x in range(-2, 3) for y in range(-2, 3)
         if -2 <= -x - y <= 2]
ROW_LENGTHS = [3, 4, 5, 4, 3]


def enumerate_placements():
    placements = []
    rows = [[-1] * 5 for _ in range(3)]

    def walk(cell_index, used_pieces, assignment):
        if cell_index == len(CELLS):
            placements.append(tuple(assignment))
            return
        x_coordinate, y_coordinate, z_coordinate = CELLS[cell_index]
        x_row, y_row, z_row = x_coordinate + 2, y_coordinate + 2, z_coordinate + 2
        for first_value in range(3):
            if rows[0][x_row] not in (-1, first_value):
                continue
            for second_value in range(3):
                if rows[1][y_row] not in (-1, second_value):
                    continue
                for third_value in range(3):
                    if rows[2][z_row] not in (-1, third_value):
                        continue
                    piece_number = first_value * 9 + second_value * 3 + third_value
                    piece_bit = 1 << piece_number
                    if used_pieces & piece_bit:
                        continue
                    previous = (rows[0][x_row], rows[1][y_row], rows[2][z_row])
                    rows[0][x_row] = first_value
                    rows[1][y_row] = second_value
                    rows[2][z_row] = third_value
                    assignment.append((first_value, second_value, third_value))
                    walk(cell_index + 1, used_pieces | piece_bit, assignment)
                    assignment.pop()
                    rows[0][x_row], rows[1][y_row], rows[2][z_row] = previous

    walk(0, 0, [])
    return placements


PLACEMENTS = enumerate_placements()


def score_placement(placement, values):
    rows = [[-1] * 5 for _ in range(3)]
    for (x_coordinate, y_coordinate, z_coordinate), piece in zip(CELLS, placement):
        rows[0][x_coordinate + 2] = piece[0]
        rows[1][y_coordinate + 2] = piece[1]
        rows[2][z_coordinate + 2] = piece[2]
    return sum(ROW_LENGTHS[row] * values[direction][rows[direction][row]]
               for direction in range(3) for row in range(5))


def oracle(input_text):
    tokens = [int(token) for token in input_text.split()]
    cursor = 0
    test_count = tokens[cursor]
    cursor += 1
    blocks = []
    for case_number in range(1, test_count + 1):
        values = [tokens[cursor:cursor + 3], tokens[cursor + 3:cursor + 6],
                  tokens[cursor + 6:cursor + 9]]
        cursor += 9
        best_score = max(score_placement(placement, values) for placement in PLACEMENTS)
        blocks.append("Test #%d\n%d\n" % (case_number, best_score))
    return "\n".join(blocks) + "\n"


SAMPLE_INPUT = "1\n9 4 3\n8 5 2\n7 6 1\n"
SAMPLE_OUTPUT = "Test #1\n308\n\n"

assert len(CELLS) == 19
assert len(PLACEMENTS) == 1296
assert all(len(set(placement)) == 19 for placement in PLACEMENTS)
assert oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT
assert oracle("1\n1 2 3\n4 5 6\n7 8 9\n") == "Test #1\n292\n\n"


def write(name, cases):
    input_text = str(len(cases)) + "\n" + "".join(
        " ".join(str(value) for value in row) + "\n" for case in cases for row in case)
    (ROOT / "in" / (name + ".txt")).write_text(input_text)
    (ROOT / "out" / (name + ".out")).write_text(oracle(input_text))


def build():
    write("2_edges", [
        ([1, 2, 3], [1, 2, 3], [1, 2, 3]),
        ([100000, 1, 1], [100000, 1, 1], [100000, 1, 1]),
        ([1, 100000, 1], [1, 100000, 1], [1, 100000, 1]),
        ([1, 1, 100000], [1, 1, 100000], [1, 1, 100000]),
        ([9, 4, 3], [8, 5, 2], [7, 6, 1]),
    ])
    write("3_wide", [
        ([100000, 99999, 99998], [99997, 99996, 99995], [99994, 99993, 99992]),
        ([1, 2, 3], [3, 2, 1], [2, 3, 1]),
        ([100, 50, 25], [25, 50, 100], [50, 100, 25]),
    ])

    rng = random.Random(20261129)
    random_cases = []
    for _ in range(40):
        rows = []
        for _ in range(3):
            numbers = rng.sample(range(1, 1000), 3)
            rows.append(numbers)
        random_cases.append(rows)
    write("4_random", random_cases)

    io_cases = []
    for index in range(2000):
        offset = index % 100
        io_cases.append([
            [offset + 3, offset + 2, offset + 1],
            [offset + 6, offset + 5, offset + 4],
            [offset + 9, offset + 8, offset + 7],
        ])
    write("5_io", io_cases)
    print("generated %d random cases and %d IO cases" % (len(random_cases), len(io_cases)))


(ROOT / "in").mkdir(exist_ok=True)
(ROOT / "out").mkdir(exist_ok=True)
(ROOT / "in" / "1_sample.txt").write_text(SAMPLE_INPUT)
(ROOT / "out" / "1_sample.out").write_text(SAMPLE_OUTPUT)
build()
