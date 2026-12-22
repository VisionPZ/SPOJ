#!/usr/bin/env python3
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MOD = 10007
INV = [0] * MOD
for _v in range(1, MOD):
    INV[_v] = pow(_v, MOD - 2, MOD)


def parse_instance(text):
    tokens = text.split()
    pos = 0
    n = int(tokens[pos])
    pos += 1
    k = [0] * (n + 1)
    p = [0] * (n + 1)
    b = [0] * (n + 1)
    for i in range(1, n + 1):
        k[i] = int(tokens[pos]) % MOD
        p[i] = int(tokens[pos + 1])
        b[i] = int(tokens[pos + 2]) % MOD
        pos += 3
    q = int(tokens[pos])
    pos += 1
    queries = []
    for _ in range(q):
        kind = tokens[pos]
        pos += 1
        if kind == "A":
            queries.append(("A", int(tokens[pos])))
            pos += 1
        elif kind == "C":
            queries.append((
                "C",
                int(tokens[pos]),
                int(tokens[pos + 1]) % MOD,
                int(tokens[pos + 2]),
                int(tokens[pos + 3]) % MOD,
            ))
            pos += 4
        else:
            raise ValueError(f"unknown query kind {kind!r}")
    return n, k, p, b, queries


def oracle_naive(text):
    n, k, p, b, queries = parse_instance(text)
    out = []
    for query in queries:
        if query[0] == "C":
            _, idx, nk, np, nb = query
            k[idx] = nk
            p[idx] = np
            b[idx] = nb
        else:
            start = query[1]
            seen = {}
            path = []
            cur = start
            while cur not in seen:
                seen[cur] = len(path)
                path.append(cur)
                cur = p[cur]
            entry = seen[cur]
            cyc_k = 1
            cyc_b = 0
            for idx in range(len(path) - 1, entry - 1, -1):
                node = path[idx]
                cyc_k = (k[node] * cyc_k) % MOD
                cyc_b = (k[node] * cyc_b + b[node]) % MOD
            if cyc_k == 1:
                out.append("-2" if cyc_b == 0 else "-1")
            else:
                denom = (1 - cyc_k) % MOD
                val = (cyc_b * INV[denom]) % MOD
                for idx in range(entry - 1, -1, -1):
                    node = path[idx]
                    val = (k[node] * val + b[node]) % MOD
                out.append(str(val))
    return "".join(line + "\n" for line in out)


