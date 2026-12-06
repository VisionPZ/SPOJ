#!/usr/bin/env python3
import sys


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


def main():
    if len(sys.argv) != 3:
        print("usage: check.py input.txt candidate.txt")
        return 2
    with open(sys.argv[1], encoding="ascii") as input_file:
        tokens = input_file.read().split()
    with open(sys.argv[2], encoding="ascii") as candidate_file:
        raw_lines = candidate_file.read().splitlines()
    position = 0
    case_count = int(tokens[position])
    position += 1
    grids = []
    for _ in range(case_count):
        rows = int(tokens[position])
        columns = int(tokens[position + 1])
        position += 2
        row_clues = []
        for _ in range(rows):
            clue = []
            while True:
                value = int(tokens[position])
                position += 1
                if value == 0:
                    break
                clue.append(value)
            row_clues.append(clue)
        column_clues = []
        for _ in range(columns):
            clue = []
            while True:
                value = int(tokens[position])
                position += 1
                if value == 0:
                    break
                clue.append(value)
            column_clues.append(clue)
        grid = []
        for _ in range(rows):
            while len(grid) <= _ and len(raw_lines) > 0:
                line = raw_lines.pop(0).strip()
                if not line:
                    continue
                grid.append(line)
                break
        if len(grid) != rows:
            print(f"case {len(grids) + 1}: missing grid lines")
            return 1
        for line in grid:
            if len(line) != columns or any(character not in ".*" for character in line):
                print(f"case {len(grids) + 1}: invalid grid line {line!r}")
                return 1
        for row in range(rows):
            if clues([1 if character == "*" else 0 for character in grid[row]]) != row_clues[row]:
                print(f"case {len(grids) + 1}: row {row + 1} clue mismatch")
                return 1
        for column in range(columns):
            values = [1 if grid[row][column] == "*" else 0 for row in range(rows)]
            if clues(values) != column_clues[column]:
                print(f"case {len(grids) + 1}: column {column + 1} clue mismatch")
                return 1
        grids.append(grid)
    return 0


if __name__ == "__main__":
    sys.exit(main())
