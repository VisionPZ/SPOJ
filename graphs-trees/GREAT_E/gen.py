#!/usr/bin/env python3
import heapq
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

INF = 10**18
MAX_N = 100000
MAX_R = 100000
MAX_M = 100000
MAX_W = 500
MAX_T = 500


def can_escape_forward(n, adj, start, target, wait_time):
    if start == target:
        return True
    dist = [INF] * n
    dist[start] = wait_time
    pq = [(wait_time << 20) | start]
    mask = (1 << 20) - 1
    while pq:
        item = heapq.heappop(pq)
        cur_t = item >> 20
        node = item & mask
        if cur_t != dist[node]:
            continue
        if node == target:
            return True
        for nxt, w, deadline in adj[node]:
            arr = cur_t + w
            if arr < deadline and arr < dist[nxt]:
                dist[nxt] = arr
                heapq.heappush(pq, (arr << 20) | nxt)
    return False


def solve_case_oracle(n, edges, max_wait, start, target):
    if start == target:
        return max_wait
    adj = [[] for _ in range(n)]
    max_finite_t = 0
    has_inf = False
    for u, v, w, t in edges:
        if u == v:
            continue
        if t is None:
            deadline = INF
            has_inf = True
        else:
            deadline = t
            if w >= deadline:
                continue
            if deadline > max_finite_t:
                max_finite_t = deadline
        adj[u].append((v, w, deadline))
        adj[v].append((u, w, deadline))

    if can_escape_forward(n, adj, start, target, max_wait):
        return max_wait
    if not can_escape_forward(n, adj, start, target, 1):
        return 0
    lo = 1
    hi = max_wait - 1
    if not has_inf and max_finite_t - 1 < hi:
        hi = max_finite_t - 1
    if max_finite_t > 0 and not can_escape_forward(n, adj, start, target, max_finite_t):
        if max_finite_t - 1 < hi:
            hi = max_finite_t - 1
    while lo < hi:
        mid = (lo + hi + 1) >> 1
        if can_escape_forward(n, adj, start, target, mid):
            lo = mid
        else:
            hi = mid - 1
    return lo


def brute_force_case(n, edges, max_wait, start, target):
    if start == target:
        return max_wait
    adj = [[] for _ in range(n)]
    for u, v, w, t in edges:
        deadline = INF if t is None else t
        adj[u].append((v, w, deadline))
        adj[v].append((u, w, deadline))
    best = 0
    used = [False] * n
    used[start] = True

    def dfs(u, elapsed, limit):
        nonlocal best
        if u == target:
            cand = max_wait if limit == INF else min(max_wait, limit)
            if cand > best:
                best = cand
            return
        for v, w, dl in adj[u]:
            if used[v]:
                continue
            new_elapsed = elapsed + w
            if dl == INF:
                new_limit = limit
            else:
                edge_max_wait = dl - 1 - new_elapsed
                if edge_max_wait <= 0:
                    continue
                new_limit = min(limit, edge_max_wait)
            if new_limit <= best:
                continue
            used[v] = True
            dfs(v, new_elapsed, new_limit)
            used[v] = False

    dfs(start, 0, INF)
    return best


def oracle(text):
    tokens = text.split()
    pos = 0
    t_cases = int(tokens[pos])
    pos += 1
    lines = []
    for idx in range(1, t_cases + 1):
        n = int(tokens[pos])
        r = int(tokens[pos + 1])
        m = int(tokens[pos + 2])
        pos += 3
        edges = []
        for _ in range(r):
            u = int(tokens[pos])
            v = int(tokens[pos + 1])
            w = int(tokens[pos + 2])
            raw_t = tokens[pos + 3]
            pos += 4
            dl = None if raw_t.upper() == "INF" else int(raw_t)
            edges.append((u, v, w, dl))
        s = int(tokens[pos])
        e = int(tokens[pos + 1])
        pos += 2
        ans = solve_case_oracle(n, edges, m, s, e)
        if ans > 0:
            lines.append(f"Case #{idx}: Primo can escape in {ans} minute(s)")
        else:
            lines.append(f"Case #{idx}: Primo can't escape")
    return "\n".join(lines) + ("\n" if lines else "")