def oracle_block_compressed(text):
    n, k, p, b, queries = parse_instance(text)
    if not queries:
        return ""
    block_size = 500
    inv = INV
    mod = MOD
    out = []
    seen_stamp = [0] * (n + 1)
    stamp = 0
    total_q = len(queries)
    for start_q in range(0, total_q, block_size):
        block = queries[start_q:start_q + block_size]
        has_ask = any(qry[0] == "A" for qry in block)
        if not has_ask:
            for qry in block:
                _, idx, nk, np, nb = qry
                k[idx] = nk
                p[idx] = np
                b[idx] = nb
            continue
        is_touched = bytearray(n + 1)
        for qry in block:
            if qry[0] == "C":
                is_touched[qry[1]] = 1
        state = bytearray(n + 1)
        kind = bytearray(n + 1)
        jump_k = [0] * (n + 1)
        jump_b = [0] * (n + 1)
        jump_target = [0] * (n + 1)
        path_pos = [-1] * (n + 1)
        for seed_node in range(1, n + 1):
            if is_touched[seed_node] or state[seed_node] == 2:
                continue
            path = []
            cur = seed_node
            while not is_touched[cur] and state[cur] == 0:
                state[cur] = 1
                path_pos[cur] = len(path)
                path.append(cur)
                cur = p[cur]
            if is_touched[cur]:
                ak = 1
                ab = 0
                for node in reversed(path):
                    ak = (k[node] * ak) % mod
                    ab = (k[node] * ab + b[node]) % mod
                    kind[node] = 1
                    jump_k[node] = ak
                    jump_b[node] = ab
                    jump_target[node] = cur
                    state[node] = 2
                    path_pos[node] = -1
            elif state[cur] == 2:
                bk = kind[cur]
                if bk == 1:
                    ak = jump_k[cur]
                    ab = jump_b[cur]
                    tgt = jump_target[cur]
                    for node in reversed(path):
                        ak = (k[node] * ak) % mod
                        ab = (k[node] * ab + b[node]) % mod
                        kind[node] = 1
                        jump_k[node] = ak
                        jump_b[node] = ab
                        jump_target[node] = tgt
                        state[node] = 2
                        path_pos[node] = -1
                else:
                    val = jump_b[cur]
                    if val < 0:
                        for node in path:
                            kind[node] = 0
                            jump_b[node] = val
                            state[node] = 2
                            path_pos[node] = -1
                    else:
                        for node in reversed(path):
                            val = (k[node] * val + b[node]) % mod
                            kind[node] = 0
                            jump_b[node] = val
                            state[node] = 2
                            path_pos[node] = -1
            else:
                entry = path_pos[cur]
                ck = 1
                cb = 0
                for idx in range(len(path) - 1, entry - 1, -1):
                    node = path[idx]
                    ck = (k[node] * ck) % mod
                    cb = (k[node] * cb + b[node]) % mod
                if ck == 1:
                    val = -2 if cb == 0 else -1
                    for node in path:
                        kind[node] = 0
                        jump_b[node] = val
                        state[node] = 2
                        path_pos[node] = -1
                else:
                    val = (cb * inv[(1 - ck) % mod]) % mod
                    for idx in range(len(path) - 1, entry - 1, -1):
                        node = path[idx]
                        val = (k[node] * val + b[node]) % mod
                        kind[node] = 0
                        jump_b[node] = val
                        state[node] = 2
                        path_pos[node] = -1
                    tail_val = jump_b[cur]
                    for idx in range(entry - 1, -1, -1):
                        node = path[idx]
                        tail_val = (k[node] * tail_val + b[node]) % mod
                        kind[node] = 0
                        jump_b[node] = tail_val
                        state[node] = 2
                        path_pos[node] = -1
        for qry in block:
            if qry[0] == "C":
                _, idx, nk, np, nb = qry
                k[idx] = nk
                p[idx] = np
                b[idx] = nb
            else:
                cur = qry[1]
                if not is_touched[cur] and kind[cur] == 0:
                    out.append(str(jump_b[cur]))
                    continue
                stamp += 1
                steps_k = []
                steps_b = []
                nodes_seen = []
                node_idx = {}
                solved = None
                while True:
                    if not is_touched[cur] and kind[cur] == 0:
                        solved = jump_b[cur]
                        break
                    if seen_stamp[cur] == stamp:
                        entry = node_idx[cur]
                        ck = 1
                        cb = 0
                        for pos in range(len(steps_k) - 1, entry - 1, -1):
                            ek = steps_k[pos]
                            eb = steps_b[pos]
                            ck = (ek * ck) % mod
                            cb = (ek * cb + eb) % mod
                        if ck == 1:
                            solved = -2 if cb == 0 else -1
                        else:
                            val = (cb * inv[(1 - ck) % mod]) % mod
                            for pos in range(entry - 1, -1, -1):
                                val = (steps_k[pos] * val + steps_b[pos]) % mod
                            solved = val
                        break
                    seen_stamp[cur] = stamp
                    node_idx[cur] = len(nodes_seen)
                    nodes_seen.append(cur)
                    if is_touched[cur]:
                        steps_k.append(k[cur])
                        steps_b.append(b[cur])
                        cur = p[cur]
                    else:
                        steps_k.append(jump_k[cur])
                        steps_b.append(jump_b[cur])
                        cur = jump_target[cur]
                if solved < 0:
                    out.append(str(solved))
                elif cur not in node_idx:
                    val = solved
                    for pos in range(len(steps_k) - 1, -1, -1):
                        val = (steps_k[pos] * val + steps_b[pos]) % mod
                    out.append(str(val))
                else:
                    out.append(str(solved))
    return "".join(line + "\n" for line in out)


SAMPLE_1 = (
    "5\n"
    "2 2 1\n"
    "2 3 2\n"
    "2 4 3\n"
    "2 5 4\n"
    "2 3 5\n"
    "5\n"
    "A 1\n"
    "A 2\n"
    "C 5 3 1 1\n"
    "A 4\n"
    "A 5\n"
)

