#!/usr/bin/env python3
from __future__ import annotations

import itertools
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

CLIQUE_CACHE: dict[tuple[int, tuple[int, ...]], tuple[int, int]] = {}


def tokenize(text: str) -> list[str]:
    return text.replace(",", " ").split()


def brute_clique_indep(k: int, edges: list[tuple[int, int]]) -> tuple[int, int]:
    if k <= 0:
        return (0, 0)
    adj = [0] * k
    for u, v in edges:
        if u != v and 0 <= u < k and 0 <= v < k:
            adj[u] |= 1 << v
            adj[v] |= 1 << u
    key = (k, tuple(adj))
    cached = CLIQUE_CACHE.get(key)
    if cached is not None:
        return cached
    if k == 1:
        CLIQUE_CACHE[key] = (1, 1)
        return (1, 1)
    max_clique = 1
    max_indep = 1
    for mask in range(1, 1 << k):
        size = mask.bit_count()
        if size <= max_clique and size <= max_indep:
            continue
        if size > max_clique:
            ok_clique = True
            rem = mask
            while rem:
                low = rem & -rem
                u = low.bit_length() - 1
                others = mask ^ low
                if (adj[u] & others) != others:
                    ok_clique = False
                    break
                rem ^= low
            if ok_clique:
                max_clique = size
        if size > max_indep:
            ok_indep = True
            rem = mask
            while rem:
                low = rem & -rem
                u = low.bit_length() - 1
                others = mask ^ low
                if (adj[u] & others) != 0:
                    ok_indep = False
                    break
                rem ^= low
            if ok_indep:
                max_indep = size
    ans = (max_clique, max_indep)
    CLIQUE_CACHE[key] = ans
    return ans


def full_graph_max_clique(adj: list[int], n: int) -> int:
    if n == 0:
        return 0
    best = 1
    for mask in range(1, 1 << n):
        size = mask.bit_count()
        if size <= best:
            continue
        ok = True
        rem = mask
        while rem:
            low = rem & -rem
            u = low.bit_length() - 1
            others = mask ^ low
            if (adj[u] & others) != others:
                ok = False
                break
            rem ^= low
        if ok:
            best = size
    return best


def verify_case_full_graph(
    groups: list[tuple[int, list[tuple[int, int]]]],
    commands: list[tuple],
    cotree_ans: int,
) -> None:
    total = sum(k for k, _ in groups)
    if total > 13:
        return
    state: dict[int, tuple[int, list[int]]] = {}
    for gid, (k, edges) in enumerate(groups):
        adj = [0] * k
        for u, v in edges:
            if u != v and 0 <= u < k and 0 <= v < k:
                adj[u] |= 1 << v
                adj[v] |= 1 << u
        state[gid] = (k, adj)
    final_gid = 0
    for cmd in commands:
        if cmd[0] == "F":
            gid = cmd[1]
            k, adj = state[gid]
            full = (1 << k) - 1
            state[gid] = (k, [full ^ adj[u] ^ (1 << u) for u in range(k)])
        elif cmd[0] == "M":
            gids = cmd[1]
            seen = set()
            merged_adj: list[int] = []
            offset = 0
            target = max(gids)
            for gid in gids:
                if gid in seen:
                    continue
                seen.add(gid)
                k, adj = state[gid]
                for row in adj:
                    merged_adj.append(row << offset)
                offset += k
            state[target] = (offset, merged_adj)
            final_gid = target
    final_k, final_adj = state[final_gid]
    brute_ans = full_graph_max_clique(final_adj, final_k)
    assert brute_ans == cotree_ans, f"oracle mismatch: brute={brute_ans} cotree={cotree_ans}"


