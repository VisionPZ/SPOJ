#!/usr/bin/env python3
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MOD = 100000007
SAMPLE = (
    "2\n"
    "3 2 1\n"
    "1 2\n"
    "2 3\n"
    "6 5 2\n"
    "1 2\n"
    "2 3\n"
    "2 4\n"
    "4 5\n"
    "4 6\n"
)


def exact_poly_mul(a, b, limit):
    la = len(a)
    lb = len(b)
    size = min(limit + 1, la + lb - 1)
    res = [0] * size
    for i, ai in enumerate(a):
        if ai == 0:
            continue
        hi = min(lb, size - i)
        for j in range(hi):
            res[i + j] += ai * b[j]
    return res


def exact_matchings(n, edges, k):
    if k == 0:
        return 1
    if k < 0 or k > n // 2:
        return 0
    adj = [[] for _ in range(n + 1)]
    for u, v in edges:
        if u == v:
            continue
        adj[u].append(v)
        adj[v].append(u)
    visited = [False] * (n + 1)
    global_poly = [1]
    for root in range(1, n + 1):
        if visited[root]:
            continue
        visited[root] = True
        parent = [0] * (n + 1)
        order = [root]
        pos = 0
        while pos < len(order):
            curr = order[pos]
            pos += 1
            for nxt in adj[curr]:
                if not visited[nxt]:
                    visited[nxt] = True
                    parent[nxt] = curr
                    order.append(nxt)
        free_poly = {node: [1] for node in order}
        used_poly = {node: [0] for node in order}
        for child in reversed(order[1:]):
            par = parent[child]
            pf = free_poly[par]
            pu = used_poly[par]
            cf = free_poly[child]
            cu = used_poly[child]
            clen = max(len(cf), len(cu))
            ctot = [
                (cf[i] if i < len(cf) else 0) + (cu[i] if i < len(cu) else 0)
                for i in range(clen)
            ]
            nf = exact_poly_mul(pf, ctot, k)
            nu_skip = exact_poly_mul(pu, ctot, k)
            nu_take = exact_poly_mul(pf, cf, k - 1)
            ulen = min(k + 1, max(len(nu_skip), len(nu_take) + 1))
            nu = [0] * ulen
            for i, val in enumerate(nu_skip):
                if i < ulen:
                    nu[i] += val
            for i, val in enumerate(nu_take):
                if i + 1 < ulen:
                    nu[i + 1] += val
            free_poly[par] = nf
            used_poly[par] = nu
        rf = free_poly[root]
        ru = used_poly[root]
        rlen = max(len(rf), len(ru))
        rtot = [
            (rf[i] if i < len(rf) else 0) + (ru[i] if i < len(ru) else 0)
            for i in range(rlen)
        ]
        global_poly = exact_poly_mul(global_poly, rtot, k)
    return global_poly[k] if k < len(global_poly) else 0


def brute_matchings(n, edges, k):
    unique = []
    seen = set()
    for u, v in edges:
        if u == v:
            continue
        pair = (u, v) if u < v else (v, u)
        if pair not in seen:
            seen.add(pair)
            unique.append(pair)
    m = len(unique)

    def dfs(idx, picked, used_mask):
        if picked == k:
            return 1
        if m - idx < k - picked:
            return 0
        total = dfs(idx + 1, picked, used_mask)
        u, v = unique[idx]
        bit_u = 1 << u
        bit_v = 1 << v
        if (used_mask & bit_u) == 0 and (used_mask & bit_v) == 0:
            total += dfs(idx + 1, picked + 1, used_mask | bit_u | bit_v)
        return total

    return dfs(0, 0, 0)


def oracle(text):
    tokens = text.split()
    t = int(tokens[0])
    pos = 1
    out_lines = []
    for _ in range(t):
        n = int(tokens[pos])
        r = int(tokens[pos + 1])
        k = int(tokens[pos + 2])
        pos += 3
        edges = []
        for _ in range(r):
            edges.append((int(tokens[pos]), int(tokens[pos + 1])))
            pos += 2
        out_lines.append(str(exact_matchings(n, edges, k) % MOD))
    return "\n".join(out_lines) + "\n"


def format_case(cases):
    lines = [str(len(cases))]
    for n, k, edges in cases:
        lines.append(f"{n} {len(edges)} {k}")
        for u, v in edges:
            lines.append(f"{u} {v}")
    return "\n".join(lines) + "\n"


def path_edges(n, rev=False):
    edges = [(i, i + 1) for i in range(1, n)]
    if rev:
        edges = [(n + 1 - v, n + 1 - u) for u, v in reversed(edges)]
    return edges


