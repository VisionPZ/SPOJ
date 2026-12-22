#!/usr/bin/env python3
"""Hard-case level-2 generator and exact/reference oracle for SPOJ SANTA2."""
from __future__ import annotations

import itertools
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def parse_case(text: str):
    tokens = text.split()
    it = iter(tokens)
    h = int(next(it))
    r = int(next(it))
    houses = [(int(next(it)), int(next(it))) for _ in range(h)]
    adj_set = [set() for _ in range(h)]
    for _ in range(r):
        a = int(next(it)) - 1
        b = int(next(it)) - 1
        if a != b:
            adj_set[a].add(b)
            adj_set[b].add(a)
    adj = [sorted(s) for s in adj_set]
    ms = int(next(it))
    fs = int(next(it))
    return h, houses, adj, ms, fs


def oracle_fraction(text: str) -> str:
    h, houses, adj, ms, fs = parse_case(text)
    cur = {(ms, 0): Fraction(1)}
    for total_left in range(ms + fs, 0, -1):
        nxt: dict[tuple[int, int], Fraction] = {}
        min_m = max(0, total_left - fs)
        max_m = min(ms, total_left)
        for m in range(min_m, max_m + 1):
            f = total_left - m
            arrived = [Fraction(0)] * h
            for u in range(h):
                p = cur.get((m, u), Fraction(0))
                if not p:
                    continue
                nbrs = adj[u]
                weights = [houses[v][0] * m + houses[v][1] * f for v in nbrs]
                total_w = sum(weights)
                if total_w == 0:
                    share = p / len(nbrs)
                    for v in nbrs:
                        arrived[v] += share
                else:
                    for v, w in zip(nbrs, weights):
                        if w:
                            arrived[v] += p * Fraction(w, total_w)
            p_male = Fraction(m, total_left)
            p_female = Fraction(f, total_left)
            for v in range(h):
                val = arrived[v]
                if not val:
                    continue
                if m > 0:
                    nxt[(m - 1, v)] = nxt.get((m - 1, v), Fraction(0)) + val * p_male
                if f > 0:
                    nxt[(m, v)] = nxt.get((m, v), Fraction(0)) + val * p_female
        cur = nxt
    lines = []
    for u in range(h):
        val = float(cur.get((0, u), Fraction(0)))
        lines.append(f"{val:.6f}")
    return "\n".join(lines) + "\n"


def oracle_float(text: str) -> str:
    h, houses, adj, ms, fs = parse_case(text)
    males = [mf[0] for mf in houses]
    females = [mf[1] for mf in houses]
    sum_m = [sum(males[v] for v in adj[u]) for u in range(h)]
    sum_f = [sum(females[v] for v in adj[u]) for u in range(h)]
    deg = [len(adj[u]) for u in range(h)]
    inv_deg = [1.0 / d if d > 0 else 0.0 for d in deg]

    cur = [[0.0] * h for _ in range(ms + 1)]
    cur[ms][0] = 1.0
    for total_left in range(ms + fs, 0, -1):
        nxt = [[0.0] * h for _ in range(ms + 1)]
        min_m = max(0, total_left - fs)
        max_m = min(ms, total_left)
        denom = float(total_left)
        for m in range(min_m, max_m + 1):
            f = total_left - m
            arrived = [0.0] * h
            row = cur[m]
            for u in range(h):
                p = row[u]
                if p == 0.0:
                    continue
                d = deg[u]
                if d == 0:
                    continue
                tw = sum_m[u] * m + sum_f[u] * f
                if tw == 0:
                    share = p * inv_deg[u]
                    for v in adj[u]:
                        arrived[v] += share
                else:
                    scale = p / float(tw)
                    for v in adj[u]:
                        w = males[v] * m + females[v] * f
                        if w > 0:
                            arrived[v] += scale * float(w)
            if m > 0:
                pm = float(m) / denom
                dst = nxt[m - 1]
                for v in range(h):
                    dst[v] += arrived[v] * pm
            if f > 0:
                pf = float(f) / denom
                dst = nxt[m]
                for v in range(h):
                    dst[v] += arrived[v] * pf
        cur = nxt

    return "\n".join(f"{cur[0][u]:.6f}" for u in range(h)) + "\n"


def oracle(text: str) -> str:
    h, houses, adj, ms, fs = parse_case(text)
    if h <= 8 and ms + fs <= 8:
        exact_out = oracle_fraction(text)
        float_out = oracle_float(text)
        if exact_out != float_out:
            raise AssertionError(f"float vs exact mismatch:\nEXACT:\n{exact_out}\nFLOAT:\n{float_out}")
        return exact_out
    return oracle_float(text)


