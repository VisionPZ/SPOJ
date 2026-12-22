#!/usr/bin/env python3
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


def oracle_dp(values, flip_limit):
    if flip_limit == 0:
        return sum(values)
    neg_inf = -(10 ** 18)
    effective_k = min(flip_limit, len(values))
    not_flip = [neg_inf] * (effective_k + 1)
    in_flip = [neg_inf] * (effective_k + 1)
    not_flip[0] = 0
    for val in values:
        next_not = [neg_inf] * (effective_k + 1)
        next_in = [neg_inf] * (effective_k + 1)
        next_not[0] = not_flip[0] + val
        for used in range(1, effective_k + 1):
            prev_best = not_flip[used]
            if in_flip[used] > prev_best:
                prev_best = in_flip[used]
            next_not[used] = prev_best + val
            stay_flip = in_flip[used]
            start_flip = not_flip[used - 1]
            if in_flip[used - 1] > start_flip:
                start_flip = in_flip[used - 1]
            if stay_flip >= start_flip:
                next_in[used] = stay_flip - val
            else:
                next_in[used] = start_flip - val
        not_flip = next_not
        in_flip = next_in
    best = not_flip[0]
    for used in range(effective_k + 1):
        if not_flip[used] > best:
            best = not_flip[used]
        if in_flip[used] > best:
            best = in_flip[used]
    return best


def eval_penalty(values, penalty):
    nv = 0
    ns = 0
    iv = -(10 ** 18)
    is_ = 0
    for val in values:
        if iv > nv or (iv == nv and is_ < ns):
            bv = iv
            bs = is_
        else:
            bv = nv
            bs = ns
        nnv = bv + val
        nns = bs
        start_v = bv - val - penalty
        start_s = bs + 1
        stay_v = iv - val
        stay_s = is_
        if stay_v > start_v or (stay_v == start_v and stay_s < start_s):
            niv = stay_v
            nis = stay_s
        else:
            niv = start_v
            nis = start_s
        nv = nnv
        ns = nns
        iv = niv
        is_ = nis
    if iv > nv or (iv == nv and is_ < ns):
        return iv, is_
    return nv, ns


def oracle_wqs(values, flip_limit):
    if flip_limit == 0:
        return sum(values)
    best0, seg0 = eval_penalty(values, 0)
    if seg0 <= flip_limit:
        return best0
    hi = 0
    for val in values:
        if val < 0:
            hi -= val
    lo = 0
    while lo < hi:
        mid = (lo + hi) // 2
        _, seg = eval_penalty(values, 2 * mid)
        if seg <= flip_limit:
            hi = mid
        else:
            lo = mid + 1
    best_val, _ = eval_penalty(values, 2 * lo)
    return best_val + 2 * lo * flip_limit


def solve_oracle(text):
    tokens = text.split()
    item_count = int(tokens[0])
    flip_limit = int(tokens[1])
    values = [int(tokens[i + 2]) for i in range(item_count)]
    if item_count * flip_limit <= 40000:
        answer = oracle_dp(values, flip_limit)
    else:
        answer = oracle_wqs(values, flip_limit)
    return f"{answer}\n"


def verify_oracles():
    assert oracle_dp([-5, 2, -3], 1) == 6
    assert oracle_wqs([-5, 2, -3], 1) == 6
    assert oracle_dp([-5, 2, -3], 0) == -6
    assert oracle_wqs([-5, 2, -3], 0) == -6
    assert oracle_dp([-5, 2, -3], 2) == 10
    assert oracle_wqs([-5, 2, -3], 2) == 10
    assert oracle_dp([-2, 1, -2, 1, -2, 1, -2], 2) == 7
    assert oracle_wqs([-2, 1, -2, 1, -2, 1, -2], 2) == 7
    rng = random.Random(12345)
    for _ in range(40):
        count = rng.randint(1, 30)
        limit = rng.randint(0, count)
        vals = [rng.randint(-10, 10) for _ in range(count)]
        assert oracle_dp(vals, limit) == oracle_wqs(vals, limit)


def fmt_case(flip_limit, values):
    return f"{len(values)} {flip_limit}\n" + " ".join(str(v) for v in values) + "\n"


