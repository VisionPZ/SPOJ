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

MIN_VAL = -1_000_000_000
MAX_VAL = 1_000_000_000
MAX_LEN = 1000
MAX_INPUT_BYTES = 10 + (11 * MAX_LEN + MAX_LEN) * 2
MAX_OUTPUT_BYTES = 5


def parse_input(text):
    tokens = text.split()
    na = int(tokens[0])
    nb = int(tokens[1])
    seq_a = [int(t) for t in tokens[2:2 + na]]
    seq_b = [int(t) for t in tokens[2 + na:2 + na + nb]]
    return seq_a, seq_b


def oracle_fenwick(seq_a, seq_b):
    na = len(seq_a)
    nb = len(seq_b)
    if na == 0 or nb == 0:
        return 0
    best = 1
    if na == 1 or nb == 1:
        return 1
    groups = {}
    for first_val in seq_a:
        for col_idx in range(nb - 1, -1, -1):
            diff = first_val - seq_b[col_idx]
            bucket = groups.get(diff)
            if bucket is None:
                groups[diff] = [col_idx]
            else:
                bucket.append(col_idx)
    max_possible = min(na, nb)
    for col_list in groups.values():
        if len(col_list) <= best:
            continue
        unique_cols = sorted(set(col_list))
        rank_count = len(unique_cols)
        if rank_count <= best:
            continue
        rank_map = {val: idx + 1 for idx, val in enumerate(unique_cols)}
        bit = [0] * (rank_count + 1)
        group_best = 0
        for col_idx in col_list:
            pos = rank_map[col_idx]
            query_idx = pos - 1
            prefix_best = 0
            while query_idx > 0:
                value = bit[query_idx]
                if value > prefix_best:
                    prefix_best = value
                query_idx -= query_idx & -query_idx
            cand = prefix_best + 1
            if cand > group_best:
                group_best = cand
            update_idx = pos
            while update_idx <= rank_count:
                if cand > bit[update_idx]:
                    bit[update_idx] = cand
                update_idx += update_idx & -update_idx
        if group_best > best:
            best = group_best
            if best == max_possible:
                return best
    return best


def brute_force(seq_a, seq_b):
    na = len(seq_a)
    nb = len(seq_b)
    diffs_a = {}
    for mask in range(1, 1 << na):
        sub = [seq_a[i] for i in range(na) if mask & (1 << i)]
        key = tuple(sub[i + 1] - sub[i] for i in range(len(sub) - 1))
        diffs_a.setdefault(len(sub), set()).add(key)
    best = 1
    for mask in range(1, 1 << nb):
        sub = [seq_b[j] for j in range(nb) if mask & (1 << j)]
        length = len(sub)
        if length <= best or length not in diffs_a:
            continue
        key = tuple(sub[i + 1] - sub[i] for i in range(length - 1))
        if key in diffs_a[length]:
            best = length
    return best


def oracle(text):
    seq_a, seq_b = parse_input(text)
    return f"{oracle_fenwick(seq_a, seq_b)}\n"


def fmt(seq_a, seq_b):
    return (
        f"{len(seq_a)} {len(seq_b)}\n"
        f"{' '.join(str(x) for x in seq_a)}\n"
        f"{' '.join(str(x) for x in seq_b)}\n"
    )


def verify_oracle():
    assert oracle_fenwick([1, 5, 8, 3], [3, 10, 5]) == 3
    assert oracle_fenwick([5], [6, 8]) == 1
    assert oracle_fenwick([1, 1, 1], [10, 10, 10]) == 3
    assert oracle_fenwick([-MAX_VAL, MAX_VAL], [MAX_VAL, -MAX_VAL]) == 1
    rng = random.Random(20261222)
    for _ in range(80):
        na = rng.randint(1, 6)
        nb = rng.randint(1, 6)
        lo = rng.choice([-1000, -5, 0])
        hi = rng.choice([1, 5, 1000])
        seq_a = [rng.randint(lo, hi) for _ in range(na)]
        seq_b = [rng.randint(lo, hi) for _ in range(nb)]
        expected = brute_force(seq_a, seq_b)
        got = oracle_fenwick(seq_a, seq_b)
        assert got == expected, (seq_a, seq_b, expected, got)


