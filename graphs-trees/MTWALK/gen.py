#!/usr/bin/env python3
import os
import random

random.seed(42)
os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)

def make_input(grid):
    n = len(grid)
    lines = [str(n)]
    for row in grid:
        lines.append(" ".join(str(v) for v in row))
    return "\n".join(lines) + "\n"

def solve_bruteforce(grid):
    n = len(grid)
    if n == 1:
        return 0
    height_range = 111
    best = height_range
    for low in range(height_range):
        for high in range(low, height_range):
            diff = high - low
            if diff >= best:
                break
            if grid[0][0] < low or grid[0][0] > high:
                continue
            if grid[n-1][n-1] < low or grid[n-1][n-1] > high:
                continue
            visited = [[0]*n for _ in range(n)]
            stack = [(0, 0)]
            visited[0][0] = 1
            while stack:
                r, c = stack.pop()
                if r == n-1 and c == n-1:
                    best = diff
                    break
                for dr, dc in ((-1,0),(1,0),(0,-1),(0,1)):
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < n and 0 <= nc < n and not visited[nr][nc]:
                        if low <= grid[nr][nc] <= high:
                            visited[nr][nc] = 1
                            stack.append((nr, nc))
    return best

def gen_sample():
    grid = [
        [1, 1, 3, 6, 8],
        [1, 2, 2, 5, 5],
        [4, 4, 0, 3, 3],
        [8, 0, 2, 3, 4],
        [4, 3, 0, 2, 1],
    ]
    inp = make_input(grid)
    out = str(solve_bruteforce(grid)) + "\n"
    with open("in/1_sample.txt", "w") as f:
        f.write(inp)
    with open("out/1_sample.txt", "w") as f:
        f.write(out)

def gen_edge():
    grid = [[5]]
    inp = make_input(grid)
    out = str(solve_bruteforce(grid)) + "\n"
    with open("in/2_edge_single.txt", "w") as f:
        f.write(inp)
    with open("out/2_edge_single.txt", "w") as f:
        f.write(out)
    n = 10
    grid = [[7]*n for _ in range(n)]
    inp = make_input(grid)
    out = str(solve_bruteforce(grid)) + "\n"
    with open("in/2_edge_flat.txt", "w") as f:
        f.write(inp)
    with open("out/2_edge_flat.txt", "w") as f:
        f.write(out)
    n = 7
    grid = [[10]*n for _ in range(n)]
    for i in range(n):
        grid[i][0] = 0
        grid[i][n-1] = 20
    inp = make_input(grid)
    out = str(solve_bruteforce(grid)) + "\n"
    with open("in/2_edge_corridor.txt", "w") as f:
        f.write(inp)
    with open("out/2_edge_corridor.txt", "w") as f:
        f.write(out)

def gen_random():
    for label, n in [("small", 10), ("medium", 30), ("large", 100)]:
        grid = [[random.randint(0, 110) for _ in range(n)] for _ in range(n)]
        inp = make_input(grid)
        out = str(solve_bruteforce(grid)) + "\n"
        with open(f"in/3_random_{label}.txt", "w") as f:
            f.write(inp)
        with open(f"out/3_random_{label}.txt", "w") as f:
            f.write(out)

def gen_wide():
    n = 100
    grid = [[0]*n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            grid[i][j] = (i + j) % 111
    inp = make_input(grid)
    out = str(solve_bruteforce(grid)) + "\n"
    with open("in/4_wide_staircase.txt", "w") as f:
        f.write(inp)
    with open("out/4_wide_staircase.txt", "w") as f:
        f.write(out)

def gen_io():
    n = 100
    grid = [[0]*n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            if i == 0 or j == 0 or i == n-1 or j == n-1:
                grid[i][j] = 0
            else:
                grid[i][j] = 110
    inp = make_input(grid)
    out = str(solve_bruteforce(grid)) + "\n"
    with open("in/5_io_max.txt", "w") as f:
        f.write(inp)
    with open("out/5_io_max.txt", "w") as f:
        f.write(out)

gen_sample()
gen_edge()
gen_random()
gen_wide()
gen_io()