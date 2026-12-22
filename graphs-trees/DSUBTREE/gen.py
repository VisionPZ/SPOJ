#!/usr/bin/env python3
from __future__ import annotations

import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

SAMPLE = """2
3
1 2
1 3
9
9 4
4 3
1 3
7 4
1 6
5 7
2 4
6 8
"""

MAX_INPUT_TARGET = 207000
MAX_OUTPUT_TARGET = 46800

WORST_ANS_15 = [
    (13, 4), (6, 8), (5, 9), (13, 3), (5, 2), (13, 5), (7, 13),
    (7, 14), (6, 7), (1, 6), (15, 5), (11, 15), (12, 8), (10, 3),
]
WORST_DP_15 = [
    (1, 3), (2, 6), (7, 10), (5, 11), (2, 5), (14, 2), (15, 12),
    (14, 13), (1, 14), (7, 1), (9, 7), (9, 15), (8, 14), (4, 9),
]
WORST_TOT_15 = [
    (2, 1), (4, 3), (2, 4), (7, 2), (14, 7), (8, 14), (13, 7),
    (15, 8), (12, 7), (10, 4), (5, 12), (11, 14), (6, 2), (9, 3),
]
WORST_TWO_15 = [
    (2, 10), (1, 12), (6, 14), (9, 6), (2, 9), (1, 2), (13, 1),
    (4, 6), (3, 9), (11, 13), (7, 9), (5, 4), (8, 3), (15, 4),
]
WORST_NIDS_15 = [
    (11, 4), (2, 10), (5, 1), (7, 5), (11, 7), (2, 11), (9, 7),
    (15, 2), (12, 5), (14, 11), (3, 15), (6, 14), (13, 12), (8, 2),
]

ORACLE_CACHE: dict[tuple[int, int], int] = {}


def validate_tree(n: int, edges: list[tuple[int, int]]) -> None:
    assert 1 <= n <= 15
    assert len(edges) == n - 1
    adj = [[] for _ in range(n)]
    seen_edges = set()
    for u, v in edges:
        assert 1 <= u <= n and 1 <= v <= n and u != v
        key = (u, v) if u < v else (v, u)
        assert key not in seen_edges
        seen_edges.add(key)
        adj[u - 1].append(v - 1)
        adj[v - 1].append(u - 1)
    visited = [False] * n
    stack = [0]
    visited[0] = True
    count = 0
    while stack:
        cur = stack.pop()
        count += 1
        for nxt in adj[cur]:
            if not visited[nxt]:
                visited[nxt] = True
                stack.append(nxt)
    assert count == n


def canonical_unrooted_key(n: int, edges: list[tuple[int, int]]) -> tuple[int, int]:
    if n == 1:
        return (1, 2)
    adj_m = [0] * n
    for u, v in edges:
        a, b = u - 1, v - 1
        adj_m[a] |= 1 << b
        adj_m[b] |= 1 << a
    full = (1 << n) - 1
    rem = full
    while True:
        leaves = 0
        cnt = 0
        m = rem
        while m:
            lb = m & -m
            u = lb.bit_length() - 1
            m ^= lb
            cnt += 1
            if (adj_m[u] & rem).bit_count() <= 1:
                leaves |= lb
        if cnt <= 2:
            break
        rem ^= leaves

    def encode(u: int, p: int) -> tuple[int, int]:
        kids = []
        m = adj_m[u]
        while m:
            lb = m & -m
            v = lb.bit_length() - 1
            m ^= lb
            if v != p:
                kids.append(encode(v, u))
        kids.sort()
        code = 1
        length = 1
        for kc, kl in kids:
            code = (code << kl) | kc
            length += kl
        return (code << 1, length + 1)

    if rem & (rem - 1) == 0:
        c = rem.bit_length() - 1
        return (1, encode(c, -1)[0])
    lb = rem & -rem
    c1 = lb.bit_length() - 1
    c2 = (rem ^ lb).bit_length() - 1
    a = encode(c1, c2)[0]
    b = encode(c2, c1)[0]
    if a > b:
        a, b = b, a
    return (2, (a << 32) | b)