def fmt_case(houses, edges, ms, fs) -> str:
    lines = [f"{len(houses)} {len(edges)}"]
    for m, f in houses:
        lines.append(f"{m} {f}")
    for a, b in edges:
        lines.append(f"{a} {b}")
    lines.append(f"{ms} {fs}")
    return "\n".join(lines) + "\n"


def complete_edges(h: int):
    return [(i, j) for i in range(1, h + 1) for j in range(i + 1, h + 1)]


def path_edges(h: int):
    return [(i, i + 1) for i in range(1, h)]


def cycle_edges(h: int):
    return [(i, i + 1) for i in range(1, h)] + [(h, 1)]


def star_edges(h: int):
    return [(1, i) for i in range(2, h + 1)]


def make_random_case(rng, _per_seed=None) -> str:
    h = rng.randint(2, 50)
    # Guarantee house 1 has at least one neighbor, and keep connected components
    # so every reachable house has degree >= 1.
    houses = []
    mode = rng.randint(0, 4)
    for _ in range(h):
        if mode == 0:
            houses.append((rng.randint(0, 10), rng.randint(0, 10)))
        elif mode == 1:
            houses.append((rng.choice([0, 0, 1, 10]), rng.choice([0, 0, 1, 10])))
        elif mode == 2:
            houses.append((rng.randint(0, 10), 0))
        elif mode == 3:
            houses.append((0, rng.randint(0, 10)))
        else:
            houses.append((0, 0) if rng.random() < 0.4 else (rng.randint(0, 10), rng.randint(0, 10)))

    edge_set = set()
    # Always build a spanning tree on a connected subset containing house 1
    connected_n = h if rng.random() < 0.7 else rng.randint(2, h)
    for v in range(2, connected_n + 1):
        u = rng.randint(1, v - 1)
        edge_set.add((u, v))
    # Optionally add extra random edges among all vertices (or just connected part)
    max_possible = h * (h - 1) // 2
    target_density = rng.choice([0.05, 0.2, 0.5, 0.8])
    pool_limit = h if rng.random() < 0.5 else connected_n
    if pool_limit >= 2:
        cand = [(i, j) for i in range(1, pool_limit + 1) for j in range(i + 1, pool_limit + 1)
                if (i, j) not in edge_set]
        rng.shuffle(cand)
        extra = min(len(cand), int(max_possible * target_density * rng.random()))
        for e in cand[:extra]:
            edge_set.add(e)
    edges = sorted(edge_set)
    # Give every edge endpoint random ordering
    oriented = [(b, a) if rng.random() < 0.5 else (a, b) for a, b in edges]
    rng.shuffle(oriented)
    ms = rng.choice([0, 1, rng.randint(0, 50), 50])
    fs = rng.choice([0, 1, rng.randint(0, 50), 50])
    return fmt_case(houses, oriented, ms, fs)


