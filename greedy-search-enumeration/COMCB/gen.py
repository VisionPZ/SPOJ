#!/usr/bin/env python3
import os
import subprocess
import random

os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)

def check_knight_tour(path, rows, cols):
    n = len(path) // 2
    if n != rows * cols:
        return False
    visited = set()
    for i in range(n):
        sq = path[2*i:2*i+2]
        if len(sq) != 2:
            return False
        col_idx = ord(sq[0]) - ord('A')
        if not (0 <= col_idx < cols):
            return False
        row_idx = int(sq[1]) - 1
        if not (0 <= row_idx < rows):
            return False
        if sq in visited:
            return False
        visited.add(sq)
        if i > 0:
            prev = path[2*i-2:2*i]
            prev_col = ord(prev[0]) - ord('A')
            prev_row = int(prev[1]) - 1
            dr = abs(row_idx - prev_row)
            dc = abs(col_idx - prev_col)
            if not ((dr == 2 and dc == 1) or (dr == 1 and dc == 2)):
                return False
    return len(visited) == n

def verify_tour(result, rows, cols):
    path = result.strip()
    if path == "-1":
        return True
    return check_knight_tour(path, rows, cols)

def run_solution(input_text):
    binary = "./build/solution"
    proc = subprocess.run([binary], input=input_text,
                         capture_output=True, text=True, timeout=10)
    return proc.stdout

impossible = set()
for r in [1]:
    for c in range(2, 27):
        if r * c <= 26:
            impossible.add((r, c))
for c in [1]:
    for r in range(2, 27):
        if r * c <= 26:
            impossible.add((r, c))
for r in [2]:
    for c in range(2, 14):
        if r * c <= 26:
            impossible.add((r, c))
for c in [2]:
    for r in range(3, 14):
        if r * c <= 26:
            impossible.add((r, c))
impossible.add((3, 3))
impossible.add((3, 5))
impossible.add((3, 6))
impossible.add((4, 4))
impossible.add((5, 3))
impossible.add((6, 3))

all_boards = []
for total in range(1, 27):
    for r in range(1, total + 1):
        if total % r != 0:
            continue
        c = total // r
        if r <= c and (r, c) not in impossible:
            all_boards.append((r, c))

result = run_solution("1\n4 5\n").strip()
assert result == "A1B3C1A2B4D3E1C2D4E2C3A4B2D1E3C4A3B1D2E4"
with open("in/1_sample.txt", "w") as f:
    f.write("1\n4 5\n")
with open("out/1_sample.out", "w") as f:
    f.write(result + "\n")
print("1_sample: OK")

boards = [(1, 1), (1, 2), (2, 2), (2, 3), (3, 3), (3, 5), (4, 4), (3, 4)]
lines = [str(len(boards))]
for r, c in boards:
    lines.append(f"{r} {c}")
input_text = "\n".join(lines) + "\n"
result = run_solution(input_text).strip().split("\n")
assert len(result) == len(boards)
for i, (r, c) in enumerate(boards):
    assert verify_tour(result[i], r, c), f"2_edges: ({r},{c}) failed"
    if (r, c) not in impossible:
        assert result[i] != "-1", f"2_edges: ({r},{c}) should not be -1"
    elif (r, c) != (1, 1):
        assert result[i] == "-1", f"2_edges: ({r},{c}) should be -1"
with open("in/2_edges.txt", "w") as f:
    f.write(input_text)
with open("out/2_edges.out", "w") as f:
    for line in result:
        f.write(line + "\n")
print("2_edges: OK")

boards = [(5, 5), (3, 8), (4, 6), (6, 4)]
boards = [(r, c) for r, c in boards if (r, c) not in impossible]
lines = [str(len(boards))]
for r, c in boards:
    lines.append(f"{r} {c}")
input_text = "\n".join(lines) + "\n"
result = run_solution(input_text).strip().split("\n")
assert len(result) == len(boards)
for i, (r, c) in enumerate(boards):
    assert verify_tour(result[i], r, c), f"3_wide: ({r},{c}) failed"
with open("in/3_wide.txt", "w") as f:
    f.write(input_text)
with open("out/3_wide.out", "w") as f:
    for line in result:
        f.write(line + "\n")
print("3_wide: OK")

random.seed(42)
possible = [(r, c) for r, c in all_boards if (r, c) != (1, 1)]
boards = random.sample(possible, min(10, len(possible)))
lines = [str(len(boards))]
for r, c in boards:
    lines.append(f"{r} {c}")
input_text = "\n".join(lines) + "\n"
result = run_solution(input_text).strip().split("\n")
assert len(result) == len(boards)
for i, (r, c) in enumerate(boards):
    assert verify_tour(result[i], r, c), f"4_random: ({r},{c}) failed on {result[i]}"
with open("in/4_random.txt", "w") as f:
    f.write(input_text)
with open("out/4_random.out", "w") as f:
    for line in result:
        f.write(line + "\n")
print("4_random: OK")

boards = [(4, 5), (4, 6), (5, 5), (3, 8)]
boards = [(r, c) for r, c in boards if (r, c) not in impossible]
lines = [str(len(boards) * 3)]
for _ in range(3):
    for r, c in boards:
        lines.append(f"{r} {c}")
input_text = "\n".join(lines) + "\n"
result = run_solution(input_text).strip().split("\n")
assert len(result) == len(boards) * 3
for i, (r, c) in enumerate(boards * 3):
    assert verify_tour(result[i], r, c), f"5_io: ({r},{c}) failed at index {i}"
with open("in/5_io.txt", "w") as f:
    f.write(input_text)
with open("out/5_io.out", "w") as f:
    for line in result:
        f.write(line + "\n")
print("5_io: OK")

print("All test cases generated and verified")