def count_distinct_subtrees_minroot(n: int, edges: list[tuple[int, int]]) -> int:
    adj_m = [0] * n
    for u, v in edges:
        a, b = u - 1, v - 1
        adj_m[a] |= 1 << b
        adj_m[b] |= 1 << a
    seen = set()

    def encode_in_mask(u: int, p: int, mask: int) -> tuple[int, int]:
        kids = []
        m = adj_m[u] & mask
        while m:
            lb = m & -m
            v = lb.bit_length() - 1
            m ^= lb
            if v != p:
                kids.append(encode_in_mask(v, u, mask))
        kids.sort()
        code = 1
        length = 1
        for kc, kl in kids:
            code = (code << kl) | kc
            length += kl
        return (code << 1, length + 1)

    def add_mask(mask: int) -> None:
        best = None
        m = mask
        while m:
            lb = m & -m
            r = lb.bit_length() - 1
            m ^= lb
            cur = encode_in_mask(r, -1, mask)[0]
            if best is None or cur < best:
                best = cur
        seen.add(best)

    for r in range(n):
        allowed = ~((1 << r) - 1)

        def dfs(mask: int, frontier: int, banned: int) -> None:
            add_mask(mask)
            f = frontier
            while f:
                lb = f & -f
                v = lb.bit_length() - 1
                f ^= lb
                nm = mask | lb
                nb = banned | lb
                nf = f | (adj_m[v] & allowed & ~nm & ~nb)
                dfs(nm, nf, nb)

        dfs(1 << r, adj_m[r] & allowed, 1 << r)
    return len(seen)


def count_distinct_subtrees_bruteforce(n: int, edges: list[tuple[int, int]]) -> int:
    key = canonical_unrooted_key(n, edges)
    cached = ORACLE_CACHE.get(key)
    if cached is not None:
        return cached
    adj_m = [0] * n
    for u, v in edges:
        a, b = u - 1, v - 1
        adj_m[a] |= 1 << b
        adj_m[b] |= 1 << a
    id_map: dict[tuple[int, ...], int] = {(): 0}

    def encode_rooted(u: int, p: int, mask: int) -> int:
        kids = []
        m = adj_m[u] & mask
        while m:
            lb = m & -m
            v = lb.bit_length() - 1
            m ^= lb
            if v != p:
                kids.append(encode_rooted(v, u, mask))
        if not kids:
            return 0
        kids.sort()
        t = tuple(kids)
        res = id_map.get(t)
        if res is None:
            res = len(id_map)
            id_map[t] = res
        return res

    seen_one = set()
    seen_two = set()

    def add_mask(mask: int) -> None:
        if mask & (mask - 1) == 0:
            seen_one.add(0)
            return
        rem = mask
        while True:
            leaves = 0
            cnt = 0
            m = rem
            while m:
                lb = m & -m
                u = lb.bit_length() - 1
                m ^= lb
                cnt += 1
                if (adj_m[u] & rem).bit_count() <= 1:
                    leaves |= lb
            if cnt <= 2:
                break
            rem ^= leaves
        if rem & (rem - 1) == 0:
            c = rem.bit_length() - 1
            seen_one.add(encode_rooted(c, -1, mask))
        else:
            lb = rem & -rem
            c1 = lb.bit_length() - 1
            c2 = (rem ^ lb).bit_length() - 1
            a = encode_rooted(c1, c2, mask)
            b = encode_rooted(c2, c1, mask)
            seen_two.add((a, b) if a <= b else (b, a))

    for r in range(n):
        allowed = ~((1 << r) - 1)

        def dfs(mask: int, frontier: int, banned: int) -> None:
            add_mask(mask)
            f = frontier
            while f:
                lb = f & -f
                v = lb.bit_length() - 1
                f ^= lb
                nm = mask | lb
                nb = banned | lb
                nf = f | (adj_m[v] & allowed & ~nm & ~nb)
                dfs(nm, nf, nb)

        dfs(1 << r, adj_m[r] & allowed, 1 << r)
    ans = len(seen_one) + len(seen_two)
    if n <= 7:
        check = count_distinct_subtrees_minroot(n, edges)
        assert ans == check
    assert 1 <= ans <= (1 << (n - 1)) + n
    ORACLE_CACHE[key] = ans
    return ans


