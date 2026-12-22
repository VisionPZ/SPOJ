#!/usr/bin/env python3
from collections import deque
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

INT_MIN = -2147483648
INT_MAX = 2147483647
MAX_N = 100000
MAX_DIM = 200

SAMPLE_INPUT = """3
3
3 1 2
2
1 1 5 3
1 2 5 2
6 4 5 6 1 3 2
1
1 1 8 10
10
2 6 7 4 5 3 1 9 10 8
2
1 1 5 5
3 6 5 5
"""

SAMPLE_EXPECTED = """Case #1:
+-o
|  
o+ 
 | 
 o 

-o
+ 
| 
o 

Case #2:
+--o+     
|   |     
o-+ o+    
  |  |    
 +o  o    
 |        
 o        

Case #3:
+o---
|    
o  +-
   | 
  +o+

o+   
 |   
 o-+ 
   | 
  +o+

"""


def render_fragments(n, left_child, right_child, depth, queries):
    out = []
    for r0, c0, ri, ci in queries:
        r1 = r0 + ri - 1
        c1 = c0 + ci - 1
        grid = [[" "] * ci for _ in range(ri)]
        for u in range(n):
            row = depth[u] * 2 + 1
            if row > r1 or row + 1 < r0:
                continue
            col = u + 1
            lc = left_child[u]
            rc = right_child[u]
            if r0 <= row <= r1:
                gr = grid[row - r0]
                if c0 <= col <= c1:
                    gr[col - c0] = "o"
                if lc != -1:
                    lcol = lc + 1
                    if c0 <= lcol <= c1:
                        gr[lcol - c0] = "+"
                    dl = lcol + 1 if lcol + 1 > c0 else c0
                    dr = col - 1 if col - 1 < c1 else c1
                    if dl <= dr:
                        for cc in range(dl - c0, dr - c0 + 1):
                            gr[cc] = "-"
                if rc != -1:
                    rcol = rc + 1
                    if c0 <= rcol <= c1:
                        gr[rcol - c0] = "+"
                    dl = col + 1 if col + 1 > c0 else c0
                    dr = rcol - 1 if rcol - 1 < c1 else c1
                    if dl <= dr:
                        for cc in range(dl - c0, dr - c0 + 1):
                            gr[cc] = "-"
            if r0 <= row + 1 <= r1:
                pr = grid[row + 1 - r0]
                if lc != -1:
                    lcol = lc + 1
                    if c0 <= lcol <= c1:
                        pr[lcol - c0] = "|"
                if rc != -1:
                    rcol = rc + 1
                    if c0 <= rcol <= c1:
                        pr[rcol - c0] = "|"
        for gr in grid:
            if any(ch != " " for ch in gr):
                out.append("".join(gr))
        out.append("")
    return out


def naive_oracle(text):
    tokens = text.split()
    pos = 0
    t = int(tokens[pos]); pos += 1
    lines = []
    for case_idx in range(1, t + 1):
        n = int(tokens[pos]); pos += 1
        keys = [int(tokens[pos + i]) for i in range(n)]; pos += n
        m = int(tokens[pos]); pos += 1
        queries = []
        for _ in range(m):
            r0 = int(tokens[pos])
            c0 = int(tokens[pos + 1])
            ri = int(tokens[pos + 2])
            ci = int(tokens[pos + 3])
            pos += 4
            queries.append((r0, c0, ri, ci))

        left_k = [-1] * n
        right_k = [-1] * n
        for i in range(1, n):
            cur = 0
            ki = keys[i]
            while True:
                if ki < keys[cur]:
                    if left_k[cur] == -1:
                        left_k[cur] = i
                        break
                    cur = left_k[cur]
                else:
                    if right_k[cur] == -1:
                        right_k[cur] = i
                        break
                    cur = right_k[cur]

        col_of = [0] * n
        depth_of = [0] * n
        stack = [(0, 0, False)]
        next_col = 0
        while stack:
            node, d, visited = stack.pop()
            if visited:
                col_of[node] = next_col
                depth_of[node] = d
                next_col += 1
            else:
                if right_k[node] != -1:
                    stack.append((right_k[node], d + 1, False))
                stack.append((node, d, True))
                if left_k[node] != -1:
                    stack.append((left_k[node], d + 1, False))

        left_r = [-1] * n
        right_r = [-1] * n
        depth_r = [0] * n
        for u in range(n):
            ru = col_of[u]
            depth_r[ru] = depth_of[u]
            if left_k[u] != -1:
                left_r[ru] = col_of[left_k[u]]
            if right_k[u] != -1:
                right_r[ru] = col_of[right_k[u]]

        lines.append(f"Case #{case_idx}:")
        lines.extend(render_fragments(n, left_r, right_r, depth_r, queries))
    return "\n".join(lines) + "\n"


