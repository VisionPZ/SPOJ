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

MOD = 1000000009
MAX_INPUT_BYTES = 989
MAX_OUTPUT_BYTES = 11


def parse_case(text):
    tokens = text.split()
    if not tokens:
        return None
    city_count = int(tokens[0])
    road_count = int(tokens[1])
    special_count = int(tokens[2])
    journey_length = int(tokens[3])
    edges = []
    idx = 4
    for _ in range(road_count):
        edges.append((int(tokens[idx]) - 1, int(tokens[idx + 1]) - 1))
        idx += 2
    return city_count, special_count, journey_length, edges


def format_case(city_count, special_count, journey_length, edges):
    lines = [f"{city_count} {len(edges)} {special_count} {journey_length}"]
    for u, v in edges:
        lines.append(f"{u + 1} {v + 1}")
    return "\n".join(lines) + "\n"


def complete_edges(city_count):
    return [(u, v) for u in range(city_count) for v in range(u + 1, city_count)]


def path_edges(city_count):
    return [(u, u + 1) for u in range(city_count - 1)]


def cycle_edges(city_count):
    return [(u, (u + 1) % city_count) for u in range(city_count)]


def star_edges(city_count, center=0):
    return [(center, u) for u in range(city_count) if u != center]


def random_graph_edges(rng, city_count, prob):
    edges = []
    for u in range(city_count):
        for v in range(u + 1, city_count):
            if rng.random() < prob:
                edges.append((u, v))
    return edges