def oracle(text: str) -> str:
    tokens = text.split()
    pos = 0
    t = int(tokens[pos])
    pos += 1
    out_lines = []
    for idx in range(1, t + 1):
        n = int(tokens[pos])
        pos += 1
        edges = []
        for _ in range(n - 1):
            u = int(tokens[pos])
            v = int(tokens[pos + 1])
            pos += 2
            edges.append((u, v))
        validate_tree(n, edges)
        ans = count_distinct_subtrees_bruteforce(n, edges)
        out_lines.append(f"Case #{idx}: {ans}")
    assert pos == len(tokens)
    return "\n".join(out_lines) + ("\n" if out_lines else "")


def format_case(n: int, edges: list[tuple[int, int]]) -> str:
    lines = [str(n)]
    for u, v in edges:
        lines.append(f"{u} {v}")
    return "\n".join(lines)


def format_batch(cases: list[tuple[int, list[tuple[int, int]]]]) -> str:
    parts = [str(len(cases))]
    for n, edges in cases:
        parts.append(format_case(n, edges))
    return "\n".join(parts) + "\n"


def relabel_tree(
    rng: random.Random,
    n: int,
    edges: list[tuple[int, int]],
    flip_edges: bool = True,
    shuffle_edges: bool = True,
) -> list[tuple[int, int]]:
    perm = list(range(1, n + 1))
    rng.shuffle(perm)
    out = []
    for u, v in edges:
        a, b = perm[u - 1], perm[v - 1]
        if flip_edges and rng.random() < 0.5:
            a, b = b, a
        out.append((a, b))
    if shuffle_edges:
        rng.shuffle(out)
    return out


def make_path(n: int) -> list[tuple[int, int]]:
    return [(i, i + 1) for i in range(1, n)]


def make_star(n: int, center: int = 1) -> list[tuple[int, int]]:
    return [(center, i) for i in range(1, n + 1) if i != center]


def make_double_star(n: int, left: int) -> list[tuple[int, int]]:
    edges = [(1, 2)]
    for i in range(3, 3 + left):
        edges.append((1, i))
    for i in range(3 + left, n + 1):
        edges.append((2, i))
    return edges