def oracle(text: str) -> str:
    tokens = tokenize(text)
    if not tokens:
        return ""
    pos = 0
    t = int(tokens[pos])
    pos += 1
    out_lines: list[str] = []
    for case_idx in range(1, t + 1):
        n = int(tokens[pos])
        m = int(tokens[pos + 1])
        pos += 2
        groups_raw: list[tuple[int, list[tuple[int, int]]]] = []
        omega = [0] * m
        alpha = [0] * m
        for gid in range(m):
            k = int(tokens[pos])
            e = int(tokens[pos + 1])
            pos += 2
            edges: list[tuple[int, int]] = []
            for _ in range(e):
                u = int(tokens[pos])
                v = int(tokens[pos + 1])
                pos += 2
                edges.append((u, v))
            w, a = brute_clique_indep(k, edges)
            omega[gid] = w
            alpha[gid] = a
            if n <= 13:
                groups_raw.append((k, edges))
        commands_raw: list[tuple] = []
        final_gid = 0
        while pos < len(tokens):
            cmd = tokens[pos]
            pos += 1
            if cmd == "*":
                break
            elif cmd == "F":
                gid = int(tokens[pos])
                pos += 1
                omega[gid], alpha[gid] = alpha[gid], omega[gid]
                if n <= 13:
                    commands_raw.append(("F", gid))
            elif cmd == "M":
                cnt = int(tokens[pos])
                pos += 1
                gids = [int(tokens[pos + i]) for i in range(cnt)]
                pos += cnt
                seen = set()
                new_w = 0
                new_a = 0
                target = -1
                for gid in gids:
                    if gid > target:
                        target = gid
                    if gid not in seen:
                        seen.add(gid)
                        if omega[gid] > new_w:
                            new_w = omega[gid]
                        new_a += alpha[gid]
                omega[target] = new_w
                alpha[target] = new_a
                final_gid = target
                if n <= 13:
                    commands_raw.append(("M", gids))
            else:
                raise ValueError(f"unexpected command token {cmd!r}")
        ans = omega[final_gid]
        if n <= 13 and sum(k for k, _ in groups_raw) <= 13:
            verify_case_full_graph(groups_raw, commands_raw, ans)
        out_lines.append(f"Case {case_idx}: {ans}")
    return "\n".join(out_lines) + "\n"


def fmt_group(k: int, edges: list[tuple[int, int]]) -> str:
    if not edges:
        return f"{k} 0"
    flat = " ".join(f"{u} {v}" for u, v in edges)
    return f"{k} {len(edges)} {flat}"


def fmt_case(
    groups: list[tuple[int, list[tuple[int, int]]]],
    commands: list[str],
    n: int | None = None,
) -> str:
    total = sum(k for k, _ in groups) if n is None else n
    lines = [f"{total} {len(groups)}"]
    for k, edges in groups:
        lines.append(fmt_group(k, edges))
    lines.extend(commands)
    lines.append("*")
    return "\n".join(lines)


def fmt_file(cases: list[str]) -> str:
    return f"{len(cases)}\n" + "\n".join(cases) + "\n"


def complete_edges(k: int) -> list[tuple[int, int]]:
    return [(u, v) for u in range(k) for v in range(u + 1, k)]


def cycle_edges(k: int) -> list[tuple[int, int]]:
    return [(i, (i + 1) % k) for i in range(k)]


def path_edges(k: int) -> list[tuple[int, int]]:
    return [(i, i + 1) for i in range(k - 1)]


def star_edges(k: int) -> list[tuple[int, int]]:
    return [(0, i) for i in range(1, k)]


def bipartite_edges(a: int, b: int) -> list[tuple[int, int]]:
    return [(u, a + v) for u in range(a) for v in range(b)]


def moon_moser_10() -> tuple[int, list[tuple[int, int]]]:
    edges: list[tuple[int, int]] = []
    parts = [(0, 1, 2), (3, 4, 5), (6, 7, 8, 9)]
    for i in range(len(parts)):
        for j in range(i + 1, len(parts)):
            for u in parts[i]:
                for v in parts[j]:
                    edges.append((u, v))
    return (10, edges)


