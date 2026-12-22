#!/usr/bin/env python3
from __future__ import annotations

import heapq
import itertools
import random
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_N = 100000
MAX_T = 20
MAX_INPUT_BYTES = len("20\n") + MAX_T * (
    len("100000 100000\n") + 2 * sum(len(f"100000 {i}\n") for i in range(1, MAX_N))
)
MAX_OUTPUT_BYTES = sum(len(f"Case {c}: 1500000000000000\n") for c in range(1, MAX_T + 1))

SAMPLE_INPUT = """2
2 4
2 1
2 3
3 1
3 4
2 1
2 1
"""


def build_adj(node_count: int, edges: list[tuple[int, int]]) -> list[list[int]]:
    adj: list[list[int]] = [[] for _ in range(node_count + 1)]
    for node_u, node_v in edges:
        adj[node_u].append(node_v)
        adj[node_v].append(node_u)
    return adj


def brute_ecc_all_pairs(node_count: int, edges: list[tuple[int, int]]) -> list[int]:
    if node_count <= 1:
        return [0] * (node_count + 1)
    adj = build_adj(node_count, edges)
    ecc = [0] * (node_count + 1)
    for start in range(1, node_count + 1):
        dist = [-1] * (node_count + 1)
        dist[start] = 0
        queue = deque([start])
        farthest = 0
        while queue:
            curr = queue.popleft()
            next_dist = dist[curr] + 1
            for nxt in adj[curr]:
                if dist[nxt] == -1:
                    dist[nxt] = next_dist
                    if next_dist > farthest:
                        farthest = next_dist
                    queue.append(nxt)
        ecc[start] = farthest
    return ecc


def brute_strength(n: int, edges1: list[tuple[int, int]], m: int, edges2: list[tuple[int, int]]) -> int:
    ecc1 = brute_ecc_all_pairs(n, edges1)
    ecc2 = brute_ecc_all_pairs(m, edges2)
    total = 0
    for u in range(1, n + 1):
        base = ecc1[u] + 1
        for v in range(1, m + 1):
            total += base + ecc2[v]
    return total


def reroot_sum_ecc_from_csr(node_count: int, head: list[int], adj: list[int]) -> int:
    if node_count <= 1:
        return 0
    parent = [0] * (node_count + 1)
    order = [0] * node_count
    order[0] = 1
    write = 1
    read = 0
    while read < write:
        curr = order[read]
        read += 1
        par = parent[curr]
        for idx in range(head[curr], head[curr + 1]):
            nxt = adj[idx]
            if nxt != par:
                parent[nxt] = curr
                order[write] = nxt
                write += 1
    down1 = [0] * (node_count + 1)
    down2 = [0] * (node_count + 1)
    down1_child = [0] * (node_count + 1)
    for idx in range(node_count - 1, -1, -1):
        curr = order[idx]
        par = parent[curr]
        if par == 0:
            continue
        cand = down1[curr] + 1
        if cand > down1[par]:
            down2[par] = down1[par]
            down1[par] = cand
            down1_child[par] = curr
        elif cand > down2[par]:
            down2[par] = cand
    up = [0] * (node_count + 1)
    total = down1[1]
    for idx in range(1, node_count):
        curr = order[idx]
        par = parent[curr]
        sibling = down2[par] if down1_child[par] == curr else down1[par]
        best_up = up[par]
        if sibling > best_up:
            best_up = sibling
        up_curr = best_up + 1
        up[curr] = up_curr
        d1 = down1[curr]
        total += d1 if d1 >= up_curr else up_curr
    return total


def reroot_sum_ecc(node_count: int, edges: list[tuple[int, int]]) -> int:
    if node_count <= 1:
        return 0
    deg = [0] * (node_count + 1)
    for u, v in edges:
        deg[u] += 1
        deg[v] += 1
    head = [0] * (node_count + 2)
    pos = [0] * (node_count + 1)
    running = 0
    for i in range(1, node_count + 1):
        head[i] = running
        pos[i] = running
        running += deg[i]
    head[node_count + 1] = running
    adj = [0] * running
    for u, v in edges:
        pu = pos[u]
        adj[pu] = v
        pos[u] = pu + 1
        pv = pos[v]
        adj[pv] = u
        pos[v] = pv + 1
    return reroot_sum_ecc_from_csr(node_count, head, adj)


