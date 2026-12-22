#!/usr/bin/env python3
from __future__ import annotations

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
MAX_DIST = 100
MAX_INPUT_BYTES = 3122
MAX_OUTPUT_BYTES = 4


def parse_case(text: str):
    tokens = [int(tok) for tok in text.split()]
    n = tokens[0]
    direct = []
    pos = 1
    missing = None
    for r in range(n):
        row = tokens[pos:pos + n]
        pos += n
        for c, val in enumerate(row):
            if val == -1:
                missing = (r, c)
        direct.append(row)
    target = []
    for r in range(n):
        target.append(tokens[pos:pos + n])
        pos += n
    assert pos == len(tokens)
    assert missing is not None
    return n, direct, target, missing


def dijkstra_row(n: int, matrix, src: int):
    dist = [INF] * n
    dist[src] = 0
    pq = [(0, src)]
    while pq:
        d, u = heapq.heappop(pq)
        if d != dist[u]:
            continue
        row = matrix[u]
        for v in range(n):
            w = row[v]
            if w < 0:
                continue
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                heapq.heappush(pq, (nd, v))
    return dist


def apsp_dijkstra(n: int, matrix):
    return [dijkstra_row(n, matrix, s) for s in range(n)]


def matches_target(n: int, matrix, target):
    for s in range(n):
        if dijkstra_row(n, matrix, s) != target[s]:
            return False
    return True


def oracle(text: str) -> str:
    n, direct, target, (mr, mc) = parse_case(text)
    work = [row[:] for row in direct]
    count = 0
    for candidate in range(MAX_DIST + 1):
        work[mr][mc] = candidate
        if matches_target(n, work, target):
            count += 1
    return f"{count}\n"


def format_case(n: int, direct, target, sep: str = " ", line_end: str = "\n",
                leading_zeros: bool = False, blank_between: bool = False,
                trailing_space: bool = False, final_newline: bool = True,
                leading_blank: bool = False) -> str:
    def fmt_num(val: int) -> str:
        if not leading_zeros:
            return str(val)
        if val < 0:
            return f"-0{-val}"
        return f"{val:03d}"

    lines = []
    if leading_blank:
        lines.append("")
    lines.append(fmt_num(n) + (" " if trailing_space else ""))
    for row in direct:
        line = sep.join(fmt_num(x) for x in row)
        lines.append(line + (" " if trailing_space else ""))
    if blank_between:
        lines.append("")
    for row in target:
        line = sep.join(fmt_num(x) for x in row)
        lines.append(line + (" " if trailing_space else ""))
    body = line_end.join(lines)
    if final_newline:
        body += line_end
    return body


def make_case_from_true(direct_full, mr: int, mc: int):
    n = len(direct_full)
    target = apsp_dijkstra(n, direct_full)
    direct = [row[:] for row in direct_full]
    direct[mr][mc] = -1
    return direct, target


def make_random_graph(rng: random.Random, n: int, lo: int = 0, hi: int = MAX_DIST,
                      zero_prob: float = 0.0):
    mat = []
    for r in range(n):
        row = []
        for c in range(n):
            if r == c:
                row.append(0)
            elif rng.random() < zero_prob:
                row.append(0)
            else:
                row.append(rng.randint(lo, hi))
        mat.append(row)
    return mat


def pick_offdiag(rng: random.Random, n: int):
    r = rng.randrange(n)
    c = rng.randrange(n - 1)
    if c >= r:
        c += 1
    return r, c


def self_check():
    sample_text = (
        "4\n"
        "0 51 61 63\n"
        "-1 0 66 24\n"
        "80 83 0 71\n"
        "60 64 52 0\n"
        "0 51 61 63\n"
        "84 0 66 24\n"
        "80 83 0 71\n"
        "60 64 52 0\n"
    )
    assert oracle(sample_text) == "17\n"
    assert oracle("2\n0 -1\n50 0\n0 30\n50 0\n") == "1\n"
    assert oracle("3\n0 -1 1\n10 0 10\n10 1 0\n0 2 1\n10 0 10\n10 1 0\n") == "99\n"
    assert oracle("3\n0 -1 1\n10 0 10\n10 1 0\n0 1 1\n10 0 10\n10 1 0\n") == "1\n"