def moon_moser_9() -> tuple[int, list[tuple[int, int]]]:
    edges: list[tuple[int, int]] = []
    parts = [(0, 1, 2), (3, 4, 5), (6, 7, 8)]
    for i in range(len(parts)):
        for j in range(i + 1, len(parts)):
            for u in parts[i]:
                for v in parts[j]:
                    edges.append((u, v))
    return (9, edges)


def random_graph(rng: random.Random, k: int, p: float) -> list[tuple[int, int]]:
    edges: list[tuple[int, int]] = []
    for u in range(k):
        for v in range(u + 1, k):
            if rng.random() < p:
                edges.append((u, v))
    return edges


def random_case(rng: random.Random, max_m: int, max_k: int) -> str:
    m = rng.randint(1, max_m)
    groups: list[tuple[int, list[tuple[int, int]]]] = []
    total = 0
    for _ in range(m):
        remaining = 1000 - total
        if remaining <= 0:
            break
        k = rng.randint(1, min(max_k, remaining))
        p = rng.choice([0.0, 0.15, 0.35, 0.5, 0.7, 0.85, 1.0])
        edges = random_graph(rng, k, p)
        if rng.random() < 0.05 and edges:
            rng.shuffle(edges)
        groups.append((k, edges))
        total += k
    m = len(groups)
    active = list(range(m))
    cmds: list[str] = []
    while len(active) > 1:
        if rng.random() < 0.45:
            gid = rng.choice(active)
            cmds.append(f"F {gid}")
        else:
            cnt = rng.randint(2, min(len(active), rng.choice([2, 2, 3, 5, len(active)])))
            chosen = rng.sample(active, cnt)
            cmds.append(f"M {cnt} " + " ".join(str(x) for x in chosen))
            target = max(chosen)
            chosen_set = set(chosen)
            active = [x for x in active if x not in chosen_set]
            active.append(target)
    for _ in range(rng.randint(0, 3)):
        cmds.append(f"F {active[0]}")
    return fmt_case(groups, cmds, n=total)


def make_chain_commands(m: int, flip_every: bool = True, reverse_order: bool = False) -> list[str]:
    if m == 1:
        return ["F 0"] if flip_every else []
    order = list(range(m - 1, -1, -1)) if reverse_order else list(range(m))
    cmds: list[str] = []
    cur = order[0]
    for nxt in order[1:]:
        if flip_every:
            cmds.append(f"F {cur}")
            cmds.append(f"F {nxt}")
        cmds.append(f"M 2 {cur} {nxt}")
        cur = max(cur, nxt)
    if flip_every:
        cmds.append(f"F {cur}")
    return cmds


