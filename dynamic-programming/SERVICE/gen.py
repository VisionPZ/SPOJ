#!/usr/bin/env python3
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def render(cases):
    lines = [str(len(cases))]
    for cost, requests in cases:
        lines.append(f"{len(cost)} {len(requests)}")
        for row in cost:
            lines.append(" ".join(str(v) for v in row))
        lines.append(" ".join(str(v + 1) for v in requests))
    return "\n".join(lines) + "\n"

def oracle(text):
    lines = text.strip().splitlines()
    cursor = 0
    tc = int(lines[cursor]); cursor += 1
    answers = []
    for _ in range(tc):
        m, n = map(int, lines[cursor].split()); cursor += 1
        cost = [list(map(int, lines[cursor + i].split())) for i in range(m)]
        cursor += m
        req = [int(x) - 1 for x in lines[cursor].split()]; cursor += 1
        INF = 10 ** 9
        dp = [[INF] * m for _ in range(m)]
        dp[1][2] = cost[0][req[0]]
        dp[0][2] = cost[1][req[0]]
        dp[0][1] = cost[2][req[0]]
        for k in range(1, n):
            prev = req[k - 1]
            cur = req[k]
            ndp = [[INF] * m for _ in range(m)]
            for a in range(m):
                for b in range(m):
                    v = dp[a][b]
                    if v >= INF:
                        continue
                    if a == b or a == prev or b == prev:
                        continue
                    na, nb = prev, b
                    if na != nb and na != cur and nb != cur:
                        if v + cost[a][cur] < ndp[na][nb]:
                            ndp[na][nb] = v + cost[a][cur]
                    na, nb = a, prev
                    if na != nb and na != cur and nb != cur:
                        if v + cost[b][cur] < ndp[na][nb]:
                            ndp[na][nb] = v + cost[b][cur]
                    na, nb = a, b
                    if na != nb and na != cur and nb != cur:
                        if v + cost[prev][cur] < ndp[na][nb]:
                            ndp[na][nb] = v + cost[prev][cur]
            dp = ndp
        ans = min(dp[i][j] for i in range(m) for j in range(m)
                  if i != j and i != req[-1] and j != req[-1])
        answers.append(str(ans))
    return "\n".join(answers) + "\n"

def brute_small(m, cost, req):
    INF = 10 ** 9
    best = INF
    def distinct(a, b, c):
        return a != b and a != c and b != c
    def dfs(idx, total, staff):
        nonlocal best
        if idx == len(req):
            if total < best:
                best = total
            return
        if total >= best:
            return
        target = req[idx]
        for s in range(3):
            old = staff[s]
            if old == target:
                dfs(idx + 1, total, staff)
            else:
                new_staff = staff[:]
                new_staff[s] = target
                if distinct(*new_staff):
                    dfs(idx + 1, total + cost[old][target], new_staff)
    dfs(0, 0, [0, 1, 2])
    return best

SAMPLE_COST = [
    [0, 1, 2, 3, 4],
    [1, 0, 2, 3, 4],
    [2, 2, 0, 1, 3],
    [3, 3, 1, 0, 2],
    [4, 4, 3, 2, 0],
]
SAMPLE_REQ = [4, 2, 3, 1]
SAMPLE_INPUT = render([(SAMPLE_COST, SAMPLE_REQ)])
SAMPLE_OUTPUT = oracle(SAMPLE_INPUT)
assert SAMPLE_OUTPUT.strip() == str(brute_small(5, SAMPLE_COST, SAMPLE_REQ))
assert oracle(render([(SAMPLE_COST, SAMPLE_REQ)])) == SAMPLE_OUTPUT

def random_cost(m):
    c = [[0] * m for _ in range(m)]
    for i in range(m):
        for j in range(m):
            if i != j:
                c[i][j] = random.randint(1, 100)
    return c

random.seed(71)
for _ in range(50):
    m = random.randint(4, 7)
    n = random.randint(1, 5)
    cost = random_cost(m)
    req = [random.randint(0, m - 1) for _ in range(n)]
    a = oracle(render([(cost, req)]))
    b = str(brute_small(m, cost, req)) + "\n"
    assert a == b, f"m={m} n={n} oracle={a!r} brute={b!r}"

random.seed(72)
for _ in range(100):
    m = random.randint(4, 10)
    n = random.randint(1, 8)
    cost = random_cost(m)
    req = [random.randint(0, m - 1) for _ in range(n)]
    a = oracle(render([(cost, req)]))
    b = str(brute_small(m, cost, req)) + "\n"
    assert a == b, f"m={m} n={n} oracle={a!r} brute={b!r}"

def write(name, cases):
    input_text = render(cases)
    (ROOT / "in" / f"{name}.txt").write_text(input_text)
    (ROOT / "out" / f"{name}.out").write_text(oracle(input_text))

def build():
    m = 200
    cost = [[0] * m for _ in range(m)]
    for i in range(m):
        for j in range(m):
            if i != j:
                cost[i][j] = random.randint(1, 100)
    write("2_edges", [
        ([[0, 10, 10], [10, 0, 10], [10, 10, 0]], [2, 0, 1]),
        ([[0, 1, 1], [1, 0, 1], [1, 1, 0]], [1] * 10),
        (cost, [0, 1, 2, 0, 1, 2]),
    ])

    random.seed(2026)
    write("3_wide", [
        (random_cost(200), [random.randint(0, 199) for _ in range(1000)]),
    ])

    random.seed(31337)
    write("4_random", [
        (random_cost(200), [random.randint(0, 199) for _ in range(1000)]),
    ])

    random.seed(4242)
    write("5_io", [
        (random_cost(200), [random.randint(0, 199) for _ in range(1000)]),
    ])

(ROOT / "in").mkdir(exist_ok=True)
(ROOT / "out").mkdir(exist_ok=True)
write("1_sample", [(SAMPLE_COST, SAMPLE_REQ)])
build()