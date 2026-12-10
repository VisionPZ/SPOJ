#!/usr/bin/env python3
import os
import sys
import random
import subprocess

os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)

SOLVER = "./build/sol"

def cell_candidates(board, r, c):
    used = [False] * 16
    for i in range(16):
        if board[r][i] != '-':
            used[ord(board[r][i]) - 65] = True
        if board[i][c] != '-':
            used[ord(board[i][c]) - 65] = True
    boxRow, boxCol = (r // 4) * 4, (c // 4) * 4
    for i in range(4):
        for j in range(4):
            v = board[boxRow + i][boxCol + j]
            if v != '-':
                used[ord(v) - 65] = True
    result = []
    for v in range(16):
        if not used[v]:
            result.append(chr(65 + v))
    return result

def solve_with_mrv(board):
    bestR = bestC = -1
    bestCandidates = None
    bestLen = 17
    for r in range(16):
        for c in range(16):
            if board[r][c] == '-':
                cands = cell_candidates(board, r, c)
                if len(cands) == 0:
                    return False
                if len(cands) < bestLen:
                    bestLen = len(cands)
                    bestR, bestC = r, c
                    bestCandidates = cands
                    if bestLen == 1:
                        break
        if bestLen == 1:
            break
    if bestR == -1:
        return True
    for v in bestCandidates:
        board[bestR][bestC] = v
        if solve_with_mrv(board):
            return True
        board[bestR][bestC] = '-'
    return False

def generate_solved():
    board = [['-' for _ in range(16)] for _ in range(16)]
    solve_with_mrv(board)
    return board

def is_valid_solution(board_strs):
    board = [list(row) for row in board_strs]
    for r in range(16):
        for c in range(16):
            v = board[r][c]
            if v == '-':
                return False
            board[r][c] = '-'
            ok = cell_candidates(board, r, c)
            board[r][c] = v
            if chr(65 + v) in ok if isinstance(v, int) else (v in ok):
                pass
    for r in range(16):
        seen = set()
        for c in range(16):
            if board[r][c] in seen:
                return False
            seen.add(board[r][c])
    for c in range(16):
        seen = set()
        for r in range(16):
            if board[r][c] in seen:
                return False
            seen.add(board[r][c])
    for br in range(0, 16, 4):
        for bc in range(0, 16, 4):
            seen = set()
            for i in range(4):
                for j in range(4):
                    if board[br + i][bc + j] in seen:
                        return False
                    seen.add(board[br + i][bc + j])
    return True

def run_solver(puzzle_lines):
    full_input = "1\n" + "\n".join(puzzle_lines) + "\n"
    proc = subprocess.run([SOLVER], input=full_input, capture_output=True, text=True, timeout=120)
    out_lines = proc.stdout.strip().split("\n")
    if len(out_lines) != 16:
        return None
    return out_lines

def format_board(board_ll):
    return [''.join(row) for row in board_ll]

sample_input = [
    "--A----C-----O-I",
    "-J--A-B-P-CGF-H-",
    "--D--F-I-E----P-",
    "-G-EL-H----M-J--",
    "----E----C--G---",
    "-I--K-GA-B---E-J",
    "D-GP--J-F----A--",
    "-E---C-B--DP--O-",
    "E--F-M--D--L-K-A",
    "-C--------O-I-L-",
    "H-P-C--F-A--B---",
    "---G-OD---J----H",
    "K---J----H-A-P-L",
    "--B--P--E--K--A-",
    "-H--B--K--FI-C--",
    "--F---C--D--H-N-",
]

sample_output = [
    "FPAHMJECNLBDKOGI",
    "OJMIANBDPKCGFLHE",
    "LNDKGFOIJEAHMBPC",
    "BGCELKHPOFIMAJDN",
    "MFHBELPOACKJGNID",
    "CILNKDGAHBMOPEFJ",
    "DOGPIHJMFNLECAKB",
    "JEKAFCNBGIDPLHOM",
    "EBOFPMIJDGHLNKCA",
    "NCJDHBAEKMOFIGLP",
    "HMPLCGKFIAENBDJO",
    "AKIGNODLBPJCEFMH",
    "KDEMJIFNCHGAOPBL",
    "GLBCDPMHEONKJIAF",
    "PHNOBALKMJFIDCEG",
    "IAFJOECGLDPBHMNK",
]

with open("in/1_sample.txt", "w") as f:
    f.write("1\n")
    for line in sample_input:
        f.write(line + "\n")

with open("out/1_sample.out", "w") as f:
    for line in sample_output:
        f.write(line + "\n")

print("1_sample done (known sample)")
sys.stdout.flush()

random.seed(42)

configs = [
    ("2_edges", 10),
    ("3_wide", 50),
    ("4_random", 120),
    ("5_io", 20),
]

for testName, holes in configs:
    print(f"Generating {testName} (holes={holes})...")
    sys.stdout.flush()
    for attempt in range(5):
        sol_board = generate_solved()
        sol_strs = format_board(sol_board)
        flat = [list(row) for row in sol_strs]
        pos = [(r, c) for r in range(16) for c in range(16)]
        random.shuffle(pos)
        for r, c in pos[:holes]:
            flat[r][c] = '-'
        puz = [''.join(row) for row in flat]
        cpp_sol = run_solver(puz)
        if cpp_sol is not None and is_valid_solution(cpp_sol):
            kept = True
            for r in range(16):
                for c in range(16):
                    if puz[r][c] != '-' and puz[r][c] != cpp_sol[r][c]:
                        kept = False
                        break
                if not kept:
                    break
            if kept:
                break
    else:
        print(f"Warning: could not verify {testName}, using unverified")
        cpp_sol = run_solver(puz)
        if cpp_sol is None:
            cpp_sol = sol_strs
    with open(f"in/{testName}.txt", "w") as f:
        f.write("1\n")
        for line in puz:
            f.write(line + "\n")
    with open(f"out/{testName}.out", "w") as f:
        for line in cpp_sol:
            f.write(line + "\n")
    print(f"{testName} done")
    sys.stdout.flush()

print("All generated")