def build_suite() -> Suite:
    suite = Suite(
        "MENMARS",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=7_500_000,
        max_output_bytes=14_893,
    )

    sample_text = (
        "1\n"
        "7 4\n"
        "3 3 0 1 0 2 1 2\n"
        "2 1 0 1\n"
        "1 0\n"
        "1 0\n"
        "F 1\n"
        "M 2 1 2\n"
        "F 0\n"
        "M 2 0 2\n"
        "F 2\n"
        "M 2 3 2\n"
        "*\n"
    )
    suite.sample(sample_text)

    suite.add("02_tiny", "single_no_cmd", fmt_file([fmt_case([(1, [])], [])]))
    suite.add("02_tiny", "single_flip", fmt_file([fmt_case([(1, [])], ["F 0"])]))
    suite.add("02_tiny", "single_merge_self", fmt_file([fmt_case([(1, [])], ["M 1 0"])]))
    suite.add("02_tiny", "two_isolated", fmt_file([fmt_case([(2, [])], ["F 0"])]))
    suite.add("02_tiny", "two_edge", fmt_file([fmt_case([(2, [(0, 1)])], ["F 0", "F 0"])]))
    suite.add("02_tiny", "self_loop_dup", fmt_file([fmt_case([(3, [(0, 0), (1, 1), (0, 1), (1, 0)])], ["F 0"])]))

    suite.add("03_boundary", "k10_empty", fmt_file([fmt_case([(10, [])], []), fmt_case([(10, [])], ["F 0"])]))
    suite.add("03_boundary", "k10_complete", fmt_file([fmt_case([(10, complete_edges(10))], []), fmt_case([(10, complete_edges(10))], ["F 0"])]))
    suite.add("03_boundary", "m1000_all_merge", fmt_file([fmt_case([(1, []) for _ in range(1000)], ["M 1000 " + " ".join(str(i) for i in range(1000)), "F 999"])]))
    suite.add("03_boundary", "m1000_no_flip", fmt_file([fmt_case([(1, []) for _ in range(1000)], ["M 1000 " + " ".join(str(i) for i in range(999, -1, -1))])]))
    suite.add("03_boundary", "flip_parity", fmt_file([
        fmt_case([(5, complete_edges(5))], ["F 0"] * 100),
        fmt_case([(5, complete_edges(5))], ["F 0"] * 101),
    ]))
    suite.add("03_boundary", "m100_k10_all_merge", fmt_file([fmt_case([(10, complete_edges(10)) for _ in range(100)], ["M 100 " + " ".join(str(i) for i in range(100)), "F 99"])]))

    suite.add("04_structured", "cycles", fmt_file([
        fmt_case([(k, cycle_edges(k)) for k in range(3, 11)], ["M 8 0 1 2 3 4 5 6 7", "F 7"]),
        fmt_case([(k, cycle_edges(k)) for k in range(3, 11)], ["F " + str(i) for i in range(8)] + ["M 8 0 1 2 3 4 5 6 7", "F 7"]),
    ]))
    suite.add("04_structured", "paths", fmt_file([
        fmt_case([(k, path_edges(k)) for k in range(1, 11)], make_chain_commands(10, flip_every=True)),
    ]))
    suite.add("04_structured", "stars_and_bipartite", fmt_file([
        fmt_case([(10, star_edges(10)), (10, bipartite_edges(5, 5)), (9, bipartite_edges(4, 5))], ["F 0", "F 1", "M 3 0 1 2", "F 2"]),
    ]))
    suite.add("04_structured", "triangles_sorted_rev", fmt_file([
        fmt_case([(3, complete_edges(3)) for _ in range(20)], make_chain_commands(20, flip_every=False, reverse_order=True)),
        fmt_case([(3, complete_edges(3)) for _ in range(20)], make_chain_commands(20, flip_every=True, reverse_order=True)),
    ]))
    suite.add("04_structured", "dup_edges_reversed", fmt_file([
        fmt_case([(6, [(2, 1), (1, 2), (0, 2), (2, 0), (0, 1), (1, 0), (3, 3), (4, 5), (5, 4)])], ["F 0"]),
    ]))
    suite.add("04_structured", "dup_gid_in_merge", fmt_file([
        fmt_case([(2, [(0, 1)]), (2, []), (3, complete_edges(3))], ["M 5 0 0 1 1 2", "F 2"]),
    ]))

    mm10 = moon_moser_10()
    mm9 = moon_moser_9()
    suite.add("05_adversarial", "moon_moser_10", fmt_file([
        fmt_case([mm10 for _ in range(100)], make_chain_commands(100, flip_every=True)),
        fmt_case([mm10 for _ in range(100)], ["M 100 " + " ".join(str(i) for i in range(100)), "F 99"]),
    ]))
    suite.add("05_adversarial", "moon_moser_9", fmt_file([
        fmt_case([mm9 for _ in range(111)], make_chain_commands(111, flip_every=True)),
    ]))
    suite.add("05_adversarial", "alternating_join_union", fmt_file([
        fmt_case([(10, bipartite_edges(5, 5)) if i % 2 == 0 else mm10 for i in range(100)], make_chain_commands(100, flip_every=True)),
    ]))
    suite.add("05_adversarial", "non_monotonic_ids", fmt_file([
        fmt_case([(10, []) for _ in range(50)], [
            "M 2 49 0",
            "F 49",
            "M 2 25 49",
            "M 2 1 49",
            "F 49",
        ] + [f"M 2 {i} 49" for i in range(2, 49) if i != 25] + ["F 49"]),
    ]))
    suite.add("05_adversarial", "clique_vs_indep_swap", fmt_file([
        fmt_case([(10, complete_edges(10)), (10, [])], ["M 2 0 1", "F 1"]),
        fmt_case([(10, complete_edges(10)), (10, [])], ["F 0", "F 1", "M 2 0 1", "F 1"]),
        fmt_case([(10, complete_edges(10)), (10, [])], ["F 0", "M 2 0 1", "F 1"]),
    ]))

    def make_random_block(rng: random.Random, per_seed: int) -> str:
        cases = []
        for idx in range(per_seed):
            if idx < 4:
                cases.append(random_case(rng, max_m=6, max_k=4))
            elif idx < 10:
                cases.append(random_case(rng, max_m=20, max_k=10))
            else:
                cases.append(random_case(rng, max_m=60, max_k=10))
        return fmt_file(cases)

    suite.random_cases(make_random_block, seeds=32, per_seed=14)

    ex_k3: list[str] = []
    edges_k3 = [(0, 1), (0, 2), (1, 2)]
    for mask in range(1 << len(edges_k3)):
        es = [edges_k3[i] for i in range(len(edges_k3)) if (mask >> i) & 1]
        ex_k3.append(fmt_case([(3, es)], []))
        ex_k3.append(fmt_case([(3, es)], ["F 0"]))
    suite.add("07_exhaustive", "all_k3_and_flips", fmt_file(ex_k3))

    ex_k4: list[str] = []
    edges_k4 = list(itertools.combinations(range(4), 2))
    for mask in range(1 << len(edges_k4)):
        es = [edges_k4[i] for i in range(len(edges_k4)) if (mask >> i) & 1]
        ex_k4.append(fmt_case([(4, es)], []))
        ex_k4.append(fmt_case([(4, es)], ["F 0"]))
    suite.add("07_exhaustive", "all_k4_and_flips", fmt_file(ex_k4))

    ex_pair_k3: list[str] = []
    for m1 in range(1 << 3):
        for m2 in range(1 << 3):
            e1 = [edges_k3[i] for i in range(3) if (m1 >> i) & 1]
            e2 = [edges_k3[i] for i in range(3) if (m2 >> i) & 1]
            ex_pair_k3.append(fmt_case([(3, e1), (3, e2)], ["M 2 0 1"]))
            ex_pair_k3.append(fmt_case([(3, e1), (3, e2)], ["F 0", "M 2 0 1", "F 1"]))
    suite.add("07_exhaustive", "all_k3_pairs", fmt_file(ex_pair_k3))

    ex_triple_k2: list[str] = []
    for b1 in (0, 1):
        for b2 in (0, 1):
            for b3 in (0, 1):
                g1 = (2, [(0, 1)] if b1 else [])
                g2 = (2, [(0, 1)] if b2 else [])
                g3 = (2, [(0, 1)] if b3 else [])
                ex_triple_k2.append(fmt_case([g1, g2, g3], ["M 2 0 1", "F 1", "M 2 1 2", "F 2"]))
                ex_triple_k2.append(fmt_case([g1, g2, g3], ["F 0", "M 3 0 1 2", "F 2"]))
    suite.add("07_exhaustive", "all_k2_triples", fmt_file(ex_triple_k2))

    max_k10_case = fmt_case(
        [(10, complete_edges(10)) for _ in range(100)],
        make_chain_commands(100, flip_every=True),
    )
    suite.add("08_max_input", "t400_k10_complete", fmt_file([max_k10_case] * 400))

    rng_in = random.Random(20260808)
    max_rand_cases = [random_case(rng_in, max_m=100, max_k=10) for _ in range(200)]
    suite.add("08_max_input", "t200_dense_random", fmt_file(max_rand_cases))

    max_out_case = fmt_case(
        [(1, []) for _ in range(1000)],
        ["M 1000 " + " ".join(str(i) for i in range(1000)), "F 999"],
    )
    suite.add("09_max_output", "t1000_ans1000", fmt_file([max_out_case] * 1000))

    max_out_small = fmt_case([(10, complete_edges(10))], ["F 0", "F 0"])
    suite.add("09_max_output", "t1000_ans10", fmt_file([max_out_small] * 1000))

    suite.add(
        "10_format",
        "blank_lines_spaces",
        "2\n\n  7   4  \n\n3 3 0 1 0 2 1 2\n\n2  1  0  1\n1 0\n1 0\n  F   1  \n  M  2  1  2 \nF 0\nM 2 0 2\nF 2\nM 2 3 2\n  *  \n\n\n  1   1\n  1   0\n  * \n",
    )
    suite.add(
        "10_format",
        "commas_and_tabs",
        "1\n4\t2\n2\t1\t0\t1\n2\t0\nF\t0\nM\t2\t0, 1\nF\t1\n*\n",
    )

    state_cases = [
        fmt_case([(1, []) for _ in range(1000)], ["M 1000 " + " ".join(str(i) for i in range(1000)), "F 999"]),
        fmt_case([(10, complete_edges(10))], []),
        fmt_case([(10, [])], ["F 0"]),
        fmt_case([(10, complete_edges(10))], ["F 0"]),
        fmt_case([(1, [])], []),
        fmt_case([(10, bipartite_edges(5, 5)), (10, star_edges(10))], ["F 0", "M 2 0 1", "F 1"]),
        fmt_case([(1, []) for _ in range(1000)], ["M 1000 " + " ".join(str(i) for i in range(1000))]),
        fmt_case([mm10 for _ in range(100)], make_chain_commands(100, flip_every=True)),
    ]
    suite.add("11_state", "mixed_sizes_alternating", fmt_file(state_cases * 20))
    suite.add("11_state", "flip_leak_check", fmt_file([
        fmt_case([(8, complete_edges(8))], ["F 0"]),
        fmt_case([(8, complete_edges(8))], []),
        fmt_case([(8, [])], []),
        fmt_case([(8, [])], ["F 0"]),
    ] * 50))

    suite.add("12_numeric", "answer_range", fmt_file([
        fmt_case([(1, [])], []),
        fmt_case([(2, [])], ["F 0"]),
        fmt_case([(10, complete_edges(10))], []),
        fmt_case([(1, []) for _ in range(99)], ["M 99 " + " ".join(str(i) for i in range(99)), "F 98"]),
        fmt_case([(1, []) for _ in range(100)], ["M 100 " + " ".join(str(i) for i in range(100)), "F 99"]),
        fmt_case([(1, []) for _ in range(999)], ["M 999 " + " ".join(str(i) for i in range(999)), "F 998"]),
        fmt_case([(1, []) for _ in range(1000)], ["M 1000 " + " ".join(str(i) for i in range(1000)), "F 999"]),
    ]))
    suite.add("12_numeric", "case_digit_boundaries", fmt_file([
        fmt_case([(1, [])], []) for _ in range(1005)
    ]))

    rng_lr = random.Random(20261313)
    long_run_cases = []
    for i in range(400):
        if i % 3 == 0:
            long_run_cases.append(fmt_case([mm10 for _ in range(100)], make_chain_commands(100, flip_every=True)))
        elif i % 3 == 1:
            long_run_cases.append(random_case(rng_lr, max_m=100, max_k=10))
        else:
            long_run_cases.append(fmt_case([(10, complete_edges(10)) for _ in range(100)], make_chain_commands(100, flip_every=True)))
    suite.add("13_long_run", "t400_heavy_mix", fmt_file(long_run_cases))

    suite.add("14_extreme", "all_max_k10_full", fmt_file([
        fmt_case([(10, complete_edges(10)) for _ in range(100)], make_chain_commands(100, flip_every=True))
        for _ in range(25)
    ]))
    suite.add("14_extreme", "all_max_m1000_chain", fmt_file([
        fmt_case([(1, []) for _ in range(1000)], make_chain_commands(1000, flip_every=True))
        for _ in range(10)
    ]))

    env_crlf = sample_text.replace("\n", "\r\n")
    suite.add("15_envelope", "crlf_no_trailing_nl", env_crlf.rstrip("\r\n"), expected="Case 1: 6\n", raw=True)
    env_zeros = (
        "001\r\n"
        "0007\t0004   \r\n"
        "003 003 00 01 00 02 01 02 \r\n"
        "02 01 00 01\t\r\n"
        "01 00\r\n"
        "01 00\r\n"
        "F 001\r\n"
        "M 002 001 002\r\n"
        "F 000\r\n"
        "M 002 000 002\r\n"
        "F 002\r\n"
        "M 002 003 002\r\n"
        "*"
    )
    suite.add("15_envelope", "leading_zeros_tabs_eof", env_zeros, expected="Case 1: 6\n", raw=True)

    suite.add("16_recursion", "depth_2000_cotree", fmt_file([
        fmt_case([(1, []) for _ in range(1000)], make_chain_commands(1000, flip_every=True)),
        fmt_case([(1, []) for _ in range(1000)], make_chain_commands(1000, flip_every=True, reverse_order=True)),
    ]))

    mem_cases = [
        fmt_case([(1, []) for _ in range(1000)], ["M 1000 " + " ".join(str(i) for i in range(1000)), "F 999"])
        for _ in range(250)
    ]
    suite.add("17_memory", "t250_buffer_growth", fmt_file(mem_cases))

    suite.skip(
        "18_precision",
        "MENMARS computes exact integer clique and independent set sizes with no floating-point arithmetic or rounding.",
    )
    suite.skip(
        "19_collision",
        "MENMARS indexes launch groups directly by dense integer IDs 0 to M-1 with no hash tables or string keys.",
    )

    suite.add("20_heuristic_trap", "merge_clique_not_sum", fmt_file([
        fmt_case([(4, complete_edges(4)), (4, complete_edges(4)), (4, complete_edges(4))], ["M 3 0 1 2"]),
        fmt_case([(4, complete_edges(4)), (4, complete_edges(4)), (4, complete_edges(4))], ["F 0", "F 1", "F 2", "M 3 0 1 2", "F 2"]),
    ]))
    suite.add("20_heuristic_trap", "indep_not_max", fmt_file([
        fmt_case([(5, [(0, 1), (1, 2), (2, 3), (3, 4)]), (5, [(0, 1), (1, 2), (2, 3), (3, 4)])], ["M 2 0 1", "F 1"]),
    ]))
    trap_edges = [(0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (0, 6), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 1)]
    suite.add("20_heuristic_trap", "degree_greedy_fails", fmt_file([
        fmt_case([(7, trap_edges)], []),
        fmt_case([(7, trap_edges)], ["F 0"]),
        fmt_case([(8, [(0, i) for i in range(1, 8)] + [(1, 2), (2, 3), (3, 4)])], ["F 0"]),
    ]))
    dup_trap = [(0, 1), (0, 1), (0, 1), (1, 2), (1, 2), (2, 2), (0, 0), (3, 3), (2, 3), (2, 3)]
    suite.add("20_heuristic_trap", "edge_count_complete_trap", fmt_file([
        fmt_case([(5, dup_trap)], []),
        fmt_case([(5, dup_trap)], ["F 0"]),
    ]))

    suite.write()


if __name__ == "__main__":
    build_suite()