def oracle(text):
    tokens = text.split()
    pos = 0
    t = int(tokens[pos]); pos += 1
    lines = []
    for case_idx in range(1, t + 1):
        n = int(tokens[pos]); pos += 1
        keys = [int(tokens[pos + i]) for i in range(n)]; pos += n
        m = int(tokens[pos]); pos += 1
        queries = []
        for _ in range(m):
            r0 = int(tokens[pos])
            c0 = int(tokens[pos + 1])
            ri = int(tokens[pos + 2])
            ci = int(tokens[pos + 3])
            pos += 4
            queries.append((r0, c0, ri, ci))

        order = sorted(range(n), key=keys.__getitem__)
        rank_of_time = [0] * n
        for r, time_idx in enumerate(order):
            rank_of_time[time_idx] = r

        prev_r = [r - 1 for r in range(n)]
        next_r = [r + 1 for r in range(n)]
        if n > 0:
            next_r[n - 1] = -1

        left_child = [-1] * n
        right_child = [-1] * n
        for time_idx in range(n - 1, 0, -1):
            r = rank_of_time[time_idx]
            p = prev_r[r]
            nx = next_r[r]
            if p == -1:
                left_child[nx] = r
            elif nx == -1:
                right_child[p] = r
            elif order[p] > order[nx]:
                right_child[p] = r
            else:
                left_child[nx] = r
            if p != -1:
                next_r[p] = nx
            if nx != -1:
                prev_r[nx] = p

        root_r = rank_of_time[0]
        depth = [0] * n
        q = deque([root_r])
        while q:
            u = q.popleft()
            nd = depth[u] + 1
            lc = left_child[u]
            if lc != -1:
                depth[lc] = nd
                q.append(lc)
            rc = right_child[u]
            if rc != -1:
                depth[rc] = nd
                q.append(rc)

        lines.append(f"Case #{case_idx}:")
        lines.extend(render_fragments(n, left_child, right_child, depth, queries))
    return "\n".join(lines) + "\n"


def format_case(keys, queries):
    return (
        f"{len(keys)}\n"
        + " ".join(str(k) for k in keys) + "\n"
        + f"{len(queries)}\n"
        + "".join(f"{r0} {c0} {ri} {ci}\n" for r0, c0, ri, ci in queries)
    )


def format_input(cases):
    return f"{len(cases)}\n" + "".join(format_case(k, q) for k, q in cases)


def balanced_order(values):
    out = []
    q = deque([(0, len(values) - 1)])
    while q:
        lo, hi = q.popleft()
        if lo > hi:
            continue
        mid = (lo + hi) // 2
        out.append(values[mid])
        q.append((lo, mid - 1))
        q.append((mid + 1, hi))
    return out


def zigzag_keys(n, start=0):
    out = []
    lo = start
    hi = start + n - 1
    flip = False
    while lo <= hi:
        if flip:
            out.append(hi)
            hi -= 1
        else:
            out.append(lo)
            lo += 1
        flip = not flip
    return out