def token_stream(text: str):
    for line in text.splitlines():
        if line:
            for tok in line.split():
                yield int(tok)


def read_tree_csr_sum(tokens, node_count: int) -> int:
    if node_count <= 1:
        return 0
    edge_count = node_count - 1
    us = [0] * edge_count
    vs = [0] * edge_count
    deg = [0] * (node_count + 1)
    for i in range(edge_count):
        u = next(tokens)
        v = next(tokens)
        us[i] = u
        vs[i] = v
        deg[u] += 1
        deg[v] += 1
    head = [0] * (node_count + 2)
    pos = [0] * (node_count + 1)
    running = 0
    for i in range(1, node_count + 1):
        head[i] = running
        pos[i] = running
        running += deg[i]
    head[node_count + 1] = running
    adj = [0] * running
    for i in range(edge_count):
        u = us[i]
        v = vs[i]
        pu = pos[u]
        adj[pu] = v
        pos[u] = pu + 1
        pv = pos[v]
        adj[pv] = u
        pos[v] = pv + 1
    return reroot_sum_ecc_from_csr(node_count, head, adj)


def oracle(text: str) -> str:
    tokens = token_stream(text)
    try:
        test_count = next(tokens)
    except StopIteration:
        return ""
    out_lines: list[str] = []
    for case_idx in range(1, test_count + 1):
        n = next(tokens)
        m = next(tokens)
        if n <= 60 and m <= 60:
            edges1 = [(next(tokens), next(tokens)) for _ in range(n - 1)]
            edges2 = [(next(tokens), next(tokens)) for _ in range(m - 1)]
            ans = brute_strength(n, edges1, m, edges2)
        else:
            sum1 = read_tree_csr_sum(tokens, n)
            sum2 = read_tree_csr_sum(tokens, m)
            ans = m * sum1 + n * sum2 + n * m
        out_lines.append(f"Case {case_idx}: {ans}")
    return "\n".join(out_lines) + "\n"


def format_case_input(cases: list[tuple[int, list[tuple[int, int]], int, list[tuple[int, int]]]]) -> str:
    parts = [str(len(cases))]
    for n, edges1, m, edges2 in cases:
        parts.append(f"{n} {m}")
        parts.extend(f"{u} {v}" for u, v in edges1)
        parts.extend(f"{u} {v}" for u, v in edges2)
    return "\n".join(parts) + "\n"


def make_path(n: int, reverse: bool = False) -> list[tuple[int, int]]:
    if not reverse:
        return [(i, i + 1) for i in range(1, n)]
    return [(n - i + 1, n - i) for i in range(1, n)]


def make_shuffled_path(n: int, rng: random.Random) -> list[tuple[int, int]]:
    perm = list(range(1, n + 1))
    rng.shuffle(perm)
    edges = [(perm[i], perm[i + 1]) for i in range(n - 1)]
    rng.shuffle(edges)
    return edges


def make_star(n: int, center: int = 1) -> list[tuple[int, int]]:
    return [(center, i) for i in range(1, n + 1) if i != center]


def make_star_edges_str(n: int, center: int, swap_order: bool = False) -> str:
    if swap_order:
        return "\n".join(f"{i} {center}" for i in range(n, 0, -1) if i != center)
    return "\n".join(f"{center} {i}" for i in range(1, n + 1) if i != center)


