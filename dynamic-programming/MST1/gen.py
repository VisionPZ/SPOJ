from collections import deque
import os, random


def oracle_bfs(n):
    if n <= 1:
        return 0
    seen = {n: 0}
    queue = deque([n])
    while queue:
        cur = queue.popleft()
        steps = seen[cur] + 1
        cands = [cur - 1]
        if cur % 2 == 0:
            cands.append(cur // 2)
        if cur % 3 == 0:
            cands.append(cur // 3)
        for nxt in cands:
            if nxt == 1:
                return steps
            if nxt not in seen:
                seen[nxt] = steps
                queue.append(nxt)
    return 0


def oracle_dp(limit):
    dp = [0] * (limit + 1)
    for i in range(2, limit + 1):
        best = dp[i - 1] + 1
        if i % 2 == 0 and dp[i // 2] + 1 < best:
            best = dp[i // 2] + 1
        if i % 3 == 0 and dp[i // 3] + 1 < best:
            best = dp[i // 3] + 1
        dp[i] = best
    return dp


SMALL_DP = oracle_dp(5000)
assert SMALL_DP[1] == 0
assert SMALL_DP[4] == 2
assert SMALL_DP[7] == 3
assert SMALL_DP[10] == 3
assert oracle_bfs(10) == 3
assert oracle_bfs(19) == 4


def oracle(n):
    if n <= 5000:
        return SMALL_DP[n]
    return oracle_bfs(n)


def write(name, cases):
    with open(f"in/{name}.txt", "w") as f:
        f.write(f"{len(cases)}\n" + "".join(f"{n}\n" for n in cases))
    with open(f"out/{name}.out", "w") as f:
        f.write("".join(f"Case {i}: {oracle(n)}\n" for i, n in enumerate(cases, 1)))


os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)

write("1_sample", [1, 4, 7])

write("2_edges", [1, 2, 3, 5, 6, 10, 11, 100, 1000, 19999999, 20000000])

write("3_wide", [20000000 - i for i in range(20)])

rng = random.Random(20261128)
rnd = [rng.randint(1, 20000000) for _ in range(50)]
write("4_random", rnd)

pool = [20000000 - i for i in range(50)]
write("5_io", [pool[i % len(pool)] for i in range(100)])

print("generated", len(rnd), "random cases")