SAMPLE_2 = (
    "4\n"
    "0 1 0\n"
    "1 3 0\n"
    "1 4 0\n"
    "1 2 0\n"
    "6\n"
    "A 1\n"
    "A 2\n"
    "A 3\n"
    "A 4\n"
    "C 1 1 1 1\n"
    "A 1\n"
)

SAMPLE_1_OUT = "4276\n7141\n4256\n2126\n"
SAMPLE_2_OUT = "0\n-2\n-2\n-2\n-1\n"


def format_case(edges, queries):
    lines = [str(len(edges))]
    for ek, ep, eb in edges:
        lines.append(f"{ek} {ep} {eb}")
    lines.append(str(len(queries)))
    for qry in queries:
        if qry[0] == "A":
            lines.append(f"A {qry[1]}")
        else:
            lines.append(f"C {qry[1]} {qry[2]} {qry[3]} {qry[4]}")
    return "\n".join(lines) + "\n"


def self_check():
    assert oracle_naive(SAMPLE_1) == SAMPLE_1_OUT
    assert oracle_block_compressed(SAMPLE_1) == SAMPLE_1_OUT
    assert oracle_naive(SAMPLE_2) == SAMPLE_2_OUT
    assert oracle_block_compressed(SAMPLE_2) == SAMPLE_2_OUT
    zero_slope_case = format_case(
        [(0, 2, 7), (1, 2, 1), (0, 4, 9), (1, 4, 0)],
        [("A", 1), ("A", 2), ("A", 3), ("A", 4), ("C", 2, 1, 2, 0), ("A", 1), ("A", 2)],
    )
    assert oracle_naive(zero_slope_case) == "-1\n-1\n-2\n-2\n-2\n-2\n"
    assert oracle_block_compressed(zero_slope_case) == oracle_naive(zero_slope_case)
    rng = random.Random(12345)
    for _ in range(10):
        n = rng.randint(1, 15)
        edges = [(rng.choice([0, 1, 2, 10006]), rng.randint(1, n), rng.randint(0, 3)) for _ in range(n)]
        queries = []
        for _ in range(60):
            if rng.random() < 0.5:
                queries.append(("A", rng.randint(1, n)))
            else:
                queries.append(("C", rng.randint(1, n), rng.choice([0, 1, 2, 10006]), rng.randint(1, n), rng.randint(0, 3)))
        txt = format_case(edges, queries)
        assert oracle_block_compressed(txt) == oracle_naive(txt)


def make_random_case(rng, per_seed):
    n = rng.randint(6, 55)
    k_pool = [0, 1, 1, 2, 10006] if rng.random() < 0.5 else None
    edges = []
    for _ in range(n):
        ek = rng.choice(k_pool) if k_pool is not None else rng.randint(0, MOD - 1)
        ep = rng.randint(1, n)
        eb = rng.randint(0, 3) if k_pool is not None else rng.randint(0, MOD - 1)
        edges.append((ek, ep, eb))
    queries = []
    for _ in range(per_seed):
        if rng.random() < 0.5:
            queries.append(("A", rng.randint(1, n)))
        else:
            node = rng.randint(1, n)
            ek = rng.choice(k_pool) if k_pool is not None else rng.randint(0, MOD - 1)
            ep = rng.randint(1, n)
            eb = rng.randint(0, 3) if k_pool is not None else rng.randint(0, MOD - 1)
            queries.append(("C", node, ek, ep, eb))
    return format_case(edges, queries)


def make_exhaustive_cases():
    out = []
    slopes = [0, 1, 2, 10006]
    offsets = [0, 1]
    for p1 in (1, 2):
        for p2 in (1, 2):
            edges = [(0, p1, 0), (0, p2, 0)]
            queries = []
            for k1 in slopes:
                for b1 in offsets:
                    queries.append(("C", 1, k1, p1, b1))
                    for k2 in slopes:
                        for b2 in offsets:
                            queries.append(("C", 2, k2, p2, b2))
                            queries.append(("A", 1))
                            queries.append(("A", 2))
            out.append((f"p{p1}_{p2}", format_case(edges, queries)))
    for p1 in (1, 2):
        for p2 in (1, 2):
            edges = [(1, p1, 0), (1, p2, 1)]
            queries = [
                ("A", 1),
                ("A", 2),
                ("C", 1, 0, 2, 5),
                ("A", 1),
                ("C", 2, 1, 1, 0),
                ("A", 1),
                ("A", 2),
                ("C", 1, 10006, 2, 10006),
                ("A", 1),
                ("A", 2),
                ("C", 2, 10006, 1, 1),
                ("A", 1),
                ("A", 2),
            ]
            out.append((f"flip{p1}_{p2}", format_case(edges, queries)))
    return out


