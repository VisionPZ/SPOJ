#!/usr/bin/env python3
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ROWS, COLS = 10, 15
CELLS = ROWS * COLS


def build_lines():
    lines = []
    for row in range(ROWS):
        lines.append([column * ROWS + row for column in range(COLS)])
    for diagonal in range(ROWS + COLS - 1):
        lines.append([column * ROWS + row for column in range(COLS)
                      for row in [diagonal - column] if 0 <= row < ROWS])
    for column in range(COLS):
        lines.append([column * ROWS + row for row in range(ROWS)])
    for diagonal in range(ROWS + COLS - 1):
        lines.append([column * ROWS + row for column in range(COLS)
                      for row in [column + ROWS - 1 - diagonal] if 0 <= row < ROWS])
    return lines


LINES = build_lines()
CELL_LINES = [[] for _ in range(CELLS)]
for line_index, line in enumerate(LINES):
    for cell in line:
        CELL_LINES[cell].append(line_index)


def sums_of(grid):
    result = []
    for line in LINES:
        result.append(sum(grid[cell // ROWS][cell % ROWS] for cell in line))
    return result


def solve(targets):
    values = [-1] * CELLS
    decided = [0] * len(LINES)
    current = [0] * len(LINES)
    trail = []
    dirty = list(range(len(LINES)))

    def assign(cell, value):
        if values[cell] != -1:
            return values[cell] == value
        values[cell] = value
        trail.append(cell)
        for line_index in CELL_LINES[cell]:
            current[line_index] += value
            decided[line_index] += 1
            dirty.append(line_index)
        return True

    def undo(mark):
        while len(trail) > mark:
            cell = trail.pop()
            value = values[cell]
            values[cell] = -1
            for line_index in CELL_LINES[cell]:
                current[line_index] -= value
                decided[line_index] -= 1
        dirty.clear()

    def propagate():
        while dirty:
            line_index = dirty.pop()
            unknown = [cell for cell in LINES[line_index] if values[cell] == -1]
            remaining = targets[line_index] - current[line_index]
            if remaining < 0 or remaining > len(unknown):
                return False
            if remaining == 0:
                for cell in unknown:
                    if not assign(cell, 0):
                        return False
            elif remaining == len(unknown):
                for cell in unknown:
                    if not assign(cell, 1):
                        return False
        return True

    def search():
        mark = len(trail)
        if not propagate():
            undo(mark)
            return None
        for cell in range(CELLS):
            if values[cell] == -1:
                for value in (0, 1):
                    branch_mark = len(trail)
                    if assign(cell, value):
                        result = search()
                        if result is not None:
                            return result
                    undo(branch_mark)
                undo(mark)
                return None
        return list(values)

    return search()


def oracle(text):
    tokens = [int(token) for token in text.split()]
    position = 0
    image_count = tokens[position]
    position += 1
    lines = []
    for image_index in range(image_count):
        targets = tokens[position:position + 73]
        position += 73
        flat = solve(targets)
        assert flat is not None
        if image_index:
            lines.append('')
        for row in range(ROWS):
            lines.append(''.join('#' if flat[column * ROWS + row] else '.'
                                 for column in range(COLS)))
    return '\n'.join(lines) + '\n'


SAMPLE_IN = """1
10 10 6 4 6 8 13 15 11 6
0 1 2 2 2 2 4 5 5 6 7 6 5 6 6 5 5 6 6 3 2 2 1 0
2 4 5 5 7 6 7 10 10 10 7 3 3 5 5
0 0 1 3 4 4 4 4 3 4 5 7 8 8 9 9 6 4 4 2 0 0 0 0
"""
SAMPLE_OUT = '\n'.join(line[1:] for line in [
    'X.##########....',
    'X.##########....',
    'X....######.....',
    'X......####.....',
    'X.......####..##',
    'X.......########',
    'X#####..########',
    'X###############',
    'X..#########..##',
    'X....######.....',
]) + '\n' 
assert oracle(SAMPLE_IN) == SAMPLE_OUT


def as_input(images):
    parts = [str(len(images))]
    for grid in images:
        parts.append(' '.join(str(value) for value in sums_of(grid)))
    return '\n'.join(parts) + '\n'


def row_image(pattern):
    return [[pattern[row] for row in range(ROWS)] for column in range(COLS)]


def column_image(pattern):
    return [[pattern[column] for row in range(ROWS)] for column in range(COLS)]


rng = random.Random(20261129)


def write(name, images, input_text=None, output_text=None):
    if input_text is None:
        input_text = as_input(images)
    if output_text is None:
        output_text = oracle(input_text)
    (ROOT / 'in' / (name + '.txt')).write_text(input_text)
    (ROOT / 'out' / (name + '.out')).write_text(output_text)


(ROOT / 'in').mkdir(exist_ok=True)
(ROOT / 'out').mkdir(exist_ok=True)

write('1_sample', [], SAMPLE_IN, SAMPLE_OUT)
all_off = row_image([0] * ROWS)
all_on = row_image([1] * ROWS)
write('2_edges', [all_off, all_on,
                  row_image([1] + [0] * 9),
                  row_image([0] * 9 + [1]),
                  column_image([1] + [0] * 14),
                  column_image([0] * 14 + [1]),
                  row_image([1] * 5 + [0] * 5)])
write('3_wide', [row_image([1 if row % 2 == 0 else 0 for row in range(ROWS)]),
                 column_image([1 if column % 2 == 0 else 0 for column in range(COLS)]),
                 row_image([1] * 10), row_image([0] * 10)])
random_images = []
for _ in range(12):
    maker = rng.choice([row_image, column_image])
    length = ROWS if maker is row_image else COLS
    random_images.append(maker([rng.randint(0, 1) for _ in range(length)]))
write('4_random', random_images)
write('5_io', [row_image([rng.randint(0, 1) for _ in range(ROWS)]) for _ in range(200)])
