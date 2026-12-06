#!/usr/bin/env python3
import os, random, subprocess

os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)

def solve_one(R, C, grid):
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
    adj = [[] for _ in range(V)]
    def add(u, v, c):
        adj[u].append([v, c, len(adj[v])])
        adj[v].append([u, 0, len(adj[u]) - 1])

    S, T = 0, V - 1
    for i in range(nrow):
        add(S, 1 + i, 1)
    for j in range(ncol):
        add(1 + nrow + j, T, 1)
    for i in range(R):
        for j in range(C):
            if grid[i][j] == 'H':
                add(1 + rowId[i][j], 1 + nrow + colId[i][j], 1)

    def bfs():
        dist = [-1] * V
        q = [S]
        dist[S] = 0
        for u in q:
            for v, c, _ in adj[u]:
                if c and dist[v] == -1:
                    dist[v] = dist[u] + 1
                    q.append(v)
        return dist[T] != -1, dist

    def dfs(u, f, dist, work):
        if u == T:
            return f
        while work[u] < len(adj[u]):
            v, c, rev = adj[u][work[u]]
            if c and dist[v] == dist[u] + 1:
                ret = dfs(v, min(f, c), dist, work)
                if ret:
                    adj[u][work[u]][1] -= ret
                    adj[v][rev][1] += ret
                    return ret
            work[u] += 1
        return 0

    flow = 0
    while True:
        ok, dist = bfs()
        if not ok:
            break
        work = [0] * V
        while True:
            f = dfs(S, 1 << 30, dist, work)
            if not f:
                break
            flow += f
    return str(flow)

def write_case(name, cases):
    t = len(cases)
    lines = [str(t)]
    for R, C, grid in cases:
        lines.append(f"{R} {C}")
        for row in grid:
            lines.append(" ".join(row))
    with open(f"in/{name}.txt", "w") as f:
        f.write("\n".join(lines) + "\n")
    with open(f"out/{name}.txt", "w") as f:
        for R, C, grid in cases:
            f.write(solve_one(R, C, grid) + "\n")

# 1_sample - from problem statement
write_case("1_sample", [
    (4, 7, [
        list("HHHHHHH"),
        list("HHHHHHH"),
        list("HHHHHHH"),
        list("HHHHHHH"),
    ]),
])

# 2_edges - edge cases
write_case("2_edges", [
    # Single cell H
    (1, 1, [list("H")]),
    # Single cell A
    (1, 1, [list("A")]),
    # Single cell D
    (1, 1, [list("D")]),
    # All D - no heaven
    (3, 3, [list("DDD"), list("DDD"), list("DDD")]),
    # All A - no vacant heavenly
    (3, 3, [list("AAA"), list("AAA"), list("AAA")]),
    # Mix: angels splitting rows/cols
    (2, 2, [list("HA"), list("HH")]),
])

# 3_blockers - angels block visibility
write_case("3_blockers", [
    # Single row with angel blocking
    (1, 5, [list("HHHHA")]),  # Only 1 row-group left of angel, 0 right (angel)
    # Angels split both row and column
    (3, 3, [
        list("HHH"),
        list("HAH"),
        list("HHH"),
    ]),
    # Two angels in same row
    (1, 6, [list("HHHAAH")]),
    # Cross pattern with angel in middle
    (5, 5, [
        list("HHHHH"),
        list("HHHHH"),
        list("HHAHH"),
        list("HHHHH"),
        list("HHHHH"),
    ]),
])

# 4_devil - blocked cells
write_case("4_devil", [
    # Devil blocking one cell
    (2, 2, [list("HH"), list("HD")]),
    # Checkerboard H/D
    (4, 4, [
        list("HDHD"),
        list("DHDH"),
        list("HDHD"),
        list("DHDH"),
    ]),
    # Mixed with angels and devils
    (3, 4, [
        list("HHDA"),
        list("ADHH"),
        list("HHHA"),
    ]),
])

# 5_large - random tests
random.seed(42)
def make_random(R, C, p_h=0.7, p_a=0.1, p_d=0.2):
    grid = []
    for i in range(R):
        row = []
        for j in range(C):
            r = random.random()
            if r < p_h:
                row.append('H')
            elif r < p_h + p_a:
                row.append('A')
            else:
                row.append('D')
        grid.append(row)
    return (R, C, grid)

write_case("5_large", [
    make_random(10, 10),
    make_random(30, 30),
    make_random(50, 50, 0.6, 0.2, 0.2),
])

# 6_io - stress test with 300x300
def make_stress():
    R, C = 300, 300
    grid = [['H'] * C for _ in range(R)]
    return (R, C, grid)

write_case("6_io", [make_stress()])