def build_trace():
    edges = [(2, 2, 1), (2, 3, 2), (2, 4, 3), (2, 5, 4), (2, 3, 5)]
    lines = ["Initial cycle: 3 -> 4 -> 5 -> 3"]
    ck, cb = 1, 0
    for node in (5, 4, 3):
        ek, ep, eb = edges[node - 1]
        ck = (ek * ck) % MOD
        cb = (ek * cb + eb) % MOD
        lines.append(f"  after node {node} (x[{node}] = {ek}*x[{ep}] + {eb}): K={ck}, B={cb}")
    denom = (1 - ck) % MOD
    x3 = (cb * INV[denom]) % MOD
    x2 = (2 * x3 + 2) % MOD
    x1 = (2 * x2 + 1) % MOD
    lines.append(f"Cycle equation: x[3] = {ck}*x[3] + {cb} (mod {MOD})")
    lines.append(f"  (1 - {ck}) = {denom} (mod {MOD}), inv({denom}) = {INV[denom]}")
    lines.append(f"  x[3] = {cb} * {INV[denom]} mod {MOD} = {x3}")
    lines.append(f"  x[2] = 2 * {x3} + 2 mod {MOD} = {x2}")
    lines.append(f"  x[1] = 2 * {x2} + 1 mod {MOD} = {x1}")
    return "\n".join(lines)