def make_binary(n: int) -> list[tuple[int, int]]:
    return [(i // 2, i) for i in range(2, n + 1)]


def make_caterpillar(n: int, spine: int) -> list[tuple[int, int]]:
    edges = [(i, i + 1) for i in range(1, spine)]
    cur = 1
    for i in range(spine + 1, n + 1):
        edges.append((cur, i))
        cur = 1 if cur == spine else cur + 1
    return edges


def make_broom(n: int, handle: int) -> list[tuple[int, int]]:
    edges = [(i, i + 1) for i in range(1, handle)]
    for i in range(handle + 1, n + 1):
        edges.append((handle, i))
    return edges


def make_spider(lengths: list[int]) -> tuple[int, list[tuple[int, int]]]:
    edges = []
    nxt = 2
    for arm in lengths:
        prev = 1
        for _ in range(arm):
            edges.append((prev, nxt))
            prev = nxt
            nxt += 1
    return nxt - 1, edges


def prufer_to_edges(seq: list[int]) -> list[tuple[int, int]]:
    n = len(seq) + 2
    deg = [1] * (n + 1)
    for x in seq:
        deg[x] += 1
    edges = []
    for x in seq:
        for i in range(1, n + 1):
            if deg[i] == 1:
                edges.append((x, i))
                deg[x] -= 1
                deg[i] -= 1
                break
    rem = [i for i in range(1, n + 1) if deg[i] == 1]
    edges.append((rem[0], rem[1]))
    return edges


def random_prufer_tree(rng: random.Random, n: int) -> list[tuple[int, int]]:
    if n <= 1:
        return []
    if n == 2:
        return [(1, 2)]
    seq = [rng.randint(1, n) for _ in range(n - 2)]
    return relabel_tree(rng, n, prufer_to_edges(seq))


def random_attach_tree(rng: random.Random, n: int, bias: float) -> list[tuple[int, int]]:
    edges = []
    for i in range(2, n + 1):
        if rng.random() < bias:
            p = rng.randint(max(1, i - 3), i - 1)
        else:
            p = rng.randint(1, max(1, min(3, i - 1)))
        edges.append((p, i))
    return relabel_tree(rng, n, edges)


def make_random_block(rng: random.Random, per_seed: int) -> str:
    cases = []
    for idx in range(per_seed):
        mode = idx % 6
        if mode == 0:
            n = rng.randint(1, 15)
            edges = random_prufer_tree(rng, n)
        elif mode == 1:
            n = rng.randint(10, 15)
            edges = random_prufer_tree(rng, n)
        elif mode == 2:
            n = rng.randint(8, 15)
            edges = random_attach_tree(rng, n, 0.85)
        elif mode == 3:
            n = rng.randint(8, 15)
            edges = random_attach_tree(rng, n, 0.25)
        elif mode == 4:
            n = 15
            edges = random_prufer_tree(rng, n)
        else:
            n = rng.randint(3, 14)
            edges = random_prufer_tree(rng, n)
        cases.append((n, edges))
    return format_batch(cases)


def all_labeled_trees_upto(max_n: int) -> list[tuple[str, str]]:
    items = []
    items.append(("n1_n2_all", format_batch([(1, []), (2, [(1, 2)])])))
    n3_cases = []
    for c in range(1, 4):
        n3_cases.append((3, prufer_to_edges([c])))
    items.append(("n3_all", format_batch(n3_cases)))
    n4_cases = []
    for a in range(1, 5):
        for b in range(1, 5):
            n4_cases.append((4, prufer_to_edges([a, b])))
    items.append(("n4_all", format_batch(n4_cases)))
    n5_cases = []
    for a in range(1, 6):
        for b in range(1, 6):
            for c in range(1, 6):
                n5_cases.append((5, prufer_to_edges([a, b, c])))
    items.append(("n5_all", format_batch(n5_cases)))
    assert max_n == 5
    return items


def build_suite() -> Suite:
    suite = Suite(
        "DSUBTREE",
        oracle,
        ROOT,
        min_random_seeds=36,
        level=2,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )

    sample_ans = oracle(SAMPLE)
    assert sample_ans == "Case #1: 3\nCase #2: 21\n"
    suite.sample(SAMPLE)

    suite.add("02_tiny", "n1_single", format_batch([(1, [])]))
    suite.add("02_tiny", "n2_edge", format_batch([(2, [(1, 2)])]))
    suite.add("02_tiny", "n2_rev", format_batch([(2, [(2, 1)])]))
    suite.add("02_tiny", "n3_mix", format_batch([
        (3, [(1, 2), (2, 3)]),
        (3, [(3, 1), (1, 2)]),
        (3, [(2, 3), (3, 1)]),
    ]))

    suite.add("03_boundary", "n1_to_n15_paths", format_batch([(n, make_path(n)) for n in range(1, 16)]))
    suite.add("03_boundary", "n1_to_n15_stars", format_batch([(n, make_star(n, 1)) for n in range(1, 16)]))
    suite.add("03_boundary", "n14_even_max", format_batch([
        (14, make_path(14)),
        (14, make_star(14, 14)),
        (14, make_double_star(14, 6)),
        (14, make_binary(14)),
    ]))
    suite.add("03_boundary", "n15_single_case", format_batch([(15, WORST_ANS_15)]))

    sp1_n, sp1_e = make_spider([4, 4, 4, 2])
    sp2_n, sp2_e = make_spider([1, 2, 3, 4, 4])
    sp3_n, sp3_e = make_spider([2, 2, 2, 2, 2, 2, 2])
    suite.add("04_structured", "paths_and_stars", format_batch([
        (15, make_path(15)),
        (15, list(reversed(make_path(15)))),
        (15, make_star(15, 1)),
        (15, make_star(15, 15)),
        (15, make_star(15, 8)),
    ]))
    suite.add("04_structured", "families_15", format_batch([
        (15, make_double_star(15, 6)),
        (15, make_double_star(15, 7)),
        (15, make_binary(15)),
        (15, make_caterpillar(15, 8)),
        (15, make_caterpillar(15, 10)),
        (15, make_broom(15, 8)),
        (15, make_broom(15, 11)),
        (sp1_n, sp1_e),
        (sp2_n, sp2_e),
        (sp3_n, sp3_e),
    ]))
    suite.add("04_structured", "sorted_and_reversed_edges", format_batch([
        (15, sorted(WORST_ANS_15)),
        (15, sorted(WORST_ANS_15, reverse=True)),
        (15, [(v, u) for u, v in WORST_ANS_15]),
    ]))

    suite.add("05_adversarial", "worst_metrics", format_batch([
        (15, WORST_ANS_15),
        (15, WORST_DP_15),
        (15, WORST_TOT_15),
        (15, WORST_TWO_15),
        (15, WORST_NIDS_15),
    ]))
    suite.add("05_adversarial", "star_and_path_extremes", format_batch([
        (15, make_star(15, 7)),
        (15, make_path(15)),
        (14, make_path(14)),
        (15, make_caterpillar(15, 7)),
    ]))

    suite.random_cases(make_random_block, seeds=36, per_seed=12)

    suite.exhaustive_cases(lambda: all_labeled_trees_upto(5))

    rng_big = random.Random(20269901)
    max_in_cases = []
    for i in range(3000):
        base = (WORST_ANS_15, WORST_DP_15, WORST_TOT_15, WORST_TWO_15, WORST_NIDS_15)[i % 5]
        if i % 3 == 0:
            max_in_cases.append((15, relabel_tree(rng_big, 15, base)))
        else:
            max_in_cases.append((15, base))
    suite.add("08_max_input", "t3000_n15", format_batch(max_in_cases))

    max_out_cases = [(15, WORST_ANS_15) for _ in range(3000)]
    suite.add("09_max_output", "t3000_ans245", format_batch(max_out_cases))

    fmt_text = (
        "  4  \n\n"
        "  1 \n\n"
        "   3   \n"
        "  1    2  \n"
        "  3    1\n\n"
        " 9\n"
        + "\n".join(f"  {u}   {v} " for u, v in [(9, 4), (4, 3), (1, 3), (7, 4), (1, 6), (5, 7), (2, 4), (6, 8)])
        + "\n\n"
        " 2 \n"
        " 2   1 \n"
    )
    suite.add("10_format", "blank_and_spaces", fmt_text)

    state_cases = [
        (15, WORST_ANS_15),
        (1, []),
        (2, [(1, 2)]),
        (15, make_path(15)),
        (1, []),
        (15, make_star(15, 15)),
        (3, [(1, 2), (1, 3)]),
        (15, WORST_TOT_15),
        (1, []),
        (15, WORST_DP_15),
        (9, [(9, 4), (4, 3), (1, 3), (7, 4), (1, 6), (5, 7), (2, 4), (6, 8)]),
        (14, make_binary(14)),
        (15, WORST_ANS_15),
    ]
    suite.add("11_state", "alternating_sizes", format_batch(state_cases))

    suite.add("12_numeric", "answer_range", format_batch([
        (1, []),
        (2, [(2, 1)]),
        (3, [(3, 2), (2, 1)]),
        (4, make_star(4, 4)),
        (4, make_path(4)),
        (15, make_star(15, 1)),
        (15, make_path(15)),
        (15, WORST_ANS_15),
    ]))

    long_pool = [
        WORST_ANS_15,
        WORST_DP_15,
        WORST_TOT_15,
        WORST_TWO_15,
        WORST_NIDS_15,
        make_caterpillar(15, 8),
        make_binary(15),
        make_path(15),
        make_star(15, 1),
        sp2_e,
    ]
    suite.add("13_long_run", "t3000_mixed_worst", format_batch([(15, long_pool[i % len(long_pool)]) for i in range(3000)]))

    suite.add("14_extreme", "t3000_all_worst", format_batch([(15, WORST_NIDS_15) for _ in range(3000)]))

    env_text = (
        "0005\r\n"
        "\r\n"
        "\t01 \r\n"
        "003\t\r\n"
        "01\t02\r\n"
        "001   003  \r\n"
        "02\r\n"
        "002\t001\r\n"
        "015\r\n"
        + "\r\n".join(f"{u:02d}\t{v:03d} " for u, v in WORST_ANS_15)
        + "\r\n"
        "004\r\n"
        "01\t02\r\n"
        "02\t03\r\n"
        "03\t04"
    )
    suite.add("15_envelope", "crlf_tabs_zeros_noeof", env_text, raw=True, expected=oracle(env_text))

    rng_rec = random.Random(20261601)
    rec_cases = []
    for start_node in range(1, 16):
        perm = list(range(1, 16))
        perm[0], perm[start_node - 1] = perm[start_node - 1], perm[0]
        rec_cases.append((15, [(perm[u - 1], perm[v - 1]) for u, v in make_path(15)]))
    for _ in range(5):
        rec_cases.append((15, relabel_tree(rng_rec, 15, make_path(15))))
    suite.add("16_recursion", "deepest_chain_p15", format_batch(rec_cases))

    mem_cases = [(15, long_pool[i % len(long_pool)]) for i in range(2900)]
    suite.add("17_memory", "t2900_shape_pools", format_batch(mem_cases))

    suite.skip(
        "18_precision",
        "DSUBTREE counts exact integer isomorphism classes of trees with n<=15; no floating-point or rounding arithmetic exists.",
    )

    rng_col = random.Random(20261901)
    col_cases = []
    for base in (WORST_ANS_15, WORST_DP_15, make_binary(15), make_star(15, 1), sp3_e):
        for _ in range(6):
            col_cases.append((15, relabel_tree(rng_col, 15, base)))
    suite.add("19_collision", "isomorphic_and_symmetric", format_batch(col_cases))

    same_deg_a = [(1, 2), (2, 3), (3, 4), (4, 5), (2, 6), (2, 7)]
    same_deg_b = [(1, 2), (2, 3), (3, 4), (4, 5), (2, 6), (3, 7)]
    same_deg_c = [(1, 2), (2, 3), (3, 4), (4, 5), (3, 6), (3, 7)]
    trap_15 = [(1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (2, 8), (2, 9), (4, 10), (4, 11), (6, 12), (6, 13), (3, 14), (5, 15)]
    suite.add("20_heuristic_trap", "equal_degree_and_center_traps", format_batch([
        (7, same_deg_a),
        (7, same_deg_b),
        (7, same_deg_c),
        (15, trap_15),
        (15, [(1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8), (2, 9), (3, 10), (4, 11), (5, 12), (6, 13), (7, 14), (1, 15)]),
        (6, [(1, 2), (2, 3), (3, 4), (4, 5), (2, 6)]),
        (6, [(1, 2), (2, 3), (3, 4), (4, 5), (3, 6)]),
    ]))

    return suite


def main() -> None:
    suite = build_suite()
    report = suite.write()
    print(
        f"DSUBTREE generated level={report['suite_level']} "
        f"cases={report['case_count']} unique={report['unique_inputs']} "
        f"seeds={report['random_seed_count']} "
        f"max_in={report['max_input_bytes']} max_out={report['max_output_bytes']}"
    )


if __name__ == "__main__":
    main()