def main():
    max_houses_max = [(10, 10) for _ in range(50)]
    max_edges_full = complete_edges(50)
    max_input_sample = fmt_case(max_houses_max, max_edges_full, 50, 50)
    max_in_bytes = len(max_input_sample.encode("utf-8"))
    max_out_bytes = 50 * 9

    suite = Suite(
        "SANTA2",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=max_in_bytes,
        max_output_bytes=max_out_bytes,
    )

    sample = (
        "4 3\n"
        "1 2\n"
        "2 1\n"
        "1 1\n"
        "4 0\n"
        "1 2\n"
        "2 4\n"
        "3 1\n"
        "1 1\n"
    )
    suite.sample(sample)

    # 02_tiny
    suite.add("02_tiny", "zero_gifts", fmt_case([(1, 2), (3, 4)], [(1, 2)], 0, 0))
    suite.add("02_tiny", "one_male", fmt_case([(0, 0), (1, 0)], [(1, 2)], 1, 0))
    suite.add("02_tiny", "one_female", fmt_case([(0, 0), (0, 1)], [(1, 2)], 0, 1))
    suite.add("02_tiny", "two_nodes_all_zero", fmt_case([(0, 0), (0, 0)], [(1, 2)], 5, 5))
    suite.add("02_tiny", "tri_equal", fmt_case([(1, 1), (1, 1), (1, 1)], [(1, 2), (2, 3), (3, 1)], 2, 2))

    # 03_boundary
    suite.add("03_boundary", "max_h_zero_gifts", fmt_case([(10, 10)] * 50, max_edges_full, 0, 0))
    suite.add("03_boundary", "max_h_one_edge", fmt_case([(10, 0)] + [(0, 10)] * 49, [(1, 2)], 50, 50))
    suite.add("03_boundary", "all_zero_houses_max", fmt_case([(0, 0)] * 50, max_edges_full, 50, 50))
    suite.add("03_boundary", "male_only_max", fmt_case([(i % 11, 10 - (i % 11)) for i in range(50)], cycle_edges(50), 50, 0))
    suite.add("03_boundary", "female_only_max", fmt_case([(i % 11, 10 - (i % 11)) for i in range(50)], cycle_edges(50), 0, 50))
    suite.add("03_boundary", "single_male_all_female_nbr", fmt_case([(0, 10), (0, 10), (0, 10)], [(1, 2), (1, 3)], 1, 0))

    # 04_structured
    suite.add("04_structured", "star_50", fmt_case([(i % 11, (i * 3) % 11) for i in range(50)], star_edges(50), 25, 25))
    suite.add("04_structured", "path_50_even", fmt_case([(1 + i % 5, 1 + (i * 2) % 5) for i in range(50)], path_edges(50), 20, 20))
    suite.add("04_structured", "path_50_odd", fmt_case([(1 + i % 5, 1 + (i * 2) % 5) for i in range(50)], path_edges(50), 21, 20))
    suite.add("04_structured", "cycle_even_50", fmt_case([(i % 3, 2 - i % 3) for i in range(50)], cycle_edges(50), 30, 20))
    suite.add("04_structured", "cycle_odd_49", fmt_case([(i % 3, 2 - i % 3) for i in range(49)], cycle_edges(49), 25, 24))
    barbell_edges = complete_edges(25) + [(25, 26)] + [(i, j) for i in range(26, 51) for j in range(i + 1, 51)]
    suite.add("04_structured", "barbell_50", fmt_case([(1, 9)] * 25 + [(9, 1)] * 25, barbell_edges, 50, 50))

    # 05_adversarial
    adv_houses = [(10, 0) if i % 2 == 0 else (0, 10) for i in range(50)]
    suite.add("05_adversarial", "alternating_gender_k50", fmt_case(adv_houses, max_edges_full, 50, 50))
    sparse_zero_houses = [(0, 0)] * 25 + [(10, 0)] * 12 + [(0, 10)] * 13
    suite.add("05_adversarial", "half_zero_weight_k50", fmt_case(sparse_zero_houses, max_edges_full, 50, 50))
    # Bridge to a clique with fallback zeroes
    bridge_houses = [(0, 0), (0, 0), (10, 1), (1, 10), (0, 0), (5, 5)]
    bridge_edges = [(1, 2), (2, 3), (3, 4), (3, 5), (4, 5), (5, 6), (6, 3)]
    suite.add("05_adversarial", "zero_fallback_bridge", fmt_case(bridge_houses, bridge_edges, 10, 10))
    # All neighbors zero on male-only, nonzero on female-only
    flip_houses = [(0, 10), (10, 0), (0, 10), (0, 0), (10, 0)]
    flip_edges = [(1, 2), (1, 3), (2, 4), (3, 5), (4, 5)]
    suite.add("05_adversarial", "asymmetric_fallback", fmt_case(flip_houses, flip_edges, 4, 4))

    # 06_random (32 seeds)
    suite.random_cases(make_random_case, seeds=32, per_seed=1)

    # 07_exhaustive (all small 2-house (m1,f1,m2,f2) in {0,1}^4 for ms=1, fs=1)
    def make_exhaustive():
        for bits in itertools.product((0, 1), repeat=4):
            m1, f1, m2, f2 = bits
            label = f"h2_{m1}{f1}_{m2}{f2}"
            yield label, fmt_case([(m1, f1), (m2, f2)], [(1, 2)], 1, 1)
        # Also all 3-house path gift splits with ms+fs=2
        for ms, fs in ((2, 0), (1, 1), (0, 2)):
            yield f"p3_{ms}_{fs}", fmt_case([(1, 0), (0, 1), (1, 1)], [(1, 2), (2, 3)], ms, fs)

    suite.exhaustive_cases(make_exhaustive)

    # 08_max_input
    suite.add("08_max_input", "k50_max", max_input_sample)

    # 09_max_output
    max_out_houses = [(1 + (i % 10), 10 - (i % 10)) for i in range(50)]
    suite.add("09_max_output", "k50_varied_max_out", fmt_case(max_out_houses, max_edges_full, 50, 50))

    # 10_format
    fmt_text = (
        "\n"
        "  4   3  \n"
        "\n"
        "  1   2\n"
        "2   1  \n"
        "1 1\n"
        "4   0\n"
        "\n"
        "1   2\n"
        "  2 4\n"
        "3   1\n"
        "\n"
        "  1   1  \n"
        "\n"
    )
    suite.add("10_format", "blank_and_spaces", fmt_text)

    # 11_state (disconnected components + full zero-clearing across DP layers)
    disc_houses = [(10, 0), (0, 10), (5, 5), (0, 0), (10, 10), (3, 7)]
    disc_edges = [(1, 2), (2, 3), (4, 5), (5, 6), (4, 6)]
    suite.add("11_state", "disconnected_components", fmt_case(disc_houses, disc_edges, 30, 30))
    suite.add("11_state", "all_odd_even_mix", fmt_case([(i % 7, (i * 5) % 9) for i in range(50)], cycle_edges(50), 49, 47))

    # 12_numeric
    num_houses = [(10, 10)] + [(0, 0)] * 47 + [(10, 10), (0, 1)]
    suite.add("12_numeric", "extreme_weight_ratio", fmt_case(num_houses, star_edges(50), 50, 50))
    suite.add("12_numeric", "tiny_vs_huge_nbr", fmt_case([(0, 0), (1, 0)] + [(10, 10)] * 48, star_edges(50), 50, 0))

    # 13_long_run
    long_houses = [((i * 7 + 3) % 11, (i * 5 + 1) % 11) for i in range(50)]
    suite.add("13_long_run", "full_k50_100steps", fmt_case(long_houses, max_edges_full, 50, 50))

    # 14_extreme
    ext_houses = [(10, 10) if i % 3 != 0 else (10, 9) for i in range(50)]
    suite.add("14_extreme", "all_max_asym", fmt_case(ext_houses, max_edges_full, 50, 50))

    # 15_envelope
    crlf_case = (
        "4\t3\r\n"
        "01\t02  \r\n"
        "02\t01\r\n"
        "01 01\r\n"
        "04\t00\r\n"
        "01 02\r\n"
        "02 04\r\n"
        "03 01\r\n"
        "01\t01"
    )
    suite.add("15_envelope", "crlf_tabs_leading_zeros_eof", crlf_case, expected=oracle(sample), raw=True)

    # 16_recursion (deepest chain P_50)
    suite.add("16_recursion", "path_50_full_100steps", fmt_case([(10, 1) if i < 25 else (1, 10) for i in range(50)], path_edges(50), 50, 50))

    # 17_memory (full state table populated)
    mem_houses = [(10 - (i % 11), i % 11) for i in range(50)]
    suite.add("17_memory", "full_dp_k50", fmt_case(mem_houses, max_edges_full, 50, 50))

    # 18_precision (100-step chain with tiny tails and exact dyadic/ratio check)
    prec_houses = [(1, 0), (1, 10)] + [(10, 10)] * 47 + [(1, 0)]
    suite.add("18_precision", "long_chain_tiny_prob", fmt_case(prec_houses, path_edges(50), 50, 50))
    suite.add("18_precision", "exact_fraction_3step", fmt_case([(1, 1), (3, 1), (1, 3), (0, 2)], [(1, 2), (1, 3), (2, 4), (3, 4)], 2, 1))

    # 19_collision
    suite.skip(
        "19_collision",
        "SANTA2 indexes fixed dense arrays by house 1..H and gift counts m,f without any hash table or key map",
    )

    # 20_heuristic_trap
    trap_houses = [(1, 1), (10, 0), (0, 10), (0, 0)]
    trap_edges = [(1, 2), (1, 3), (2, 4), (3, 4)]
    suite.add("20_heuristic_trap", "gender_ratio_overrides_total_pop", fmt_case(trap_houses, trap_edges, 0, 5))
    trap_houses2 = [(1, 1), (10, 10), (1, 0), (0, 1)]
    trap_edges2 = [(1, 2), (1, 3), (2, 3), (3, 4)]
    suite.add("20_heuristic_trap", "fallback_after_exhaustion", fmt_case(trap_houses2, trap_edges2, 1, 5))

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B")


if __name__ == "__main__":
    main()