def make_planted(rng, na, nb, planted_len, lo, hi, offset):
    pos_a = sorted(rng.sample(range(na), planted_len))
    pos_b = sorted(rng.sample(range(nb), planted_len))
    seq_a = [rng.randint(lo, hi) for _ in range(na)]
    seq_b = [rng.randint(lo, hi) for _ in range(nb)]
    for pa, pb in zip(pos_a, pos_b):
        val = rng.randint(max(lo, lo - offset), min(hi, hi - offset))
        seq_a[pa] = val
        seq_b[pb] = val + offset
    return seq_a, seq_b


def main():
    verify_oracle()
    suite = Suite(
        "LCDS",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("4 3\n1 5 8 3\n3 10 5\n")

    suite.add("02_tiny", "sample2", fmt([5], [6, 8]))
    suite.add("02_tiny", "one_one_zero", fmt([0], [0]))
    suite.add("02_tiny", "one_one_neg", fmt([-7], [9]))
    suite.add("02_tiny", "one_many", fmt([42], [1, 2, 3, 4, 5]))
    suite.add("02_tiny", "many_one", fmt([1, 2, 3, 4, 5], [42]))
    suite.add("02_tiny", "two_two_match", fmt([1, 5], [10, 14]))
    suite.add("02_tiny", "two_two_cross", fmt([1, 5], [5, 1]))
    suite.add("02_tiny", "two_two_neg_step", fmt([5, 1], [14, 10]))
    suite.add("02_tiny", "two_three_dup", fmt([3, 3], [8, 1, 8]))

    suite.add("03_boundary", "neg_max_shift", fmt([MIN_VAL, MIN_VAL + 1], [MAX_VAL, MAX_VAL - 1]))
    suite.add("03_boundary", "pos_max_shift", fmt([MAX_VAL, 0, MAX_VAL], [MIN_VAL, 0, MIN_VAL]))
    suite.add("03_boundary", "full_span_equal", fmt([MIN_VAL, -500_000_000, 0, MAX_VAL], [MIN_VAL, -500_000_000, 0, MAX_VAL]))
    suite.add("03_boundary", "extreme_alt", fmt([MIN_VAL, MAX_VAL, MIN_VAL, MAX_VAL], [MAX_VAL, MIN_VAL, MAX_VAL, MIN_VAL]))
    suite.add("03_boundary", "radix_edges", fmt(
        [0, 2047, 2048, 4194303, 4194304, MAX_VAL, MIN_VAL],
        [0, 1, 2047, 2048, 4194303, 4194304, MAX_VAL],
    ))
    suite.add("03_boundary", "max_na_min_nb", fmt([i for i in range(MAX_LEN)], [0]))
    suite.add("03_boundary", "min_na_max_nb", fmt([0], [i for i in range(MAX_LEN)]))
    suite.add("03_boundary", "shift_near_2e9", fmt(
        [MAX_VAL - 10, MAX_VAL - 5, MAX_VAL],
        [MIN_VAL, MIN_VAL + 5, MIN_VAL + 10],
    ))

    suite.add("04_structured", "all_equal_small", fmt([7] * 60, [7] * 60))
    suite.add("04_structured", "all_zero_shifted", fmt([0] * 50, [999] * 50))
    suite.add("04_structured", "sorted_shifted", fmt(list(range(100)), [x + 12345 for x in range(100)]))
    suite.add("04_structured", "reverse_unequal_gaps", fmt(
        [i * i for i in range(100)],
        [-(i * i) for i in range(100)],
    ))
    suite.add("04_structured", "alternating_two", fmt([1 if i % 2 == 0 else -1 for i in range(80)], [10 if i % 2 == 0 else 8 for i in range(80)]))
    suite.add("04_structured", "small_alphabet", fmt([(i * 3) % 5 for i in range(90)], [(i * 7) % 5 for i in range(90)]))
    suite.add("04_structured", "powers_of_two", fmt([1 << i for i in range(29)], [-(1 << i) for i in range(29)]))
    suite.add("04_structured", "shifted_noise", fmt(
        [100, 1, 200, 5, 300, 12, 400, 25, 500, 50],
        [999, -9, 888, -5, 777, 2, 666, 15, 555, 40],
    ))

    suite.add("05_adversarial", "all_equal_max", fmt([0] * MAX_LEN, [0] * MAX_LEN))
    suite.add("05_adversarial", "all_distinct_max", fmt(
        [MIN_VAL + i * 1_999_993 for i in range(MAX_LEN)],
        [MIN_VAL + j * 1_999_979 for j in range(MAX_LEN)],
    ))
    suite.add("05_adversarial", "same_i_ties", fmt(
        [i // 50 for i in range(500)],
        [(j * 7) % 10 for j in range(500)],
    ))
    suite.add("05_adversarial", "anti_diagonal", fmt(
        list(range(MAX_LEN)),
        list(range(MAX_LEN - 1, -1, -1)),
    ))
    suite.add("05_adversarial", "two_huge_groups", fmt(
        [0 if i % 2 == 0 else 1 for i in range(MAX_LEN)],
        [10 if j % 2 == 0 else 11 for j in range(MAX_LEN)],
    ))
    suite.add("05_adversarial", "radix_bucket_stress", fmt(
        [(i * 2048) % 1_000_000_000 for i in range(MAX_LEN)],
        [(j * 4194304) % 1_000_000_000 for j in range(MAX_LEN)],
    ))

    def make_random(rng, _per_seed):
        mode = rng.randrange(5)
        if mode == 0:
            na = rng.randint(1, 25)
            nb = rng.randint(1, 25)
            return fmt([rng.randint(-10, 10) for _ in range(na)], [rng.randint(-10, 10) for _ in range(nb)])
        if mode == 1:
            na = rng.randint(10, 80)
            nb = rng.randint(10, 80)
            return fmt([rng.randint(MIN_VAL, MAX_VAL) for _ in range(na)], [rng.randint(MIN_VAL, MAX_VAL) for _ in range(nb)])
        if mode == 2:
            na = rng.randint(20, 120)
            nb = rng.randint(20, 120)
            planted = rng.randint(2, min(na, nb) // 2)
            offset = rng.randint(-500_000, 500_000)
            seq_a, seq_b = make_planted(rng, na, nb, planted, -1_000_000, 1_000_000, offset)
            return fmt(seq_a, seq_b)
        if mode == 3:
            na = rng.randint(15, 100)
            nb = rng.randint(15, 100)
            alpha = rng.randint(2, 6)
            return fmt([rng.randint(-alpha, alpha) for _ in range(na)], [rng.randint(-alpha, alpha) for _ in range(nb)])
        na = rng.randint(50, 160)
        nb = rng.randint(50, 160)
        planted = rng.randint(3, min(na, nb))
        offset = rng.randint(-500_000_000, 500_000_000)
        seq_a, seq_b = make_planted(rng, na, nb, planted, MIN_VAL, MAX_VAL, offset)
        return fmt(seq_a, seq_b)

    suite.random_cases(make_random, seeds=32, per_seed=1)

    def make_exhaustive():
        for mask_a in range(8):
            seq_a = [(mask_a >> i) & 1 for i in range(3)]
            for mask_b in range(4):
                seq_b = [(mask_b >> j) & 1 for j in range(2)]
                yield (f"a{mask_a}_b{mask_b}", fmt(seq_a, seq_b))

    suite.exhaustive_cases(make_exhaustive)

    max_in_a = [MIN_VAL + (i * 3) % 1000 for i in range(MAX_LEN)]
    max_in_b = [MIN_VAL + (j * 7) % 1000 for j in range(MAX_LEN)]
    suite.add("08_max_input", "max_11char_tokens", fmt(max_in_a, max_in_b))

    max_out_a = [MIN_VAL + i * 2_000_000 for i in range(MAX_LEN)]
    max_out_b = [x + 1 for x in max_out_a]
    suite.add("09_max_output", "answer_1000", fmt(max_out_a, max_out_b))

    suite.add("10_format", "blank_lines", "\n\n  4   3  \n\n 1   5  8   3 \n\n  3  10   5  \n\n", raw=True, expected="3\n")
    suite.add("10_format", "crlf_lines", "4 3\r\n1 5 8 3\r\n3 10 5\r\n", raw=True, expected="3\n")

    suite.add("11_state", "shifted_copy_pos", fmt([101, 105, 108, 103], [103, 110, 105]))
    suite.add("11_state", "shifted_copy_neg", fmt([-101, -105, -108, -103], [-103, -110, -105]))

    suite.add("12_numeric", "signed_edges", fmt(
        [MIN_VAL, -1, 0, 1, MAX_VAL],
        [-1000000000, -1, 0, 1, 1000000000],
    ))
    suite.add("12_numeric", "diff_zero_and_4e9", fmt(
        [MIN_VAL, MAX_VAL, 0, MAX_VAL, MIN_VAL],
        [MAX_VAL, MIN_VAL, 0, MIN_VAL, MAX_VAL],
    ))
    suite.add("12_numeric", "large_neg_diff", fmt(
        [MIN_VAL + i * 100_000 for i in range(200)],
        [MAX_VAL - 20_000_000 + i * 100_000 for i in range(200)],
    ))

    rng_long = random.Random(20269991)
    suite.add("13_long_run", "small_alpha_1000", fmt(
        [rng_long.randint(-3, 3) for _ in range(MAX_LEN)],
        [rng_long.randint(-3, 3) for _ in range(MAX_LEN)],
    ))
    suite.add("13_long_run", "med_alpha_1000", fmt(
        [rng_long.randint(-15, 15) for _ in range(MAX_LEN)],
        [rng_long.randint(-15, 15) for _ in range(MAX_LEN)],
    ))
    suite.add("13_long_run", "full_range_1000", fmt(
        [rng_long.randint(MIN_VAL, MAX_VAL) for _ in range(MAX_LEN)],
        [rng_long.randint(MIN_VAL, MAX_VAL) for _ in range(MAX_LEN)],
    ))

    ext_a = [MIN_VAL + i for i in range(MAX_LEN)]
    ext_b = [MIN_VAL + i for i in range(MAX_LEN)]
    suite.add("14_extreme", "max_in_and_max_out", fmt(ext_a, ext_b))

    suite.add("15_envelope", "no_trailing_nl", "4 3\n1 5 8 3\n3 10 5", raw=True, expected="3\n")
    suite.add("15_envelope", "leading_zeros_plus", "0004 0003\n001 +005 008 003\n003 010 005\n", raw=True, expected="3\n")
    suite.add("15_envelope", "tabs_crlf_spaces", "\t4\t3  \r\n\r\n  1\t5\t8\t3  \r\n  3\t10\t5\t\r\n", raw=True, expected="3\n")
    suite.add("15_envelope", "neg_zero_tokens", "3 3\n-0 +0 5\n0 -0 5\n", raw=True, expected="3\n")

    suite.skip(
        "16_recursion",
        "Input contains two flat integer sequences of length at most 1000 with no tree, graph, or recursive structure; solver is fully iterative.",
    )

    mem_a = [MIN_VAL + (i * 1_999_993) % 2_000_000_000 for i in range(MAX_LEN)]
    mem_b = [MAX_VAL - (j * 1_999_979) % 2_000_000_000 for j in range(MAX_LEN)]
    suite.add("17_memory", "full_pair_buffer", fmt(mem_a, mem_b))

    suite.skip(
        "18_precision",
        "Statement restricts all sequence values and the output length to exact integers with no division or floating-point operations.",
    )

    col_a = [(i * 65536) % 1_000_000_000 for i in range(MAX_LEN)]
    col_b = [(j * 65536 + 1000003) % 1_000_000_000 for j in range(MAX_LEN)]
    suite.add("19_collision", "power_of_two_keys", fmt(col_a, col_b))
    col_prime_a = [((i * 1000003) % 1_000_000_000) - 500_000_000 for i in range(MAX_LEN)]
    col_prime_b = [((j * 1000003) % 1_000_000_000) - 500_000_000 for j in range(MAX_LEN)]
    suite.add("19_collision", "prime_mod_keys", fmt(col_prime_a, col_prime_b))

    suite.add("20_heuristic_trap", "most_freq_diff_trap", fmt(
        [10, 20, 30, 40, 50, 1000, 1010, 1020, 1030],
        [50, 40, 30, 20, 10, 1100, 1110, 1120, 1130],
    ))
    suite.add("20_heuristic_trap", "plain_lcs_trap", fmt(
        [1, 5, 2, 9, 3, 14],
        [101, 105, 102, 109, 103, 114],
    ))
    suite.add("20_heuristic_trap", "greedy_order_trap", fmt(
        [0, 10, 20, 30, 40],
        [40, 0, 10, 20, 30],
    ))

    report = suite.write()
    print(
        f"generated LCDS: level={report['suite_level']} "
        f"cases={report['case_count']} unique={report['unique_inputs']} "
        f"seeds={report['random_seed_count']} "
        f"max_in={report['max_input_bytes']}/{MAX_INPUT_BYTES} "
        f"max_out={report['max_output_bytes']}/{MAX_OUTPUT_BYTES}"
    )


if __name__ == "__main__":
    main()