def diagonal_queries(m=5, dim=200):
    return [(1 + dim * j, 1 + (dim // 2) * j, dim, dim) for j in range(m)]


def random_case(rng, per_seed):
    n = per_seed
    if rng.randrange(2) == 0:
        keys = rng.sample(range(-1000, 1001), n)
    else:
        pool = set()
        while len(pool) < n:
            pool.add(rng.randint(INT_MIN, INT_MAX))
        keys = list(pool)
        rng.shuffle(keys)
    queries = []
    for _ in range(5):
        mode = rng.randrange(4)
        if mode == 0:
            r0 = rng.randint(1, 25)
            c0 = rng.randint(1, max(1, n - 10))
            ri = rng.randint(1, 40)
            ci = rng.randint(1, 40)
        elif mode == 1:
            r0 = 1
            c0 = rng.randint(1, n)
            ri = 1
            ci = rng.randint(1, 200)
        elif mode == 2:
            r0 = rng.randint(1, 2 * n)
            c0 = rng.randint(1, n)
            ri = rng.randint(1, 200)
            ci = rng.randint(1, 200)
        else:
            r0 = rng.randint(1, 3 * n)
            c0 = rng.randint(1, 2 * n)
            ri = rng.randint(1, 15)
            ci = rng.randint(1, 15)
        queries.append((r0, c0, ri, ci))
    return format_input([(keys, queries)])


def exhaustive_cases():
    from itertools import permutations
    p1 = list(permutations([1]))
    p2 = list(permutations([1, 2]))
    p3 = list(permutations([1, 2, 3]))
    p4 = list(permutations([1, 2, 3, 4]))
    yield "n1", format_input([(list(p), [(1, 1, 3, 3)]) for p in p1])
    yield "n2", format_input([(list(p), [(1, 1, 5, 5), (2, 1, 2, 2)]) for p in p2])
    yield "n3", format_input([(list(p), [(1, 1, 7, 7), (1, 2, 5, 2)]) for p in p3])
    for chunk in range(0, len(p4), 6):
        group = p4[chunk:chunk + 6]
        yield f"n4_{chunk:02d}", format_input(
            [(list(p), [(1, 1, 9, 9), (2, 2, 4, 3)]) for p in group]
        )


def print_trace():
    print(oracle(SAMPLE_INPUT), end="")


if len(sys.argv) > 1 and sys.argv[1] == "--trace":
    print_trace()
    raise SystemExit(0)

assert oracle(SAMPLE_INPUT) == SAMPLE_EXPECTED
assert naive_oracle(SAMPLE_INPUT) == SAMPLE_EXPECTED
check_rng = random.Random(12345)
for trial in range(25):
    nn = check_rng.randint(1, 35)
    ks = check_rng.sample(range(-100, 100), nn)
    qs = [(check_rng.randint(1, 20), check_rng.randint(1, nn + 5),
           check_rng.randint(1, 15), check_rng.randint(1, 15)) for _ in range(3)]
    txt = format_input([(ks, qs)])
    assert oracle(txt) == naive_oracle(txt)

suite = Suite(
    "VBWORK",
    oracle,
    ROOT,
    level=2,
    max_input_bytes=1200000,
    max_output_bytes=201014,
)

suite.sample(SAMPLE_INPUT)

suite.add_many("02_tiny", [
    format_input([([0], [(1, 1, 1, 1)])]),
    format_input([([0], [(2, 1, 5, 5), (1, 2, 5, 5)])]),
    format_input([([2, 1], [(1, 1, 5, 5), (1, 1, 1, 2), (2, 1, 2, 1)])]),
    format_input([([1, 2], [(1, 1, 5, 5), (1, 2, 3, 1), (3, 2, 1, 1)])]),
    format_input([([2, 1, 3], [(1, 1, 5, 5), (1, 1, 1, 3), (2, 1, 1, 3)])]),
    format_input([([1, 3, 2], [(1, 1, 6, 6), (1, 2, 1, 1), (2, 2, 3, 2)])]),
])

suite.add_many("03_boundary", [
    format_input([([INT_MIN, INT_MAX], [(1, 1, 4, 4), (1, 1, 200, 200)])]),
    format_input([([INT_MAX, INT_MIN], [(1, 1, 4, 4), (INT_MAX, INT_MAX, 200, 200)])]),
    format_input([([INT_MIN, 0, INT_MAX, -1, 1], [(1, 1, 200, 200), (1, 1, 1, 1), (1, 2, 1, 1), (1, 4, 1, 1)])]),
    format_input([([10, 5, 15, 2, 7, 12, 20], [(1, 1, 1, 200), (200, 1, 200, 200), (1, 200, 200, 200)])]),
    format_input([([1, 2, 3, 4, 5], [(INT_MAX - 5, 1, 200, 200), (1, INT_MAX - 5, 200, 200), (9, 5, 1, 1)])]),
])

suite.add_many("04_structured", [
    format_input([(list(range(1, 101)), [(1, 1, 200, 120), (1, 1, 100, 50)])]),
    format_input([(list(range(100, 0, -1)), [(1, 1, 200, 120), (101, 1, 100, 50)])]),
    format_input([(zigzag_keys(100, -50), [(1, 1, 200, 120), (1, 40, 20, 40)])]),
    format_input([(balanced_order(list(range(1, 128))), [(1, 1, 20, 130), (1, 1, 1, 127)])]),
    format_input([([1, 1000] + list(range(2, 1000)), [(1, 1, 5, 200), (1, 400, 1, 200), (1, 850, 3, 160)])]),
])

organ_pipe = list(range(0, 5000, 2)) + list(range(4999, 0, -2))
suite.add_many("05_adversarial", [
    format_input([(list(range(1, 5001)), [(1, 1, 200, 200), (9801, 4801, 200, 200)])]),
    format_input([(list(range(5000, 0, -1)), [(1, 4801, 200, 200), (9801, 1, 200, 200)])]),
    format_input([(zigzag_keys(5000, -2500), [(1, 1, 200, 200), (5000, 2400, 200, 200)])]),
    format_input([([1, 10000] + list(range(2, 10000)), [(1, 4900, 200, 200), (1, 1, 200, 200), (3, 9801, 200, 200)])]),
    format_input([(organ_pipe, [(1, 1, 200, 200), (1, 2400, 200, 200)])]),
])

suite.random_cases(random_case, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_cases)

max_in_keys = list(range(INT_MIN, INT_MIN + MAX_N))
random.Random(20260808).shuffle(max_in_keys)
suite.add("08_max_input", "full", format_input([(max_in_keys, [
    (1, 1, 200, 200),
    (1, 49900, 200, 200),
    (1, 99801, 200, 200),
    (15, 30000, 200, 200),
    (25, 60000, 200, 200),
])]))

max_out_keys = list(range(1, MAX_N + 1))
suite.add("09_max_output", "full", format_input([(max_out_keys, diagonal_queries(5, 200))]))

suite.add_many("10_format", [
    "\n3\n\n3\n  3   1   2 \n2\n 1 1 5 3\n1 2 5 2\n\n6\n4\n5\n6\n1\n3\n2\n1\n1 1 8 10\n\n10\n2 6 7 4 5\n3 1 9 10 8\n2\n1 1 5 5\n3 6 5 5\n\n",
    "2\r\n3\r\n3 1 2\r\n2\r\n1 1 5 3\r\n1 2 5 2\r\n2\r\n1 2\r\n1\r\n1 1 4 4\r\n",
    "1\n   4\n   10   -5   20   0\n\n   2\n   1   1   5   5\n   2   1   4   4\n",
])

suite.add_many("11_state", [
    format_input([
        (list(range(1, 1001)), [(1, 1, 200, 200), (1801, 801, 200, 200)]),
        ([42], [(1, 1, 200, 200)]),
        (list(range(500, 0, -1)), [(1, 301, 200, 200), (801, 1, 200, 200)]),
        ([-1], [(1, 1, 5, 5)]),
        (list(range(1, 1001)), [(1, 1, 200, 200), (1801, 801, 200, 200)]),
    ]),
    format_input([([3, 1, 2], [(1, 1, 5, 3), (1, 2, 5, 2)])] * 6),
])

suite.add_many("12_numeric", [
    format_input([([INT_MIN, INT_MIN + 1, -1, 0, 1, INT_MAX - 1, INT_MAX], [
        (1, 1, 20, 20), (INT_MAX, 1, 200, 200), (1, INT_MAX, 200, 200),
    ])]),
    format_input([(list(range(INT_MIN, INT_MIN + 500)), [(1, 1, 200, 200), (801, 301, 200, 200)])]),
    format_input([(list(range(INT_MAX, INT_MAX - 500, -1)), [(1, 301, 200, 200), (801, 1, 200, 200)])]),
])

long_rng = random.Random(20261313)
long_rand = list(range(-50000, 50000))
long_rng.shuffle(long_rand)
long_rand2 = list(range(INT_MAX - MAX_N + 1, INT_MAX + 1))
long_rng.shuffle(long_rand2)
suite.add("13_long_run", "five_max_n", format_input([
    (long_rand, [(1, 1, 200, 200), (1, 50000, 200, 200), (15, 25000, 200, 200), (30, 75000, 200, 200), (1, 99801, 200, 200)]),
    (list(range(1, MAX_N + 1)), diagonal_queries(5, 200)),
    (list(range(MAX_N, 0, -1)), [(1, 99801, 200, 200), (199800, 1, 200, 200), (100000, 49900, 200, 200), (201, 99701, 200, 200), (401, 99601, 200, 200)]),
    (zigzag_keys(MAX_N, -50000), [(1, 1, 200, 200), (1000, 1, 200, 200), (1, 99801, 200, 200), (5000, 2000, 200, 200), (199800, 49900, 200, 200)]),
    (long_rand2, [(1, 1, 200, 200), (1, 49900, 200, 200), (1, 99801, 200, 200), (20, 40000, 200, 200), (25, 60000, 200, 200)]),
]))

extreme_keys = []
lo_e, hi_e = INT_MIN, INT_MAX
for idx in range(MAX_N):
    if idx % 2 == 0:
        extreme_keys.append(lo_e)
        lo_e += 1
    else:
        extreme_keys.append(hi_e)
        hi_e -= 1
suite.add("14_extreme", "combined", format_input([(extreme_keys, [
    (1, 1, 200, 200),
    (1, 49900, 200, 200),
    (1, 99801, 200, 200),
    (199800, 49900, 200, 200),
    (INT_MAX, INT_MAX, 200, 200),
])]))

suite.add("15_envelope", "no_newline", "1\n3\n3 1 2\n1\n1 1 5 3", raw=True)
suite.add("15_envelope", "tabs", "1\n3\n3\t1\t2\n1\n1\t1\t5\t3\n", raw=True)
suite.add("15_envelope", "leading_zeros", "1\n0003\n0003 0001 0002\n0001\n0001 0001 0005 0003\n", raw=True)
suite.add("15_envelope", "trailing_spaces", "1   \n3   \n3 1 2   \n1   \n1 1 5 3   \n   \n", raw=True)

suite.add("16_recursion", "desc_chain_100k", format_input([(list(range(MAX_N, 0, -1)), [
    (1, 99801, 200, 200),
    (199800, 1, 200, 200),
    (100001, 49900, 200, 200),
])]))

suite.add("17_memory", "max_n_5_full_frags", format_input([(long_rand, [
    (1, 1, 200, 200),
    (1, 25000, 200, 200),
    (1, 50000, 200, 200),
    (1, 75000, 200, 200),
    (1, 99801, 200, 200),
])]))

suite.skip(
    "18_precision",
    "The statement uses only 32-bit signed integer keys and integer grid coordinates; no floating-point values or rounding exist.",
)

collision_keys = [INT_MIN + (idx * 65536) % 2147483647 for idx in range(MAX_N)]
collision_seen = set()
dedup_collision = []
for val in collision_keys:
    while val in collision_seen or val > INT_MAX:
        val = INT_MIN + ((val - INT_MIN + 1) % 4294967295)
    collision_seen.add(val)
    dedup_collision.append(val)
suite.add("19_collision", "stride_65536", format_input([(dedup_collision, [
    (1, 1, 200, 200),
    (1, 49900, 200, 200),
    (1, 99801, 200, 200),
])]))

trap_keys = [1, 1000] + list(range(2, 1000))
suite.add("20_heuristic_trap", "wide_root_dash_only", format_input([(trap_keys, [
    (1, 400, 1, 200),
    (1, 300, 3, 200),
    (1, 200, 10, 200),
])]))

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
