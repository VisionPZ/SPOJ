#!/usr/bin/env python3
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SAMPLE_INPUT = "4\n0 1 1 1\n1 1 1 0\n1 0 0 0\n0 0 0 1\n2\n0 1 2 1\n1 2 1 0\n0\n"
SAMPLE_OUTPUT = "1\n0\n"


def accepted_model(text):
    tokens = [int(token) for token in text.split()]
    cursor = 0
    answers = []
    while tokens[cursor]:
        count = tokens[cursor]
        cursor += 1
        segments = []
        xs, ys = set(), set()
        for _ in range(count):
            x_one, y_one, x_two, y_two = tokens[cursor:cursor + 4]
            cursor += 4
            if x_one == x_two:
                low, high = sorted((y_one, y_two))
                segments.append((True, x_one, low, high))
                xs.add(x_one)
                ys.update((low, high))
            else:
                low, high = sorted((x_one, x_two))
                segments.append((False, y_one, low, high))
                xs.update((low, high))
                ys.add(y_one)
        x_pos = {value: index for index, value in enumerate(sorted(xs), 1)}
        y_pos = {value: index for index, value in enumerate(sorted(ys), 1)}
        width, height = len(x_pos), len(y_pos)
        blocked = [[[False] * 4 for _ in range(height + 1)] for _ in range(width + 1)]
        for vertical, fixed, low, high in segments:
            if vertical:
                column = x_pos[fixed]
                for row in range(y_pos[low], y_pos[high]):
                    blocked[column][row][0] = True
                    blocked[column - 1][row][1] = True
            else:
                row = y_pos[fixed]
                for column in range(x_pos[low], x_pos[high]):
                    blocked[column][row][2] = True
                    blocked[column][row - 1][3] = True
        cover = [[0] * (height + 1) for _ in range(width + 1)]
        delta = ((-1, 0), (1, 0), (0, -1), (0, 1))
        label = [1]

        def flood(start_x, start_y, value):
            stack = [(start_x, start_y)]
            cover[start_x][start_y] = value
            while stack:
                x_coord, y_coord = stack.pop()
                for direction, (step_x, step_y) in enumerate(delta):
                    if blocked[x_coord][y_coord][direction]:
                        continue
                    next_x, next_y = x_coord + step_x, y_coord + step_y
                    if not (0 <= next_x <= width and 0 <= next_y <= height):
                        continue
                    if cover[next_x][next_y]:
                        continue
                    cover[next_x][next_y] = value
                    stack.append((next_x, next_y))

        flood(0, 0, 1)
        for x_coord in range(width + 1):
            for y_coord in range(height + 1):
                if not cover[x_coord][y_coord]:
                    label[0] += 1
                    flood(x_coord, y_coord, label[0])
        result = label[0]
        parent = {value: value for value in range(1, label[0] + 1)}

        def find(value):
            while parent[value] != value:
                parent[value] = parent[parent[value]]
                value = parent[value]
            return value

        for x_coord in range(width + 1):
            for y_coord in range(height + 1):
                if cover[x_coord][y_coord] == 1:
                    continue
                for step_x, step_y in delta:
                    next_x, next_y = x_coord + step_x, y_coord + step_y
                    if not (0 <= next_x <= width and 0 <= next_y <= height):
                        continue
                    if cover[next_x][next_y] == 1:
                        continue
                    first, second = find(cover[x_coord][y_coord]), find(cover[next_x][next_y])
                    if first != second:
                        parent[first] = second
                        result -= 1
        answers.append(str(result - 1))
    return "\n".join(answers) + "\n"


def oracle(text):
    return accepted_model(text)


assert oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT
TWO_SQUARES = ("8\n0 0 2 0\n2 0 2 2\n2 2 0 2\n0 2 0 0\n"
               "5 5 7 5\n7 5 7 7\n7 7 5 7\n5 7 5 5\n0\n")
assert oracle(TWO_SQUARES) == "2\n"
assert oracle("1\n0 0 3 0\n0\n") == "0\n"


def write(name, cases):
    blocks = []
    for segments in cases:
        blocks.append(str(len(segments)))
        blocks.extend("%d %d %d %d" % segment for segment in segments)
    input_text = "\n".join(blocks) + "\n0\n"
    (ROOT / "in" / (name + ".txt")).write_text(input_text)
    (ROOT / "out" / (name + ".out")).write_text(oracle(input_text))


def random_segments(rng, count, low, high):
    result = []
    for _ in range(count):
        first = rng.randint(low, high)
        second = rng.randint(low, high)
        fixed = rng.randint(low, high)
        partner = fixed + rng.choice([-1, 1]) * rng.randint(1, max(1, high - low))
        if rng.random() < 0.5:
            result.append((fixed, first, fixed, partner))
        else:
            result.append((first, fixed, partner, fixed))
    return result


(ROOT / "in").mkdir(exist_ok=True)
(ROOT / "out").mkdir(exist_ok=True)
(ROOT / "in" / "1_sample.txt").write_text(SAMPLE_INPUT)
(ROOT / "out" / "1_sample.out").write_text(SAMPLE_OUTPUT)

write("2_edges", [
    [(0, 0, 5, 5)],
    [(0, 0, 5, 0), (5, 0, 5, 5), (5, 5, 0, 5), (0, 5, 0, 0)],
    [(0, 0, 5, 0), (2, 0, 7, 0)],
    [(0, 0, 3, 3), (0, 3, 3, 0)],
    [(0, 0, 2, 0), (2, 0, 2, 2), (2, 2, 0, 2), (0, 2, 0, 0),
     (4, 4, 6, 4), (6, 4, 6, 6), (6, 6, 4, 6), (4, 6, 4, 4)],
])
wide_rng = random.Random(24680)
write("3_wide", [
    random_segments(wide_rng, 100, 0, 20),
    random_segments(wide_rng, 100, 10 ** 9 - 500, 10 ** 9),
    random_segments(wide_rng, 100, -10 ** 9, -10 ** 9 + 500),
    random_segments(wide_rng, 100, 0, 3),
])
random_rng = random.Random(1958)
write("4_random", [random_segments(random_rng, random_rng.randint(1, 100), 0, 30) for _ in range(25)])
io_rng = random.Random(31415)
write("5_io", [random_segments(io_rng, 2, -10 ** 6, 10 ** 6) for _ in range(80000)])
