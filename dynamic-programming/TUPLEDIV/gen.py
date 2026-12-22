#!/usr/bin/env python3
from collections import deque
import os
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_N = 10000
MAX_M = 10
MAX_T = 50
MAX_V = 10000
MAX_INPUT_BYTES = 3 + MAX_T * (9 + 50 + MAX_N * 60)
MAX_OUTPUT_BYTES = MAX_T * (MAX_M * 8 + MAX_M)

SAMPLE_INPUT = """2
4 2
2 1
3 2
2 1
2 2
1 1
4 3
1 1 2
8 7 1
8 7 2
8 7 4
8 2 3
"""

SAMPLE_EXPECTED = "5 2\n8 7 7\n"


def parse_input(text):
    tokens = text.split()
    pos = 0
    t = int(tokens[pos])
    pos += 1
    cases = []
    for _ in range(t):
        n = int(tokens[pos])
        m = int(tokens[pos + 1])
        pos += 2
        demand = [int(tokens[pos + j]) for j in range(m)]
        pos += m
        rows = []
        for _ in range(n):
            rows.append([int(tokens[pos + j]) for j in range(m)])
            pos += m
        cases.append((n, m, demand, rows))
    if pos != len(tokens):
        raise ValueError(f"trailing tokens: {len(tokens) - pos}")
    return cases


def format_cases(cases):
    parts = [str(len(cases))]
    for n, m, demand, rows in cases:
        parts.append(f"{n} {m}")
        parts.append(" ".join(str(x) for x in demand))
        for row in rows:
            parts.append(" ".join(str(x) for x in row))
    return "\n".join(parts) + "\n"


def solve_brute(n, m, demand, rows):
    rem = list(demand)
    cur = [0] * m
    best = [-1] * m

    def dfs(idx, left):
        if idx == n:
            for j in range(m):
                if cur[j] != best[j]:
                    if cur[j] > best[j]:
                        best[:] = cur
                    break
            return
        if left < n - idx:
            dfs(idx + 1, left)
        row = rows[idx]
        for j in range(m):
            if rem[j] > 0:
                rem[j] -= 1
                cur[j] += row[j]
                dfs(idx + 1, left - 1)
                cur[j] -= row[j]
                rem[j] += 1

    dfs(0, sum(demand))
    return best


def solve_mcmf_bigint(n, m, demand, rows):
    total_demand = sum(demand)
    if total_demand == 0:
        return [0] * m
    base = (MAX_V + 1) * n + 1
    weights = [base ** (m - 1 - j) for j in range(m)]
    src = 0
    sink = 1 + n + m
    vcount = sink + 1
    adj = [[] for _ in range(vcount)]

    def add_edge(u, v, cap, cost):
        adj[u].append([v, cap, cost, len(adj[v])])
        adj[v].append([u, 0, -cost, len(adj[u]) - 1])

    for i in range(n):
        add_edge(src, 1 + i, 1, 0)
        row = rows[i]
        for j in range(m):
            if demand[j] > 0:
                add_edge(1 + i, 1 + n + j, 1, -row[j] * weights[j])
    for j in range(m):
        if demand[j] > 0:
            add_edge(1 + n + j, sink, demand[j], 0)
    inf = base ** (m + 1)
    for _ in range(total_demand):
        dist = [inf] * vcount
        in_q = [False] * vcount
        prev_v = [-1] * vcount
        prev_e = [-1] * vcount
        dist[src] = 0
        q = deque([src])
        in_q[src] = True
        while q:
            u = q.popleft()
            in_q[u] = False
            du = dist[u]
            for ei, e in enumerate(adj[u]):
                if e[1] > 0 and du + e[2] < dist[e[0]]:
                    dist[e[0]] = du + e[2]
                    prev_v[e[0]] = u
                    prev_e[e[0]] = ei
                    if not in_q[e[0]]:
                        q.append(e[0])
                        in_q[e[0]] = True
        v = sink
        while v != src:
            u = prev_v[v]
            ei = prev_e[v]
            e = adj[u][ei]
            e[1] -= 1
            adj[v][e[3]][1] += 1
            v = u
    scores = [0] * m
    for i in range(n):
        for e in adj[1 + i]:
            if 1 + n <= e[0] < sink and e[1] == 0:
                j = e[0] - (1 + n)
                scores[j] += rows[i][j]
    return scores


def oracle_mcmf(text):
    cases = parse_input(text)
    out = []
    for n, m, demand, rows in cases:
        out.append(" ".join(str(x) for x in solve_mcmf_bigint(n, m, demand, rows)))
    return "\n".join(out) + "\n"


def format_scores(rows):
    return "\n".join(" ".join(str(x) for x in r) for r in rows) + "\n"


