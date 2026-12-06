#!/usr/bin/env python3
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def perimeter(grid, click_row, click_col, rows, cols):
    if grid[click_row][click_col] != 'X':
        return 0
    from collections import deque
    visited = [[False]*cols for _ in range(rows)]
    q = deque()
    q.append((click_row, click_col))
    visited[click_row][click_col] = True
    total = 0
    dr = [-1, -1, -1, 0, 0, 1, 1, 1]
    dc = [-1, 0, 1, -1, 1, -1, 0, 1]
    while q:
        r, c = q.popleft()
        total += 4
        if r > 0 and grid[r-1][c] == 'X':
            total -= 1
        if r + 1 < rows and grid[r+1][c] == 'X':
            total -= 1
        if c > 0 and grid[r][c-1] == 'X':
            total -= 1
        if c + 1 < cols and grid[r][c+1] == 'X':
            total -= 1
        for d in range(8):
            nr, nc = r + dr[d], c + dc[d]
            if 0 <= nr < rows and 0 <= nc < cols and not visited[nr][nc] and grid[nr][nc] == 'X':
                visited[nr][nc] = True
                q.append((nr, nc))
    return total


def oracle(text):
    lines = text.strip().splitlines()
    idx = 0
    answers = []
    while idx < len(lines):
        parts = lines[idx].split()
        idx += 1
        rows = int(parts[0])
        cols = int(parts[1])
        click_r = int(parts[2]) - 1
        click_c = int(parts[3]) - 1
        if rows == 0:
            break
        grid = []
        for _ in range(rows):
            grid.append(list(lines[idx].strip()))
            idx += 1
        answers.append(str(perimeter(grid, click_r, click_c, rows, cols)))
    return "\n".join(answers) + "\n"


SAMPLE = """2 2 2 2
XX
XX
6 4 2 3
.XXX
.XXX
.XXX
...X
..X.
X...
5 6 1 3
.XXXX.
X....X
..XX.X
.X...X
..XXX.
7 7 2 6
XXXXXXX
XX...XX
X..X..X
X..X...
X..X..X
X.....X
XXXXXXX
7 7 4 4
XXXXXXX
XX...XX
X..X..X
X..X...
X..X..X
X.....X
XXXXXXX
0 0 0 0
"""
SAMPLE_OUT = "8\n18\n40\n48\n8\n"
assert oracle(SAMPLE) == SAMPLE_OUT, f"oracle mismatch:\n{oracle(SAMPLE)!r} vs {SAMPLE_OUT!r}"

# Edge case: single X
assert oracle("1 1 1 1\nX\n0 0 0 0\n") == "4\n"
# Click on empty space -> 0
assert oracle("1 1 1 1\n.\n0 0 0 0\n") == "0\n"
# Edge case: 2x2 all X
assert oracle("2 2 1 1\nXX\nXX\n0 0 0 0\n") == "8\n"
# Two disconnected objects, click on one
assert oracle("2 3 1 1\nX..\nX..\n0 0 0 0\n") == "6\n"


def cases_to_text(cases):
    lines = []
    for rows, cols, click_r, click_c, grid in cases:
        lines.append(f"{rows} {cols} {click_r} {click_c}")
        for row in grid:
            lines.append("".join(row))
    lines.append("0 0 0 0")
    return "\n".join(lines) + "\n"


def write(name, text):
    (ROOT / "in" / f"{name}.txt").write_text(text)
    (ROOT / "out" / f"{name}.out").write_text(oracle(text))


def build():
    rng = random.Random(20261126)

    # Edge cases
    edges = []
    edges.append((1, 1, 1, 1, ["X"]))
    edges.append((1, 1, 1, 1, ["."]))  # click on empty space, no object
    edges.append((2, 2, 1, 1, ["X.", ".."]))
    edges.append((2, 2, 1, 1, ["XX", "XX"]))
    edges.append((3, 3, 2, 2, ["X.X", "...", "X.X"]))
    edges.append((5, 5, 3, 3, ["XXXXX", "X...X", "X...X", "X...X", "XXXXX"]))
    edges.append((3, 3, 1, 1, ["X..", "XX.", "..."]))
    write("2_edges", cases_to_text(edges))

    # Wide (max size 20x20 = 400 cells, full grid of X)
    wide_cases = []
    wide_cases.append((20, 20, 10, 10, ["X" * 20 for _ in range(20)]))
    write("3_wide", cases_to_text(wide_cases))

    # Random cases
    random_cases = []
    for _ in range(100):
        rows = rng.randint(1, 20)
        cols = rng.randint(1, 20)
        grid = []
        for _ in range(rows):
            row = ["X" if rng.random() < 0.35 else "." for _ in range(cols)]
            grid.append(row)
        # Find at least one X to click on
        all_x = [(r, c) for r in range(rows) for c in range(cols) if grid[r][c] == "X"]
        if all_x:
            click_r, click_c = rng.choice(all_x)
        else:
            grid[0][0] = "X"
            click_r, click_c = 0, 0
        random_cases.append((rows, cols, click_r + 1, click_c + 1, grid))
    write("4_random", cases_to_text(random_cases))

    # Max output: many small cases
    io_cases = []
    for _ in range(100):
        rows = 1
        cols = 1
        grid = ["X"]
        io_cases.append((rows, cols, 1, 1, grid))
    # Also some bigger cases that maximize perimeter
    io_cases.append((20, 20, 1, 1, ["X" * 20 for _ in range(20)]))
    io_cases.append((20, 1, 1, 1, ["X" for _ in range(20)]))
    write("5_io", cases_to_text(io_cases))


(ROOT / "in").mkdir(exist_ok=True)
(ROOT / "out").mkdir(exist_ok=True)
write("1_sample", SAMPLE)
build()