def main():
    self_check()
    suite = Suite(
        "DCEPC803",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    sample_text = (
        "4\n"
        "0 51 61 63\n"
        "-1 0 66 24\n"
        "80 83 0 71\n"
        "60 64 52 0\n"
        "0 51 61 63\n"
        "84 0 66 24\n"
        "80 83 0 71\n"
        "60 64 52 0\n"
    )
    suite.sample(sample_text)

    suite.add("02_tiny", "n2_pin_3", "2\n0 -1\n5 0\n0 3\n5 0\n")
    suite.add("02_tiny", "n2_pin_99", "2\n0 -1\n99 0\n0 99\n99 0\n")
    suite.add("02_tiny", "n2_rev_missing", "2\n0 77\n-1 0\n0 77\n42 0\n")
    suite.add("02_tiny", "n2_all_zero_missing", "2\n0 0\n-1 0\n0 0\n0 0\n")

    suite.add("03_boundary", "range_101", "3\n0 -1 0\n100 0 100\n100 0 0\n0 0 0\n100 0 100\n100 0 0\n")
    suite.add("03_boundary", "range_100", "3\n0 -1 0\n100 0 100\n100 1 0\n0 1 0\n100 0 100\n100 1 0\n")
    suite.add("03_boundary", "range_1_at_100", "3\n0 -1 100\n100 0 100\n100 0 0\n0 100 100\n100 0 100\n100 0 0\n")
    suite.add("03_boundary", "range_1_at_0", "3\n0 -1 50\n50 0 50\n50 50 0\n0 0 50\n50 0 50\n50 50 0\n")
    suite.add("03_boundary", "range_2_at_99_100", "3\n0 -1 99\n100 0 100\n100 0 0\n0 99 99\n100 0 100\n100 0 0\n")
    suite.add("03_boundary", "infeasible_gt_base", "3\n0 -1 10\n10 0 10\n10 10 0\n0 25 10\n10 0 10\n10 10 0\n")
    suite.add("03_boundary", "infeasible_below_zero", "3\n0 -1 10\n10 0 10\n10 10 0\n0 10 5\n10 0 10\n10 10 0\n")

    n_eq = 10
    eq_full = [[0 if r == c else 50 for c in range(n_eq)] for r in range(n_eq)]
    d_eq, t_eq = make_case_from_true(eq_full, 3, 7)
    suite.add("04_structured", "all_equal_50", format_case(n_eq, d_eq, t_eq))

    n_zero = 8
    zero_full = [[0] * n_zero for _ in range(n_zero)]
    d_z, t_z = make_case_from_true(zero_full, 0, 7)
    suite.add("04_structured", "all_zero_8", format_case(n_zero, d_z, t_z))

    n_ring = 12
    ring_full = [[0 if r == c else (5 if (r + 1) % n_ring == c else 100)
                  for c in range(n_ring)] for r in range(n_ring)]
    d_r, t_r = make_case_from_true(ring_full, 0, 1)
    suite.add("04_structured", "directed_ring_pin", format_case(n_ring, d_r, t_r))

    d_r2, t_r2 = make_case_from_true(ring_full, 0, 5)
    suite.add("04_structured", "directed_ring_free", format_case(n_ring, d_r2, t_r2))

    n_alt = 10
    alt_full = [[0 if r == c else (0 if (r + c) % 2 == 0 else 100)
                 for c in range(n_alt)] for r in range(n_alt)]
    d_a, t_a = make_case_from_true(alt_full, 1, 2)
    suite.add("04_structured", "alternating_0_100", format_case(n_alt, d_a, t_a))

    n_sym = 9
    sym_full = [[0 if r == c else abs(r - c) * 10 for c in range(n_sym)] for r in range(n_sym)]
    d_s, t_s = make_case_from_true(sym_full, 0, 8)
    suite.add("04_structured", "symmetric_line", format_case(n_sym, d_s, t_s))

    n_adv = 20
    chain_full = [[0 if r == c else 100 for c in range(n_adv)] for r in range(n_adv)]
    for i in range(n_adv - 1):
        chain_full[i][i + 1] = 2
    d_ch, t_ch = make_case_from_true(chain_full, 9, 10)
    suite.add("05_adversarial", "chain_critical_edge", format_case(n_adv, d_ch, t_ch))

    d_ch2, t_ch2 = make_case_from_true(chain_full, 9, 10)
    t_ch2[0][19] = t_ch2[0][19] + 1
    suite.add("05_adversarial", "chain_distant_contradiction", format_case(n_adv, d_ch2, t_ch2))

    zcyc_full = [[0 if r == c else 100 for c in range(n_adv)] for r in range(n_adv)]
    for i in range(n_adv - 1):
        zcyc_full[i][i + 1] = 0
    zcyc_full[n_adv - 1][0] = 0
    d_zc, t_zc = make_case_from_true(zcyc_full, 5, 6)
    suite.add("05_adversarial", "zero_cycle_pin", format_case(n_adv, d_zc, t_zc))

    zcyc_free = [row[:] for row in zcyc_full]
    zcyc_free[5][12] = 0
    zcyc_free[12][6] = 0
    d_zf, t_zf = make_case_from_true(zcyc_free, 5, 6)
    suite.add("05_adversarial", "zero_cycle_free_101", format_case(n_adv, d_zf, t_zf))

    def make_random_block(rng: random.Random, per_seed: int):
        seed_tag = rng.randint(0, 10**9)
        mode = seed_tag % 4
        n = rng.randint(10, 20)
        if mode == 0:
            full = make_random_graph(rng, n, 0, MAX_DIST, zero_prob=0.1)
            mr, mc = pick_offdiag(rng, n)
            direct, target = make_case_from_true(full, mr, mc)
        elif mode == 1:
            full = make_random_graph(rng, n, 1, 20, zero_prob=0.0)
            mr, mc = pick_offdiag(rng, n)
            full[mr][mc] = rng.randint(1, 15)
            direct, target = make_case_from_true(full, mr, mc)
        elif mode == 2:
            full = make_random_graph(rng, n, 40, MAX_DIST, zero_prob=0.0)
            mr, mc = pick_offdiag(rng, n)
            full[mr][mc] = rng.randint(0, 40)
            direct, target = make_case_from_true(full, mr, mc)
        else:
            full = make_random_graph(rng, n, 0, MAX_DIST, zero_prob=0.05)
            mr, mc = pick_offdiag(rng, n)
            direct, target = make_case_from_true(full, mr, mc)
            if rng.random() < 0.5:
                u, v = pick_offdiag(rng, n)
                delta = rng.choice([-1, 1])
                if 0 <= target[u][v] + delta <= MAX_DIST:
                    target[u][v] += delta
        return format_case(n, direct, target)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        items = []
        for other in (0, 1, 50, 100):
            for dist_rc in (0, 1, 50, 100):
                d = [[0, -1], [other, 0]]
                t = [[0, dist_rc], [other, 0]]
                items.append((f"n2_o{other}_d{dist_rc}", format_case(2, d, t)))
        return items

    suite.exhaustive_cases(make_exhaustive)

    max_full = [[0 if r == c else 100 for c in range(20)] for r in range(20)]
    d_max, t_max = make_case_from_true(max_full, 19, 18)
    suite.add("08_max_input", "n20_all_100", format_case(20, d_max, t_max))

    max_out_full = [[0 if r == c else 100 for c in range(20)] for r in range(20)]
    max_out_full[0][2] = 0
    max_out_full[2][1] = 0
    d_mo, t_mo = make_case_from_true(max_out_full, 0, 1)
    suite.add("09_max_output", "n20_answer_101", format_case(20, d_mo, t_mo))

    d_fmt, t_fmt = make_case_from_true(
        [[0, 51, 61, 63], [84, 0, 66, 24], [80, 83, 0, 71], [60, 64, 52, 0]], 1, 0
    )
    suite.add(
        "10_format",
        "crlf_blank_spaces",
        format_case(4, d_fmt, t_fmt, sep="   ", line_end="\r\n",
                    blank_between=True, trailing_space=True, leading_blank=True),
        raw=True,
    )

    suite.add("11_state", "corner_0_19", format_case(20, *make_case_from_true(max_full, 0, 19)))
    suite.add("11_state", "corner_19_0", format_case(20, *make_case_from_true(max_full, 19, 0)))

    d_num, t_num = make_case_from_true(
        [[0, 100, 100], [100, 0, 100], [100, 100, 0]], 0, 1
    )
    t_num[0][1] = 0
    suite.add("12_numeric", "pin_exact_0", format_case(3, d_num, t_num))
    t_num2 = [row[:] for row in t_num]
    t_num2[0][1] = 100
    suite.add("12_numeric", "pin_exact_100", format_case(3, d_num, t_num2))

    rng_lr = random.Random(20269991)
    for idx in range(3):
        lr_full = make_random_graph(rng_lr, 20, 0, MAX_DIST, zero_prob=0.0)
        mr, mc = pick_offdiag(rng_lr, 20)
        d_lr, t_lr = make_case_from_true(lr_full, mr, mc)
        suite.add("13_long_run", f"n20_dense_{idx}", format_case(20, d_lr, t_lr))

    ext_full = [[0 if r == c else 100 for c in range(20)] for r in range(20)]
    ext_full[0][10] = 0
    ext_full[10][19] = 0
    d_ext, t_ext = make_case_from_true(ext_full, 0, 19)
    suite.add("14_extreme", "n20_max_in_and_out", format_case(20, d_ext, t_ext))

    suite.add(
        "15_envelope",
        "tabs_leading_zeros_no_eof_nl",
        format_case(4, d_fmt, t_fmt, sep="\t", line_end="\r\n",
                    leading_zeros=True, blank_between=True,
                    trailing_space=True, final_newline=False, leading_blank=True),
        raw=True,
    )

    suite.skip(
        "16_recursion",
        "Statement gives a fixed complete matrix with N <= 20 and no tree, chain, or recursive structure; Floyd-Warshall uses flat iterative loops.",
    )

    rng_mem = random.Random(20267777)
    mem_full = make_random_graph(rng_mem, 20, 10, MAX_DIST, zero_prob=0.0)
    d_mem, t_mem = make_case_from_true(mem_full, 12, 5)
    suite.add("17_memory", "n20_full_matrix", format_case(20, d_mem, t_mem))

    suite.skip(
        "18_precision",
        "Statement restricts all direct and shortest distances to integers in 0..100 with an integer count output; no floating-point arithmetic exists.",
    )

    suite.skip(
        "19_collision",
        "Statement has N <= 20 indexed matrix entries stored in flat 2D arrays; no hashing, string keys, or associative containers are used.",
    )

    trap_full = [[0 if r == c else 100 for c in range(5)] for r in range(5)]
    trap_full[0][2] = 1
    trap_full[2][1] = 1
    d_tr, t_tr = make_case_from_true(trap_full, 0, 1)
    t_tr[3][4] = 0
    suite.add("20_heuristic_trap", "distant_pair_invalidates", format_case(5, d_tr, t_tr))

    trap2_full = [[0 if r == c else 50 for c in range(4)] for r in range(4)]
    trap2_full[0][1] = 10
    d_tr2, t_tr2 = make_case_from_true(trap2_full, 0, 1)
    suite.add("20_heuristic_trap", "pinned_not_range", format_case(4, d_tr2, t_tr2))

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    main()