def build_suite():
    verify_oracles()
    suite = Suite(
        "SFLIP",
        solve_oracle,
        ROOT,
        level=2,
        max_input_bytes=700014,
        max_output_bytes=12,
    )

    suite.sample("3 1\n-5 2 -3\n")

    suite.add("02_tiny", "n1_neg_k0", fmt_case(0, [-5]))
    suite.add("02_tiny", "n1_neg_k1", fmt_case(1, [-5]))
    suite.add("02_tiny", "n1_pos_k1", fmt_case(1, [7]))
    suite.add("02_tiny", "n1_zero_k1", fmt_case(1, [0]))
    suite.add("02_tiny", "n2_neg_neg_k1", fmt_case(1, [-4, -9]))
    suite.add("02_tiny", "n2_neg_pos_k1", fmt_case(1, [-4, 9]))
    suite.add("02_tiny", "n2_pos_neg_k2", fmt_case(2, [4, -9]))
    suite.add("02_tiny", "n2_zeros_k2", fmt_case(2, [0, 0]))

    suite.add("03_boundary", "max_n_k0_mixed", fmt_case(0, [(-10000 if i % 2 == 0 else 10000) for i in range(100000)]))
    suite.add("03_boundary", "max_n_k_eq_n_mixed", fmt_case(100000, [(-10000 if i % 2 == 0 else 10000) for i in range(100000)]))
    suite.add("03_boundary", "max_n_all_pos_k1", fmt_case(1, [10000] * 100000))
    suite.add("03_boundary", "max_n_all_zero_k50k", fmt_case(50000, [0] * 100000))
    suite.add("03_boundary", "k_eq_pos_blocks", fmt_case(3, [-5, 2, -3, 4, -6]))
    suite.add("03_boundary", "k_eq_pos_minus_1", fmt_case(2, [-5, 2, -3, 4, -6]))
    suite.add("03_boundary", "k_eq_pos_plus_1", fmt_case(4, [-5, 2, -3, 4, -6]))

    suite.add("04_structured", "all_negative", fmt_case(3, [-10, -20, -30, -40, -50]))
    suite.add("04_structured", "all_positive", fmt_case(3, [10, 20, 30, 40, 50]))
    suite.add("04_structured", "zeros_between_neg", fmt_case(1, [-5, 0, -4, 0, -3, 0, -2]))
    suite.add("04_structured", "zeros_everywhere", fmt_case(2, [0, -5, 0, 2, 0, -3, 0, 4, 0]))
    suite.add("04_structured", "sorted_asc", fmt_case(2, list(range(-50, 51))))
    suite.add("04_structured", "sorted_desc", fmt_case(2, list(range(50, -51, -1))))
    suite.add("04_structured", "clustered_big_pos", fmt_case(2, [-1, 1000, -2, 1000, -3, 1000, -1]))
    suite.add("04_structured", "clustered_tiny_pos", fmt_case(2, [-100, 1, -100, 1, -100, 1, -100]))
    suite.add("04_structured", "alt_unit", fmt_case(15, [(-1 if i % 2 == 0 else 1) for i in range(60)]))

    suite.add("05_adversarial", "alt_equal_cost_k1", fmt_case(1, [(-10000 if i % 2 == 0 else 10000) for i in range(100000)]))
    suite.add("05_adversarial", "alt_equal_cost_k25000", fmt_case(25000, [(-10000 if i % 2 == 0 else 10000) for i in range(100000)]))
    suite.add("05_adversarial", "alt_equal_cost_k49999", fmt_case(49999, [(-10000 if i % 2 == 0 else 10000) for i in range(100000)]))
    valley = [(-1 if i % 2 == 0 else 1) * (10000 - abs(i - 100)) for i in range(201)]
    suite.add("05_adversarial", "valley_cascading", fmt_case(10, valley))
    peaks = [(-1 if i % 2 == 0 else 1) * (1 + (i % 7) * 100) for i in range(2001)]
    suite.add("05_adversarial", "sawtooth_k1", fmt_case(1, peaks))

    for seed in range(32):
        rng = random.Random(20260000 + seed * 7919)
        if seed < 10:
            count = 200
            low, high = -3, 3
        elif seed < 20:
            count = 200
            low, high = -100, 100
        elif seed < 28:
            count = 200
            low, high = -10000, 10000
        else:
            count = 200
            low, high = -10000, 0
        limit = rng.randint(0, count)
        if seed % 5 == 0:
            vals = [0 if rng.random() < 0.4 else rng.randint(low, high) for _ in range(count)]
        else:
            vals = [rng.randint(low, high) for _ in range(count)]
        suite.add("06_random", f"s{seed:02d}", fmt_case(limit, vals), seed=str(seed))

    for idx, triple in enumerate(itertools.product((-1, 0, 1), repeat=3)):
        suite.add("07_exhaustive", f"n3_k1_{idx:02d}", fmt_case(1, list(triple)))
    for idx, quad in enumerate(itertools.product((-1, 1), repeat=4)):
        suite.add("07_exhaustive", f"n4_k2_{idx:02d}", fmt_case(2, list(quad)))

    suite.add("08_max_input", "all_min_k50000", fmt_case(50000, [-10000] * 100000))
    suite.add("09_max_output", "all_min_k0", fmt_case(0, [-10000] * 100000))
    suite.add("09_max_output", "all_min_k100000", fmt_case(100000, [-10000] * 100000))

    suite.add("10_format", "extra_spaces_blank_lines", "  5   2  \n\n  -5   2   -3   4   -1  \n\n", raw=True)
    suite.add("10_format", "multiline_values_crlf", "5 2\r\n-5\r\n2\r\n-3\r\n4\r\n-1\r\n", raw=True)

    suite.add("11_state", "repeat_sample_variant", "3 1\n-5 2 -3 \n", raw=True)
    suite.add("11_state", "single_neg_flip", fmt_case(1, [-10000] * 1000))

    suite.add("12_numeric", "max_pos_sum", fmt_case(100000, [10000] * 100000))
    suite.add("12_numeric", "max_delta_2e9", fmt_case(1, [-10000] * 99999 + [10000]))
    suite.add("12_numeric", "near_int32_half", fmt_case(49999, [(-10000 if i % 2 == 0 else 9999) for i in range(99999)]))

    suite.add("13_long_run", "worst_alt_k1", fmt_case(1, [(-10000 if i % 2 == 0 else 9999) for i in range(99999)]))
    rng_long = random.Random(999991)
    suite.add("13_long_run", "max_n_random_k1", fmt_case(1, [rng_long.randint(-10000, 10000) for _ in range(100000)]))

    suite.add("14_extreme", "max_n_max_mag_alt_k50k", fmt_case(50000, [(-10000 if i % 2 == 0 else 10000) for i in range(99999)]))

    suite.add("15_envelope", "no_trailing_newline", "3 1\n-5 2 -3", raw=True)
    suite.add("15_envelope", "leading_zeros_plus_tabs", "00003\t00001\r\n-00005\t+00002\t-00003   ", raw=True)
    suite.add("15_envelope", "blank_leading_crlf", "\r\n\r\n  3\t\t2\r\n\r\n-0005  0000  -0003\r\n", raw=True)

    suite.skip("16_recursion", "Statement is a flat 1D array of integers with no tree, graph, or nested structure requiring recursion.")
    suite.add("17_memory", "max_blocks_99999", fmt_case(2, [(-9999 if i % 2 == 0 else 9998) for i in range(99999)]))
    suite.skip("18_precision", "Statement uses only exact integer inputs and outputs with no division, roots, or floating-point operations.")
    suite.skip("19_collision", "Statement asks for segment flip sums over an array with no string keys, sets, or hash-table lookups.")

    suite.add("20_heuristic_trap", "kadane_greedy_trap", fmt_case(2, [-6, 4, -6, 1, -6, 4, -6]))
    suite.add("20_heuristic_trap", "merge_only_trap", fmt_case(2, [-1, 100, -10, 100, -10]))
    suite.add("20_heuristic_trap", "drop_endpoint_trap", fmt_case(2, [-10, 1, -10, 100, -10]))
    suite.add("20_heuristic_trap", "largest_block_first_trap", fmt_case(2, [-5, 100, -5, 1, -6, 1, -5, 100, -5]))

    suite.write()


if __name__ == "__main__":
    build_suite()
