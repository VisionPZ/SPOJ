#!/usr/bin/env python3
import random
import sys
from collections import deque
from pathlib import Path

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import csc_matrix

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_N = 100000
MAX_K = 20
MAX_INPUT_BYTES = len(f"{MAX_N} {MAX_N} {MAX_K}\n") + sum(
    len(f"{MAX_N} {v}\n") for v in range(1, MAX_N)
)
MAX_OUTPUT_BYTES = len(f"{MAX_N}\n")

SAMPLE_INPUT = """12 3 1
1 12
3 8
7 8
8 9
2 12
10 12
9 12
4 8
5 8
8 11
6 8
"""


def parse_case(text):
    tokens = text.split()
    it = iter(tokens)
    n = int(next(it))
    s = int(next(it))
    k = int(next(it))
    edges = []
    for _ in range(n - 1):
        u = int(next(it)) - 1
        v = int(next(it)) - 1
        edges.append((u, v))
    return n, s, k, edges


def format_case(n, s, k, edges):
    lines = [f"{n} {s} {k}"]
    lines.extend(f"{u} {v}" for u, v in edges)
    return "\n".join(lines) + "\n"


def solve_milp(n, s, k, edges):
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    dist = [[0] * n for _ in range(n)]
    for src in range(n):
        seen = [False] * n
        seen[src] = True
        q = deque([src])
        while q:
            u = q.popleft()
            du = dist[src][u]
            for w in adj[u]:
                if not seen[w]:
                    seen[w] = True
                    dist[src][w] = du + 1
                    q.append(w)
    rows = []
    cols = []
    vals = []
    pair_count = 0
    for i in range(n):
        for j in range(n):
            if dist[i][j] <= k:
                var_idx = n + pair_count
                pair_count += 1
                rows.append(i)
                cols.append(var_idx)
                vals.append(1.0)
                rows.append(n + j)
                cols.append(var_idx)
                vals.append(1.0)
    for j in range(n):
        rows.append(n + j)
        cols.append(j)
        vals.append(-float(s))
    num_vars = n + pair_count
    c = np.zeros(num_vars, dtype=np.float64)
    c[:n] = 1.0
    lb = np.zeros(num_vars, dtype=np.float64)
    ub = np.full(num_vars, np.inf, dtype=np.float64)
    ub[n:] = 1.0
    mat = csc_matrix((vals, (rows, cols)), shape=(2 * n, num_vars))
    l_b = np.concatenate([np.ones(n), np.full(n, -np.inf)])
    u_b = np.concatenate([np.ones(n), np.zeros(n)])
    res = milp(
        c=c,
        integrality=np.ones(num_vars),
        bounds=Bounds(lb, ub),
        constraints=LinearConstraint(mat, l_b, u_b),
        options={"mip_rel_gap": 0.0},
    )
    if not res.success:
        raise RuntimeError(f"MILP failed: {res.message}")
    return int(round(res.fun))


def solve_tree_oracle(n, s, k, edges, root=0):
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    parent = [-1] * n
    parent[root] = root
    order = [root]
    head = 0
    while head < len(order):
        u = order[head]
        head += 1
        for w in adj[u]:
            if parent[w] == -1:
                parent[w] = u
                order.append(w)
    assert len(order) == n, "input graph is not a connected tree"

    stride = k + 1
    uncov = [[0] * stride for _ in range(n)]
    spare = [[0] * stride for _ in range(n)]
    ans = 0
    for u in reversed(order):
        uu = uncov[u]
        su = spare[u]
        uu[0] += 1
        if uu[k] > 0:
            need = (uu[k] + s - 1) // s
            ans += need
            su[0] += need * s
        for i in range(stride):
            j = k - i
            uval = uu[i]
            if uval and su[j]:
                take = uval if uval < su[j] else su[j]
                uu[i] -= take
                su[j] -= take
        if u != root:
            for i in range(k):
                j = k - 1 - i
                uval = uu[i]
                if uval and su[j]:
                    take = uval if uval < su[j] else su[j]
                    uu[i] -= take
                    su[j] -= take
            p = parent[u]
            up = uncov[p]
            sp = spare[p]
            for d in range(k):
                up[d + 1] += uu[d]
                sp[d + 1] += su[d]
        else:
            for i in range(k, -1, -1):
                uval = uu[i]
                if uval:
                    for j in range(k - i, -1, -1):
                        sval = su[j]
                        if sval:
                            take = uval if uval < sval else sval
                            uval -= take
                            su[j] -= take
                            if uval == 0:
                                break
                    uu[i] = uval
            rem = sum(uu)
            if rem > 0:
                ans += (rem + s - 1) // s
    return ans