def make_binary_tree(n: int) -> list[tuple[int, int]]:
    return [(i // 2, i) for i in range(2, n + 1)]


def make_kary_tree(n: int, k: int) -> list[tuple[int, int]]:
    return [((i - 2) // k + 1, i) for i in range(2, n + 1)]


def make_double_star(n: int) -> list[tuple[int, int]]:
    if n <= 2:
        return make_path(n)
    edges = [(1, 2)]
    half = (n - 2) // 2
    for i in range(3, 3 + half):
        edges.append((1, i))
    for i in range(3 + half, n + 1):
        edges.append((2, i))
    return edges


def make_broom(n: int, path_len: int) -> list[tuple[int, int]]:
    path_len = max(1, min(path_len, n))
    edges = [(i, i + 1) for i in range(1, path_len)]
    for i in range(path_len + 1, n + 1):
        edges.append((path_len, i))
    return edges


def make_caterpillar(n: int, spine_len: int) -> list[tuple[int, int]]:
    spine_len = max(1, min(spine_len, n))
    edges = [(i, i + 1) for i in range(1, spine_len)]
    for idx, node in enumerate(range(spine_len + 1, n + 1)):
        edges.append(((idx % spine_len) + 1, node))
    return edges


def make_random_tree(n: int, rng: random.Random, mode: str = "attach") -> list[tuple[int, int]]:
    if n <= 1:
        return []
    if n == 2:
        return [(1, 2)]
    if mode == "prufer":
        code = [rng.randint(1, n) for _ in range(n - 2)]
        deg = [1] * (n + 1)
        for v in code:
            deg[v] += 1
        leaves = [i for i in range(1, n + 1) if deg[i] == 1]
        heapq.heapify(leaves)
        edges: list[tuple[int, int]] = []
        for v in code:
            leaf = heapq.heappop(leaves)
            edges.append((leaf, v))
            deg[leaf] -= 1
            deg[v] -= 1
            if deg[v] == 1:
                heapq.heappush(leaves, v)
        edges.append((leaves[0], leaves[1]))
    elif mode == "deep":
        edges = []
        for i in range(2, n + 1):
            span = min(i - 1, 3)
            edges.append((i - rng.randint(1, span), i))
    else:
        edges = [(rng.randint(1, i - 1), i) for i in range(2, n + 1)]
    perm = list(range(1, n + 1))
    rng.shuffle(perm)
    remapped = []
    for u, v in edges:
        pu, pv = perm[u - 1], perm[v - 1]
        if rng.random() < 0.5:
            remapped.append((pu, pv))
        else:
            remapped.append((pv, pu))
    rng.shuffle(remapped)
    return remapped


def make_all_labeled_trees(n: int) -> list[list[tuple[int, int]]]:
    if n == 1:
        return [[]]
    if n == 2:
        return [[(1, 2)]]
    trees: list[list[tuple[int, int]]] = []
    for code in itertools.product(range(1, n + 1), repeat=n - 2):
        deg = [1] * (n + 1)
        for v in code:
            deg[v] += 1
        edges: list[tuple[int, int]] = []
        for v in code:
            leaf = next(i for i in range(1, n + 1) if deg[i] == 1)
            edges.append((leaf, v))
            deg[leaf] -= 1
            deg[v] -= 1
        rem = [i for i in range(1, n + 1) if deg[i] == 1]
        edges.append((rem[0], rem[1]))
        trees.append(edges)
    return trees


def closed_form_path_sum(n: int) -> int:
    if n <= 1:
        return 0
    return sum(max(i, n - 1 - i) for i in range(n))


def self_check() -> None:
    assert oracle(SAMPLE_INPUT) == "Case 1: 30\nCase 2: 4\n"
    rng = random.Random(123456)
    for n in (1, 2, 3, 5, 10, 25):
        p = make_path(n)
        s = make_star(n, max(1, n // 2))
        assert reroot_sum_ecc(n, p) == sum(brute_ecc_all_pairs(n, p)[1:])
        assert reroot_sum_ecc(n, p) == closed_form_path_sum(n)
        expected_star = 0 if n == 1 else (2 if n == 2 else 2 * n - 1)
        assert reroot_sum_ecc(n, s) == expected_star
        assert reroot_sum_ecc(n, s) == sum(brute_ecc_all_pairs(n, s)[1:])
        r = make_random_tree(n, rng, "prufer")
        assert reroot_sum_ecc(n, r) == sum(brute_ecc_all_pairs(n, r)[1:])
    assert MAX_N * closed_form_path_sum(MAX_N) * 2 + MAX_N * MAX_N == 1500000000000000


def build_max_input_case() -> str:
    lines = ["20"]
    star_a = make_star_edges_str(MAX_N, MAX_N, swap_order=False)
    star_b = make_star_edges_str(MAX_N, MAX_N, swap_order=True)
    header = f"{MAX_N} {MAX_N}"
    for c in range(20):
        lines.append(header)
        lines.append(star_a if (c & 1) == 0 else star_b)
        lines.append(star_b if (c & 1) == 0 else star_a)
    return "\n".join(lines) + "\n"


def build_max_output_case() -> str:
    lines = ["20"]
    path_fwd = "\n".join(f"{i} {i + 1}" for i in range(1, MAX_N))
    path_rev = "\n".join(f"{i + 1} {i}" for i in range(MAX_N - 1, 0, -1))
    header = f"{MAX_N} {MAX_N}"
    for c in range(20):
        lines.append(header)
        lines.append(path_fwd if (c & 1) == 0 else path_rev)
        lines.append(path_rev if (c & 1) == 0 else path_fwd)
    return "\n".join(lines) + "\n"


def build_long_run_case() -> str:
    rng = random.Random(20269991)
    lines = ["20"]
    header = f"{MAX_N} {MAX_N}"
    for c in range(20):
        lines.append(header)
        if c % 4 == 0:
            t1 = make_shuffled_path(MAX_N, rng)
            t2 = make_random_tree(MAX_N, rng, "attach")
        elif c % 4 == 1:
            t1 = make_random_tree(MAX_N, rng, "deep")
            t2 = make_shuffled_path(MAX_N, rng)
        elif c % 4 == 2:
            t1 = make_broom(MAX_N, MAX_N // 2)
            t2 = make_caterpillar(MAX_N, MAX_N // 3)
        else:
            t1 = make_random_tree(MAX_N, rng, "attach")
            t2 = make_random_tree(MAX_N, rng, "deep")
        lines.extend(f"{u} {v}" for u, v in t1)
        lines.extend(f"{u} {v}" for u, v in t2)
    return "\n".join(lines) + "\n"


def build_extreme_case() -> str:
    rng = random.Random(20268881)
    lines = ["20"]
    header = f"{MAX_N} {MAX_N}"
    star_hi = make_star_edges_str(MAX_N, MAX_N, swap_order=False)
    path_hi = "\n".join(f"{i} {i + 1}" for i in range(1, MAX_N))
    for c in range(20):
        lines.append(header)
        if c < 10:
            lines.append(path_hi)
            lines.append(star_hi)
        elif c < 16:
            t1 = make_double_star(MAX_N)
            t2 = make_shuffled_path(MAX_N, rng)
            lines.extend(f"{u} {v}" for u, v in t1)
            lines.extend(f"{u} {v}" for u, v in t2)
        else:
            lines.append(star_hi)
            lines.append(path_hi)
    return "\n".join(lines) + "\n"


def main() -> None:
    self_check()
    suite = Suite(
        "SPACEBRG",
        oracle,
        ROOT,
        level=2,
        max_total_bytes=256 * 1024 * 1024,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )
    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "one_one", format_case_input([(1, [], 1, [])]))
    suite.add("02_tiny", "one_two_mix", format_case_input([
        (1, [], 2, [(1, 2)]),
        (2, [(2, 1)], 1, []),
        (2, [(1, 2)], 2, [(2, 1)]),
        (1, [], 3, [(1, 2), (2, 3)]),
        (3, [(1, 3), (2, 3)], 1, []),
        (2, [(1, 2)], 3, [(1, 2), (1, 3)]),
        (3, [(1, 2), (2, 3)], 3, [(2, 1), (2, 3)]),
    ]))

    suite.add("03_boundary", "max_n_one", format_case_input([
        (MAX_N, make_path(MAX_N), 1, []),
        (1, [], MAX_N, make_path(MAX_N)),
        (MAX_N, make_star(MAX_N, MAX_N), 1, []),
        (1, [], MAX_N, make_star(MAX_N, 1)),
    ]))
    suite.add("03_boundary", "max_n_two", format_case_input([
        (MAX_N, make_path(MAX_N), 2, [(1, 2)]),
        (2, [(2, 1)], MAX_N, make_star(MAX_N, MAX_N // 2)),
    ]))
    suite.add("03_boundary", "single_max_pair", format_case_input([
        (MAX_N, make_path(MAX_N), MAX_N, make_star(MAX_N, MAX_N)),
    ]))
    suite.add("03_boundary", "twenty_tiny", format_case_input([
        (1 + (i % 3), make_path(1 + (i % 3)), 1 + ((i + 1) % 3), make_star(1 + ((i + 1) % 3), 1))
        for i in range(20)
    ]))

    suite.add("04_structured", "paths_and_stars", format_case_input([
        (50, make_path(50, False), 50, make_path(50, True)),
        (50, make_star(50, 1), 50, make_star(50, 50)),
        (50, make_star(50, 25), 50, make_double_star(50)),
        (63, make_binary_tree(63), 64, make_binary_tree(64)),
        (100, make_kary_tree(100, 3), 100, make_kary_tree(100, 7)),
        (100, make_broom(100, 40), 100, make_broom(100, 80)),
        (100, make_caterpillar(100, 25), 100, make_caterpillar(100, 60)),
    ]))
    suite.add("04_structured", "equal_shapes", format_case_input([
        (120, make_binary_tree(120), 120, make_binary_tree(120)),
        (120, make_double_star(120), 120, make_double_star(120)),
        (120, make_caterpillar(120, 40), 120, make_caterpillar(120, 40)),
        (120, make_broom(120, 60), 120, make_broom(120, 60)),
    ]))

    adv_rng = random.Random(20260505)
    suite.add("05_adversarial", "shuffled_deep_and_ties", format_case_input([
        (50000, make_shuffled_path(50000, adv_rng), 50000, make_double_star(50000)),
        (50000, make_broom(50000, 10000), 50000, make_broom(50000, 45000)),
        (20000, make_caterpillar(20000, 10000), 20000, make_kary_tree(20000, 100)),
        (10000, make_random_tree(10000, adv_rng, "deep"), 10000, make_shuffled_path(10000, adv_rng)),
    ]))
    suite.add("05_adversarial", "equal_diameter_spiders", format_case_input([
        (1501, [(1, 2 + k * 300) for k in range(5)] + [
            (2 + k * 300 + j, 2 + k * 300 + j + 1) for k in range(5) for j in range(299)
        ], 1501, make_star(1501, 751)),
        (2001, [(1, 2 + k * 200) for k in range(10)] + [
            (2 + k * 200 + j, 2 + k * 200 + j + 1) for k in range(10) for j in range(199)
        ], 2001, make_path(2001, True)),
    ]))

    def make_random_block(rng: random.Random, per_seed: int) -> str:
        case_count = 20
        cases = []
        modes = ("attach", "prufer", "deep")
        for idx in range(case_count):
            if idx == 0:
                n = rng.randint(1, 5)
                m = rng.randint(1, 5)
            elif idx < 12:
                n = rng.randint(2, 30)
                m = rng.randint(2, 30)
            else:
                n = rng.randint(20, max(25, per_seed // 2))
                m = rng.randint(20, max(25, per_seed // 2))
            mode1 = modes[rng.randrange(len(modes))]
            mode2 = modes[rng.randrange(len(modes))]
            if n > 80 and mode1 == "prufer":
                mode1 = "attach"
            if m > 80 and mode2 == "prufer":
                mode2 = "attach"
            cases.append((n, make_random_tree(n, rng, mode1), m, make_random_tree(m, rng, mode2)))
        return format_case_input(cases)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        trees3 = make_all_labeled_trees(3)
        trees4 = make_all_labeled_trees(4)
        pairs_33 = [(3, t1, 3, t2) for t1 in trees3 for t2 in trees3]
        yield "all_n3_m3", format_case_input(pairs_33)
        for batch in range(4):
            chunk = [(4, trees4[i], 4, trees4[(i + batch * 4 + 3) % len(trees4)])
                     for i in range(batch * 4, (batch + 1) * 4)]
            yield f"all_n4_b{batch}", format_case_input(chunk)
        for idx in range(len(trees4)):
            t1 = trees4[idx]
            t2 = trees3[idx % len(trees3)]
            yield f"n4_m3_{idx:02d}", format_case_input([(4, t1, 3, t2)])

    suite.exhaustive_cases(make_exhaustive)

    suite.add("08_max_input", "twenty_max_stars", build_max_input_case())
    suite.add("09_max_output", "twenty_max_paths", build_max_output_case())

    suite.add("10_format", "blank_lines_and_spaces",
              "\n\n  2 \n\n  2   4  \n 2 1\n\n 2  3 \n3 1\n 3   4\n\n\n  2  1\n  2   1  \n\n")
    suite.add("10_format", "repeated_sample_block",
              format_case_input([
                  (2, [(2, 1)], 4, [(2, 3), (3, 1), (3, 4)]),
                  (2, [(2, 1)], 4, [(2, 3), (3, 1), (3, 4)]),
                  (2, [(2, 1)], 1, []),
                  (2, [(2, 1)], 1, []),
              ]))

    state_rng = random.Random(20261111)
    suite.add("11_state", "big_tiny_mixed", format_case_input([
        (20000, make_path(20000), 15000, make_star(15000, 15000)),
        (1, [], 1, []),
        (2, [(1, 2)], 2, [(2, 1)]),
        (500, make_random_tree(500, state_rng, "attach"), 1, []),
        (1, [], 500, make_random_tree(500, state_rng, "deep")),
        (20000, make_star(20000, 1), 15000, make_path(15000, True)),
        (1, [], 1, []),
        (3, [(1, 2), (2, 3)], 3, [(1, 2), (1, 3)]),
    ]))

    suite.add("12_numeric", "overflow_32bit_edges", format_case_input([
        (46341, make_path(46341), 46341, make_path(46341)),
        (65536, make_path(65536), 65536, make_path(65536)),
        (99999, make_path(99999), 100000, make_path(100000)),
        (100000, make_path(100000), 100000, make_path(100000)),
    ]))

    suite.add("13_long_run", "twenty_max_mixed", build_long_run_case())
    suite.add("14_extreme", "twenty_max_combined", build_extreme_case())

    envelope_crlf = (
        "0002\r\n"
        "\t0002   0004\t\r\n"
        "  0002\t0001  \r\n"
        "\r\n"
        "0002 0003\r\n"
        "0003 0001\r\n"
        "0003\t0004\r\n"
        "   \r\n"
        "0002  0001\r\n"
        "0002 0001"
    )
    suite.add("15_envelope", "crlf_tabs_zeros_no_eof_nl", envelope_crlf,
              expected="Case 1: 30\nCase 2: 4\n", raw=True)

    suite.add("15_envelope", "no_trailing_newline_large",
              format_case_input([
                  (5000, make_path(5000, True), 5000, make_path(5000, False)),
              ]).rstrip("\n"),
              expected=oracle(format_case_input([
                  (5000, make_path(5000, True), 5000, make_path(5000, False)),
              ])),
              raw=True)

    suite.add("16_recursion", "deep_100k_chains", format_case_input([
        (MAX_N, make_path(MAX_N, False), MAX_N, make_path(MAX_N, True)),
    ]))

    mem_rng = random.Random(20261717)
    suite.add("17_memory", "max_adj_varied", format_case_input([
        (MAX_N, make_binary_tree(MAX_N), MAX_N, make_random_tree(MAX_N, mem_rng, "attach")),
    ]))

    suite.skip(
        "18_precision",
        "SPACEBRG uses only exact integer tree path lengths and counts, with no floating-point arithmetic, rounding, or tolerance comparisons in the problem statement.",
    )
    suite.skip(
        "19_collision",
        "SPACEBRG operates solely on dense integer vertex labels 1 to n and 1 to m stored in flat arrays, so no hash table or collision-prone container is used.",
    )

    trap_t1 = [(1, 2), (2, 3), (3, 4), (4, 5), (3, 6), (6, 7), (7, 8), (8, 9), (9, 10)]
    trap_t2 = [(1, 2), (2, 3), (2, 4), (2, 5), (2, 6), (2, 7), (2, 8), (8, 9), (9, 10), (10, 11), (11, 12)]
    trap_t3 = [(1, 2), (1, 3), (1, 4), (1, 5), (1, 6), (2, 7), (7, 8), (8, 9), (9, 10), (10, 11), (11, 12)]
    suite.add("20_heuristic_trap", "centroid_vs_center", format_case_input([
        (10, trap_t1, 12, trap_t2),
        (12, trap_t3, 12, trap_t2),
        (1, [], 12, trap_t3),
    ]))

    suite.write()


if __name__ == "__main__":
    main()
