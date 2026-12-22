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

INF = 10**9


def dijkstra_heap(n, adj):
    dist = [INF] * (n + 1)
    dist[1] = 0
    pq = [(0, 1)]
    while pq:
        d, u = heapq.heappop(pq)
        if d != dist[u]:
            continue
        for v, w in adj[u].items():
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                heapq.heappush(pq, (nd, v))
    return dist


def dijkstra_dense(n, adj):
    dist = [INF] * (n + 1)
    used = [False] * (n + 1)
    dist[1] = 0
    for _ in range(n):
        best_u = 0
        best_d = INF
        for u in range(1, n + 1):
            if not used[u] and dist[u] < best_d:
                best_d = dist[u]
                best_u = u
        if best_u == 0:
            break
        used[best_u] = True
        for v, w in adj[best_u].items():
            nd = best_d + w
            if nd < dist[v]:
                dist[v] = nd
    return dist


def oracle(text):
    tokens = text.split()
    pos = 0
    total = len(tokens)
    out = []
    while pos + 1 < total:
        n = int(tokens[pos])
        m = int(tokens[pos + 1])
        pos += 2
        if n == 0 and m == 0:
            break
        adj = [{} for _ in range(n + 1)]
        for _ in range(m):
            u = int(tokens[pos])
            v = int(tokens[pos + 1])
            w = int(tokens[pos + 2])
            pos += 3
            adj[u][v] = w
        q = int(tokens[pos])
        pos += 1
        dist = None
        for _ in range(q):
            cmd = tokens[pos]
            pos += 1
            if cmd == "R":
                u = int(tokens[pos])
                v = int(tokens[pos + 1])
                pos += 2
                if v in adj[u]:
                    del adj[u][v]
                    dist = None
            elif cmd == "I":
                u = int(tokens[pos])
                v = int(tokens[pos + 1])
                w = int(tokens[pos + 2])
                pos += 3
                adj[u][v] = w
                dist = None
            elif cmd == "P":
                v = int(tokens[pos])
                pos += 1
                if dist is None:
                    dist = dijkstra_heap(n, adj)
                ans = dist[v]
                out.append("-1" if ans >= INF else str(ans))
            else:
                raise ValueError(f"unexpected command {cmd!r}")
        out.append("")
    return "\n".join(out) + ("\n" if out else "")


def fmt_case(n, edges, ops):
    lines = [f"{n} {len(edges)}"]
    for u, v, w in edges:
        lines.append(f"{u} {v} {w}")
    lines.append(str(len(ops)))
    for op in ops:
        lines.append(op)
    return "\n".join(lines)


def fmt_multi(cases, trailer="0 0", sep="\n"):
    return sep.join(cases + [trailer]) + "\n"


def add_random_edges(rng, n, m, w_lo=1, w_hi=100, allow_self=False):
    seen = set()
    edges = []
    max_possible = n * n if allow_self else n * (n - 1)
    target = min(m, max_possible)
    while len(edges) < target:
        u = rng.randint(1, n)
        v = rng.randint(1, n)
        if not allow_self and u == v:
            continue
        if (u, v) in seen:
            continue
        seen.add((u, v))
        edges.append((u, v, rng.randint(w_lo, w_hi)))
    return edges, seen


def make_random_case(rng, n, m, q, w_lo=1, w_hi=100, p_insert=0.3, p_remove=0.3, allow_self=False):
    edges, edge_set = add_random_edges(rng, n, m, w_lo, w_hi, allow_self=allow_self)
    edge_list = list(edge_set)
    ops = []
    for _ in range(q):
        r = rng.random()
        if r < p_remove:
            if edge_list and rng.random() < 0.8:
                u, v = rng.choice(edge_list)
            else:
                u = rng.randint(1, n)
                v = rng.randint(1, n)
            ops.append(f"R {u} {v}")
        elif r < p_remove + p_insert:
            if edge_list and rng.random() < 0.25:
                u, v = rng.choice(edge_list)
            else:
                u = rng.randint(1, n)
                v = rng.randint(1, n)
                if not allow_self and u == v:
                    v = 1 if u != 1 else 2
            w = rng.randint(w_lo, w_hi)
            ops.append(f"I {u} {v} {w}")
            if (u, v) not in edge_set:
                edge_set.add((u, v))
                edge_list.append((u, v))
        else:
            ops.append(f"P {rng.randint(1, n)}")
    return fmt_case(n, edges, ops)