def make_uniform_block(n, m, demand, val):
    line = " ".join([str(val)] * m)
    head = f"{n} {m}\n" + " ".join(str(x) for x in demand) + "\n"
    body = "\n".join([line] * n) + "\n"
    return head + body


def make_repeated_max_input(t, n, m, demand, val):
    one = make_uniform_block(n, m, demand, val)
    text = f"{t}\n" + one * t
    exp = format_scores([[d * val for d in demand] for _ in range(t)])
    return text, exp


def make_forced_block_case(n, m, block_size, hi_vals, lo_val):
    demand = [block_size] * m
    lines = [f"{n} {m}", " ".join(str(x) for x in demand)]
    for b in range(m):
        hi = hi_vals[b]
        row = []
        for j in range(m):
            if j == b:
                row.append(str(hi))
            elif j < b:
                row.append(str(lo_val))
            else:
                row.append(str(hi))
        line = " ".join(row)
        lines.extend([line] * block_size)
    rem = n - m * block_size
    if rem > 0:
        line = " ".join([str(lo_val)] * m)
        lines.extend([line] * rem)
    return "\n".join(lines) + "\n", [block_size * h for h in hi_vals]


def make_seeded_case(rng, n_lo, n_hi, m_lo, m_hi, v_hi, mode="mix"):
    n = rng.randint(n_lo, n_hi)
    m = rng.randint(m_lo, m_hi)
    if mode == "full":
        demand = [n // m] * m
        for j in range(n % m):
            demand[j] += 1
    else:
        demand = [0] * m
        rem = n
        for j in range(m):
            if rem > 0 and rng.random() < 0.8:
                take = rng.randint(0, rem if j == m - 1 else max(1, rem // max(1, m - j) + 1))
                take = min(take, rem)
                demand[j] = take
                rem -= take
    rows = [[rng.randint(0, v_hi) for _ in range(m)] for _ in range(n)]
    return n, m, demand, rows


def self_check():
    sample_bf = [solve_brute(n, m, d, r) for n, m, d, r in parse_input(SAMPLE_INPUT)]
    sample_mc = [solve_mcmf_bigint(n, m, d, r) for n, m, d, r in parse_input(SAMPLE_INPUT)]
    assert sample_bf == sample_mc == [[5, 2], [8, 7, 7]], (sample_bf, sample_mc)
    rng = random.Random(9001)
    for _ in range(80):
        n = rng.randint(1, 6)
        m = rng.randint(1, 4)
        demand = [0] * m
        rem = n
        for j in range(m):
            if rem > 0:
                take = rng.randint(0, min(rem, 2))
                demand[j] = take
                rem -= take
        hi = rng.choice([1, 2, 4, 10000])
        rows = [[rng.randint(0, hi) for _ in range(m)] for _ in range(n)]
        bf = solve_brute(n, m, demand, rows)
        mc = solve_mcmf_bigint(n, m, demand, rows)
        assert bf == mc, (n, m, demand, rows, bf, mc)


def main():
    self_check()
    suite = Suite(
        "TUPLEDIV",
        oracle_mcmf,
        HERE,
        level=2,
        min_random_seeds=32,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
        max_total_bytes=160 * 1024 * 1024,
    )

    suite.sample(SAMPLE_INPUT)
    assert suite.cases[0]["expected"] == SAMPLE_EXPECTED

    suite.add("02_tiny", "single_zero_demand", format_cases([(1, 1, [0], [[10000]])]))
    suite.add("02_tiny", "single_one_demand", format_cases([(1, 1, [1], [[7]])]))
    suite.add("02_tiny", "all_zero_demands", format_cases([(3, 4, [0, 0, 0, 0], [[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12]])]))
    suite.add("02_tiny", "single_dim_n1", format_cases([(1, 1, [1], [[0]])]))
    suite.add("02_tiny", "two_tuples_two_dims", format_cases([(2, 2, [1, 1], [[3, 9], [3, 1]])]))

    suite.add("03_boundary", "zero_and_max_vals", format_cases([
        (1, 1, [1], [[0]]),
        (1, 1, [1], [[MAX_V]]),
        (2, 2, [0, 2], [[MAX_V, 0], [0, MAX_V]]),
        (2, 2, [2, 0], [[MAX_V, 0], [0, MAX_V]]),
        (10, 10, [1] * 10, [[MAX_V if i == j else 0 for j in range(10)] for i in range(10)]),
        (10, 10, [1] * 10, [[0 if i == j else MAX_V for j in range(10)] for i in range(10)]),
    ]))
    suite.add("03_boundary", "sparse_demands_m10", format_cases([
        (12, 10, [0, 3, 0, 0, 4, 0, 0, 0, 5, 0],
         [[(i * 17 + j * 31) % 10001 for j in range(10)] for i in range(12)]),
        (12, 10, [0, 0, 0, 0, 0, 0, 0, 0, 0, 12],
         [[(i * 997 + j * 13) % 10001 for j in range(10)] for i in range(12)]),
        (12, 10, [12, 0, 0, 0, 0, 0, 0, 0, 0, 0],
         [[(i * 997 + j * 13) % 10001 for j in range(10)] for i in range(12)]),
    ]))

    suite.add("04_structured", "sorted_and_reverse", format_cases([
        (10, 5, [2, 2, 2, 2, 2], [[i * 1000 + j for j in range(5)] for i in range(10)]),
        (10, 5, [2, 2, 2, 2, 2], [[(9 - i) * 1000 + (4 - j) for j in range(5)] for i in range(10)]),
        (10, 5, [2, 2, 2, 2, 2], [[5000] * 5 for _ in range(10)]),
        (10, 5, [2, 2, 2, 2, 2], [[5000 if (i + j) % 2 == 0 else 4999 for j in range(5)] for i in range(10)]),
    ]))
    suite.add("04_structured", "all_equal_zero_and_max", format_cases([
        (15, 6, [2, 3, 1, 4, 2, 3], [[0] * 6 for _ in range(15)]),
        (15, 6, [2, 3, 1, 4, 2, 3], [[MAX_V] * 6 for _ in range(15)]),
    ]))

    suite.add("05_adversarial", "chain_swaps_m10", format_cases([
        (10, 10, [1] * 10,
         [[100 if j in (i, i + 1) else (99 if j == i - 1 else 0) for j in range(10)] for i in range(10)]),
        (11, 10, [1] * 10,
         [[100 if j in (i, i + 1) else (99 if i == 10 and j == 9 else 0) for j in range(10)] for i in range(11)]),
    ]))
    adv_rng = random.Random(20260505)
    adv_cases = []
    for _ in range(25):
        adv_cases.append(make_seeded_case(adv_rng, 10, 22, 5, 10, 2, mode="full"))
    suite.add("05_adversarial", "dense_ties_binary_ternary", format_cases(adv_cases))
    adv_big_text, adv_big_exp = make_forced_block_case(MAX_N, MAX_M, 1000, [10000] * MAX_M, 9999)
    suite.add("05_adversarial", "forced_chain_n10000_m10", f"1\n{adv_big_text}", expected=format_scores([adv_big_exp]))

    def make_random_block(rng, per_seed):
        batch = []
        for idx in range(per_seed):
            if idx % 3 == 0:
                hi = 1
            elif idx % 3 == 1:
                hi = 3
            else:
                hi = MAX_V
            batch.append(make_seeded_case(rng, 2, 18, 1, 10, hi, mode="mix" if idx % 2 else "full"))
        return format_cases(batch)

    suite.random_cases(make_random_block, seeds=32, per_seed=8)

    ex_items = []
    for c0 in range(3):
        for c1 in range(3):
            if c0 + c1 > 3:
                continue
            for mask in range(64):
                rows = [[(mask >> (2 * i + j)) & 1 for j in range(2)] for i in range(3)]
                ex_items.append((3, 2, [c0, c1], rows))
    for i in range(0, len(ex_items), 48):
        chunk = ex_items[i:i + 48]
        suite.add("07_exhaustive", f"n3_m2_b{i // 48:02d}", format_cases(chunk))

    max_in_text, max_in_exp = make_repeated_max_input(MAX_T, MAX_N, MAX_M, [9991] + [1] * 9, MAX_V)
    suite.add("08_max_input", "t50_n10000_m10_skew_demands", max_in_text, expected=max_in_exp)

    max_out_text, max_out_exp = make_repeated_max_input(MAX_T, MAX_N, MAX_M, [1000] * MAX_M, MAX_V)
    suite.add("09_max_output", "t50_n10000_m10_all_10000", max_out_text, expected=max_out_exp)

    fmt_text = (
        "\n\n  002  \n\n"
        "  0004   0002  \n"
        " 002  001 \n"
        " 003  002 \n\n"
        " 002  001 \n"
        " 002  002 \n"
        " 001  001 \n\n"
        "  4   3  \n"
        " 1   1   2 \n"
        " 8   7   1 \n"
        " 8   7   2 \n"
        " 8   7   4 \n"
        " 8   2   3 \n\n"
    )
    suite.add("10_format", "blank_lines_and_leading_zeros", fmt_text, expected=SAMPLE_EXPECTED, raw=True)

    state_cases = [
        (5, 3, [2, 2, 1], [[10000] * 3 for _ in range(5)]),
        (3, 1, [0], [[5], [6], [7]]),
        (4, 2, [2, 1], [[3, 2], [2, 1], [2, 2], [1, 1]]),
        (2, 10, [0, 0, 0, 0, 1, 0, 0, 0, 0, 1], [[i + j for j in range(10)] for i in range(2)]),
        (4, 3, [1, 1, 2], [[8, 7, 1], [8, 7, 2], [8, 7, 4], [8, 2, 3]]),
        (1, 1, [1], [[0]]),
        (6, 4, [1, 2, 1, 2], [[(i * 5 + j * 3) % 7 for j in range(4)] for i in range(6)]),
    ]
    suite.add("11_state", "mixed_sizes_and_zero_demands", format_cases(state_cases))

    num_cases = [
        (20, 2, [20, 0], [[MAX_V, 0] for _ in range(20)]),
        (20, 2, [0, 20], [[0, MAX_V] for _ in range(20)]),
        (20, 10, [2] * 10, [[MAX_V] * 10 for _ in range(20)]),
        (10, 10, [1] * 10, [[0] * 10 for _ in range(10)]),
    ]
    suite.add("12_numeric", "extreme_value_sums", format_cases(num_cases))
    big_num_text, big_num_exp = make_repeated_max_input(1, MAX_N, 1, [MAX_N], MAX_V)
    suite.add("12_numeric", "single_group_1e8", big_num_text, expected=big_num_exp)

    lr_parts = [str(MAX_T)]
    lr_exp = []
    for tc in range(MAX_T):
        hi_vals = [10000 - (tc + j) % 10 for j in range(MAX_M)]
        txt, sc = make_forced_block_case(MAX_N, MAX_M, 1000, hi_vals, 9980)
        lr_parts.append(txt.rstrip("\n"))
        lr_exp.append(sc)
    suite.add("13_long_run", "t50_forced_distinct_optima", "\n".join(lr_parts) + "\n", expected=format_scores(lr_exp))

    ex_parts = [str(MAX_T)]
    ex_exp = []
    for tc in range(MAX_T):
        hi_vals = [10000 - ((tc * 3 + j) % 7) for j in range(MAX_M)]
        txt, sc = make_forced_block_case(MAX_N, MAX_M, 999, hi_vals, 9990)
        ex_parts.append(txt.rstrip("\n"))
        ex_exp.append(sc)
    suite.add("14_extreme", "t50_n10000_m10_chain_extreme", "\n".join(ex_parts) + "\n", expected=format_scores(ex_exp))

    env_text = (
        "2\t\r\n"
        "04\t02 \r\n"
        "002\t001\r\n"
        "003\t002  \r\n"
        "002\t001\r\n"
        "002\t002\r\n"
        "001\t001\r\n"
        "4\t3\r\n"
        "1\t1\t2\r\n"
        "8\t7\t1\r\n"
        "8\t7\t2\r\n"
        "8\t7\t4\r\n"
        "8\t2\t3   "
    )
    suite.add("15_envelope", "crlf_tabs_leading_zeros_no_eof_nl", env_text, expected=SAMPLE_EXPECTED, raw=True)

    suite.skip(
        "16_recursion",
        "Flat independent test cases with N <= 10000 and M <= 10 define a bipartite assignment problem with no recursive grammar or tree structure.",
    )

    mem_text, mem_exp = make_repeated_max_input(2, MAX_N, MAX_M, [1000] * MAX_M, MAX_V)
    suite.add("17_memory", "t2_n10000_m10_full_buffers", mem_text, expected=mem_exp)

    suite.skip(
        "18_precision",
        "All inputs C_i and T_ij are integers in [0, 10000] and scores are exact integer sums up to 10^8 with no floating point arithmetic or division.",
    )

    suite.skip(
        "19_collision",
        "Tuple indices, group indices, and value counts are indexed directly in dense arrays without any hash table or key hashing structure.",
    )

    trap_cases = [
        (2, 2, [1, 1], [[5, 100], [5, 1]]),
        (3, 3, [1, 1, 1], [[5, 5, 1], [5, 1, 10], [1, 5, 100]]),
        (4, 3, [1, 1, 2], [[5, 10, 100], [5, 9, 5], [1, 10, 1], [1, 10, 1]]),
        (5, 4, [1, 1, 1, 1], [
            [10, 10, 1, 1],
            [10, 1, 10, 1],
            [1, 10, 10, 1],
            [1, 1, 10, 50],
            [1, 1, 1, 100],
        ]),
        (6, 5, [1, 1, 1, 1, 2], [
            [8, 8, 0, 0, 0],
            [8, 0, 8, 0, 0],
            [0, 8, 8, 0, 0],
            [0, 0, 8, 8, 0],
            [0, 0, 0, 8, 90],
            [0, 0, 0, 0, 100],
        ]),
    ]
    suite.add("20_heuristic_trap", "greedy_tie_and_chain_traps", format_cases(trap_cases))

    report = suite.write()
    print(
        f"TUPLEDIV level={report['suite_level']} cases={report['case_count']} "
        f"seeds={report['random_seed_count']} max_in={report['max_input_bytes']} "
        f"max_out={report['max_output_bytes']}"
    )


if __name__ == "__main__":
    main()