def star_edges(n, center=1):
    return [(center, i) for i in range(1, n + 1) if i != center]


def binary_edges(n):
    edges = []
    for i in range(2, n + 1):
        edges.append((i // 2, i))
    return edges


def caterpillar_edges(n):
    spine = max(1, n // 2)
    edges = [(i, i + 1) for i in range(1, spine)]
    nxt = spine + 1
    idx = 1
    while nxt <= n:
        edges.append((idx, nxt))
        nxt += 1
        idx = idx + 1 if idx < spine else 1
    return edges


def spider_edges(legs, leg_len):
    edges = []
    nxt = 2
    for _ in range(legs):
        prev = 1
        for _ in range(leg_len):
            edges.append((prev, nxt))
            prev = nxt
            nxt += 1
    return nxt - 1, edges


def double_star_edges(left_leaves, bridge_len, right_leaves):
    edges = []
    left_center = 1
    nxt = 2
    for _ in range(left_leaves):
        edges.append((left_center, nxt))
        nxt += 1
    prev = left_center
    for _ in range(bridge_len):
        edges.append((prev, nxt))
        prev = nxt
        nxt += 1
    right_center = prev
    for _ in range(right_leaves):
        edges.append((right_center, nxt))
        nxt += 1
    return nxt - 1, edges


def max_bytes_tree_edges(n):
    edges = [(100, i) for i in range(1, 100)]
    for i in range(101, n + 1):
        edges.append((100 + (i - 101) // 2, i))
    return edges


def prufer_tree(rng, n):
    if n <= 1:
        return []
    if n == 2:
        return [(1, 2)]
    seq = [rng.randint(1, n) for _ in range(n - 2)]
    deg = [1] * (n + 1)
    for x in seq:
        deg[x] += 1
    import heapq
    leaves = [i for i in range(1, n + 1) if deg[i] == 1]
    heapq.heapify(leaves)
    edges = []
    for x in seq:
        leaf = heapq.heappop(leaves)
        edges.append((leaf, x))
        deg[leaf] -= 1
        deg[x] -= 1
        if deg[x] == 1:
            heapq.heappush(leaves, x)
    u = heapq.heappop(leaves)
    v = heapq.heappop(leaves)
    edges.append((u, v))
    return edges


def random_tree(rng, n):
    if n <= 1:
        return []
    kind = rng.randint(0, 4)
    if kind == 0:
        edges = prufer_tree(rng, n)
    elif kind == 1:
        edges = [(rng.randint(1, i - 1), i) for i in range(2, n + 1)]
    elif kind == 2:
        edges = path_edges(n)
    elif kind == 3:
        edges = binary_edges(n)
    else:
        edges = [(max(1, i - rng.randint(1, min(i - 1, 5))), i) for i in range(2, n + 1)]
    perm = list(range(1, n + 1))
    rng.shuffle(perm)
    out_edges = []
    for u, v in edges:
        a, b = perm[u - 1], perm[v - 1]
        if rng.random() < 0.5:
            a, b = b, a
        out_edges.append((a, b))
    rng.shuffle(out_edges)
    return out_edges


def balanced_merge_tree(rng, n):
    edges = binary_edges(n)
    perm = list(range(1, n + 1))
    rng.shuffle(perm)
    out_edges = [(perm[u - 1], perm[v - 1]) for u, v in edges]
    rng.shuffle(out_edges)
    return out_edges


def verify_oracle():
    assert oracle(SAMPLE) == "2\n4\n"
    assert exact_matchings(1, [], 0) == 1
    assert exact_matchings(1, [], 1) == 0
    assert exact_matchings(10, star_edges(10, 1), 1) == 9
    assert exact_matchings(10, star_edges(10, 1), 2) == 0
    assert exact_matchings(12, path_edges(12), 6) == 1
    rng = random.Random(1234567)
    for n in range(1, 13):
        for _ in range(4):
            edges = random_tree(rng, n)
            for k in range(0, n // 2 + 2):
                assert exact_matchings(n, edges, k) == brute_matchings(n, edges, k)


def make_random_block(rng, _per_seed):
    t = rng.randint(1, 10)
    cases = []
    for _ in range(t):
        n = rng.choice([1, 2, 3, 5, 10, 25, 60, 150, 250, 399, rng.randint(1, 399)])
        edges = random_tree(rng, n)
        mode = rng.randint(0, 4)
        if mode == 0:
            k = 0
        elif mode == 1:
            k = rng.randint(0, min(n // 2, 399))
        elif mode == 2:
            k = n // 2
        elif mode == 3:
            k = rng.randint(1, max(1, n // 3))
        else:
            k = rng.randint(0, 399)
        cases.append((n, k, edges))
    return format_case(cases)


def all_labeled_n4_cases():
    trees = []
    for a in range(1, 5):
        for b in range(1, 5):
            deg = [1] * 5
            deg[a] += 1
            deg[b] += 1
            edges = []
            for x in (a, b):
                for leaf in range(1, 5):
                    if deg[leaf] == 1:
                        edges.append((leaf, x))
                        deg[leaf] -= 1
                        deg[x] -= 1
                        break
            rem = [i for i in range(1, 5) if deg[i] == 1]
            edges.append((rem[0], rem[1]))
            trees.append(edges)
    out = []
    for idx in range(0, len(trees), 8):
        chunk = trees[idx:idx + 8]
        cases = [(4, 1, e) for e in chunk]
        out.append((f"n4_k1_b{idx // 8}", format_case(cases)))
        cases2 = [(4, 2, e) for e in chunk]
        out.append((f"n4_k2_b{idx // 8}", format_case(cases2)))
    return out


def find_8digit_output_cases():
    rng = random.Random(998877)
    cases = []
    base_edges = path_edges(399)
    for k in range(80, 180):
        ans = exact_matchings(399, base_edges, k) % MOD
        if ans >= 10000000:
            cases.append((399, k, base_edges))
            if len(cases) == 10:
                break
    while len(cases) < 10:
        edges = random_tree(rng, 399)
        k = rng.randint(60, 140)
        if exact_matchings(399, edges, k) % MOD >= 10000000:
            cases.append((399, k, edges))
    return cases


def main():
    verify_oracle()
    suite = Suite(
        "SSTRCITS",
        oracle,
        ROOT,
        level=2,
        min_random_seeds=32,
        max_input_bytes=30883,
        max_output_bytes=90,
    )
    suite.sample(SAMPLE)

    suite.add("02_tiny", "n1_k0", format_case([(1, 0, [])]))
    suite.add("02_tiny", "n1_k1", format_case([(1, 1, [])]))
    suite.add("02_tiny", "n2_k0", format_case([(2, 0, [(1, 2)])]))
    suite.add("02_tiny", "n2_k1", format_case([(2, 1, [(1, 2)])]))
    suite.add("02_tiny", "n2_k2", format_case([(2, 2, [(1, 2)])]))
    suite.add("02_tiny", "n3_k2", format_case([(3, 2, [(1, 2), (2, 3)])]))

    suite.add("03_boundary", "n399_k0", format_case([(399, 0, path_edges(399))]))
    suite.add("03_boundary", "n399_k1", format_case([(399, 1, path_edges(399))]))
    suite.add("03_boundary", "n399_k199_path", format_case([(399, 199, path_edges(399))]))
    suite.add("03_boundary", "n399_k200_path", format_case([(399, 200, path_edges(399))]))
    suite.add("03_boundary", "n399_k399_path", format_case([(399, 399, path_edges(399))]))
    suite.add("03_boundary", "n398_k199_path", format_case([(398, 199, path_edges(398))]))
    suite.add("03_boundary", "n398_k198_path", format_case([(398, 198, path_edges(398))]))
    suite.add("03_boundary", "n399_k1_star", format_case([(399, 1, star_edges(399, 1))]))

    sp_n, sp_e = spider_edges(10, 39)
    ds_n, ds_e = double_star_edges(190, 17, 190)
    suite.add("04_structured", "path_rev", format_case([(399, 120, path_edges(399, rev=True))]))
    suite.add("04_structured", "star_c1", format_case([(399, 2, star_edges(399, 1))]))
    suite.add("04_structured", "star_c399", format_case([(399, 1, star_edges(399, 399))]))
    suite.add("04_structured", "binary399", format_case([(399, 100, binary_edges(399))]))
    suite.add("04_structured", "caterpillar", format_case([(399, 120, caterpillar_edges(399))]))
    suite.add("04_structured", "spider", format_case([(sp_n, 150, sp_e)]))
    suite.add("04_structured", "double_star", format_case([(ds_n, k, ds_e) for k in (1, 2, 5, 10, 11)]))

    adv_rng = random.Random(20261222)
    suite.add(
        "05_adversarial",
        "balanced_k199",
        format_case([(399, 199, balanced_merge_tree(adv_rng, 399)) for _ in range(10)]),
    )
    suite.add(
        "05_adversarial",
        "balanced_k133",
        format_case([(399, 133, balanced_merge_tree(adv_rng, 399)) for _ in range(10)]),
    )
    suite.add(
        "05_adversarial",
        "prufer_k150",
        format_case([(399, 150, prufer_tree(adv_rng, 399)) for _ in range(10)]),
    )

    suite.random_cases(make_random_block, seeds=32, per_seed=1)
    suite.exhaustive_cases(all_labeled_n4_cases)

    max_edges = max_bytes_tree_edges(399)
    suite.add(
        "08_max_input",
        "max_bytes",
        format_case([(399, 399, max_edges) for _ in range(10)]),
    )

    max_out_cases = find_8digit_output_cases()
    suite.add("09_max_output", "ten_8digit", format_case(max_out_cases))

    fmt_text = (
        "\n  2   \n\n"
        "  3   2   1  \n"
        "1   2\n\n"
        "  2\t3  \n"
        "6  5  2\n"
        "1 2\n"
        "2   3\n"
        "2 4\n"
        "4 5\n"
        "4 6\n\n"
    )
    suite.add("10_format", "spare_ws", fmt_text)

    state_cases = [
        (399, 130, binary_edges(399)),
        (1, 0, []),
        (399, 0, path_edges(399)),
        (2, 1, [(1, 2)]),
        (399, 399, star_edges(399, 1)),
        (399, 100, caterpillar_edges(399)),
        (1, 1, []),
        (6, 2, [(1, 2), (2, 3), (2, 4), (4, 5), (4, 6)]),
        (399, 199, path_edges(399)),
        (3, 1, [(1, 2), (2, 3)]),
    ]
    suite.add("11_state", "mixed_sizes", format_case(state_cases))

    mod_distinguish = []
    for n_small in (130, 140, 150, 160, 170):
        edges_small = path_edges(n_small)
        val = exact_matchings(n_small, edges_small, 5)
        if MOD < val < 1000000007:
            mod_distinguish.append((n_small, 5, edges_small))
    assert len(mod_distinguish) >= 3
    for k in (50, 60, 70, 80, 90):
        val = exact_matchings(399, binary_edges(399), k)
        if val > 10 ** 40 and len(mod_distinguish) < 10:
            mod_distinguish.append((399, k, binary_edges(399)))
    suite.add("12_numeric", "mod_1e8_plus_7", format_case(mod_distinguish))
    suite.add(
        "12_numeric",
        "huge_bigint",
        format_case([(399, k, path_edges(399)) for k in (100, 120, 133, 150, 170)]),
    )

    lr_rng = random.Random(77777)
    suite.add(
        "13_long_run",
        "ten_max_dp",
        format_case([(399, 133, random_tree(lr_rng, 399)) for _ in range(10)]),
    )

    suite.add(
        "14_extreme",
        "ten_n399_k199",
        format_case([(399, 199, max_edges) for _ in range(10)]),
    )

    env_text = (
        "\r\n02\r\n"
        "03\t02\t01  \r\n"
        "01 02\r\n"
        "02\t03\r\n"
        "06 05 02\r\n"
        "1 2\r\n"
        "2 3\r\n"
        "2 4\r\n"
        "4 5\r\n"
        "4 6"
    )
    suite.add("15_envelope", "crlf_tabs_lz_eof", env_text, expected="2\n4\n", raw=True)

    rec_cases = [
        (399, 199, path_edges(399, rev=False)),
        (399, 198, path_edges(399, rev=True)),
        (399, 150, path_edges(399, rev=False)),
        (399, 100, path_edges(399, rev=True)),
        (399, 133, path_edges(399, rev=False)),
    ]
    suite.add("16_recursion", "deep_path399", format_case(rec_cases))

    mem_rng = random.Random(55555)
    suite.add(
        "17_memory",
        "max_dp_table",
        format_case([(399, 199, binary_edges(399)) if i % 2 == 0 else (399, 399, prufer_tree(mem_rng, 399)) for i in range(10)]),
    )

    suite.skip(
        "18_precision",
        "Exact integer matching counts modulo 100000007 use no floating-point or division arithmetic.",
    )
    suite.skip(
        "19_collision",
        "Cities are indexed 1 to N in dense arrays; the solution uses no hash tables or keyed maps.",
    )

    trap_n1, trap_e1 = double_star_edges(198, 1, 198)
    trap_cases = [
        (399, 2, star_edges(399, 1)),
        (399, 199, star_edges(399, 200)),
        (trap_n1, 3, trap_e1),
        (trap_n1, 2, trap_e1),
        (sp_n, 190, sp_e),
        (sp_n, 195, sp_e),
    ]
    suite.add("20_heuristic_trap", "star_and_broom_zeros", format_case(trap_cases))

    suite.write()


if __name__ == "__main__":
    main()