def fmt_case(n, edges, m, s, e):
    out = [f"{n} {len(edges)} {m}"]
    for u, v, w, dl in edges:
        out.append(f"{u} {v} {w} {'INF' if dl is None else dl}")
    out.append(f"{s} {e}")
    return "\n".join(out)


def fmt_suite(cases):
    return str(len(cases)) + "\n" + "\n".join(cases) + "\n"


def check_oracle_guards():
    sample_expected = (
        "Case #1: Primo can't escape\n"
        "Case #2: Primo can escape in 100 minute(s)\n"
        "Case #3: Primo can escape in 9 minute(s)\n"
        "Case #4: Primo can't escape\n"
    )
    assert oracle(SAMPLE_TEXT) == sample_expected
    assert solve_case_oracle(2, [(0, 1, 1, 3)], 100, 0, 1) == 1
    assert solve_case_oracle(3, [(0, 1, 1, 4), (1, 2, 1, 4), (0, 2, 50, None)], 100, 0, 2) == 100
    assert solve_case_oracle(3, [(0, 1, 90, 100), (1, 2, 1, None), (0, 2, 10, 50)], 100, 0, 2) == 39
    rng = random.Random(12345)
    for _ in range(80):
        n = rng.randint(2, 6)
        edges = []
        for v in range(1, n):
            u = rng.randint(0, v - 1)
            w = rng.randint(1, 20)
            dl = None if rng.random() < 0.25 else rng.randint(1, 80)
            edges.append((u, v, w, dl))
        extra = rng.randint(0, 6)
        for _ in range(extra):
            u = rng.randint(0, n - 1)
            v = rng.randint(0, n - 1)
            if u == v:
                continue
            w = rng.randint(1, 20)
            dl = None if rng.random() < 0.25 else rng.randint(1, 80)
            edges.append((u, v, w, dl))
        m = rng.randint(1, 100)
        s = rng.randint(0, n - 1)
        e = rng.randint(0, n - 1)
        assert solve_case_oracle(n, edges, m, s, e) == brute_force_case(n, edges, m, s, e)


SAMPLE_TEXT = """4
3 2 100
0 1 30 40
1 2 10 40
0 2
3 2 100
0 1 30 INF
1 2 10 INF
0 2
4 3 100
0 1 20 INF
1 2 40 INF
2 3 50 120
0 3
2 1 100
0 1 1 2
0 1
"""


def make_random_case(rng, small=False):
    if small:
        n = rng.randint(2, 10)
        extra = rng.randint(0, 12)
        m = rng.randint(1, 150)
        max_w = 30
        max_t = 120
    else:
        n = rng.randint(5, 45)
        extra = rng.randint(0, 90)
        m = rng.randint(1, MAX_M)
        max_w = MAX_W
        max_t = MAX_T
    edges = []
    seen = set()
    for v in range(1, n):
        u = rng.randint(0, v - 1)
        w = rng.randint(1, max_w)
        p = rng.random()
        if p < 0.35:
            dl = None
        else:
            dl = rng.randint(1, max_t)
        edges.append((u, v, w, dl))
        seen.add((min(u, v), max(u, v)))
    for _ in range(extra):
        u = rng.randint(0, n - 1)
        v = rng.randint(0, n - 1)
        if u == v:
            continue
        key = (min(u, v), max(u, v))
        if key in seen:
            continue
        seen.add(key)
        w = rng.randint(1, max_w)
        dl = None if rng.random() < 0.3 else rng.randint(1, max_t)
        edges.append((u, v, w, dl))
    s = rng.randint(0, n - 1)
    if rng.random() < 0.08:
        e = s
    else:
        e = rng.randint(0, n - 1)
    return fmt_case(n, edges, m, s, e)


