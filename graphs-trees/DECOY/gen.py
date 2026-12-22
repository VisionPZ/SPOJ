#!/usr/bin/env python3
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

SAMPLE_INPUT = """3
2 1
1 2
2 1
1 2
2 2
1 2
2 1
2 1
1 2
3 2
1 2
2 3
2 1
1 2
"""


def parse_input(text):
    tokens = text.split()
    pos = 0
    if pos >= len(tokens):
        return []
    case_count = int(tokens[pos])
    pos += 1
    cases = []
    for _ in range(case_count):
        fields = []
        for _ in range(2):
            node_count = int(tokens[pos])
            edge_count = int(tokens[pos + 1])
            pos += 2
            edges = []
            for _ in range(edge_count):
                src = int(tokens[pos]) - 1
                dst = int(tokens[pos + 1]) - 1
                pos += 2
                edges.append((src, dst))
            fields.append((node_count, edges))
        cases.append((fields[0], fields[1]))
    return cases


def build_adj(node_count, edges):
    adj_sets = [set() for _ in range(node_count)]
    for src, dst in edges:
        adj_sets[src].add(dst)
    adj = [sorted(s) for s in adj_sets]
    rev = [[] for _ in range(node_count)]
    for src in range(node_count):
        for dst in adj[src]:
            rev[dst].append(src)
    return adj, rev


def retrograde_outcome(field1, field2):
    n1, edges1 = field1
    n2, edges2 = field2
    adj1, rev1 = build_adj(n1, edges1)
    adj2, rev2 = build_adj(n2, edges2)
    deg1 = [len(a) for a in adj1]
    deg2 = [len(a) for a in adj2]
    total = n1 * n2
    outdeg = [0] * total
    state = [0] * total
    queue = deque()
    for u in range(n1):
        du = deg1[u]
        base = u * n2
        for v in range(n2):
            d = du + deg2[v]
            outdeg[base + v] = d
            if d == 0:
                state[base + v] = -1
                queue.append(base + v)
    while queue:
        cur = queue.popleft()
        u, v = divmod(cur, n2)
        st = state[cur]
        if st == -1:
            for pu in rev1[u]:
                prev = pu * n2 + v
                if state[prev] == 0:
                    state[prev] = 1
                    if prev == 0:
                        return "I win"
                    queue.append(prev)
            for pv in rev2[v]:
                prev = u * n2 + pv
                if state[prev] == 0:
                    state[prev] = 1
                    if prev == 0:
                        return "I win"
                    queue.append(prev)
        else:
            for pu in rev1[u]:
                prev = pu * n2 + v
                if state[prev] == 0:
                    outdeg[prev] -= 1
                    if outdeg[prev] == 0:
                        state[prev] = -1
                        if prev == 0:
                            return "I lose"
                        queue.append(prev)
            for pv in rev2[v]:
                prev = u * n2 + pv
                if state[prev] == 0:
                    outdeg[prev] -= 1
                    if outdeg[prev] == 0:
                        state[prev] = -1
                        if prev == 0:
                            return "I lose"
                        queue.append(prev)
    if state[0] == 1:
        return "I win"
    if state[0] == -1:
        return "I lose"
    return "Deadlock"


def oracle(text):
    cases = parse_input(text)
    if not cases:
        return ""
    lines = [retrograde_outcome(f1, f2) for f1, f2 in cases]
    return "\n".join(lines) + "\n"


def check_oracle_asserts():
    assert oracle(SAMPLE_INPUT) == "I lose\nDeadlock\nI win\n"
    assert oracle("1\n1 1\n1 1\n1 1\n1 1\n") == "Deadlock\n"
    assert oracle("1\n1 1\n1 1\n2 1\n1 2\n") == "Deadlock\n"
    assert oracle("1\n3 2\n1 2\n2 3\n3 2\n1 2\n2 3\n") == "I lose\n"


def fmt_field(node_count, edges):
    out = [f"{node_count} {len(edges)}"]
    out.extend(f"{u} {v}" for u, v in edges)
    return "\n".join(out)


def fmt_cases(cases):
    out = [str(len(cases))]
    for (n1, e1), (n2, e2) in cases:
        out.append(fmt_field(n1, e1))
        out.append(fmt_field(n2, e2))
    return "\n".join(out) + "\n"


def chain_edges(n):
    return [(i, i + 1) for i in range(1, n)]


def cycle_edges(n):
    return [(i, i + 1) for i in range(1, n)] + [(n, 1)]


