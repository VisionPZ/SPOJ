#!/usr/bin/env python3
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_N = 200000
MAX_Q = 300000
MAX_INPUT_BYTES = 7 + 2688881 + 7 + MAX_Q * 16
MAX_OUTPUT_BYTES = 290000 * 6

SAMPLE_TEXT = """5
1 2
1 3
2 4
2 5
9
Q 1
M 3 5
Q 1
Q 3
M 1 4
Q 3
Q 4
D 3 5
Q 3
"""

SAMPLE_EXPECTED = """0
0
1
2
1
1
"""


def parse_case(text):
    tokens = text.split()
    pos = 0
    node_count = int(tokens[pos])
    pos += 1
    edges = []
    for _ in range(node_count - 1):
        u = int(tokens[pos])
        v = int(tokens[pos + 1])
        pos += 2
        edges.append((u, v))
    query_count = int(tokens[pos])
    pos += 1
    queries = []
    for _ in range(query_count):
        op = tokens[pos]
        pos += 1
        if op == "Q":
            queries.append(("Q", int(tokens[pos])))
            pos += 1
        else:
            u = int(tokens[pos])
            v = int(tokens[pos + 1])
            pos += 2
            queries.append((op, u, v))
    return node_count, edges, queries


def reroot_oracle(node_count, edges, queries):
    adj = [[] for _ in range(node_count + 1)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    intervals_by_root = {}
    active = set()
    out = []
    for query in queries:
        op = query[0]
        if op == "M":
            pair = (min(query[1], query[2]), max(query[1], query[2]))
            assert pair not in active, f"duplicate marriage {pair}"
            assert pair[0] != pair[1], "self marriage"
            active.add(pair)
        elif op == "D":
            pair = (min(query[1], query[2]), max(query[1], query[2]))
            assert pair in active, f"divorce of non-married {pair}"
            active.remove(pair)
        else:
            root = query[1]
            if root not in intervals_by_root:
                tin = [0] * (node_count + 1)
                tout = [0] * (node_count + 1)
                parent = [0] * (node_count + 1)
                stack = [(root, 0, False)]
                timer = 0
                while stack:
                    node, par, leaving = stack.pop()
                    if leaving:
                        tout[node] = timer
                        continue
                    timer += 1
                    tin[node] = timer
                    parent[node] = par
                    stack.append((node, par, True))
                    for nxt in adj[node]:
                        if nxt != par:
                            stack.append((nxt, node, False))
                intervals_by_root[root] = (tin, tout)
            tin, tout = intervals_by_root[root]
            bad = 0
            for u, v in active:
                if (tin[u] <= tin[v] <= tout[u]) or (tin[v] <= tin[u] <= tout[v]):
                    bad += 1
            out.append(str(bad))
    return "\n".join(out) + ("\n" if out else "")


def lifting_segtree_oracle(node_count, edges, queries):
    adj = [[] for _ in range(node_count + 1)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    parent = [0] * (node_count + 1)
    depth = [0] * (node_count + 1)
    tin = [0] * (node_count + 1)
    tout = [0] * (node_count + 1)
    order = []
    stack = [(1, 0, False)]
    timer = 0
    while stack:
        node, par, leaving = stack.pop()
        if leaving:
            tout[node] = timer
            continue
        timer += 1
        tin[node] = timer
        parent[node] = par
        order.append(node)
        stack.append((node, par, True))
        for nxt in adj[node]:
            if nxt != par:
                depth[nxt] = depth[node] + 1
                stack.append((nxt, node, False))

    max_bit = (node_count).bit_length()
    up = [parent[:]]
    for bit in range(1, max_bit):
        prev = up[bit - 1]
        curr = [0] * (node_count + 1)
        for node in range(1, node_count + 1):
            curr[node] = prev[prev[node]]
        up.append(curr)

    def lift_by(node, steps):
        bit = 0
        while steps:
            if steps & 1:
                node = up[bit][node]
            steps >>= 1
            bit += 1
        return node

    seg_size = 1
    while seg_size < node_count:
        seg_size <<= 1
    seg = [0] * (2 * seg_size)

    def seg_add(left, right, delta):
        l = left - 1 + seg_size
        r = right - 1 + seg_size
        while l <= r:
            if l & 1:
                seg[l] += delta
                l += 1
            if not (r & 1):
                seg[r] += delta
                r -= 1
            l >>= 1
            r >>= 1

    def seg_get(pos):
        idx = pos - 1 + seg_size
        total = 0
        while idx:
            total += seg[idx]
            idx >>= 1
        return total

    active = set()
    global_bad = 0
    out = []
    for query in queries:
        op = query[0]
        if op == "Q":
            out.append(str(global_bad + seg_get(tin[query[1]])))
        else:
            u = query[1]
            v = query[2]
            pair = (u, v) if u < v else (v, u)
            assert u != v, "self marriage"
            if op == "M":
                assert pair not in active, f"duplicate marriage {pair}"
                active.add(pair)
                delta = 1
            else:
                assert pair in active, f"divorce of non-married {pair}"
                active.remove(pair)
                delta = -1
            if tin[u] <= tin[v] <= tout[u]:
                global_bad += delta
                if depth[v] - depth[u] > 1:
                    child = lift_by(v, depth[v] - depth[u] - 1)
                    seg_add(tin[child], tout[child], -delta)
                    seg_add(tin[v], tout[v], delta)
            elif tin[v] <= tin[u] <= tout[v]:
                global_bad += delta
                if depth[u] - depth[v] > 1:
                    child = lift_by(u, depth[u] - depth[v] - 1)
                    seg_add(tin[child], tout[child], -delta)
                    seg_add(tin[u], tout[u], delta)
            else:
                seg_add(tin[u], tout[u], delta)
                seg_add(tin[v], tout[v], delta)
    return "\n".join(out) + ("\n" if out else "")


def oracle(text):
    node_count, edges, queries = parse_case(text)
    if node_count <= 200 and len(queries) <= 500:
        return reroot_oracle(node_count, edges, queries)
    return lifting_segtree_oracle(node_count, edges, queries)


def fmt_case(node_count, edges, queries, line_end="\n"):
    lines = [str(node_count)]
    for u, v in edges:
        a, b = (u, v) if u < v else (v, u)
        lines.append(f"{a} {b}")
    lines.append(str(len(queries)))
    for q in queries:
        if q[0] == "Q":
            lines.append(f"Q {q[1]}")
        else:
            lines.append(f"{q[0]} {q[1]} {q[2]}")
    return line_end.join(lines) + line_end


def make_star_edges(node_count, center):
    edges = []
    for node in range(1, node_count + 1):
        if node != center:
            edges.append((min(node, center), max(node, center)))
    return edges


def make_path_edges(node_count):
    return [(i, i + 1) for i in range(1, node_count)]


def make_binary_tree_edges(node_count):
    return [(i // 2, i) for i in range(2, node_count + 1)]


def make_caterpillar_edges(node_count, spine_len):
    edges = [(i, i + 1) for i in range(1, spine_len)]
    for idx in range(spine_len + 1, node_count + 1):
        parent = 1 + ((idx - spine_len - 1) % spine_len)
        edges.append((parent, idx))
    return edges


def make_broom_edges(node_count, handle_len):
    edges = [(i, i + 1) for i in range(1, handle_len)]
    for idx in range(handle_len + 1, node_count + 1):
        edges.append((handle_len, idx))
    return edges


def make_random_tree(rng, node_count):
    mode = rng.randrange(4)
    if mode == 0:
        edges = [(rng.randint(1, i - 1), i) for i in range(2, node_count + 1)]
    elif mode == 1:
        edges = [(rng.randint(max(1, i - 3), i - 1), i) for i in range(2, node_count + 1)]
    elif mode == 2:
        edges = [(rng.randint(1, min(4, i - 1)), i) for i in range(2, node_count + 1)]
    else:
        edges = []
        for i in range(2, node_count + 1):
            p = rng.randint(1, max(1, (i - 1) // 2))
            edges.append((p, i))
    return edges


def make_random_queries(rng, node_count, query_count, allow_reverse=True):
    active = set()
    active_list = []
    queries = []
    for _ in range(query_count):
        roll = rng.randrange(10)
        if roll < 4 or not active_list:
            if roll < 2 and len(active_list) < node_count * (node_count - 1) // 2:
                for _attempt in range(20):
                    u = rng.randint(1, node_count)
                    v = rng.randint(1, node_count)
                    if u == v:
                        continue
                    pair = (min(u, v), max(u, v))
                    if pair not in active:
                        active.add(pair)
                        active_list.append(pair)
                        if allow_reverse and rng.randrange(2):
                            queries.append(("M", v, u))
                        else:
                            queries.append(("M", u, v))
                        break
                else:
                    queries.append(("Q", rng.randint(1, node_count)))
            else:
                queries.append(("Q", rng.randint(1, node_count)))
        elif roll < 7:
            for _attempt in range(20):
                u = rng.randint(1, node_count)
                v = rng.randint(1, node_count)
                if u == v:
                    continue
                pair = (min(u, v), max(u, v))
                if pair not in active:
                    active.add(pair)
                    active_list.append(pair)
                    if allow_reverse and rng.randrange(2):
                        queries.append(("M", v, u))
                    else:
                        queries.append(("M", u, v))
                    break
            else:
                queries.append(("Q", rng.randint(1, node_count)))
        else:
            idx = rng.randrange(len(active_list))
            pair = active_list[idx]
            active_list[idx] = active_list[-1]
            active_list.pop()
            active.remove(pair)
            if allow_reverse and rng.randrange(2):
                queries.append(("D", pair[1], pair[0]))
            else:
                queries.append(("D", pair[0], pair[1]))
    return queries


def make_random_block(rng, per_seed):
    node_count = rng.randint(12, 80)
    edges = make_random_tree(rng, node_count)
    queries = make_random_queries(rng, node_count, per_seed)
    return fmt_case(node_count, edges, queries)


def make_hld_killer_edges(node_count):
    edges = []
    for i in range(2, node_count + 1):
        edges.append((i // 2, i))
    return edges


def run_self_checks():
    sample_reroot = reroot_oracle(*parse_case(SAMPLE_TEXT))
    sample_fast = lifting_segtree_oracle(*parse_case(SAMPLE_TEXT))
    assert sample_reroot == SAMPLE_EXPECTED, f"reroot mismatch: {sample_reroot!r}"
    assert sample_fast == SAMPLE_EXPECTED, f"fast mismatch: {sample_fast!r}"
    rng = random.Random(42)
    for _ in range(10):
        n = rng.randint(2, 40)
        edges = make_random_tree(rng, n)
        queries = make_random_queries(rng, n, 120)
        r1 = reroot_oracle(n, edges, queries)
        r2 = lifting_segtree_oracle(n, edges, queries)
        assert r1 == r2, "reroot and lifting/segtree oracles disagreed"
    star_edges = make_star_edges(10, 10)
    star_queries = [("M", 1, 10), ("M", 2, 3), ("Q", 1), ("Q", 2), ("Q", 4), ("Q", 10)]
    assert reroot_oracle(10, star_edges, star_queries) == "1\n2\n1\n1\n"


def make_max_input_case():
    edges = make_star_edges(MAX_N, MAX_N)
    queries = []
    used = 0
    for u in range(100000, 199999):
        for v in range(u + 1, 200001):
            queries.append(("M", u, v))
            used += 1
            if used == MAX_Q - 1:
                break
        if used == MAX_Q - 1:
            break
    queries.append(("Q", MAX_N))
    return fmt_case(MAX_N, edges, queries)


def make_max_output_case():
    edges = make_star_edges(MAX_N, MAX_N)
    queries = [("M", i, MAX_N) for i in range(1, 10001)]
    for i in range(290000):
        queries.append(("Q", 1 + (i % MAX_N)))
    return fmt_case(MAX_N, edges, queries)


def make_numeric_max_active():
    edges = make_star_edges(MAX_N, MAX_N)
    queries = [("M", i, MAX_N) for i in range(1, MAX_N)]
    for i in range(MAX_Q - (MAX_N - 1)):
        queries.append(("Q", 1 + (i % MAX_N)))
    return fmt_case(MAX_N, edges, queries)


def make_adversarial_balanced_case():
    edges = make_hld_killer_edges(MAX_N)
    queries = []
    pairs = []
    leaf_start = MAX_N // 2 + 1
    pair_count = 100000
    for i in range(pair_count):
        u = 1 + (i % 7)
        v = leaf_start + ((i * 97) % (MAX_N - leaf_start + 1))
        if u == v:
            v = MAX_N
        if u > v:
            u, v = v, u
        pairs.append((u, v))
    seen = set()
    unique_pairs = []
    for p in pairs:
        if p not in seen:
            seen.add(p)
            unique_pairs.append(p)
    for i in range(len(unique_pairs)):
        u, v = unique_pairs[i]
        queries.append(("M", u, v))
    for i in range(len(unique_pairs)):
        if len(queries) + 2 > MAX_Q:
            break
        if i % 2 == 0:
            queries.append(("Q", 1 + ((i * 131) % MAX_N)))
        else:
            u, v = unique_pairs[i]
            queries.append(("D", v, u))
    while len(queries) < MAX_Q:
        queries.append(("Q", 1 + (len(queries) % MAX_N)))
    return fmt_case(MAX_N, edges, queries)


def make_long_run_hld_case():
    edges = make_hld_killer_edges(MAX_N)
    queries = []
    half = MAX_N // 2
    pair_list = []
    for i in range(100000):
        u = 1 + (i % 500)
        v = MAX_N - i
        if u == v:
            continue
        pair_list.append((min(u, v), max(u, v)))
    dedup = []
    seen = set()
    for p in pair_list:
        if p not in seen:
            seen.add(p)
            dedup.append(p)
    for u, v in dedup:
        queries.append(("M", u, v))
    for i in range(len(dedup)):
        u, v = dedup[i]
        queries.append(("D", u, v))
        queries.append(("Q", 1 + ((i * 37 + half) % MAX_N)))
        if len(queries) >= MAX_Q:
            break
    queries = queries[:MAX_Q]
    while len(queries) < MAX_Q:
        queries.append(("Q", 1 + (len(queries) % MAX_N)))
    return fmt_case(MAX_N, edges, queries)


def make_long_run_case1_heavy():
    edges = make_hld_killer_edges(MAX_N)
    queries = []
    left_base = MAX_N // 2 + 1
    right_base = (MAX_N * 3) // 4 + 1
    span = right_base - left_base
    right_span = MAX_N - right_base + 1
    pairs = []
    for i in range(100000):
        u = left_base + (i % span)
        v = right_base + ((i + i // span) % right_span)
        if u == v:
            continue
        pairs.append((u, v))
    for u, v in pairs:
        queries.append(("M", u, v))
    for i in range(100000):
        queries.append(("Q", 1 + ((i * 19) % MAX_N)))
    for u, v in pairs:
        queries.append(("D", u, v))
    return fmt_case(MAX_N, edges, queries)


def make_extreme_case():
    edges = make_star_edges(MAX_N, MAX_N)
    queries = []
    for i in range(100000):
        queries.append(("M", 100000 + i, MAX_N))
    for i in range(100000):
        queries.append(("Q", 100000 + i))
    for i in range(100000):
        queries.append(("D", MAX_N, 100000 + i))
    return fmt_case(MAX_N, edges, queries)


def make_recursion_path_case():
    edges = make_path_edges(MAX_N)
    queries = []
    for i in range(100000):
        queries.append(("M", i + 1, MAX_N - i))
    for i in range(100000):
        queries.append(("Q", 1 + ((i * 2 + 1) % MAX_N)))
    for i in range(100000):
        queries.append(("D", MAX_N - i, i + 1))
    return fmt_case(MAX_N, edges, queries)


def make_memory_case():
    edges = make_broom_edges(MAX_N, 50000)
    queries = []
    for i in range(150000):
        queries.append(("M", 1 + (i % 49999), 50001 + i))
    for i in range(150000):
        queries.append(("Q", 1 + (i % MAX_N)))
    return fmt_case(MAX_N, edges, queries)


def main():
    run_self_checks()
    suite = Suite(
        "INCEST",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample(SAMPLE_TEXT)

    suite.add("02_tiny", "n2_q_only", fmt_case(2, [(1, 2)], [("Q", 1)]))
    suite.add("02_tiny", "n2_q2_only", fmt_case(2, [(1, 2)], [("Q", 2)]))
    suite.add(
        "02_tiny",
        "n2_marry_divorce_remarry",
        fmt_case(
            2,
            [(1, 2)],
            [("Q", 1), ("M", 1, 2), ("Q", 1), ("Q", 2), ("D", 2, 1), ("Q", 2), ("M", 2, 1), ("Q", 1)],
        ),
    )
    suite.add(
        "02_tiny",
        "n3_path",
        fmt_case(3, [(1, 2), (2, 3)], [("M", 1, 3), ("Q", 1), ("Q", 2), ("Q", 3), ("D", 1, 3), ("Q", 1)]),
    )
    suite.add(
        "02_tiny",
        "n3_star",
        fmt_case(3, [(1, 2), (1, 3)], [("M", 2, 3), ("Q", 1), ("Q", 2), ("Q", 3), ("D", 3, 2), ("Q", 2)]),
    )

    suite.add(
        "03_boundary",
        "all_pairs_k4_path",
        fmt_case(
            4,
            [(1, 2), (2, 3), (3, 4)],
            [
                ("M", 1, 2), ("M", 1, 3), ("M", 1, 4),
                ("M", 2, 3), ("M", 2, 4), ("M", 3, 4),
                ("Q", 1), ("Q", 2), ("Q", 3), ("Q", 4),
                ("D", 4, 1), ("D", 3, 2), ("D", 4, 2),
                ("Q", 1), ("Q", 2), ("Q", 3), ("Q", 4),
                ("D", 2, 1), ("D", 3, 1), ("D", 4, 3),
                ("Q", 1), ("Q", 4),
            ],
        ),
    )
    suite.add(
        "03_boundary",
        "all_pairs_k4_star",
        fmt_case(
            4,
            [(1, 2), (1, 3), (1, 4)],
            [
                ("M", 2, 3), ("M", 2, 4), ("M", 3, 4),
                ("M", 1, 2), ("M", 1, 3), ("M", 1, 4),
                ("Q", 1), ("Q", 2), ("Q", 3), ("Q", 4),
                ("D", 4, 3), ("Q", 1), ("Q", 3), ("Q", 4),
            ],
        ),
    )
    suite.add(
        "03_boundary",
        "reversed_endpoints_only",
        fmt_case(
            6,
            [(1, 2), (2, 3), (3, 4), (4, 5), (2, 6)],
            [
                ("M", 6, 1), ("M", 5, 3), ("M", 6, 4),
                ("Q", 1), ("Q", 2), ("Q", 3), ("Q", 4), ("Q", 5), ("Q", 6),
                ("D", 4, 6), ("Q", 2), ("Q", 4), ("Q", 6),
            ],
        ),
    )

    suite.add(
        "04_structured",
        "path_10",
        fmt_case(
            10,
            make_path_edges(10),
            [("M", 1, 10), ("M", 2, 9), ("M", 3, 8), ("M", 4, 7), ("M", 5, 6)]
            + [("Q", i) for i in range(1, 11)],
        ),
    )
    suite.add(
        "04_structured",
        "star_root1",
        fmt_case(
            12,
            make_star_edges(12, 1),
            [("M", i, i + 1) for i in range(2, 12)]
            + [("M", 1, 5), ("M", 1, 12)]
            + [("Q", i) for i in range(1, 13)],
        ),
    )
    suite.add(
        "04_structured",
        "star_root12",
        fmt_case(
            12,
            make_star_edges(12, 12),
            [("M", i, i + 1) for i in range(1, 11)]
            + [("M", 1, 12), ("M", 6, 12)]
            + [("Q", i) for i in range(1, 13)],
        ),
    )
    suite.add(
        "04_structured",
        "binary_tree_31",
        fmt_case(
            31,
            make_binary_tree_edges(31),
            [("M", 1, 31), ("M", 2, 20), ("M", 16, 30), ("M", 8, 9), ("M", 3, 27)]
            + [("Q", i) for i in range(1, 32)],
        ),
    )
    suite.add(
        "04_structured",
        "caterpillar_20",
        fmt_case(
            20,
            make_caterpillar_edges(20, 8),
            [("M", 1, 8), ("M", 9, 16), ("M", 10, 17), ("M", 2, 18), ("M", 7, 20)]
            + [("Q", i) for i in range(1, 21)],
        ),
    )
    suite.add(
        "04_structured",
        "broom_20",
        fmt_case(
            20,
            make_broom_edges(20, 10),
            [("M", 1, 15), ("M", 11, 20), ("M", 5, 19), ("M", 10, 12)]
            + [("Q", i) for i in range(1, 21)],
        ),
    )

    suite.add("05_adversarial", "hld_killer_balanced", make_adversarial_balanced_case())

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        edges = [(1, 2), (2, 3), (3, 4)]
        pairs = [(1, 2), (1, 3), (1, 4), (2, 3), (2, 4), (3, 4)]
        for mask in range(64):
            queries = [("M", pairs[i][0], pairs[i][1]) for i in range(6) if (mask >> i) & 1]
            queries.extend([("Q", 1), ("Q", 2), ("Q", 3), ("Q", 4)])
            yield f"p4_m{mask:02d}", fmt_case(4, edges, queries)
        for center in (1, 2, 3, 4):
            edges = make_star_edges(4, center)
            other = [x for x in range(1, 5) if x != center]
            queries = [
                ("M", other[0], other[1]),
                ("M", center, other[2]),
                ("Q", 1), ("Q", 2), ("Q", 3), ("Q", 4),
            ]
            yield f"s4_c{center}", fmt_case(4, edges, queries)

    suite.exhaustive_cases(make_exhaustive)

    suite.add("08_max_input", "star_max_input", make_max_input_case())
    suite.add("09_max_output", "star_max_output", make_max_output_case())

    format_text = "\n\n  5  \n\n1   2\n  1 3\n2 4  \n2 5\n\n  9\nQ   1\nM  3  5 \nQ 1\nQ 3\nM 1 4\nQ 3\nQ 4\nD 3 5\nQ 3  \n\n"
    suite.add("10_format", "blank_lines_and_spaces", format_text, raw=True)

    suite.add(
        "11_state",
        "clear_and_remarry",
        fmt_case(
            8,
            [(1, 2), (1, 3), (2, 4), (2, 5), (3, 6), (3, 7), (7, 8)],
            [("M", 4, 8), ("M", 1, 8), ("M", 2, 5)]
            + [("Q", i) for i in range(1, 9)]
            + [("D", 8, 4), ("D", 8, 1), ("D", 5, 2)]
            + [("Q", i) for i in range(1, 9)]
            + [("M", 4, 8), ("M", 5, 6), ("M", 3, 7)]
            + [("Q", i) for i in range(1, 9)],
        ),
    )

    suite.add("12_numeric", "max_active_marriages", make_numeric_max_active())
    suite.add("13_long_run", "hld_deep_cycle", make_long_run_hld_case())
    suite.add("13_long_run", "hld_case1_cycle", make_long_run_case1_heavy())
    suite.add("14_extreme", "max_n_q_6digit_out", make_extreme_case())

    env_text = "0005\r\n01\t02  \r\n1\t3\r\n\t\r\n2 4\r\n2\t5\r\n009\r\nQ\t001\r\nM 003 005\r\nQ 1\r\nQ 3\r\nM 1 4\r\nQ 3\r\nQ 4\r\nD 3 5\r\nQ 3"
    suite.add("15_envelope", "crlf_tabs_zeros_no_eof", env_text, raw=True, expected=SAMPLE_EXPECTED)

    suite.add("16_recursion", "path_200k_deep", make_recursion_path_case())
    suite.add("17_memory", "broom_200k_150k_active", make_memory_case())

    suite.skip(
        "18_precision",
        "All inputs and answers are exact integers with no floating-point arithmetic, division, or rounding in the problem statement.",
    )
    suite.skip(
        "19_collision",
        "The solution uses flat arrays, HLD, and a Fenwick tree with no hash table or hash-based container because married pairs never duplicate while active.",
    )

    suite.add(
        "20_heuristic_trap",
        "mixed_case1_case2_bridge",
        fmt_case(
            9,
            [(1, 2), (2, 3), (3, 4), (4, 5), (2, 6), (3, 7), (4, 8), (7, 9)],
            [
                ("M", 1, 5),
                ("M", 6, 8),
                ("M", 2, 9),
                ("M", 4, 3),
                ("Q", 1), ("Q", 2), ("Q", 3), ("Q", 4), ("Q", 5),
                ("Q", 6), ("Q", 7), ("Q", 8), ("Q", 9),
                ("D", 5, 1),
                ("Q", 1), ("Q", 2), ("Q", 3), ("Q", 5), ("Q", 7), ("Q", 9),
            ],
        ),
    )

    suite.write()
    print(f"Generated {len(suite.cases)} cases for INCEST")


if __name__ == "__main__":
    main()