def make_chain_case(n=1000, m_extra=9001, q=1000, edge_w=100, mode="break_restore"):
    edges = [(i, i + 1, edge_w) for i in range(1, n)]
    seen = set((u, v) for u, v, _ in edges)
    if mode == "max_out":
        rng = random.Random(9001)
        while len(edges) < n - 1 + m_extra:
            u = rng.randint(2, n)
            v = rng.randint(1, u - 1)
            if (u, v) not in seen:
                seen.add((u, v))
                edges.append((u, v, 100))
        ops = []
        for idx in range(q):
            if idx == 1:
                ops.append("I 1000 1 100")
            else:
                ops.append(f"P {n - (idx % 10)}")
        return fmt_case(n, edges, ops)

    rng = random.Random(5005 if mode == "break_restore" else 5006)
    while len(edges) < n - 1 + m_extra:
        u = rng.randint(2, n)
        v = rng.randint(1, u - 1)
        if (u, v) not in seen:
            seen.add((u, v))
            edges.append((u, v, edge_w))
    ops = []
    if mode == "break_restore":
        for idx in range(q // 4):
            ops.append("R 1 2")
            ops.append(f"P {n}")
            ops.append(f"I 1 2 {(idx % 100) + 1}")
            ops.append(f"P {n}")
    elif mode == "tail_flip":
        for idx in range(q // 4):
            ops.append(f"R {n - 1} {n}")
            ops.append(f"P {n}")
            ops.append(f"I {n - 1} {n} {(idx % 100) + 1}")
            ops.append(f"P {n}")
    return fmt_case(n, edges, ops)


def make_diamond_case(layers=250):
    edges = []
    n = 1 + 2 * layers
    prev = [1]
    nxt = 2
    for _ in range(layers):
        a = nxt
        b = nxt + 1
        nxt += 2
        for p in prev:
            edges.append((p, a, 2))
            edges.append((p, b, 2))
        prev = [a, b]
    ops = []
    for k in range(1, layers + 1):
        a = 2 * k
        b = a + 1
        if k == 1:
            ops.append(f"P {n}")
            ops.append(f"R 1 {a}")
            ops.append(f"P {b}")
            ops.append(f"P {n}")
        else:
            pa = 2 * (k - 1)
            ops.append(f"R {pa} {a}")
            ops.append(f"P {a}")
            ops.append(f"I {pa} {a} 1")
            ops.append(f"P {n}")
    return fmt_case(n, edges, ops[:1000])


def make_max_input_case(seed=8001):
    rng = random.Random(seed)
    n = 1000
    m = 10000
    q = 1000
    seen = set()
    edges = []
    while len(edges) < m:
        u = rng.randint(100, 1000)
        v = rng.randint(100, 1000)
        if u == v or (u, v) in seen:
            continue
        seen.add((u, v))
        edges.append((u, v, rng.randint(10, 100)))
    ops = []
    for idx in range(q):
        if idx % 20 == 19:
            ops.append(f"P {rng.randint(100, 1000)}")
        elif idx % 5 == 0:
            u, v = rng.randint(100, 1000), rng.randint(100, 1000)
            ops.append(f"R {u} {v}")
        else:
            u = rng.randint(100, 1000)
            v = rng.randint(100, 1000)
            if u == v:
                v = 1000 if u != 1000 else 999
            ops.append(f"I {u} {v} 100")
    return fmt_case(n, edges, ops)


def make_long_run_case():
    cases = []
    for idx in range(5):
        rng = random.Random(13000 + idx)
        if idx == 0:
            cases.append(make_chain_case(1000, 9001, 1000, 100, "break_restore"))
        elif idx == 1:
            cases.append(make_chain_case(1000, 9001, 1000, 100, "tail_flip"))
        elif idx == 2:
            cases.append(make_random_case(rng, 1000, 10000, 1000, 1, 100, 0.35, 0.35))
        elif idx == 3:
            cases.append(make_random_case(rng, 1000, 10000, 1000, 1, 1, 0.4, 0.4))
        else:
            cases.append(make_max_input_case(13999))
    return fmt_multi(cases)


def verify_oracle_against_dense():
    rng = random.Random(42)
    for _ in range(25):
        n = rng.randint(2, 20)
        m = rng.randint(1, n * (n - 1))
        edges, _ = add_random_edges(rng, n, m, 1, 100, allow_self=True)
        adj = [{} for _ in range(n + 1)]
        for u, v, w in edges:
            adj[u][v] = w
        assert dijkstra_heap(n, adj) == dijkstra_dense(n, adj)


def build_suite():
    verify_oracle_against_dense()
    suite = Suite(
        "HELPCOMM",
        oracle,
        ROOT,
        level=2,
        min_random_seeds=32,
        max_input_bytes=140000,
        max_output_bytes=6000,
    )

    sample = (
        "3 3\n"
        "1 2 2\n"
        "2 3 3\n"
        "1 3 4\n"
        "5\n"
        "P 3\n"
        "R 2 3\n"
        "P 3\n"
        "I 2 3 1\n"
        "P 3\n"
        "\n"
        "0 0\n"
    )
    suite.sample(sample)

    suite.add("02_tiny", "two_nodes_basic", fmt_multi([
        fmt_case(2, [(1, 2, 1)], ["P 1", "P 2", "R 1 2", "P 1", "P 2", "I 1 2 100", "P 2"])
    ]))
    suite.add("02_tiny", "unreachable_and_absent_remove", fmt_multi([
        fmt_case(2, [(2, 1, 5)], ["P 2", "R 1 2", "P 2", "I 1 2 7", "P 2", "R 1 2", "R 1 2", "P 2"])
    ]))
    suite.add("02_tiny", "self_loop_and_zero_p", fmt_multi([
        fmt_case(2, [(1, 1, 1)], ["P 1", "P 2", "I 1 1 2", "R 1 1", "I 2 2 3", "P 1", "P 2"]),
        fmt_case(2, [(1, 2, 4)], ["I 1 2 2", "R 1 2"]),
        fmt_case(2, [(1, 2, 9)], ["P 2"]),
    ]))

    suite.add("03_boundary", "n2_max_w_overwrite", fmt_multi([
        fmt_case(2, [(1, 2, 100)], ["P 2", "I 1 2 100", "P 2", "I 1 2 1", "P 2", "I 1 2 50", "P 2", "R 1 2", "P 2"])
    ]))
    suite.add("03_boundary", "n1000_single_edge_q1000", fmt_multi([
        fmt_case(1000, [(1, 1000, 42)], ["P 1000" if i % 2 == 0 else "P 1" for i in range(999)] + ["P 500"])
    ]))
    suite.add("03_boundary", "p1_after_all_out_removed", fmt_multi([
        fmt_case(4, [(1, 2, 1), (1, 3, 2), (2, 4, 3), (3, 4, 1)], [
            "P 4", "R 1 2", "R 1 3", "P 1", "P 2", "P 3", "P 4", "I 1 4 10", "P 4"
        ])
    ]))
    suite.add("03_boundary", "w_increase_then_decrease_same_batch", fmt_multi([
        fmt_case(4, [(1, 2, 1), (2, 3, 1), (3, 4, 1), (1, 3, 5)], [
            "P 4", "I 1 2 10", "I 1 2 2", "P 4", "R 1 2", "I 1 2 1", "P 4", "R 2 3", "I 2 3 9", "P 4"
        ])
    ]))

    suite.add("04_structured", "reverse_chain", fmt_multi([
        fmt_case(20, [(i + 1, i, 5) for i in range(1, 20)], ["P 1", "P 2", "P 20", "I 1 20 1", "P 20", "P 19"])
    ]))
    suite.add("04_structured", "equal_cost_diamond_large", fmt_multi([make_diamond_case(250)]))
    suite.add("04_structured", "directed_cycle", fmt_multi([
        fmt_case(
            30,
            [(i, i % 30 + 1, 7) for i in range(1, 31)],
            ["P 30", "R 15 16", "P 30", "P 15", "I 1 30 3", "P 30", "P 16", "I 30 16 1", "P 16"]
        )
    ]))
    suite.add("04_structured", "all_equal_complete_small", fmt_multi([
        fmt_case(
            12,
            [(u, v, 1) for u in range(1, 13) for v in range(1, 13) if u != v],
            ["P 12"] + [f"R 1 {v}" for v in range(2, 12)] + ["P 12", "R 1 12", "P 12", "I 1 5 1", "P 12"]
        )
    ]))

    suite.add("05_adversarial", "chain_break_restore_1000", fmt_multi([
        make_chain_case(1000, 9001, 1000, 100, "break_restore")
    ]))
    suite.add("05_adversarial", "chain_tail_flip_1000", fmt_multi([
        make_chain_case(1000, 9001, 1000, 100, "tail_flip")
    ]))
    suite.add("05_adversarial", "mixed_batch_subtrees", fmt_multi([
        fmt_case(
            10,
            [(1, 2, 2), (2, 3, 2), (3, 4, 2), (4, 5, 2), (1, 6, 5), (6, 7, 1), (7, 8, 1), (8, 9, 1), (9, 10, 1)],
            [
                "P 10", "P 5",
                "R 2 3", "I 1 3 10", "I 3 10 1", "I 6 8 1", "R 8 9",
                "P 3", "P 4", "P 5", "P 8", "P 9", "P 10",
                "I 5 9 1", "I 1 5 1", "R 1 6",
                "P 6", "P 7", "P 8", "P 9", "P 10",
            ]
        )
    ]))
    suite.add("05_adversarial", "equal_cost_reparent_cascade", fmt_multi([
        fmt_case(
            8,
            [
                (1, 2, 1), (1, 3, 1), (2, 4, 1), (3, 4, 1),
                (4, 5, 1), (4, 6, 1), (5, 7, 1), (6, 7, 1), (7, 8, 1),
                (1, 4, 2), (2, 5, 2), (3, 6, 2),
            ],
            [
                "P 8",
                "R 2 4", "P 8",
                "R 3 4", "P 8",
                "R 1 4", "P 8",
                "R 5 7", "P 8",
                "R 6 7", "P 8",
                "I 1 8 9", "P 8",
                "I 1 4 1", "P 8",
            ]
        )
    ]))
    suite.add("05_adversarial", "newly_reachable_chain_in_batch", fmt_multi([
        fmt_case(
            6,
            [(1, 2, 3), (3, 4, 2), (4, 5, 1)],
            [
                "P 5",
                "I 5 6 4",
                "I 2 3 1",
                "P 3", "P 4", "P 5", "P 6",
                "R 2 3", "I 1 6 20", "P 3", "P 5", "P 6",
            ]
        )
    ]))
    suite.add("05_adversarial", "safe_node_reparent_to_orphan_subtree", fmt_multi([
        fmt_case(
            6,
            [(1, 2, 1), (2, 3, 1), (3, 4, 1), (1, 5, 2), (5, 4, 1), (4, 6, 1)],
            [
                "P 6",
                "R 1 2", "R 5 4", "P 4", "P 6",
                "I 1 4 50", "P 4", "P 6",
                "I 1 3 1", "P 3", "P 4", "P 6",
            ]
        )
    ]))

    def make_random_block(rng, _per_seed):
        cases = []
        sub_count = rng.randint(3, 5)
        for idx in range(sub_count):
            if idx == 0:
                n = rng.randint(2, 15)
                m = rng.randint(1, min(60, n * n))
                q = rng.randint(20, 60)
                cases.append(make_random_case(rng, n, m, q, 1, 10, 0.35, 0.35, allow_self=True))
            elif idx == 1:
                n = rng.randint(16, 80)
                m = rng.randint(n, min(600, n * (n - 1)))
                q = rng.randint(60, 140)
                cases.append(make_random_case(rng, n, m, q, 1, 100, 0.35, 0.35))
            else:
                n = rng.randint(50, 200)
                m = rng.randint(n, min(1500, n * (n - 1)))
                q = rng.randint(50, 120)
                cases.append(make_random_case(rng, n, m, q, 1, 100, 0.3, 0.3))
        return fmt_multi(cases)

    suite.random_cases(make_random_block, seeds=36, per_seed=1)

    def make_exhaustive():
        items = []
        edges_list = [
            [(1, 2, 1)],
            [(1, 2, 1), (2, 1, 1)],
            [(1, 2, 1), (1, 3, 2), (2, 3, 1)],
            [(1, 2, 2), (1, 3, 2), (2, 3, 1)],
        ]
        op_seqs = [
            ["P 2", "R 1 2", "P 2"],
            ["P 3", "R 2 3", "P 3", "I 2 3 5", "P 3"],
            ["P 3", "R 1 3", "R 1 2", "P 3", "I 1 3 1", "P 3"],
            ["P 3", "I 1 3 1", "I 1 2 1", "R 2 3", "P 2", "P 3"],
        ]
        idx = 0
        for e in edges_list:
            n = 2 if idx < 2 else 3
            for ops in op_seqs:
                if n == 2 and any("3" in op for op in ops):
                    continue
                items.append((f"e{idx:02d}", fmt_multi([fmt_case(n, e, ops)])))
                idx += 1
        return items

    suite.exhaustive_cases(make_exhaustive)

    suite.add("08_max_input", "n1000_m10000_q1000", fmt_multi([make_max_input_case(8001)]))
    suite.add("09_max_output", "chain_max_dist_q1000", fmt_multi([
        make_chain_case(1000, 9001, 1000, 100, "max_out")
    ]))

    suite.add("10_format", "blank_lines_and_spaces", (
        "\n\n  3    3  \n"
        " 1  2   2 \n"
        "2\t3\t3\n"
        "1 3 4\n\n"
        "  5  \n"
        "  P   3  \n"
        "R   2   3\n"
        "P 3\n"
        "I  2  3  1\n"
        "P   3\n\n\n"
        "2 1\n"
        "1 2 9\n"
        "2\n"
        "I 1 2 3\n"
        "R 1 2\n\n"
        "3 2\n"
        "1 2 5\n"
        "2 3 6\n"
        "1\n"
        "P 3\n\n"
        "0   0\n"
    ))

    suite.add("11_state", "size_oscillation_reset", fmt_multi([
        make_chain_case(1000, 2000, 80, 100, "break_restore"),
        fmt_case(2, [(1, 2, 1)], ["P 2", "P 1"]),
        make_random_case(random.Random(11002), 500, 3000, 120, 1, 100, 0.3, 0.3),
        fmt_case(3, [(2, 3, 1)], ["P 3", "I 1 2 1", "P 3"]),
        make_chain_case(1000, 2000, 80, 50, "tail_flip"),
    ]))

    suite.add("12_numeric", "max_and_min_path_sums", fmt_multi([
        fmt_case(
            1000,
            [(i, i + 1, 100 if i % 2 == 1 else 1) for i in range(1, 1000)],
            ["P 1000", "P 999", "I 1 1000 1", "P 1000", "R 1 1000", "P 1000"]
        ),
        fmt_case(
            1000,
            [(i, i + 1, 100) for i in range(1, 1000)],
            ["P 1000", "P 1", "I 1 1000 100", "P 1000", "R 1 1000", "P 1000"]
        ),
    ]))

    suite.add("13_long_run", "five_max_cases", make_long_run_case())
    suite.add("14_extreme", "combined_maxima", fmt_multi([
        make_chain_case(1000, 9001, 1000, 100, "break_restore"),
        make_max_input_case(14002),
    ]))

    env_text = (
        "\r\n\t003\t0003  \r\n"
        "01 02 002\r\n"
        "02\t03\t03\r\n"
        "1 3 04\r\n\r\n"
        "0005\r\n"
        "P\t003   \r\n"
        "R 02 03\r\n"
        "P 3\r\n"
        "I 2 3 001\r\n"
        "P 3\r\n"
        "\r\n"
        "00 00"
    )
    suite.add("15_envelope", "crlf_tabs_leading_zeros_no_eof_nl", env_text, expected=oracle(env_text), raw=True)

    suite.add("16_recursion", "deep_chain_999", fmt_multi([
        fmt_case(
            1000,
            [(i, i + 1, 1) for i in range(1, 1000)],
            ["P 1000", "R 1 2", "P 1000", "I 1 2 1", "P 1000", "R 500 501", "P 500", "P 501", "P 1000", "I 500 501 2", "P 1000"]
        )
    ]))

    mem_cases = []
    for s in range(3):
        rng = random.Random(17000 + s)
        edges, seen = add_random_edges(rng, 1000, 10000, 1, 100)
        ops = []
        while len(ops) < 995:
            u = rng.randint(1, 1000)
            v = rng.randint(1, 1000)
            if u == v or (u, v) in seen:
                continue
            seen.add((u, v))
            ops.append(f"I {u} {v} {rng.randint(1, 100)}")
        for t in (1, 250, 500, 750, 1000):
            ops.append(f"P {t}")
        mem_cases.append(fmt_case(1000, edges, ops))
    suite.add("17_memory", "max_edges_with_1000_inserts", fmt_multi(mem_cases))

    suite.skip(
        "18_precision",
        "All distances and weights are exact integers in 1..99900 with no floating-point arithmetic or rounding."
    )
    suite.skip(
        "19_collision",
        "Direct array indexing by node ID 1..N replaces hash tables so no hash collisions can occur."
    )

    suite.add("20_heuristic_trap", "ignore_weights_and_stale_parent", fmt_multi([
        fmt_case(
            5,
            [(1, 5, 100), (1, 2, 1), (2, 3, 1), (3, 4, 1), (4, 5, 1)],
            ["P 5", "R 2 3", "P 5", "I 1 3 1", "P 5", "I 3 5 1", "P 5", "I 3 5 50", "P 5"]
        ),
        fmt_case(
            5,
            [(1, 2, 1), (2, 3, 1), (3, 4, 1), (1, 4, 4), (4, 5, 1)],
            ["P 5", "I 1 2 10", "P 5", "R 1 4", "P 5", "I 2 5 2", "P 5"]
        ),
        fmt_case(
            6,
            [(1, 2, 1), (2, 3, 5), (1, 4, 2), (4, 3, 2), (3, 5, 1), (5, 6, 1)],
            ["P 6", "I 2 3 2", "P 6", "R 4 3", "P 6", "I 1 5 3", "P 6", "R 1 5", "P 6"]
        ),
    ]))

    suite.write()


if __name__ == "__main__":
    build_suite()
