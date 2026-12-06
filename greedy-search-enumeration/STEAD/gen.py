#!/usr/bin/env python3
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def dinic_max_flow(N, B, pref, cap, lo, hi):
    nn = 1 + N + B + 1
    SRC = 0
    SNK = 1 + N + B
    graph = [[] for _ in range(nn)]

    def add(u, v, c):
        graph[u].append([v, c, len(graph[v])])
        graph[v].append([u, 0, len(graph[u]) - 1])

    for i in range(N):
        add(SRC, 1 + i, 1)
        for r in range(lo, hi + 1):
            add(1 + i, 1 + N + pref[i][r - 1] - 1, 1)
    for j in range(B):
        add(1 + N + j, SNK, cap[j])

    flow = 0
    INF = 10 ** 9
    while True:
        level = [-1] * nn
        q = [SRC]
        level[SRC] = 0
        for v in q:
            for to, c, rev in graph[v]:
                if c > 0 and level[to] < 0:
                    level[to] = level[v] + 1
                    q.append(to)
        if level[SNK] < 0:
            break
        it = [0] * nn

        def dfs(v, f):
            if v == SNK:
                return f
            for i in range(it[v], len(graph[v])):
                to, c, rev = graph[v][i]
                if c > 0 and level[v] + 1 == level[to]:
                    ret = dfs(to, min(f, c))
                    if ret:
                        graph[v][i][1] -= ret
                        graph[to][rev][1] += ret
                        return ret
                it[v] += 1
            return 0

        while True:
            pushed = dfs(SRC, INF)
            if not pushed:
                break
            flow += pushed
    return flow


def solve_bruteforce(N, B, pref, cap):
    best = B
    for lo in range(1, B + 1):
        for hi in range(lo, B + 1):
            if dinic_max_flow(N, B, pref, cap, lo, hi) == N:
                best = min(best, hi - lo + 1)
    return best


def oracle(text):
    tokens = text.split()
    cursor = 0
    N = int(tokens[cursor]); cursor += 1
    B = int(tokens[cursor]); cursor += 1
    pref = []
    for _ in range(N):
        row = [int(tokens[cursor + i]) for i in range(B)]
        cursor += B
        pref.append(row)
    cap = [int(tokens[cursor + i]) for i in range(B)]
    cursor += B

    lo = 0
    hi = B
    while lo < hi:
        mid = (lo + hi) // 2
        ok = False
        for start in range(1, B - mid + 2):
            if dinic_max_flow(N, B, pref, cap, start, start + mid - 1) == N:
                ok = True
                break
        if ok:
            hi = mid
        else:
            lo = mid + 1
    return str(lo) + "\n"


def write(name, cases):
    parts = []
    for N, B, pref, cap in cases:
        parts.append(f"{N} {B}\n")
        for row in pref:
            parts.append(" ".join(str(x) for x in row) + "\n")
        parts.append(" ".join(str(x) for x in cap) + "\n")
    input_text = "".join(parts)
    (ROOT / "in" / f"{name}.txt").write_text(input_text)
    (ROOT / "out" / f"{name}.out").write_text(oracle(input_text))


SAMPLE = [
    (6, 4, [
        [1, 2, 3, 4],
        [2, 3, 1, 4],
        [4, 2, 3, 1],
        [3, 1, 2, 4],
        [1, 3, 4, 2],
        [1, 4, 2, 3],
    ], [2, 1, 3, 2])
]

assert int(oracle("6 4\n1 2 3 4\n2 3 1 4\n4 2 3 1\n3 1 2 4\n1 3 4 2\n1 4 2 3\n2 1 3 2\n").strip()) == 2


def build():
    rng = random.Random(2026)

    edges = []

    edges.append((1, 1, [[1]], [1]))

    edges.append((1, 3, [[1, 2, 3]], [1, 0, 0]))

    edges.append((5, 2, [[1, 2]] * 5, [5, 0]))

    edges.append((5, 2, [[1, 2]] * 5, [3, 2]))

    edges.append((3, 3, [[1, 2, 3], [2, 1, 3], [3, 1, 2]], [1, 1, 1]))

    edges.append((4, 2, [[1, 2], [1, 2], [2, 1], [2, 1]], [1, 3]))

    write("2_edges", edges)

    wide = []
    N = 1000
    B = 20
    pref = []
    for i in range(N):
        row = list(range(1, B + 1))
        rng.shuffle(row)
        pref.append(row)
    cap = [N // B + 1] * (B - 1) + [N - (N // B + 1) * (B - 1)]
    wide.append((N, B, pref, cap))

    pref2 = []
    for i in range(N):
        row = list(range(1, B + 1))
        rng.shuffle(row)
        pref2.append(row)
    cap2 = [50] * 20
    wide.append((N, B, pref2, cap2))

    write("3_wide", wide)

    random_cases = []
    for _ in range(30):
        N = rng.randint(1, 50)
        B = rng.randint(1, 10)
        pref = []
        for i in range(N):
            row = list(range(1, B + 1))
            rng.shuffle(row)
            pref.append(row)
        cap = [rng.randint(0, N) for _ in range(B)]
        if sum(cap) < N:
            cap[rng.randint(0, B - 1)] += N - sum(cap)
        random_cases.append((N, B, pref, cap))

    for N, B, pref, cap in random_cases:
        if N <= 8 and B <= 4:
            text = f"{N} {B}\n"
            for row in pref:
                text += " ".join(str(x) for x in row) + "\n"
            text += " ".join(str(x) for x in cap) + "\n"
            oracle_ans = int(oracle(text).strip())
            brute_ans = solve_bruteforce(N, B, pref, cap)
            assert oracle_ans == brute_ans, f"Mismatch: {oracle_ans} vs {brute_ans}"

    write("4_random", random_cases)

    io_cases = []
    for _ in range(200):
        N = rng.randint(5, 30)
        B = rng.randint(2, 10)
        pref = []
        for i in range(N):
            row = list(range(1, B + 1))
            rng.shuffle(row)
            pref.append(row)
        cap = [rng.randint(0, N) for _ in range(B)]
        if sum(cap) < N:
            cap[rng.randint(0, B - 1)] += N - sum(cap)
        io_cases.append((N, B, pref, cap))
    write("5_io", io_cases)


(ROOT / "in").mkdir(exist_ok=True)
(ROOT / "out").mkdir(exist_ok=True)
write("1_sample", SAMPLE)
build()