def complete_edges(n, self_loops=True):
    edges = []
    for u in range(1, n + 1):
        for v in range(1, n + 1):
            if self_loops or u != v:
                edges.append((u, v))
    return edges


def transitive_tournament(n):
    edges = []
    for u in range(1, n + 1):
        for v in range(u + 1, n + 1):
            edges.append((u, v))
    return edges


def pad_edges(edges, target_m, rng):
    out = list(edges)
    while len(out) < target_m:
        out.append(edges[rng.randrange(len(edges))])
    return out[:target_m]


def cycle_with_exits(exit_values):
    edges = [(1, 2), (2, 1)]
    next_id = 3
    for val in exit_values:
        if val == 0:
            sink = next_id
            next_id += 1
            edges.append((1, sink))
        else:
            start = next_id
            next_id += val + 1
            edges.append((1, start))
            for i in range(val):
                edges.append((start + i, start + i + 1))
    return next_id - 1, edges


def smith_multipass_field(depth):
    nodes = 2 * depth + 1
    edges = []
    for i in range(1, depth):
        edges.append((i, i + 1))
    edges.append((depth, depth + 1))
    for i in range(1, depth + 1):
        edges.append((i, depth + 1 + (i - 1)))
    edges.append((depth, nodes))
    for i in range(depth + 1, nodes):
        edges.append((i, i + 1))
    edges.append((nodes, 1))
    return nodes, edges


def make_random_field(rng, min_n=1, max_n=10, allow_self=True, allow_dup=True):
    n = rng.randint(min_n, max_n)
    mode = rng.randrange(6)
    if mode == 0:
        edges = []
        p = rng.choice([0.08, 0.15, 0.25, 0.45])
        for u in range(1, n + 1):
            for v in range(1, n + 1):
                if not allow_self and u == v:
                    continue
                if rng.random() < p:
                    edges.append((u, v))
        if not edges:
            u = rng.randint(1, n)
            v = u if (allow_self or n == 1) else (u % n) + 1
            edges.append((u, v))
    elif mode == 1:
        edges = []
        for u in range(1, n + 1):
            for v in range(u + 1, n + 1):
                if rng.random() < 0.4:
                    edges.append((u, v))
        if not edges:
            edges.append((1, 1 if n == 1 else 2))
    elif mode == 2:
        edges = chain_edges(n) if n > 1 else [(1, 1)]
        extra = rng.randint(0, max(1, n))
        for _ in range(extra):
            u = rng.randint(1, n)
            v = rng.randint(1, n)
            if allow_self or u != v:
                edges.append((u, v))
    elif mode == 3:
        k = rng.randint(1, n)
        edges = cycle_edges(k)
        for v in range(k + 1, n + 1):
            u = rng.randint(1, v - 1)
            edges.append((u, v))
    elif mode == 4:
        edges = [(1, rng.randint(1, n))]
        m = rng.randint(1, min(2 * n + 2, n * n))
        while len(edges) < m:
            u = rng.randint(1, n)
            v = rng.randint(1, n)
            if allow_self or u != v:
                edges.append((u, v))
    else:
        edges = []
        for _ in range(rng.randint(1, max(1, n * 2))):
            u = rng.randint(1, n)
            v = rng.randint(1, n)
            if allow_self or u != v:
                edges.append((u, v))
        if not edges:
            edges.append((1, 1))
    if allow_dup and len(edges) < 10 and rng.random() < 0.35:
        for _ in range(rng.randint(1, 3)):
            edges.append(edges[rng.randrange(len(edges))])
    return n, edges


