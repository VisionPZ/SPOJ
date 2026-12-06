#!/usr/bin/env python3
"""
Generator for HKNAP - Huge Knap Sack
"""
import random
import sys
import os

os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)

def solve_one(N, S, Y, C, items):
    best_volume = [0] * 18
    period = 1
    for W, V in items:
        if best_volume[V] < W:
            best_volume[V] = W
    for V in range(1, 18):
        if best_volume[V] > 0:
            g = __import__('math').gcd(period, V)
            period = period // g * V
    best_weight = [0] * (period + 1)
    for vol in range(1, period + 1):
        for v in range(1, 18):
            if best_volume[v] > 0 and v <= vol:
                cand = best_weight[vol - v] + best_volume[v]
                if best_weight[vol] < cand:
                    best_weight[vol] = cand
    period_weight = best_weight[period]
    dp = [0] * (S + 1)
    for i in range(1, S + 1):
        for ns in range(1, i + 1):
            total_vol = ns * Y
            val = period_weight * (total_vol // period) + best_weight[total_vol % period]
            val -= (ns - 1) * C
            cand = dp[i - ns] + val
            if dp[i] < cand:
                dp[i] = cand
    return dp[S]

def gen_sample():
    N = 2
    S = 3
    Y = 10
    C = 5
    items = [(10, 3), (15, 4)]
    ans = solve_one(N, S, Y, C, items)
    in_lines = [f"{N} {S} {Y}", str(C)]
    for W, V in items:
        in_lines.append(f"{W} {V}")
    return ["1"] + in_lines, [str(ans)]

def gen_edges():
    N = 1
    S = 1
    Y = 5
    C = 0
    items = [(7, 3)]
    ans = solve_one(N, S, Y, C, items)
    in_lines = [f"{N} {S} {Y}", str(C)]
    for W, V in items:
        in_lines.append(f"{W} {V}")
    return ["1"] + in_lines, [str(ans)]

def gen_edges2():
    N = 1
    S = 5
    Y = 7
    C = 100
    items = [(5, 2)]
    ans = solve_one(N, S, Y, C, items)
    in_lines = [f"{N} {S} {Y}", str(C)]
    for W, V in items:
        in_lines.append(f"{W} {V}")
    return ["1"] + in_lines, [str(ans)]

def gen_edges3():
    N = 3
    S = 2
    Y = 5
    C = 0
    items = [(3, 1), (7, 2), (12, 3)]
    ans = solve_one(N, S, Y, C, items)
    in_lines = [f"{N} {S} {Y}", str(C)]
    for W, V in items:
        in_lines.append(f"{W} {V}")
    return ["1"] + in_lines, [str(ans)]

def gen_wide():
    random.seed(42)
    N = 10
    S = 100
    Y = 20
    C = 5
    items = []
    used_vols = set()
    for _ in range(N):
        attempts = 0
        while attempts < 20:
            V = random.randint(1, 17)
            if V not in used_vols:
                used_vols.add(V)
                W = random.randint(1, 100)
                items.append((W, V))
                break
            attempts += 1
    N = len(items)
    ans = solve_one(N, S, Y, C, items)
    in_lines = [f"{N} {S} {Y}", str(C)]
    for W, V in items:
        in_lines.append(f"{W} {V}")
    return ["1"] + in_lines, [str(ans)]

def gen_wide2():
    random.seed(123)
    N = 12
    S = 500
    Y = 100
    C = 50
    items = []
    used_vols = set()
    for _ in range(N):
        attempts = 0
        while attempts < 20:
            V = random.randint(1, 17)
            if V not in used_vols:
                used_vols.add(V)
                W = random.randint(1, 1000)
                items.append((W, V))
                break
            attempts += 1
    N = len(items)
    ans = solve_one(N, S, Y, C, items)
    in_lines = [f"{N} {S} {Y}", str(C)]
    for W, V in items:
        in_lines.append(f"{W} {V}")
    return ["1"] + in_lines, [str(ans)]

def gen_random():
    random.seed(99)
    T = 5
    cases = []
    for _ in range(T):
        S = random.randint(1, 20)
        Y = random.randint(5, 30)
        C = random.randint(0, 20)
        items = []
        used_vols = set()
        targetN = random.randint(2, 8)
        for _ in range(targetN):
            attempts = 0
            while attempts < 20:
                V = random.randint(1, 17)
                if V not in used_vols:
                    used_vols.add(V)
                    W = random.randint(1, 200)
                    items.append((W, V))
                    break
                attempts += 1
        N = len(items)
        ans = solve_one(N, S, Y, C, items)
        case_in = [f"{N} {S} {Y}", str(C)]
        for W, V in items:
            case_in.append(f"{W} {V}")
        cases.append((case_in, str(ans)))
    in_lines = [str(T)]
    out_lines = []
    for cin, cout in cases:
        in_lines.extend(cin)
        out_lines.append(cout)
    return in_lines, out_lines

def gen_io():
    N = 17
    S = 1000
    Y = 1000
    C = 10
    items = []
    for V in range(1, 18):
        W = V * 10
        items.append((W, V))
    ans = solve_one(N, S, Y, C, items)
    in_lines = [f"{N} {S} {Y}", str(C)]
    for W, V in items:
        in_lines.append(f"{W} {V}")
    return ["1"] + in_lines, [str(ans)]

tests = [
    ("1_sample", gen_sample),
    ("2_edges", gen_edges),
    ("3_edges2", gen_edges2),
    ("4_edges3", gen_edges3),
    ("5_wide", gen_wide),
    ("6_wide2", gen_wide2),
    ("7_random", gen_random),
    ("8_io", gen_io),
]

for name, gen_fn in tests:
    in_lines, out_lines = gen_fn()
    in_text = "\n".join(in_lines) + ("\n" if in_lines else "")
    out_text = "\n".join(out_lines) + ("\n" if out_lines else "")
    with open(f"in/{name}.txt", "w") as f:
        f.write(in_text)
    with open(f"out/{name}.out", "w") as f:
        f.write(out_text)
    print(f"Generated {name}: {len(in_text)} bytes in, {len(out_text)} bytes out")