def main():
    self_check()
    if "--trace" in sys.argv:
        print(build_trace())
        return
    suite = Suite(
        "DCES",
        oracle_block_compressed,
        ROOT,
        level=2,
        max_input_bytes=3_140_000,
        max_output_bytes=600_000,
    )
    suite.sample(SAMPLE_1)

    suite.add("02_tiny", "sample2", SAMPLE_2)
    suite.add("02_tiny", "self_zero", format_case([(0, 1, 0)], [("A", 1)]))
    suite.add("02_tiny", "self_unique", format_case([(2, 1, 5)], [("A", 1)]))
    suite.add("02_tiny", "self_many", format_case([(1, 1, 0)], [("A", 1)]))
    suite.add("02_tiny", "self_none", format_case([(1, 1, 1)], [("A", 1)]))
    suite.add("02_tiny", "no_queries", format_case([(2, 1, 3)], []))
    suite.add("02_tiny", "two_swap", format_case([(2, 2, 1), (3, 1, 4)], [("A", 1), ("A", 2), ("C", 1, 2, 1, 1), ("A", 1), ("A", 2)]))

    suite.add("03_boundary", "zero_slope_to_none_many", format_case(
        [(0, 2, 7), (1, 2, 1), (0, 4, 9), (1, 4, 0), (0, 6, 3), (1, 7, 1), (1, 6, 10006)],
        [("A", i) for i in range(1, 8)] + [
            ("C", 2, 1, 2, 0), ("A", 1), ("A", 2),
            ("C", 4, 2, 4, 10006), ("A", 3), ("A", 4),
            ("C", 6, 1, 7, 2), ("A", 5), ("A", 6), ("A", 7),
        ],
    ))
    suite.add("03_boundary", "mod_edges", format_case(
        [(10006, 2, 10006), (10006, 1, 10006), (1, 3, 10006), (1, 4, 0), (0, 5, 10006)],
        [("A", i) for i in range(1, 6)] + [
            ("C", 2, 10006, 1, 1), ("A", 1), ("A", 2),
            ("C", 1, 10006, 2, 1), ("A", 1), ("A", 2),
            ("C", 3, 1, 3, 10007), ("A", 3),
        ],
    ))
    suite.add("03_boundary", "self_relink", format_case(
        [(1, 1, 1), (2, 2, 3), (3, 3, 5)],
        [
            ("A", 1), ("A", 2), ("A", 3),
            ("C", 1, 2, 2, 4), ("A", 1),
            ("C", 1, 1, 1, 0), ("A", 1),
            ("C", 1, 1, 3, 2), ("A", 1),
            ("C", 3, 1, 1, 10005), ("A", 1), ("A", 3),
        ],
    ))
    suite.add("03_boundary", "max_n_one_q", format_case(
        [(2, (i % 30000) + 1, i % MOD) for i in range(1, 30001)],
        [("A", 30000)],
    ))
    suite.add("03_boundary", "min_max_ids", format_case(
        [(10006, 30000, 1)] + [(1, i - 1, 0) for i in range(2, 30001)],
        [("A", 1), ("A", 30000), ("C", 30000, 0, 1, 42), ("A", 1), ("A", 30000)],
    ))
    suite.add("03_boundary", "all_max_k_b_small_cycle", format_case(
        [(10006, 2, 10006), (10006, 3, 10006), (10006, 1, 10006), (10006, 5, 10006), (10006, 4, 10006)],
        [("A", i) for i in range(1, 6)],
    ))

    suite.add("04_structured", "cycle_200", format_case(
        [(2, (i % 200) + 1, i) for i in range(1, 201)],
        [("A", i) for i in range(1, 201, 5)],
    ))
    suite.add("04_structured", "star_to_self", format_case(
        [(3, 1, 7)] + [(2, 1, i % MOD) for i in range(2, 501)],
        [("A", 1), ("A", 2), ("A", 500), ("C", 1, 1, 1, 0), ("A", 250), ("C", 1, 1, 1, 1), ("A", 250)],
    ))
    suite.add("04_structured", "star_to_2cycle", format_case(
        [(2, 2, 3), (3, 1, 5)] + [(5, 1 if i % 2 == 0 else 2, i) for i in range(3, 301)],
        [("A", i) for i in range(1, 301, 10)] + [("C", 2, 5004, 1, 0), ("A", 1), ("A", 3), ("A", 4)],
    ))
    suite.add("04_structured", "pure_chain", format_case(
        [(2, i + 1, i) for i in range(1, 400)] + [(3, 400, 1)],
        [("A", 1), ("A", 200), ("A", 400), ("C", 400, 1, 1, 1), ("A", 1), ("A", 400)],
    ))
    suite.add("04_structured", "disjoint_mix", format_case(
        [
            (1, 2, 0), (1, 1, 0),
            (1, 4, 1), (1, 3, 0),
            (2, 6, 1), (3, 5, 2),
            (0, 7, 999),
            (1, 8, 1),
            (1, 9, 0),
        ],
        [("A", i) for i in range(1, 10)],
    ))
    suite.add("04_structured", "all_unit_slope", format_case(
        [(1, (i % 100) + 1, 1) for i in range(1, 101)],
        [("A", 1), ("A", 50), ("C", 100, 1, 1, 9908), ("A", 1), ("A", 50), ("C", 100, 1, 1, 9909), ("A", 1)],
    ))
    suite.add("04_structured", "all_zero_slope", format_case(
        [(0, (i * 7) % 100 + 1, (i * 13) % MOD) for i in range(1, 101)],
        [("A", i) for i in range(1, 101, 2)],
    ))

    n_adv = 30000
    suite.add("05_adversarial", "chain_cycle_toggle", format_case(
        [(2, i + 1 if i < n_adv else 1, i % MOD) for i in range(1, n_adv + 1)],
        [
            ("A", 1) if q % 4 == 0 else
            ("A", n_adv // 2) if q % 4 == 1 else
            ("C", n_adv, 3, 1 + (q % n_adv), 5) if q % 4 == 2 else
            ("C", 1 + (q % n_adv), 2, n_adv, 7)
            for q in range(100000)
        ],
    ))
    suite.add("05_adversarial", "same_target_updates", format_case(
        [(2, i + 1 if i < 200 else 1, i) for i in range(1, 201)],
        [
            ("C", 1 + (q % 200), (q * 3 + 1) % MOD, (1 + (q % 200)) % 200 + 1, q % MOD) if q % 2 == 0
            else ("A", 1 + (q % 200))
            for q in range(2000)
        ],
    ))
    suite.add("05_adversarial", "star_flip_leaves", format_case(
        [(0, 1, 5)] + [(10006, 1, i % MOD) for i in range(2, n_adv + 1)],
        [
            ("C", 1, 1, 1, 0) if q % 6 == 0 else
            ("C", 1, 1, 1, 1) if q % 6 == 2 else
            ("C", 1, 0, 1, 7) if q % 6 == 4 else
            ("A", 2 + (q % (n_adv - 1)))
            for q in range(6000)
        ],
    ))
    suite.add("05_adversarial", "merge_split_cycles", format_case(
        [(2, i + 1 if i != 15000 else 1, 1) for i in range(1, 15001)]
        + [(3, i + 1 if i != 30000 else 15001, 2) for i in range(15001, 30001)],
        [
            ("C", 15000, 2, 15001, 3) if q % 4 == 0 else
            ("A", 1) if q % 4 == 1 else
            ("C", 15000, 2, 1, 1) if q % 4 == 2 else
            ("A", 20000)
            for q in range(2000)
        ],
    ))
    suite.add("05_adversarial", "zero_slope_root_flips", format_case(
        [(0, 1, 100), (0, 1, 200), (0, 2, 300), (1, 5, 1), (1, 4, 10006)],
        [
            ("A", 1), ("A", 2), ("A", 3), ("A", 4), ("A", 5),
            ("C", 3, 0, 4, 55), ("A", 3),
            ("C", 4, 1, 5, 0), ("A", 3),
            ("C", 3, 1, 3, 0), ("A", 3),
            ("C", 3, 1, 3, 1), ("A", 3),
        ],
    ))
    suite.add("05_adversarial", "cycle_root_self_cycle", format_case(
        [(2, 2, 1), (3, 3, 2), (5, 4, 3), (7, 5, 4), (11, 1, 5)],
        [
            ("C", 1, 1, 1, 1), ("A", 2), ("A", 5),
            ("C", 2, 1, 2, 0), ("A", 1), ("A", 2), ("A", 3),
            ("C", 3, 2, 1, 9), ("A", 1), ("A", 3), ("A", 5),
            ("C", 1, 4, 4, 6), ("A", 1), ("A", 2), ("A", 4),
            ("C", 4, 1, 5, 0), ("A", 1), ("A", 4), ("A", 5),
        ],
    ))

    suite.random_cases(make_random_case, seeds=32, per_seed=200)
    suite.exhaustive_cases(make_exhaustive_cases)

    n_max = 30000
    q_max = 100000
    max_in_edges = [(10005, 10000 + (i % 20000), 10006) for i in range(1, n_max + 1)]
    max_in_queries = [
        ("C", 10000 + (q % 20001), 10000 + (q % 7), 10000 + ((q * 7) % 20001), 10000 + (q % 7))
        for q in range(q_max)
    ]
    suite.add("08_max_input", "max_all_c", format_case(max_in_edges, max_in_queries))

    max_out_edges = [(0, i, 10000 + (i % 7)) for i in range(1, n_max + 1)]
    max_out_queries = [("A", 1 + (q % n_max)) for q in range(q_max)]
    suite.add("09_max_output", "max_all_a", format_case(max_out_edges, max_out_queries))

    fmt_text = (
        "\n\n  5  \n\n"
        "  2\t2   1  \n"
        "2 3 2\n"
        "  2 4 3\n\n"
        "2 5 4\n"
        "2\t3\t5\n\n"
        "5\n\n"
        "  A   1 \n\n"
        "A\t2\n"
        "C   5   3\t1   1  \n\n"
        "A 4\n"
        "  A 5  \n\n"
    )
    suite.add("10_format", "blanks_tabs_spaces", fmt_text, expected=SAMPLE_1_OUT, raw=True)

    suite.add("11_state", "repeated_cycles", format_case(
        [(2, 2, 1), (3, 3, 2), (4, 1, 3)],
        [
            ("A", 1), ("A", 2), ("A", 3),
            ("C", 3, 1, 3, 0), ("A", 1), ("A", 2), ("A", 3),
            ("C", 3, 1, 3, 1), ("A", 1), ("A", 2), ("A", 3),
            ("C", 3, 4, 1, 3), ("A", 1), ("A", 2), ("A", 3),
            ("C", 1, 1, 1, 0), ("A", 1), ("A", 2), ("A", 3),
            ("C", 2, 1, 2, 1), ("A", 1), ("A", 2), ("A", 3),
            ("C", 1, 2, 2, 1), ("C", 2, 3, 3, 2), ("C", 3, 4, 1, 3),
            ("A", 1), ("A", 2), ("A", 3),
        ],
    ))

    suite.add("12_numeric", "large_and_negative_mod", format_case(
        [
            (1000000000, 2, -1000000000),
            (-10007, 1, 10007),
            (1000000000000, 3, -999999999999),
            (10006, 5, 10006),
            (10006, 4, 10006),
            (1, 6, 10007),
            (1, 7, -10007),
            (1, 8, 10008),
            (1, 9, -1),
        ],
        [("A", i) for i in range(1, 10)] + [
            ("C", 1, 2000000000000000, 2, -2000000000000000),
            ("A", 1), ("A", 2),
        ],
    ))

    rng_lr = random.Random(42)
    lr_edges = [(rng_lr.randint(1, MOD - 1), rng_lr.randint(1, n_max), rng_lr.randint(0, MOD - 1)) for _ in range(n_max)]
    lr_queries = []
    for _ in range(q_max):
        if rng_lr.random() < 0.5:
            lr_queries.append(("A", rng_lr.randint(1, n_max)))
        else:
            lr_queries.append(("C", rng_lr.randint(1, n_max), rng_lr.randint(0, MOD - 1), rng_lr.randint(1, n_max), rng_lr.randint(0, MOD - 1)))
    suite.add("13_long_run", "rand_max_mixed", format_case(lr_edges, lr_queries))

    rng_ex = random.Random(999)
    ex_edges = [(rng_ex.randint(1, MOD - 1), i + 1 if i < n_max else 1, rng_ex.randint(0, MOD - 1)) for i in range(1, n_max + 1)]
    ex_queries = []
    for q in range(q_max):
        if q % 2 == 0:
            ex_queries.append(("A", rng_ex.randint(1, n_max)))
        else:
            ex_queries.append(("C", rng_ex.randint(1, n_max), rng_ex.randint(1, MOD - 1), rng_ex.randint(1, n_max), rng_ex.randint(0, MOD - 1)))
    suite.add("14_extreme", "max_chain_mixed", format_case(ex_edges, ex_queries))

    env_text = (
        "00005\r\n"
        "00002\t00002   00001  \r\n"
        "  \r\n"
        "2 3 2\r\n"
        "2 4 3\r\n"
        "2 5 4\r\n"
        "2 3 5\r\n"
        "00005\r\n"
        "A 00001\r\n"
        "A 2  \r\n"
        "C\t00005\t00003\t00001\t00001\r\n"
        "A 4\r\n"
        "A 5   "
    )
    suite.add("15_envelope", "crlf_leading_zeros_no_eof_nl", env_text, expected=SAMPLE_1_OUT, raw=True)

    suite.add("16_recursion", "depth_30000_chain", format_case(
        [(2, i + 1 if i < n_max else 1, 1) for i in range(1, n_max + 1)],
        [("A", 1), ("A", 15000), ("A", n_max), ("C", n_max, 1, 1, 2), ("A", 1), ("A", n_max)],
    ))

    suite.add("17_memory", "max_forest_rebuild", format_case(
        [(2, i, i % MOD) for i in range(1, n_max + 1)],
        [("C", i, 3, i + 1, 1) for i in range(1, n_max)]
        + [("A", i) for i in range(1, n_max + 1)],
    ))

    suite.skip(
        "18_precision",
        "All congruence coefficients and answers are exact integers modulo prime 10007; no floating-point arithmetic appears in the statement.",
    )
    suite.skip(
        "19_collision",
        "The solution indexes nodes densely in arrays 1..N with no hash table, map, or hash-based container anywhere in the program.",
    )
    suite.skip(
        "20_heuristic_trap",
        "Every query has a unique exact algebraic answer under modular affine composition with no greedy or approximate choice.",
    )

    suite.write()


if __name__ == "__main__":
    main()
