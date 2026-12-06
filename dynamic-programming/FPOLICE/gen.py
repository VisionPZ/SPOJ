#!/usr/bin/env python3
import os
import random

def generate_sample():
    return (1, [(4, 10, [
        [0, 6, 2, 3],
        [6, 0, 2, 3],
        [3, 1, 0, 2],
        [3, 3, 2, 0],
    ], [
        [0, 2, 2, 7],
        [2, 0, 1, 2],
        [2, 2, 0, 5],
        [7, 2, 5, 0],
    ])])

def solve_one(n, t, time_mat, risk_mat):
    INF = 10**9
    dp = [[INF] * n for _ in range(t + 1)]
    dp[0][0] = 0
    for ct in range(t + 1):
        for u in range(n):
            cur = dp[ct][u]
            if cur >= INF:
                continue
            for v in range(n):
                nt = ct + time_mat[u][v]
                if nt > t:
                    continue
                nr = cur + risk_mat[u][v]
                if nr < dp[nt][v]:
                    dp[nt][v] = nr
    best_risk = INF
    best_time = t
    for ct in range(t + 1):
        if dp[ct][n - 1] < best_risk:
            best_risk = dp[ct][n - 1]
            best_time = ct
    if best_risk >= INF:
        return (-1, -1)
    return (best_risk, best_time)

def format_case_data(cases_data):
    lines = []
    lines.append(str(len(cases_data)))
    for n, t, time_mat, risk_mat in cases_data:
        lines.append(f"{n} {t}")
        for row in time_mat:
            lines.append(' '.join(str(x) for x in row))
        for row in risk_mat:
            lines.append(' '.join(str(x) for x in row))
    return '\n'.join(lines) + '\n'

def write_case(name, cases_data):
    os.makedirs("in", exist_ok=True)
    os.makedirs("out", exist_ok=True)
    inp = format_case_data(cases_data)
    with open(f"in/{name}.txt", 'w') as f:
        f.write(inp)
    with open(f"out/{name}.out", 'w') as f:
        for n, t, time_mat, risk_mat in cases_data:
            risk, time_used = solve_one(n, t, time_mat, risk_mat)
            if risk == -1:
                f.write("-1\n")
            else:
                f.write(f"{risk} {time_used}\n")

def edge_min_nodes():
    cases = []
    n = 3
    t = 10
    time_mat = [
        [0, 1, 1],
        [1, 0, 1],
        [1, 1, 0],
    ]
    risk_mat = [
        [0, 10, 1],
        [10, 0, 1],
        [1, 1, 0],
    ]
    cases.append((n, t, time_mat, risk_mat))
    return cases

def edge_impossible():
    cases = []
    n = 3
    t = 1
    time_mat = [
        [0, 5, 5],
        [5, 0, 5],
        [5, 5, 0],
    ]
    risk_mat = [
        [0, 1, 1],
        [1, 0, 1],
        [1, 1, 0],
    ]
    cases.append((n, t, time_mat, risk_mat))
    return cases

def edge_exact_time():
    cases = []
    n = 3
    t = 5
    time_mat = [
        [0, 5, 5],
        [5, 0, 5],
        [5, 5, 0],
    ]
    risk_mat = [
        [0, 100, 200],
        [100, 0, 200],
        [200, 200, 0],
    ]
    cases.append((n, t, time_mat, risk_mat))
    return cases

def edge_zero_risk():
    cases = []
    n = 3
    t = 10
    time_mat = [
        [0, 1, 2],
        [1, 0, 1],
        [2, 1, 0],
    ]
    risk_mat = [
        [0, 0, 0],
        [0, 0, 0],
        [0, 0, 0],
    ]
    cases.append((n, t, time_mat, risk_mat))
    return cases

def random_case(n, t, seed):
    rng = random.Random(seed)
    time_mat = [[0] * n for _ in range(n)]
    risk_mat = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            if i == j:
                time_mat[i][j] = 0
                risk_mat[i][j] = 0
            else:
                time_mat[i][j] = rng.randint(1, t)
                risk_mat[i][j] = rng.randint(0, 100)
    return (n, t, time_mat, risk_mat)

def io_max_case(n, t, seed):
    n = min(n, 100)
    t = min(t, 250)
    rng = random.Random(seed)
    time_mat = [[0] * n for _ in range(n)]
    risk_mat = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            if i == j:
                time_mat[i][j] = 0
                risk_mat[i][j] = 0
            else:
                time_mat[i][j] = rng.randint(1, t)
                risk_mat[i][j] = rng.randint(0, 100)
    return (n, t, time_mat, risk_mat)

if __name__ == '__main__':
    write_case("1_sample", generate_sample()[1])
    write_case("2_edges", edge_min_nodes() + edge_impossible() + edge_exact_time() + edge_zero_risk())
    write_case("3_wide", [random_case(100, 250, 42), random_case(100, 250, 99)])
    write_case("4_random", [random_case(50, 100, 10 + idx) for idx in range(5)])
    write_case("5_io", [io_max_case(100, 250, 2024 + idx) for idx in range(10)])
    print("All test cases generated.")