def oracle_bitmask_dp(city_count, special_count, journey_length, edges):
    adj = [[] for _ in range(city_count)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    full_mask = (1 << special_count) - 1
    dp = [[0] * (full_mask + 1) for _ in range(city_count)]
    for city in range(city_count):
        init_mask = (1 << city) if city < special_count else 0
        dp[city][init_mask] = 1
    for _ in range(journey_length - 1):
        nxt = [[0] * (full_mask + 1) for _ in range(city_count)]
        for city in range(city_count):
            row = dp[city]
            for mask in range(full_mask + 1):
                ways = row[mask]
                if not ways:
                    continue
                for nb in adj[city]:
                    nmask = mask | (1 << nb) if nb < special_count else mask
                    nxt[nb][nmask] = (nxt[nb][nmask] + ways) % MOD
        dp = nxt
    return sum(dp[city][full_mask] for city in range(city_count)) % MOD


def berlekamp_massey(seq):
    cur = [1]
    old = [1]
    lf = 0
    step = 1
    prev_delta = 1
    for idx, val in enumerate(seq):
        delta = val
        for j in range(1, lf + 1):
            delta = (delta + cur[j] * seq[idx - j]) % MOD
        if delta == 0:
            step += 1
            continue
        temp = cur[:]
        coef = delta * pow(prev_delta, MOD - 2, MOD) % MOD
        if len(cur) < len(old) + step:
            cur.extend([0] * (len(old) + step - len(cur)))
        for j, o_val in enumerate(old):
            cur[j + step] = (cur[j + step] - coef * o_val) % MOD
        if 2 * lf <= idx:
            lf = idx + 1 - lf
            old = temp
            prev_delta = delta
            step = 1
        else:
            step += 1
    return [(-c) % MOD for c in cur[1 : lf + 1]]


def kitamasa_term(rec, init, target_idx):
    order = len(rec)
    if target_idx < len(init):
        return init[target_idx]
    if order == 0:
        return 0

    def combine(left, right):
        prod = [0] * (2 * order - 1)
        for i, lv in enumerate(left):
            if lv:
                for j, rv in enumerate(right):
                    prod[i + j] = (prod[i + j] + lv * rv) % MOD
        for i in range(len(prod) - 1, order - 1, -1):
            coef = prod[i]
            if coef:
                for j in range(order):
                    prod[i - 1 - j] = (prod[i - 1 - j] + coef * rec[j]) % MOD
        return prod[:order]

    res = [0] * order
    res[0] = 1
    base = [0] * order
    if order == 1:
        base[0] = rec[0]
    else:
        base[1] = 1
    exp = target_idx
    while exp > 0:
        if exp & 1:
            res = combine(res, base)
        exp >>= 1
        if exp:
            base = combine(base, base)
    total = 0
    for coef, val in zip(res, init):
        total = (total + coef * val) % MOD
    return total


def walks_via_bm_kitamasa(adj, active, steps):
    count = len(active)
    if count == 0:
        return 0
    if steps == 0:
        return count % MOD
    pos = {v: i for i, v in enumerate(active)}
    sub_adj = [[pos[nb] for nb in adj[v] if nb in pos] for v in active]
    sample_len = 2 * count
    vec = [1] * count
    seq = [count % MOD]
    for _ in range(sample_len - 1):
        nxt = [0] * count
        for u in range(count):
            acc = 0
            for w in sub_adj[u]:
                acc += vec[w]
            nxt[u] = acc % MOD
        vec = nxt
        seq.append(sum(vec) % MOD)
    if steps < len(seq):
        return seq[steps]
    rec = berlekamp_massey(seq)
    return kitamasa_term(rec, seq[: len(rec)], steps)


def oracle_bm_ie(city_count, special_count, journey_length, edges):
    adj = [[] for _ in range(city_count)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    steps = journey_length - 1
    total = 0
    for mask in range(1 << special_count):
        active = [v for v in range(city_count) if not (v < special_count and (mask >> v) & 1)]
        ways = walks_via_bm_kitamasa(adj, active, steps)
        if mask.bit_count() & 1:
            total = (total - ways) % MOD
        else:
            total = (total + ways) % MOD
    return total


def oracle(text):
    parsed = parse_case(text)
    if parsed is None:
        return ""
    city_count, special_count, journey_length, edges = parsed
    if journey_length <= 60:
        ans = oracle_bitmask_dp(city_count, special_count, journey_length, edges)
    else:
        ans = oracle_bm_ie(city_count, special_count, journey_length, edges)
    return f"{ans}\n"


def self_check():
    sample_edges = [(0, 1), (1, 2), (2, 0), (1, 3)]
    assert oracle_bitmask_dp(4, 2, 3, sample_edges) == 10
    assert oracle_bm_ie(4, 2, 3, sample_edges) == 10
    assert oracle_bitmask_dp(1, 1, 1, []) == 1
    assert oracle_bm_ie(1, 1, 1, []) == 1
    assert oracle_bitmask_dp(3, 2, 1, complete_edges(3)) == 0
    assert oracle_bm_ie(3, 2, 1, complete_edges(3)) == 0
    assert oracle_bm_ie(3, 1, 51148187, complete_edges(3)) == 1000000000
    assert oracle_bitmask_dp(5, 3, 12, path_edges(5)) == oracle_bm_ie(5, 3, 12, path_edges(5))
    assert oracle_bitmask_dp(6, 4, 15, complete_edges(6)) == oracle_bm_ie(6, 4, 15, complete_edges(6))


def main():
    self_check()
    suite = Suite(
        "IE2",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    sample = "4 4 2 3\n1 2\n2 3\n3 1\n2 4\n"
    suite.sample(sample)

    tiny_cases = [
        ("n1_m0_k1_d1", 1, 1, 1, []),
        ("n1_m0_k1_d2", 1, 1, 2, []),
        ("n1_m0_k1_dmax", 1, 1, 1000000000, []),
        ("n2_m0_k1_d1", 2, 1, 1, []),
        ("n2_m0_k1_d2", 2, 1, 2, []),
        ("n2_m0_k2_d1", 2, 2, 1, []),
        ("n2_m1_k1_d2", 2, 1, 2, [(0, 1)]),
        ("n2_m1_k2_d2", 2, 2, 2, [(0, 1)]),
        ("n2_m1_k2_d3", 2, 2, 3, [(0, 1)]),
    ]
    for label, n, k, d, edges in tiny_cases:
        suite.add("02_tiny", label, format_case(n, k, d, edges))

    boundary_cases = [
        ("n20_m0_k1_d1", 20, 1, 1, []),
        ("n20_m0_k7_d1", 20, 7, 1, []),
        ("n20_m0_k7_dmax", 20, 7, 1000000000, []),
        ("k7_d6_below_min", 7, 7, 6, complete_edges(7)),
        ("k7_d7_exact_min", 7, 7, 7, complete_edges(7)),
        ("k7_dmax_complete", 7, 7, 1000000000, complete_edges(7)),
        ("k20_k1_dmax", 20, 1, 1000000000, complete_edges(20)),
        ("k20_k7_d1", 20, 7, 1, complete_edges(20)),
        ("k20_k7_d2", 20, 7, 2, complete_edges(20)),
    ]
    for label, n, k, d, edges in boundary_cases:
        suite.add("03_boundary", label, format_case(n, k, d, edges))

    two_k10 = [(u, v) for u in range(10) for v in range(u + 1, 10)] + [
        (u, v) for u in range(10, 20) for v in range(u + 1, 20)
    ]
    bip_10_10 = [(u, v) for u in range(10) for v in range(10, 20)]
    structured_cases = [
        ("path20_k7_d20", 20, 7, 20, path_edges(20)),
        ("path20_k7_dmax", 20, 7, 1000000000, path_edges(20)),
        ("cycle20_even_dmax", 20, 7, 999999999, cycle_edges(20)),
        ("cycle19_odd_dmax", 19, 7, 1000000000, cycle_edges(19)),
        ("star20_center_special", 20, 7, 1000000000, star_edges(20, 0)),
        ("star20_center_plain", 20, 7, 1000000000, star_edges(20, 19)),
        ("bipartite_10_10", 20, 7, 1000000000, bip_10_10),
        ("disjoint_two_k10_same", 20, 7, 1000000000, two_k10),
        ("barbell_two_k10", 20, 7, 1000000000, two_k10 + [(9, 10)]),
    ]
    for label, n, k, d, edges in structured_cases:
        suite.add("04_structured", label, format_case(n, k, d, edges))

    almost_k20 = [(u, v) for u, v in complete_edges(20) if not (u == 0 and v == 1)]
    split_two_k10 = [(u, v) for u in range(10) for v in range(u + 1, 10)] + [
        (u, v) for u in range(10, 20) for v in range(u + 1, 20)
    ]
    isolated_special = [(u, v) for u in range(1, 20) for v in range(u + 1, 20)]
    adversarial_cases = [
        ("k20_d_all_29_bits", 20, 7, 536870912, complete_edges(20)),
        ("k20_d_max_minus_1", 20, 7, 999999999, complete_edges(20)),
        ("almost_k20_missing_01", 20, 7, 1000000000, almost_k20),
        ("isolated_special_d2", 20, 7, 2, isolated_special),
        ("isolated_special_dmax", 20, 7, 1000000000, isolated_special),
        ("bipartite_split_k6", 20, 6, 13, [(u, v) for u in range(3) for v in range(3, 6)] + [(u, v) for u in range(6, 10) for v in range(10, 20)]),
        ("disjoint_split_k7", 20, 7, 1000000000, [(u, v) for u in range(4) for v in range(4, 10)] + [(u, v) for u in range(10, 20) for v in range(u + 1, 20)]),
        ("chain_with_chord", 20, 7, 987654321, path_edges(20) + [(0, 19), (2, 17), (5, 14)]),
    ]
    for label, n, k, d, edges in adversarial_cases:
        suite.add("05_adversarial", label, format_case(n, k, d, edges))

    for seed in range(32):
        rng = random.Random(20260000 + seed * 7919)
        if seed < 12:
            n = rng.randint(1, 10)
            k = rng.randint(1, min(n, 7))
            d = rng.randint(1, 40)
            prob = rng.uniform(0.15, 0.9)
        elif seed < 24:
            n = rng.randint(6, 20)
            k = rng.randint(1, min(n, 7))
            d = rng.randint(61, 10000)
            prob = rng.uniform(0.1, 0.85)
        else:
            n = rng.randint(13, 20)
            k = rng.randint(5, min(n, 7))
            d = rng.randint(100000, 1000000000)
            prob = rng.uniform(0.25, 0.95)
        edges = random_graph_edges(rng, n, prob)
        rng.shuffle(edges)
        edges = [(v, u) if rng.random() < 0.5 else (u, v) for u, v in edges]
        suite.add("06_random", f"s{seed:02d}", format_case(n, k, d, edges), seed=seed)

    def make_exhaustive():
        all_pairs = [(0, 1), (0, 2), (1, 2)]
        for mask in range(8):
            edges = [all_pairs[i] for i in range(3) if (mask >> i) & 1]
            yield (f"n3_m{mask}_k2_d4", format_case(3, 2, 4, edges))

    suite.exhaustive_cases(make_exhaustive)

    max_in_edges = complete_edges(20)
    suite.add("08_max_input", "k20_max_bytes", format_case(20, 7, 1000000000, max_in_edges))

    suite.add("09_max_output", "k3_ten_digit_mod", format_case(3, 1, 51148187, complete_edges(3)))

    suite.add(
        "10_format",
        "blank_lines_and_spaces",
        "\n  4   4   2   3  \n\n 1  2 \n\n2  3\n   3  1\n2  4  \n\n",
        raw=True,
        expected="10\n",
    )

    suite.add("11_state", "sample_reordered", "4 4 2 3\n2 4\n3 1\n2 3\n1 2\n")
    suite.add("11_state", "sample_relabeled_plain", "4 4 2 3\n1 2\n2 4\n4 1\n2 3\n")

    numeric_cases = [
        ("k20_k7_d25_large_raw", 20, 7, 25, complete_edges(20)),
        ("k20_k7_d_pow2_29_plus_1", 20, 7, (1 << 29) + 1, complete_edges(20)),
        ("k3_k1_adjacent_to_max", 3, 1, 51148188, complete_edges(3)),
        ("k20_k7_d_1e9_minus_7", 20, 7, 999999993, complete_edges(20)),
    ]
    for label, n, k, d, edges in numeric_cases:
        suite.add("12_numeric", label, format_case(n, k, d, edges))

    rng_lr = random.Random(20269991)
    dense_edges = random_graph_edges(rng_lr, 20, 0.92)
    shuffled_k20 = complete_edges(20)
    rng_lr.shuffle(shuffled_k20)
    suite.add("13_long_run", "k20_k7_prime_near_1e9", format_case(20, 7, 999999937, complete_edges(20)))
    suite.add("13_long_run", "k20_k7_shuffled_1e9", format_case(20, 7, 999999991, shuffled_k20))
    suite.add("13_long_run", "dense20_k7_1e9", format_case(20, 7, 1000000000, dense_edges))

    rev_k20 = [(v, u) for u, v in reversed(complete_edges(20))]
    suite.add("14_extreme", "k20_m190_k7_1e9_rev", format_case(20, 7, 1000000000, rev_k20))
    suite.add("14_extreme", "k20_m190_k7_999999998", format_case(20, 7, 999999998, rev_k20))

    suite.add("15_envelope", "no_trailing_newline", "4 4 2 3\n1 2\n2 3\n3 1\n2 4", raw=True, expected="10\n")
    suite.add("15_envelope", "crlf", "4 4 2 3\r\n1 2\r\n2 3\r\n3 1\r\n2 4\r\n", raw=True, expected="10\n")
    suite.add("15_envelope", "tabs_and_trailing_spaces", "4\t4\t2\t3   \n1\t2 \n2\t3\t\n3\t1 \n2\t4", raw=True, expected="10\n")
    suite.add("15_envelope", "leading_zeros", "004 004 002 003\n01 02\n02 03\n03 01\n02 04\n", raw=True, expected="10\n")
    suite.add("15_envelope", "mixed_blank_crlf_no_eof_nl", "\r\n  4\t4 2\t3\r\n\r\n1 2\r\n\t2\t3\r\n3 1\r\n2 4  ", raw=True, expected="10\n")

    suite.skip(
        "16_recursion",
        "The graph has at most n=20 cities and the solution uses purely iterative loops with no recursion, so stack overflow is impossible.",
    )

    suite.add("17_memory", "max_adj_and_subsets", format_case(20, 7, 987654321, complete_edges(20)))

    suite.skip(
        "18_precision",
        "All inputs, transition counts, and the modulo 10^9+9 answer are exact integers with no floating-point arithmetic or rounding specified.",
    )

    suite.skip(
        "19_collision",
        "The graph has at most 20 vertices indexed directly in fixed 20x20 arrays with no hash tables or dynamic key containers.",
    )

    suite.add("20_heuristic_trap", "star_revisit_center_required", format_case(5, 3, 5, star_edges(5, 4)))
    suite.add("20_heuristic_trap", "start_end_outside_specials", format_case(4, 2, 4, [(0, 1), (1, 2), (2, 3)]))

    suite.write()
    print(f"wrote {len(suite.cases)} cases")


if __name__ == "__main__":
    main()