def oracle(text):
    n, s, k, edges = parse_case(text)
    ans = solve_tree_oracle(n, s, k, edges, root=0)
    if n <= 24:
        alt_ans = solve_milp(n, s, k, edges)
        if ans != alt_ans:
            raise AssertionError(f"MILP mismatch: greedy={ans} milp={alt_ans} n={n} s={s} k={k}")
    if s == 1:
        assert ans == n, f"S=1 expected {n}, got {ans}"
    return f"{ans}\n"


def permute_tree(edges, n, rng):
    perm = list(range(1, n + 1))
    rng.shuffle(perm)
    out = []
    for u, v in edges:
        a, b = perm[u], perm[v]
        if rng.random() < 0.5:
            a, b = b, a
        out.append((a, b))
    rng.shuffle(out)
    return out


def make_path(n, s, k, rng=None, reverse=False):
    edges = [(i + 1, i + 2) for i in range(n - 1)]
    if reverse:
        edges = [(n - i, n - i - 1) for i in range(n - 1)]
    elif rng is not None:
        edges = permute_tree([(i, i + 1) for i in range(n - 1)], n, rng)
    return format_case(n, s, k, edges)


def make_star(n, s, k, center=1):
    edges = [(center, v) for v in range(1, n + 1) if v != center]
    return format_case(n, s, k, edges)


