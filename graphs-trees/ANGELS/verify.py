#!/usr/bin/env python3
"""Verify solution output for ANGELS by comparing C solution against Python reference."""
import subprocess, glob, sys

def solve_bruteforce(R, C, grid):
    """Ford-Fulkerson with adjacency matrix and iterative BFS (all caps are 1)."""
    nrow = 0
    rowId = [[0]*C for _ in range(R)]
    for i in range(R):
        nrow += 1
        for j in range(C):
            if grid[i][j] == 'A':
                nrow += 1
            elif grid[i][j] == 'H':
                rowId[i][j] = nrow - 1

    ncol = 0
    colId = [[0]*C for _ in range(R)]
    for j in range(C):
        ncol += 1
        for i in range(R):
            if grid[i][j] == 'A':
                ncol += 1
            elif grid[i][j] == 'H':
                colId[i][j] = ncol - 1

    V = nrow + ncol + 2
    S, T = 0, V - 1
    G = [[0]*V for _ in range(V)]
    for i in range(nrow):
        G[S][1 + i] = 1
    for j in range(ncol):
        G[1 + nrow + j][T] = 1
    for i in range(R):
        for j in range(C):
            if grid[i][j] == 'H':
                G[1 + rowId[i][j]][1 + nrow + colId[i][j]] = 1

    flow = 0
    while True:
        q = [S]
        prev = [-1]*V
        prev[S] = S
        for u in q:
            for v in range(V):
                if prev[v] == -1 and G[u][v]:
                    prev[v] = u
                    q.append(v)
        if prev[T] == -1:
            break
        v = T
        while v != S:
            u = prev[v]
            G[u][v] -= 1
            G[v][u] += 1
            v = u
        flow += 1
    return flow

def read_cases(infile):
    with open(infile) as f:
        lines = f.read().strip().split("\n")
    t = int(lines[0])
    cases = []
    idx = 1
    for _ in range(t):
        R, C = map(int, lines[idx].split())
        idx += 1
        grid = []
        for _ in range(R):
            grid.append(lines[idx].split())
            idx += 1
        cases.append((R, C, grid))
    return cases

if __name__ == "__main__":
    any_fail = False
    for infile in sorted(glob.glob("in/*.txt")):
        base = infile[3:-4]
        cases = read_cases(infile)

        if not cases:
            continue

        total_cells = sum(R * C for R, C, _ in cases)
        if total_cells > 500:
            sol = subprocess.run(["./build/sol"], stdin=open(infile), stdout=subprocess.PIPE)
            out_lines = sol.stdout.decode().strip().split()
            if len(out_lines) != len(cases):
                print(f"FAIL {base}: expected {len(cases)} lines, got {len(out_lines)}")
                any_fail = True
                continue
            ok = all(v.isdigit() and int(v) >= 0 for v in out_lines)
            print(f"{'OK' if ok else 'FAIL'} {base} (large, output check)")
            if not ok:
                any_fail = True
            continue

        sol = subprocess.run(["./build/sol"], stdin=open(infile), stdout=subprocess.PIPE)
        out_lines = sol.stdout.decode().strip().split()
        out_idx = 0
        ok = True
        for R, C, grid in cases:
            expected = solve_bruteforce(R, C, grid)
            if out_idx >= len(out_lines):
                ok = False
                break
            got = int(out_lines[out_idx])
            out_idx += 1
            if got != expected:
                ok = False
                break

        if ok and out_idx == len(out_lines):
            print(f"OK {base}")
        else:
            print(f"FAIL {base}")
            any_fail = True

    if any_fail:
        sys.exit(1)
    print("all verified")