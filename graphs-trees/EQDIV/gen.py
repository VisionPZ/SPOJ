#!/usr/bin/env python3
import os
import random

os.makedirs('in', exist_ok=True)
os.makedirs('out', exist_ok=True)

def solve_brute(grid, n):
    for regionId in range(1, n + 1):
        visited = set()
        start = None
        for r in range(n):
            for c in range(n):
                if grid[r][c] == regionId:
                    start = (r, c)
                    break
            if start:
                break
        if not start:
            return "wrong"
        stack = [start]
        visited.add(start)
        while stack:
            r, c = stack.pop()
            for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
                nr, nc = r + dr, c + dc
                if 0 <= nr < n and 0 <= nc < n and (nr, nc) not in visited and grid[nr][nc] == regionId:
                    visited.add((nr, nc))
                    stack.append((nr, nc))
        if len(visited) != n:
            return "wrong"
    return "good"

def generate_good(n):
    grid = [[n] * n for _ in range(n)]
    for regionId in range(1, n):
        for col in range(n):
            grid[regionId - 1][col] = regionId
    return grid

def grid_to_input_pairs(grid, n, regionId):
    pairs = []
    for r in range(n):
        for c in range(n):
            if grid[r][c] == regionId:
                pairs.append((r + 1, c + 1))
    while len(pairs) < n:
        pairs.append((1, 1))
    return ' '.join(f'{a} {b}' for a, b in pairs[:n])

sample_in = "2\n1 2 2 1\n5\n"
n = 5
good_grid = generate_good(n)
for regionId in range(1, n):
    sample_in += grid_to_input_pairs(good_grid, n, regionId) + '\n'
sample_in += "5\n"
wrong_pairs = {1: [(1,1),(1,2),(1,3),(2,1),(3,1)],
               2: [(2,2),(2,3),(3,2),(3,3),(4,1)],
               3: [(3,4),(3,5),(4,4),(4,5),(5,5)],
               4: [(5,2),(5,3),(5,4),(5,5),(1,4)]}
for regionId in range(1, n):
    sample_in += ' '.join(f'{a} {b}' for a, b in wrong_pairs[regionId]) + '\n'
sample_in += "0\n"

with open('in/1_sample.txt', 'w') as f:
    f.write(sample_in)

in_lines = sample_in.strip().split('\n')
idx = 0
out_lines = []
while idx < len(in_lines):
    n_val = int(in_lines[idx].strip())
    idx += 1
    if n_val == 0:
        break
    grid = [[n_val] * n_val for _ in range(n_val)]
    for regionId in range(1, n_val):
        line = in_lines[idx].strip()
        idx += 1
        parts = list(map(int, line.split()))
        for pr in range(min(n_val, len(parts) // 2)):
            a, b = parts[2*pr], parts[2*pr+1]
            grid[a-1][b-1] = regionId
    out_lines.append(solve_brute(grid, n_val))
with open('out/1_sample.out', 'w') as f:
    f.write('\n'.join(out_lines) + '\n')

testId = 2
for n_val in [1, 3, 4]:
    good_grid = generate_good(n_val)
    lines = [str(n_val)]
    for regionId in range(1, n_val):
        lines.append(grid_to_input_pairs(good_grid, n_val, regionId))
    lines.append('0')
    with open(f'in/{testId}_edges_good{n_val}.txt', 'w') as f:
        f.write('\n'.join(lines) + '\n')
    with open(f'out/{testId}_edges_good{n_val}.out', 'w') as f:
        f.write('good\n' if n_val >= 1 else '')
    testId += 1

n_val = 99
lines = [str(n_val)]
good_grid = generate_good(n_val)
for regionId in range(1, n_val):
    lines.append(grid_to_input_pairs(good_grid, n_val, regionId))
lines.append('0')
with open('in/3_wide.txt', 'w') as f:
    f.write('\n'.join(lines) + '\n')
with open('out/3_wide.out', 'w') as f:
    f.write('good\n')

random.seed(42)
for idx in range(3):
    n_val = random.randint(3, 30)
    good_grid = generate_good(n_val)
    lines = [str(n_val)]
    for regionId in range(1, n_val):
        lines.append(grid_to_input_pairs(good_grid, n_val, regionId))
    lines.append('0')
    with open(f'in/4_random_{idx}.txt', 'w') as f:
        f.write('\n'.join(lines) + '\n')
    with open(f'out/4_random_{idx}.out', 'w') as f:
        f.write('good\n')

n_val = 99
io_lines = []
good_grid = generate_good(n_val)
for tc in range(5):
    io_lines.append(str(n_val))
    for regionId in range(1, n_val):
        io_lines.append(grid_to_input_pairs(good_grid, n_val, regionId))
io_lines.append('0')
with open('in/5_io.txt', 'w') as f:
    f.write('\n'.join(io_lines) + '\n')
with open('out/5_io.out', 'w') as f:
    for _ in range(5):
        f.write('good\n')