def make_random_block(rng, per_seed):
    cases = []
    for i in range(per_seed):
        cases.append(make_random_case(rng, small=(i % 3 != 0)))
    return fmt_suite(cases)


def make_large_finite_case(seed, n=MAX_N, r=MAX_R, m=MAX_M, mode="mixed"):
    rng = random.Random(seed)
    lines = [f"{n} {r} {m}"]
    if mode == "wide_finite_escape":
        layer_width = 400
        for i in range(1, n):
            if i <= layer_width:
                parent = 0
            else:
                parent = rng.randint(max(1, i - layer_width - 100), i - 1)
                if i - parent > layer_width * 2:
                    parent = i - layer_width
            w = 1
            dl = rng.randint(450, 500)
            lines.append(f"{parent} {i} {w} {dl}")
        used = n - 1
        while used < r:
            u = rng.randint(1, n - 1)
            v = max(0, u - rng.randint(1, layer_width))
            if u == v:
                v = 0
            w = rng.randint(1, 3)
            dl = rng.randint(420, 500)
            lines.append(f"{u} {v} {w} {dl}")
            used += 1
        lines.append(f"{n - 1} 0")
        return "\n".join(lines)
    if mode == "chain_decay":
        for i in range(n - 1):
            w = 1
            dl = 500
            lines.append(f"{i} {i + 1} {w} {dl}")
        used = n - 1
        while used < r:
            u = used % (n - 2)
            v = u + 2
            lines.append(f"{u} {v} 2 500")
            used += 1
        lines.append(f"0 {n - 1}")
        return "\n".join(lines)
    if mode == "all_finite_max":
        for i in range(1, n):
            parent = rng.randint(max(0, i - 500), i - 1)
            w = 1
            dl = rng.randint(470, 500)
            lines.append(f"{parent} {i} {w} {dl}")
        used = n - 1
        while used < r:
            u = rng.randint(0, n - 1)
            v = rng.randint(max(0, u - 500), min(n - 1, u + 500))
            if u == v:
                v = (u + 1) % n
            w = rng.randint(1, 5)
            dl = rng.randint(400, 500)
            lines.append(f"{u} {v} {w} {dl}")
            used += 1
        lines.append(f"{n - 1} 0")
        return "\n".join(lines)
    if mode == "all_finite_dense_heap":
        for i in range(1, n):
            parent = max(0, i - 400)
            w = 1
            dl = 500
            lines.append(f"{parent} {i} {w} {dl}")
        used = n - 1
        while used < r:
            u = (used * 37) % n
            v = max(0, u - ((used % 300) + 1))
            if u == v:
                v = (u + 1) % n
            w = 1
            dl = 350 + (used % 151)
            lines.append(f"{u} {v} {w} {dl}")
            used += 1
        lines.append(f"{n - 1} 0")
        return "\n".join(lines)
    for i in range(1, n):
        parent = max(0, (i - 1) // 2)
        w = rng.randint(1, 10)
        dl = "INF" if (i % 5 == 0) else str(rng.randint(350, 500))
        lines.append(f"{parent} {i} {w} {dl}")
    used = n - 1
    while used < r:
        u = (used * 73) % n
        v = (u + 17) % n
        if u == v:
            v = (u + 1) % n
        w = rng.randint(1, 20)
        dl = "INF" if used % 4 == 0 else str(rng.randint(250, 500))
        lines.append(f"{u} {v} {w} {dl}")
        used += 1
    lines.append(f"0 {n - 1}")
    return "\n".join(lines)


def make_chain_case(n, w_list, dl_list, m=MAX_M, rev=False):
    edges = []
    for i in range(n - 1):
        edges.append((i, i + 1, w_list[i], dl_list[i]))
    if rev:
        return fmt_case(n, edges, m, n - 1, 0)
    return fmt_case(n, edges, m, 0, n - 1)


def make_exhaustive_cases():
    out = []
    weights = [1, 2, 10]
    deadlines = [2, 3, 5, 20, None]
    case_idx = 0
    for w1 in weights:
        for d1 in deadlines:
            for w2 in weights:
                for d2 in deadlines:
                    if case_idx % 2 == 0:
                        edges = [(0, 1, w1, d1), (1, 2, w2, d2)]
                    else:
                        edges = [(0, 1, w1, d1), (1, 2, w2, d2), (0, 2, w1 + w2, d1)]
                    out.append(fmt_case(3, edges, 10, 0, 2))
                    case_idx += 1
    return fmt_suite(out)


def build_suite():
    check_oracle_guards()
    suite = Suite(
        "GREAT_E",
        oracle,
        ROOT,
        level=2,
        min_random_seeds=32,
        max_input_bytes=2_000_000,
        max_output_bytes=40_000,
    )

    suite.sample(SAMPLE_TEXT)

    tiny_cases = [
        fmt_case(1, [(0, 0, 1, 1)], 1, 0, 0),
        fmt_case(2, [(0, 1, 1, 3)], 1, 0, 1),
        fmt_case(2, [(0, 1, 1, 2)], 1, 0, 1),
        fmt_case(2, [(0, 1, 1, 1)], 5, 0, 1),
        fmt_case(2, [(0, 1, 500, None)], 1, 0, 1),
        fmt_case(2, [(0, 1, 10, 50)], 100, 0, 0),
        fmt_case(2, [(0, 1, 500, 500)], 100, 0, 1),
        fmt_case(2, [(0, 1, 1, None)], 1, 1, 0),
    ]
    suite.add("02_tiny", "degenerate", fmt_suite(tiny_cases))

    boundary_cases = [
        fmt_case(2, [(0, 1, 1, 500)], MAX_M, 0, 1),
        fmt_case(2, [(0, 1, 498, 500)], MAX_M, 0, 1),
        fmt_case(2, [(0, 1, 499, 500)], MAX_M, 0, 1),
        fmt_case(2, [(0, 1, 500, 500)], MAX_M, 0, 1),
        fmt_case(2, [(0, 1, 1, None)], MAX_M, 0, 1),
        fmt_case(2, [(0, 1, 1, 101)], 100, 0, 1),
        fmt_case(2, [(0, 1, 1, 102)], 100, 0, 1),
        fmt_case(2, [(0, 1, 1, 103)], 100, 0, 1),
        fmt_case(3, [(0, 1, 10, 12), (1, 2, 10, None)], 100, 0, 2),
        fmt_case(3, [(0, 1, 10, 13), (1, 2, 10, None)], 100, 0, 2),
        fmt_case(3, [(0, 1, 10, None), (1, 2, 10, 21)], 100, 0, 2),
        fmt_case(3, [(0, 1, 10, None), (1, 2, 10, 22)], 100, 0, 2),
        fmt_case(3, [(0, 1, 1, 250), (1, 2, 1, 250)], 247, 0, 2),
        fmt_case(3, [(0, 1, 1, 250), (1, 2, 1, 250)], 248, 0, 2),
        fmt_case(3, [(0, 1, 1, 250), (1, 2, 1, 250)], 500, 0, 2),
    ]
    suite.add("03_boundary", "limits_and_off_by_one", fmt_suite(boundary_cases))

    star_e = [(i, 0, i * 2 + 1, 100 + i * 3) for i in range(1, 30)]
    star_inf = [(i, 0, 500, None) for i in range(1, 30)]
    parallel = [
        (0, 1, 1, 5),
        (0, 1, 2, 20),
        (0, 1, 10, 15),
        (0, 1, 50, None),
        (1, 2, 5, 60),
        (1, 2, 1, 55),
    ]
    cycle = [(i, (i + 1) % 25, 1 + (i % 7), 120 + i * 4 if i % 3 else None) for i in range(25)]
    grid_edges = []
    for r_idx in range(5):
        for c_idx in range(5):
            u = r_idx * 5 + c_idx
            if c_idx + 1 < 5:
                grid_edges.append((u, u + 1, 3 + r_idx, 100 + (r_idx + c_idx) * 15))
            if r_idx + 1 < 5:
                grid_edges.append((u, u + 5, 2 + c_idx, None if (r_idx + c_idx) % 2 == 0 else 150 + u * 5))
    structured_1 = [
        make_chain_case(30, [1] * 29, [None] * 29),
        make_chain_case(30, [1] * 29, [50 + i * 10 for i in range(29)]),
        make_chain_case(30, [1] * 29, [450 - i * 10 for i in range(29)]),
        make_chain_case(30, [5] * 29, [400] * 29, rev=True),
        fmt_case(30, star_e, 1000, 15, 0),
        fmt_case(30, star_inf, 1000, 15, 29),
        fmt_case(3, parallel, 1000, 0, 2),
        fmt_case(25, cycle, 1000, 0, 12),
        fmt_case(25, grid_edges, 1000, 0, 24),
    ]
    suite.add("04_structured", "shapes_and_parallel", fmt_suite(structured_1))

    k10 = []
    for i in range(10):
        for j in range(i + 1, 10):
            k10.append((i, j, 1 + ((i * 7 + j * 3) % 19), None if (i + j) % 5 == 0 else 100 + (i * j) * 4))
    disconnected_extra = [
        (0, 1, 5, 50),
        (1, 2, 5, 60),
        (3, 4, 1, None),
        (4, 5, 1, None),
    ]
    structured_2 = [
        fmt_case(10, k10, 1000, 0, 9),
        fmt_case(6, disconnected_extra, 1000, 0, 2),
        fmt_case(6, disconnected_extra, 1000, 3, 5),
        fmt_case(4, [(0, 1, 5, 50), (0, 2, 5, 50), (1, 3, 5, 50), (2, 3, 5, 50)], 100, 0, 3),
    ]
    suite.add("04_structured", "complete_and_components", fmt_suite(structured_2))

    adv_chain_498 = make_chain_case(499, [1] * 498, [500] * 498, m=MAX_M)
    adv_chain_499 = make_chain_case(500, [1] * 499, [500] * 499, m=MAX_M)
    adv_chain_500 = make_chain_case(501, [1] * 500, [500] * 500, m=MAX_M)
    suite.add("05_adversarial", "hop_limit_chains", fmt_suite([adv_chain_498, adv_chain_499, adv_chain_500]))

    adv_inf_seed_edges = [(i, i + 1, 1, None) for i in range(1, MAX_N - 1)]
    adv_inf_seed_edges.append((0, 1, 1, 250))
    suite.add("05_adversarial", "massive_inf_seed", fmt_suite([fmt_case(MAX_N, adv_inf_seed_edges, MAX_M, 0, MAX_N - 1)]))

    adv_star_e = [(i, 0, 1 + (i % 40), 100 + (i % 400)) for i in range(1, MAX_N)]
    adv_star_e.append((1, 2, 1, 499))
    suite.add("05_adversarial", "star_centered_at_target", fmt_suite([fmt_case(MAX_N, adv_star_e, MAX_M, 2, 0)]))

    adv_star_s = [(0, i, 1 + (i % 50), 200 + (i % 300)) for i in range(1, MAX_N)]
    adv_star_s.append((1, 2, 1, 499))
    suite.add("05_adversarial", "star_centered_at_start", fmt_suite([fmt_case(MAX_N, adv_star_s, MAX_M, 0, 2)]))

    adv_relax = []
    for i in range(300):
        adv_relax.append((i, i + 1, 1, 500))
        if i + 2 <= 300:
            adv_relax.append((i, i + 2, 1, 300 + (i % 200)))
        if i + 3 <= 300:
            adv_relax.append((i, i + 3, 2, 400 + (i % 100)))
    suite.add("05_adversarial", "layered_relaxations", fmt_suite([fmt_case(301, adv_relax, MAX_M, 0, 300)]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    suite.add("07_exhaustive", "all_small_n3", make_exhaustive_cases())

    max_in_1 = fmt_suite([make_large_finite_case(7001, MAX_N, MAX_R, MAX_M, "all_finite_max")])
    suite.add("08_max_input", "all_finite_100k", max_in_1)

    max_in_2 = fmt_suite([make_large_finite_case(7002, MAX_N, MAX_R, MAX_M, "all_finite_dense_heap")])
    suite.add("08_max_input", "dense_heap_100k", max_in_2)

    max_out_cases = [fmt_case(2, [(0, 1, 1, None)], MAX_M, 0, 1) for _ in range(1000)]
    suite.add("09_max_output", "thousand_escapes", fmt_suite(max_out_cases))

    format_crlf = SAMPLE_TEXT.replace("\n", "\r\n")
    suite.add("10_format", "crlf_sample", format_crlf, raw=True)

    format_spaces = (
        "\n\n  3  \n"
        "  3   2   100  \n"
        "  0  1  30   40  \n\n"
        "  1  2  10   40  \n"
        "  0   2  \n\n"
        "  3 2 100 \n"
        "  0 1 30 INF \n"
        "  1 2 10 INF \n"
        "  0 2 \n"
        "  4 3 100 \n"
        "  0 1 20 INF \n"
        "  1 2 40 INF \n"
        "  2 3 50 120 \n"
        "  0 3 \n\n"
    )
    suite.add("10_format", "blank_lines_and_spaces", format_spaces, raw=True)

    state_cases = [
        make_large_finite_case(8001, 5000, 12000, MAX_M, "all_finite_max"),
        fmt_case(2, [(0, 1, 1, 2)], 100, 0, 1),
        fmt_case(2, [(0, 1, 1, None)], 100, 0, 1),
        fmt_case(2, [(0, 1, 500, 500)], 100, 0, 1),
        fmt_case(3, [(0, 1, 20, None), (1, 2, 30, 60)], 100, 0, 2),
        fmt_case(1, [(0, 0, 5, 10)], 77, 0, 0),
        make_large_finite_case(8002, 5000, 12000, MAX_M, "mixed"),
        fmt_case(2, [(0, 1, 1, 3)], 100, 0, 1),
        fmt_case(3, [(0, 1, 10, 40), (1, 2, 10, 40)], 100, 0, 2),
    ]
    suite.add("11_state", "mixed_reuse", fmt_suite(state_cases))

    numeric_long_inf = make_chain_case(MAX_N, [MAX_W] * (MAX_N - 1), [None] * (MAX_N - 1), m=MAX_M)
    suite.add("12_numeric", "long_inf_sum_50m", fmt_suite([numeric_long_inf]))

    numeric_long_fail = make_chain_case(1000, [MAX_W] * 999, [MAX_T] * 999, m=MAX_M)
    numeric_exact_1 = fmt_case(2, [(0, 1, 1, 3)], MAX_M, 0, 1)
    numeric_exact_498 = fmt_case(2, [(0, 1, 1, 500)], MAX_M, 0, 1)
    suite.add("12_numeric", "overflow_and_exact_edges", fmt_suite([numeric_long_fail, numeric_exact_1, numeric_exact_498]))

    long_run_cases = [
        make_large_finite_case(9001, MAX_N, MAX_R, MAX_M, "all_finite_max"),
        make_large_finite_case(9002, MAX_N, MAX_R, MAX_M, "all_finite_dense_heap"),
        make_large_finite_case(9003, MAX_N, MAX_R, MAX_M, "wide_finite_escape"),
        make_large_finite_case(9004, MAX_N, MAX_R, MAX_M, "mixed"),
    ]
    suite.add("13_long_run", "four_max_graphs", fmt_suite(long_run_cases))

    extreme_case = make_large_finite_case(9501, MAX_N, MAX_R, MAX_M, "all_finite_max")
    suite.add("14_extreme", "all_max_combined", fmt_suite([extreme_case]))

    envelope_no_nl = SAMPLE_TEXT.rstrip("\n")
    suite.add("15_envelope", "no_trailing_newline", envelope_no_nl, raw=True)

    envelope_weird = (
        "\n\t 00003 \t \r\n"
        "00003\t00002\t00100 \r\n"
        "00000 00001 00030 00040\r\n"
        "00001\t00002\t00010\t00040 \r\n"
        "00000\t00002\r\n"
        "\r\n"
        "00004\t00003\t00100\r\n"
        "00000\t00001\t00020\tINF\r\n"
        "00001\t00002\t00040\tINF\r\n"
        "00002\t00003\t00050\t00120\r\n"
        "00000\t00003\r\n"
        "00002\t00001\t00100\r\n"
        "00000\t00001\t00001\t00003\r\n"
        "00000\t00001"
    )
    suite.add("15_envelope", "leading_zeros_tabs_crlf_eof", envelope_weird, raw=True)

    deep_chain = make_chain_case(MAX_N, [1] * (MAX_N - 1), [None] * (MAX_N - 1), m=MAX_M)
    suite.add("16_recursion", "chain_100k", fmt_suite([deep_chain]))

    mem_case = make_large_finite_case(9601, MAX_N, MAX_R, MAX_M, "mixed")
    suite.add("17_memory", "max_graph_allocation", fmt_suite([mem_case]))

    suite.skip(
        "18_precision",
        "all edge weights, deadlines, and wait times are exact integers with no floating point or rounding in the statement",
    )
    suite.skip(
        "19_collision",
        "intersection ids are dense integers in 0 to N-1 so no hash map or string key container is needed",
    )

    trap_shortest = fmt_case(
        4,
        [
            (0, 1, 1, 4),
            (1, 2, 1, 4),
            (0, 3, 50, None),
            (3, 2, 50, None),
        ],
        100,
        0,
        2,
    )
    suite.add("20_heuristic_trap", "shortest_path_loses_to_inf", fmt_suite([trap_shortest]))

    trap_widest = fmt_case(
        3,
        [
            (0, 1, 90, 100),
            (1, 2, 1, None),
            (0, 2, 10, 50),
        ],
        100,
        0,
        2,
    )
    suite.add("20_heuristic_trap", "widest_deadline_loses", fmt_suite([trap_widest]))

    trap_pareto_1 = fmt_case(
        3,
        [
            (0, 1, 1, 10),
            (0, 1, 5, None),
            (1, 2, 10, None),
        ],
        100,
        0,
        2,
    )
    trap_pareto_2 = fmt_case(
        3,
        [
            (0, 1, 1, 10),
            (0, 1, 5, None),
            (1, 2, 1, 12),
        ],
        100,
        0,
        2,
    )
    suite.add("20_heuristic_trap", "forward_pareto_conflict", fmt_suite([trap_pareto_1, trap_pareto_2]))

    trap_local = fmt_case(
        5,
        [
            (0, 1, 1, 500),
            (1, 4, 495, 500),
            (0, 2, 10, 200),
            (2, 3, 10, 200),
            (3, 4, 10, 200),
        ],
        500,
        0,
        4,
    )
    suite.add("20_heuristic_trap", "local_best_first_edge_traps", fmt_suite([trap_local]))

    report = suite.write()
    print(f"wrote {report['case_count']} cases, {report['total_input_bytes']}B in, {report['total_output_bytes']}B out")


if __name__ == "__main__":
    build_suite()