def make_complete_binary(n, s, k):
    edges = [(i // 2, i) for i in range(2, n + 1)]
    return format_case(n, s, k, edges)


def make_caterpillar(n, spine_len, s, k, rng):
    edges = [(i, i + 1) for i in range(spine_len - 1)]
    for v in range(spine_len, n):
        edges.append((rng.randrange(spine_len), v))
    return format_case(n, s, k, [(u + 1, v + 1) for u, v in edges])


def make_broom(n, handle_len, s, k):
    edges = [(i + 1, i + 2) for i in range(handle_len - 1)]
    for v in range(handle_len + 1, n + 1):
        edges.append((handle_len, v))
    return format_case(n, s, k, edges)


def make_spider(legs, leg_len, s, k):
    edges = []
    nxt = 2
    for _ in range(legs):
        prev = 1
        for _ in range(leg_len):
            edges.append((prev, nxt))
            prev = nxt
            nxt += 1
    n = nxt - 1
    return format_case(n, s, k, edges)


def make_random_tree(n, rng, mode="uniform"):
    if mode == "uniform":
        return [(rng.randrange(i), i) for i in range(1, n)]
    if mode == "deep":
        return [(max(0, i - rng.randint(1, 3)), i) for i in range(1, n)]
    if mode == "wide":
        return [(rng.randrange(min(i, 5)) if rng.random() < 0.7 else rng.randrange(i), i) for i in range(1, n)]
    if mode == "alt":
        edges = []
        for i in range(1, n):
            if i % 5 == 0:
                edges.append((i - 1, i))
            else:
                edges.append((max(0, i - rng.randint(1, 4)), i))
        return edges
    raise ValueError(mode)


def make_star_of_paths(branches, path_len, s, k):
    edges = []
    nxt = 2
    for _ in range(branches):
        prev = 1
        for _ in range(path_len):
            edges.append((prev, nxt))
            prev = nxt
            nxt += 1
    n = nxt - 1
    return format_case(n, s, k, edges)


def find_wrong_order_trap():
    def bad_order_greedy(n, s, k, edges):
        adj = [[] for _ in range(n)]
        for u, v in edges:
            adj[u].append(v)
            adj[v].append(u)
        parent = [-1] * n
        parent[0] = 0
        order = [0]
        for u in order:
            for w in adj[u]:
                if parent[w] == -1:
                    parent[w] = u
                    order.append(w)
        uncov = [[0] * (k + 1) for _ in range(n)]
        spare = [[0] * (k + 1) for _ in range(n)]
        ans = 0
        for u in reversed(order):
            uncov[u][0] = 1
            for w in adj[u]:
                if parent[w] == u:
                    for d in range(k):
                        uncov[u][d + 1] += uncov[w][d]
                        spare[u][d + 1] += spare[w][d]
            if uncov[u][k] > 0:
                need = (uncov[u][k] + s - 1) // s
                ans += need
                spare[u][0] += need * s
            if u != 0:
                for i in range(k):
                    j = k - 1 - i
                    m = min(uncov[u][i], spare[u][j])
                    uncov[u][i] -= m
                    spare[u][j] -= m
            for i in range(k + 1):
                j = k - i
                m = min(uncov[u][i], spare[u][j])
                uncov[u][i] -= m
                spare[u][j] -= m
            if u == 0:
                for i in range(k, -1, -1):
                    for j in range(k - i, -1, -1):
                        m = min(uncov[u][i], spare[u][j])
                        uncov[u][i] -= m
                        spare[u][j] -= m
                ans += (sum(uncov[u]) + s - 1) // s
        return ans

    rng = random.Random(20260401)
    traps = []
    for _ in range(2000):
        n = rng.randint(10, 22)
        s = rng.randint(2, 6)
        k = rng.randint(2, 5)
        edges = [(rng.randrange(i), i) for i in range(1, n)]
        good = solve_tree_oracle(n, s, k, edges)
        bad = bad_order_greedy(n, s, k, edges)
        if bad > good:
            traps.append((n, s, k, [(u + 1, v + 1) for u, v in edges]))
            if len(traps) >= 2:
                return traps
    raise RuntimeError("failed to find wrong-order trap")


def find_no_share_trap():
    # Two leaves sharing a parent/grandparent where ignoring spare slots across siblings overcounts.
    edges = [(1, 2), (2, 3), (3, 4), (1, 5), (5, 6), (6, 7)]
    return format_case(7, 3, 2, edges)


def make_all_labeled_n4():
    # Prufer sequences for all 4^2 = 16 labeled trees on 4 vertices.
    cases = []
    for p0 in range(4):
        for p1 in range(4):
            prufer = [p0, p1]
            deg = [1] * 4
            for x in prufer:
                deg[x] += 1
            edges = []
            for x in prufer:
                leaf = next(i for i in range(4) if deg[i] == 1)
                edges.append((leaf + 1, x + 1))
                deg[leaf] -= 1
                deg[x] -= 1
            rem = [i + 1 for i in range(4) if deg[i] == 1]
            edges.append((rem[0], rem[1]))
            cases.append((f"p{p0}{p1}_k1_s2", format_case(4, 2, 1, edges)))
    return cases


def build_suite():
    suite = Suite(
        "STC01",
        oracle,
        ROOT,
        level=2,
        min_random_seeds=32,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "n1_s1_k1", format_case(1, 1, 1, []))
    suite.add("02_tiny", "n1_s1_k20", format_case(1, 1, 20, []))
    suite.add("02_tiny", "n2_s1_k1", format_case(2, 1, 1, [(1, 2)]))
    suite.add("02_tiny", "n2_s2_k1", format_case(2, 2, 1, [(1, 2)]))
    suite.add("02_tiny", "n3_path_s2_k1", format_case(3, 2, 1, [(1, 2), (2, 3)]))
    suite.add("02_tiny", "n3_path_s3_k1", format_case(3, 3, 1, [(1, 2), (2, 3)]))

    suite.add("03_boundary", "path_exact_cover_2k1", make_path(5, 5, 2))
    suite.add("03_boundary", "path_plus_one_2k1", make_path(6, 6, 2))
    suite.add("03_boundary", "path_41_k20_sn", make_path(41, 41, 20))
    suite.add("03_boundary", "path_42_k20_sn", make_path(42, 42, 20))
    suite.add("03_boundary", "star_s_exact_mult", make_star(12, 4, 1, center=1))
    suite.add("03_boundary", "star_s_mult_plus1", make_star(13, 4, 1, center=1))
    suite.add("03_boundary", "s_equals_n_k1_deep", make_path(21, 21, 1))
    suite.add("03_boundary", "s_equals_1_k20", make_path(21, 1, 20))

    suite.add("04_structured", "path_500_s10_k5", make_path(500, 10, 5))
    suite.add("04_structured", "path_500_rev_s7_k3", make_path(500, 7, 3, reverse=True))
    suite.add("04_structured", "star_500_center1", make_star(500, 13, 1, center=1))
    suite.add("04_structured", "star_500_center500", make_star(500, 13, 2, center=500))
    suite.add("04_structured", "binary_1023_s15_k3", make_complete_binary(1023, 15, 3))
    suite.add("04_structured", "caterpillar_600_s9_k4", make_caterpillar(600, 150, 9, 4, random.Random(404)))
    suite.add("04_structured", "broom_400_s12_k6", make_broom(400, 120, 12, 6))
    suite.add("04_structured", "spider_10x20_s11_k4", make_spider(10, 20, 11, 4))

    suite.add("05_adversarial", "many_merges_k20", make_spider(200, 25, 3, 20))
    suite.add("05_adversarial", "tight_k1_deep_alt", make_caterpillar(1000, 200, 2, 1, random.Random(505)))
    suite.add("05_adversarial", "capacity_spill_star", make_broom(5000, 200, 50, 20))
    suite.add("05_adversarial", "wide_shuffled_k20", format_case(2000, 17, 20, permute_tree(make_random_tree(2000, random.Random(506), "alt"), 2000, random.Random(507))))

    def make_random_block(rng, _per_seed):
        idx = rng.randrange(100000)
        mode_sel = idx % 4
        if mode_sel == 0:
            n = rng.randint(6, 20)
            k = rng.randint(1, 6)
            s = rng.randint(1, n)
            edges = make_random_tree(n, rng, "uniform")
        elif mode_sel == 1:
            n = rng.randint(8, 22)
            k = rng.randint(1, 5)
            s = rng.randint(1, min(n, 6))
            edges = make_random_tree(n, rng, "deep")
        elif mode_sel == 2:
            n = rng.randint(25, 300)
            k = rng.randint(1, 20)
            s = rng.randint(1, min(n, 25))
            edges = make_random_tree(n, rng, "wide")
        else:
            n = rng.randint(100, 1000)
            k = rng.randint(1, 20)
            s = rng.randint(1, n)
            edges = make_random_tree(n, rng, "alt")
        return format_case(n, s, k, permute_tree(edges, n, rng))

    suite.random_cases(make_random_block, seeds=32, per_seed=1)

    suite.exhaustive_cases(make_all_labeled_n4)

    suite.add("08_max_input", "star_center_100000", make_star(MAX_N, MAX_N, MAX_K, center=MAX_N))

    suite.add("09_max_output", "all_singletons_n100000", make_path(MAX_N, 1, 1))

    fmt_edges = [(12, 1), (8, 3), (8, 7), (9, 8), (12, 2), (12, 10), (12, 9), (8, 4), (8, 5), (11, 8), (8, 6)]
    fmt_text = "\n\n  12   3\t1  \n\n" + "\n".join(f"  {u}   {v}  " for u, v in fmt_edges) + "\n\n"
    suite.add("10_format", "blank_lines_spaces_reversed", fmt_text)

    state_edges = permute_tree(make_random_tree(400, random.Random(1101), "uniform"), 400, random.Random(1102))
    suite.add("11_state", "root_is_relabeled_leaf", format_case(400, 5, 3, state_edges))

    suite.add("12_numeric", "spare_int32_overflow_k1", make_star_of_paths(49999, 2, 49999, 1))
    extra_edges = [(1, 2 * i) for i in range(1, 50000)] + [(2 * i, 2 * i + 1) for i in range(1, 50000)] + [(1, 100000)]
    suite.add("12_numeric", "spare_int32_overflow_n100000", format_case(100000, 50000, 1, extra_edges))
    suite.add("12_numeric", "spare_big_k20", make_star_of_paths(4760, 21, 90000, 20))

    suite.add("13_long_run", "dense_random_100k_k20_s7", format_case(MAX_N, 7, MAX_K, permute_tree(make_random_tree(MAX_N, random.Random(1301), "alt"), MAX_N, random.Random(1302))))
    suite.add("13_long_run", "deep_tree_100k_k20_s13", format_case(MAX_N, 13, MAX_K, permute_tree(make_random_tree(MAX_N, random.Random(1303), "deep"), MAX_N, random.Random(1304))))

    suite.add("14_extreme", "path_100k_k20_s100k", make_path(MAX_N, MAX_N, MAX_K))
    suite.add("14_extreme", "path_100k_k20_s1", make_path(MAX_N, 1, MAX_K))
    suite.add("14_extreme", "star_100k_k20_s1", make_star(MAX_N, 1, MAX_K, center=1))

    env_lines = ["00012\t00003   00001  "]
    for u, v in [(1, 12), (3, 8), (7, 8), (8, 9), (2, 12), (10, 12), (9, 12), (4, 8), (5, 8), (8, 11), (6, 8)]:
        env_lines.append(f"00{u}\t00{v} ")
    env_text = "\r\n".join(env_lines)
    suite.add("15_envelope", "crlf_leading_zeros_tabs_no_eol", env_text, expected="4\n", raw=True)

    suite.add("16_recursion", "path_100k_ordered_k20_s17", make_path(MAX_N, 17, MAX_K))
    suite.add("16_recursion", "path_100k_shuffled_k20_s17", make_path(MAX_N, 17, MAX_K, rng=random.Random(1601)))

    suite.add("17_memory", "high_fanout_depth_100k_k20", format_case(MAX_N, 31, MAX_K, permute_tree(make_random_tree(MAX_N, random.Random(1701), "wide"), MAX_N, random.Random(1702))))

    suite.skip("18_precision", "problem uses exact integer counts only with no floating-point or rounding math")
    suite.skip("19_collision", "chambers are dense integers 1..N so no hash table or collision-prone keys exist")

    traps = find_wrong_order_trap()
    for idx, (n, s, k, edges) in enumerate(traps):
        suite.add("20_heuristic_trap", f"wrong_match_order_{idx}", format_case(n, s, k, edges))
    suite.add("20_heuristic_trap", "cross_branch_sharing", find_no_share_trap())

    return suite


if __name__ == "__main__":
    report = build_suite().write()
    print(f"generated {report['case_count']} cases, max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B")