def main():
    check_oracle_asserts()
    suite = Suite(
        "DECOY",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=1_200_000,
        max_output_bytes=400_000,
    )
    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "self_loops", fmt_cases([((1, [(1, 1)]), (1, [(1, 1)]))]))
    suite.add("02_tiny", "self_vs_step", fmt_cases([((1, [(1, 1)]), (2, [(1, 2)]))]))
    suite.add("02_tiny", "step_vs_self", fmt_cases([((2, [(1, 2)]), (1, [(1, 1)]))]))
    suite.add("02_tiny", "two_node_mix", fmt_cases([
        ((2, [(1, 2)]), (2, [(1, 2)])),
        ((2, [(1, 2)]), (2, [(2, 1)])),
        ((2, [(1, 1)]), (2, [(1, 2)])),
        ((2, [(1, 2), (2, 1)]), (2, [(1, 2), (2, 1)])),
    ]))
    suite.add("02_tiny", "disconnected_start", fmt_cases([
        ((3, [(2, 3)]), (3, [(2, 3)])),
        ((3, [(2, 3), (3, 2)]), (2, [(1, 2)])),
        ((2, [(2, 1)]), (2, [(2, 2)])),
    ]))

    rng_b = random.Random(101)
    suite.add("03_boundary", "n100_m1", fmt_cases([
        ((100, [(1, 100)]), (100, [(1, 100)])),
        ((100, [(1, 100)]), (100, [(100, 1)])),
        ((100, [(1, 1)]), (100, [(1, 100)])),
    ]))
    suite.add("03_boundary", "n1_m10000", fmt_cases([
        ((1, [(1, 1)] * 10000), (1, [(1, 1)] * 10000)),
        ((1, [(1, 1)] * 10000), (2, [(1, 2)] * 10000)),
    ]))
    suite.add("03_boundary", "word_boundaries", fmt_cases([
        ((63, chain_edges(63)), (63, chain_edges(63))),
        ((64, chain_edges(64)), (64, chain_edges(64))),
        ((65, chain_edges(65)), (65, chain_edges(65))),
        ((64, chain_edges(64)), (65, chain_edges(65))),
        ((64, [(1, 64), (64, 1)]), (65, [(1, 65), (65, 2)])),
        ((65, [(1, 65), (65, 1)]), (64, [(1, 64)])),
    ]))
    suite.add("03_boundary", "complete_self_and_noself", fmt_cases([
        ((100, complete_edges(100, True)), (100, complete_edges(100, False))),
        ((100, complete_edges(100, False)), (100, [(1, 2)])),
    ]))
    suite.add("03_boundary", "max_n_single_exit", fmt_cases([
        ((100, pad_edges(chain_edges(100), 10000, rng_b)), (100, chain_edges(99))),
    ]))

    suite.add("04_structured", "chains_and_cycles", fmt_cases([
        ((10, chain_edges(10)), (10, chain_edges(10))),
        ((10, chain_edges(10)), (11, chain_edges(11))),
        ((5, cycle_edges(5)), (5, cycle_edges(5))),
        ((2, cycle_edges(2)), (100, cycle_edges(100))),
        ((10, chain_edges(10) + [(10, 5)]), (10, chain_edges(10))),
    ]))
    bipartite = [(u, v) for u in range(1, 6) for v in range(6, 11)] + [(v, u) for v in range(6, 11) for u in range(1, 6)]
    star_out = [(1, v) for v in range(2, 101)]
    star_in = [(u, 1) for u in range(2, 101)]
    suite.add("04_structured", "bipartite_stars_tournaments", fmt_cases([
        ((10, bipartite), (10, star_out[:9])),
        ((100, star_out), (100, star_out)),
        ((100, star_out), (100, star_in)),
        ((50, transitive_tournament(50)), (50, transitive_tournament(50))),
        ((50, transitive_tournament(50)), (51, transitive_tournament(51))),
    ]))
    suite.add("04_structured", "cycle_exits_and_disconnected", fmt_cases([
        (cycle_with_exits([0, 1, 2, 3]), (5, chain_edges(5))),
        (cycle_with_exits([0, 1, 2, 3]), (4, chain_edges(4))),
        (cycle_with_exits([0, 2, 3]), (3, chain_edges(3))),
        (cycle_with_exits([0, 2, 3]), (2, chain_edges(2))),
        ((10, [(1, 2), (2, 1)] + [(i, i + 1) for i in range(3, 10)]), (2, [(1, 2)])),
    ]))

    c_miss99_n, c_miss99_e = cycle_with_exits(list(range(12)))
    c_has_n, c_has_e = cycle_with_exits([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12])
    suite.add("05_adversarial", "high_grundy_and_exits", fmt_cases([
        ((100, transitive_tournament(100)), (100, transitive_tournament(100))),
        ((100, transitive_tournament(100)), (99, transitive_tournament(99))),
        ((c_miss99_n, c_miss99_e), (13, chain_edges(13))),
        ((c_has_n, c_has_e), (13, chain_edges(13))),
        ((13, chain_edges(13)), (c_miss99_n, c_miss99_e)),
        ((13, chain_edges(13)), (c_has_n, c_has_e)),
    ]))
    cycle_tt_hit = [(1, 2), (2, 1)] + [(1, v) for v in range(3, 101)] + [
        (u, v) for u in range(3, 101) for v in range(u + 1, 101)
    ]
    cycle_tt_miss = [(1, 2), (2, 1)] + [(1, v) for v in range(4, 101)] + [
        (u, v) for u in range(3, 101) for v in range(u + 1, 101)
    ]
    suite.add("05_adversarial", "smith_round_99", fmt_cases([
        ((100, transitive_tournament(100)), (100, cycle_tt_hit)),
        ((100, transitive_tournament(100)), (100, cycle_tt_miss)),
        ((100, cycle_tt_hit), (100, transitive_tournament(100))),
        ((100, cycle_tt_miss), (100, transitive_tournament(100))),
        ((98, transitive_tournament(98)), (100, cycle_tt_hit)),
        ((98, transitive_tournament(98)), (100, cycle_tt_miss)),
        ((100, [(1, 100)] + [(i, i - 1) for i in range(100, 2, -1)]), (99, chain_edges(99))),
    ]))
    even_pass_edges = [(i, i + 1) for i in range(1, 100)] + [(i, i - 1) for i in range(2, 100, 2)]
    even_pass_edges_win = even_pass_edges + [(2, 100)]
    mp1_n, mp1_e = smith_multipass_field(25)
    mp2_n, mp2_e = smith_multipass_field(40)
    suite.add("05_adversarial", "multipass_convergence", fmt_cases([
        ((100, even_pass_edges), (100, even_pass_edges)),
        ((100, even_pass_edges_win), (100, even_pass_edges)),
        ((mp1_n, mp1_e), (mp1_n, mp1_e)),
        ((mp2_n, mp2_e), (100, chain_edges(100))),
    ]))
    trap_loopy = [(1, 2), (2, 1), (1, 3)] + [
        (u, v) for u in range(3, 101) for v in range(u + 1, 101)
    ]
    suite.add("05_adversarial", "early_stop_trap", fmt_cases([
        ((100, trap_loopy), (98, transitive_tournament(98))),
        ((100, trap_loopy), (97, transitive_tournament(97))),
        ((100, trap_loopy), (99, transitive_tournament(99))),
        ((98, transitive_tournament(98)), (100, trap_loopy)),
        ((97, transitive_tournament(97)), (100, trap_loopy)),
    ]))
    dense_one_sink = []
    for u in range(1, 100):
        for v in range(1, 101):
            if u != v:
                dense_one_sink.append((u, v))
    suite.add("05_adversarial", "dense_one_sink", fmt_cases([
        ((100, dense_one_sink), (2, [(1, 2)])),
        ((100, dense_one_sink), (1, [(1, 1)])),
    ]))
    hi_cycle_exit = [(1, 65), (65, 66), (66, 65), (65, 100), (66, 99), (99, 98)]
    suite.add("05_adversarial", "hi_word_interactions", fmt_cases([
        ((100, hi_cycle_exit), (3, chain_edges(3))),
        ((100, hi_cycle_exit), (2, chain_edges(2))),
        ((100, hi_cycle_exit), (100, hi_cycle_exit)),
        ((100, [(1, 64), (64, 65), (65, 66), (66, 64), (66, 100)]), (4, chain_edges(4))),
    ]))

    def make_random_block(rng, per_seed):
        cases = []
        for idx in range(per_seed):
            if idx % 20 == 0:
                max_n = 20
            else:
                max_n = 9
            allow_self = (idx % 3 != 0)
            allow_dup = (idx % 2 == 0)
            f1 = make_random_field(rng, 1, max_n, allow_self=allow_self, allow_dup=allow_dup)
            f2 = make_random_field(rng, 1, max_n, allow_self=(idx % 4 != 0), allow_dup=allow_dup)
            cases.append((f1, f2))
        return fmt_cases(cases)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        all_edges_2 = [(1, 1), (1, 2), (2, 1), (2, 2)]
        graphs_2 = []
        for mask in range(1, 1 << len(all_edges_2)):
            edges = [all_edges_2[b] for b in range(len(all_edges_2)) if (mask >> b) & 1]
            graphs_2.append((2, edges))
        pairs = []
        for g1 in graphs_2:
            for g2 in graphs_2:
                pairs.append((g1, g2))
        yield "all_n2_pairs", fmt_cases(pairs)
        all_edges_3 = [(u, v) for u in range(1, 4) for v in range(1, 4) if u != v]
        pairs_3 = []
        for mask in range(1, 1 << len(all_edges_3)):
            edges = [all_edges_3[b] for b in range(len(all_edges_3)) if (mask >> b) & 1]
            pairs_3.append(((3, edges), (2, [(1, 2)])))
            pairs_3.append(((3, edges), (2, [(1, 2), (2, 1)])))
            pairs_3.append(((3, edges), (3, [(1, 2), (2, 3)])))
        yield "all_n3_loopless_vs_refs", fmt_cases(pairs_3)

    suite.exhaustive_cases(make_exhaustive)

    rng_m = random.Random(2026)
    max_in_cases = []
    full_self = complete_edges(100, True)
    full_noself = pad_edges(complete_edges(100, False), 10000, rng_m)
    tt100 = pad_edges(transitive_tournament(100), 10000, rng_m)
    ch100 = pad_edges(chain_edges(100), 10000, rng_m)
    c99_hit = pad_edges(cycle_tt_hit, 10000, rng_m)
    c99_miss = pad_edges(cycle_tt_miss, 10000, rng_m)
    max_in_cases.extend([
        ((100, full_self), (100, full_self)),
        ((100, full_self), (100, tt100)),
        ((100, tt100), (100, tt100)),
        ((100, tt100), (100, ch100)),
        ((100, ch100), (100, c99_hit)),
        ((100, ch100), (100, c99_miss)),
        ((100, full_noself), (100, full_noself)),
        ((100, pad_edges(dense_one_sink, 10000, rng_m)), (100, tt100)),
        ((100, pad_edges(even_pass_edges, 10000, rng_m)), (100, ch100)),
        ((100, pad_edges(even_pass_edges_win, 10000, rng_m)), (100, tt100)),
    ])
    suite.add("08_max_input", "t10_full_m10000", fmt_cases(max_in_cases))

    rng_o = random.Random(3030)
    small_pool = [
        ((2, [(1, 2)]), (2, [(1, 2)])),
        ((2, [(1, 2), (2, 1)]), (2, [(1, 2)])),
        ((3, [(1, 2), (2, 3)]), (2, [(1, 2)])),
        ((1, [(1, 1)]), (1, [(1, 1)])),
        ((1, [(1, 1)]), (2, [(1, 2)])),
        ((3, [(1, 2), (2, 3)]), (3, [(1, 2), (2, 3)])),
    ]
    out_cases = [small_pool[i % len(small_pool)] for i in range(56000)]
    suite.add("09_max_output", "t56000_small", fmt_cases(out_cases))

    suite.add("10_format", "blank_lines_and_spaces",
              "  3  \n\n  2   1 \n 1 2 \n\n 2 1\n  1   2\n\n\n2 2\n1 2\n2 1\n2 1\n1 2\n\n3 2\n1 2\n2 3\n2 1\n1 2\n  \n",
              raw=True)
    suite.add("10_format", "crlf_line_endings",
              SAMPLE_INPUT.replace("\n", "\r\n"),
              raw=True)

    mixed_state = [
        ((100, tt100), (100, tt100)),
        ((1, [(1, 1)]), (1, [(1, 1)])),
        ((100, ch100), (100, c99_hit)),
        ((2, [(1, 2)]), (3, [(1, 2), (2, 3)])),
        ((100, ch100), (100, c99_miss)),
        ((100, full_self), (100, tt100)),
        ((2, [(1, 2)]), (2, [(1, 2)])),
    ]
    suite.add("11_state", "repeated_identical", fmt_cases([((100, transitive_tournament(100)), (100, transitive_tournament(100)))] * 5))
    suite.add("11_state", "mixed_sizes_and_outcomes", fmt_cases(mixed_state * 3))

    suite.add("12_numeric", "index_extremes", fmt_cases([
        ((100, [(1, 100), (100, 1)]), (100, [(1, 100)])),
        ((100, [(1, 64), (64, 65), (65, 100)]), (100, [(1, 65), (65, 100)])),
        ((100, [(1, 64), (64, 100)]), (100, [(1, 65), (65, 100)])),
        ((100, [(1, 64), (64, 64)]), (100, [(1, 65), (65, 65)])),
        ((100, [(1, 100)] * 10000), (100, [(1, 99)] * 10000)),
    ]))

    long_run_cases = []
    for _ in range(6):
        long_run_cases.append(((100, tt100), (100, tt100)))
        long_run_cases.append(((100, pad_edges(even_pass_edges_win, 10000, rng_m)), (100, c99_hit)))
        long_run_cases.append(((100, pad_edges(dense_one_sink, 10000, rng_m)), (100, ch100)))
    suite.add("13_long_run", "t18_worst_work", fmt_cases(long_run_cases))

    extreme_cases = [
        ((100, tt100), (100, c99_hit)),
        ((100, tt100), (100, c99_miss)),
        ((100, pad_edges(chain_edges(100), 10000, rng_m)), (100, pad_edges(transitive_tournament(100), 10000, rng_m))),
        ((100, full_noself), (100, pad_edges(dense_one_sink, 10000, rng_m))),
        ((100, pad_edges(trap_loopy, 10000, rng_m)), (100, pad_edges(chain_edges(99), 10000, rng_m))),
        ((100, pad_edges(trap_loopy, 10000, rng_m)), (100, pad_edges(chain_edges(98), 10000, rng_m))),
        ((100, full_self), (100, pad_edges(chain_edges(100), 10000, rng_m))),
        ((100, pad_edges(even_pass_edges, 10000, rng_m)), (100, pad_edges(even_pass_edges_win, 10000, rng_m))),
    ]
    suite.add("14_extreme", "combined_max_shapes", fmt_cases(extreme_cases))

    suite.add("15_envelope", "no_trailing_newline",
              SAMPLE_INPUT.rstrip("\n"), raw=True)
    suite.add("15_envelope", "leading_zeros_tabs_crlf",
              "0003\t\r\n002\t001\r\n001\t002  \r\n  \r\n002 001\r\n01 02\r\n"
              "002 002\r\n01 02\r\n02 01\r\n002 001\r\n01 02\r\n"
              "003 002\r\n01 02\r\n02 03\r\n002 001\r\n01 02",
              raw=True)
    suite.add("15_envelope", "single_line_tokens",
              " ".join(SAMPLE_INPUT.split()), raw=True)
    suite.add("15_envelope", "huge_single_line",
              " ".join(fmt_cases([((100, transitive_tournament(100)), (100, chain_edges(100)))]).split()),
              raw=True)

    suite.add("16_recursion", "max_chain_depth_100", fmt_cases([
        ((100, chain_edges(100)), (100, chain_edges(100))),
        ((100, chain_edges(100)), (99, chain_edges(99))),
        ((100, [(i, i + 1) for i in range(1, 100)] + [(100, 1)]), (100, chain_edges(100))),
    ]))

    suite.add("17_memory", "max_adjacency_graphs", fmt_cases([
        ((100, complete_edges(100, True)), (100, complete_edges(100, True))),
        ((100, pad_edges(complete_edges(100, False), 10000, rng_o)), (100, tt100)),
        ((100, tt100), (100, tt100)),
    ]))

    suite.skip(
        "18_precision",
        "The statement defines purely discrete directed graph games with integer node indices and exact string outputs, with no floating-point values or rounding.",
    )

    suite.add("19_collision", "duplicate_edge_flood", fmt_cases([
        ((100, [(1, 2)] * 10000), (100, [(1, 2)] * 10000)),
        ((100, [(1, 1)] * 10000), (100, [(1, 2)] * 10000)),
        ((100, [(1, 100)] * 5000 + [(100, 1)] * 5000), (100, [(1, 100)] * 10000)),
        ((100, [(1, v) for v in range(2, 101)] * 100), (100, [(v, 1) for v in range(2, 101)] * 100)),
    ]))

    suite.add("20_heuristic_trap", "cycle_and_reachability_traps", fmt_cases([
        ((3, [(1, 2), (2, 1), (1, 3)]), (2, [(1, 2)])),
        ((3, [(1, 2), (2, 1), (1, 3)]), (1, [(1, 1)])),
        ((3, [(1, 2), (2, 1), (2, 3)]), (1, [(1, 1)])),
        ((4, [(1, 2), (2, 1), (1, 3), (3, 4)]), (2, [(1, 2)])),
        ((4, [(1, 2), (2, 1), (1, 3), (3, 4)]), (3, [(1, 2), (2, 3)])),
        ((5, [(1, 2), (2, 1), (1, 3), (3, 4), (4, 5)]), (3, [(1, 2), (2, 3)])),
        ((2, [(1, 1), (1, 2)]), (2, [(1, 2)])),
        ((2, [(1, 1), (1, 2)]), (1, [(1, 1)])),
        ((4, [(1, 2), (3, 4), (4, 3)]), (2, [(1, 2)])),
        ((4, [(1, 2), (2, 1), (3, 4)]), (2, [(1, 2)])),
    ]))

    report = suite.write()
    print(f"wrote {report['case_count']} cases, {report['unique_inputs']} unique, "
          f"max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B, "
          f"seeds={report['random_seed_count']}")


if __name__ == "__main__":
    main()
