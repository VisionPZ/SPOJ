#!/usr/bin/env python3
from math import comb
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_N = 1_000_000_000
MAX_CASE_COUNT = 100_000
MAX_INPUT_BYTES = MAX_CASE_COUNT * len(f"{MAX_N}\n")
MAX_OUTPUT_BYTES = MAX_CASE_COUNT * 31
COINS_UNIT = (1, 1, 2, 5, 10)
PERIOD = 10


def poly_mul(first, second):
    out = [0] * (len(first) + len(second) - 1)
    for left_idx, left_val in enumerate(first):
        for right_idx, right_val in enumerate(second):
            out[left_idx + right_idx] += left_val * right_val
    return out


def build_residue_numerators():
    numerator = [1]
    for coin in COINS_UNIT:
        factor = [0] * PERIOD
        for power in range(0, PERIOD, coin):
            factor[power] = 1
        numerator = poly_mul(numerator, factor)
    buckets = [[] for _ in range(PERIOD)]
    for deg, coeff in enumerate(numerator):
        rem = deg % PERIOD
        quot = deg // PERIOD
        while len(buckets[rem]) <= quot:
            buckets[rem].append(0)
        buckets[rem][quot] += coeff
    return buckets


RESIDUE_NUMERATORS = build_residue_numerators()


def count_ways_exact(cents):
    reduced = cents // 5
    block_idx, rem_idx = divmod(reduced, PERIOD)
    total = 0
    for deg, coeff in enumerate(RESIDUE_NUMERATORS[rem_idx]):
        if block_idx >= deg:
            total += coeff * comb(block_idx - deg + 4, 4)
    return total


def verify_oracle_with_dp():
    limit = 1000
    dp = [0] * (limit + 1)
    dp[0] = 1
    for coin in (1, 5, 10, 25, 50):
        for amount in range(coin, limit + 1):
            dp[amount] += dp[amount - coin]
    for amount in range(limit + 1):
        got = count_ways_exact(amount)
        assert got == dp[amount], (amount, got, dp[amount])
    assert count_ways_exact(1) == 1
    assert count_ways_exact(13) == 4
    assert count_ways_exact(50) == 50
    assert count_ways_exact(100) == 292
    assert count_ways_exact(100_000_000) == 66666793333412666685000001
    assert count_ways_exact(1_000_000_000) == 666666793333341266666850000001


def oracle(text):
    tokens = text.split()
    return "\n".join(str(count_ways_exact(int(tok))) for tok in tokens) + ("\n" if tokens else "")


def format_lines(values):
    return "\n".join(str(v) for v in values) + "\n"


def make_random_block(rng, count):
    mode = rng.randrange(4)
    values = []
    for idx in range(count):
        if mode == 0:
            values.append(rng.randint(1, MAX_N))
        elif mode == 1:
            values.append(rng.randint(1, 500))
        elif mode == 2:
            values.append(rng.randint(MAX_N - 500_000, MAX_N))
        else:
            choice = idx % 5
            if choice == 0:
                values.append(rng.randint(1, 100))
            elif choice == 1:
                values.append(rng.randint(100, 100_000))
            elif choice == 2:
                values.append(rng.randint(100_000, 50_000_000))
            elif choice == 3:
                values.append(rng.randint(MAX_N - 10_000, MAX_N))
            else:
                values.append(rng.randint(1, MAX_N))
    return format_lines(values)


def build_suite():
    verify_oracle_with_dp()
    suite = Suite(
        "TPC07",
        oracle,
        ROOT,
        level=2,
        min_random_seeds=32,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("13\n100000000\n")

    suite.add("02_tiny", "one", "1\n")
    suite.add("02_tiny", "sub_nickel", format_lines([1, 2, 3, 4]))
    suite.add("02_tiny", "first_twenty", format_lines(list(range(1, 21))))

    suite.add("03_boundary", "coin_thresholds", format_lines([
        1, 4, 5, 6, 9, 10, 11, 24, 25, 26, 49, 50, 51, 99, 100, 101,
    ]))
    suite.add("03_boundary", "max_single", f"{MAX_N}\n")
    suite.add("03_boundary", "around_sample_large", format_lines([
        99_999_995, 99_999_999, 100_000_000, 100_000_001, 100_000_005,
    ]))
    suite.add("03_boundary", "top_window", format_lines(list(range(MAX_N - 55, MAX_N + 1))))

    suite.add("04_structured", "ascending_200", format_lines(list(range(1, 201))))
    suite.add("04_structured", "descending_200", format_lines(list(range(200, 0, -1))))
    suite.add("04_structured", "multiples_of_5", format_lines([5 * i for i in range(1, 101)]))
    suite.add("04_structured", "multiples_of_10", format_lines([10 * i for i in range(1, 101)]))
    suite.add("04_structured", "multiples_of_25", format_lines([25 * i for i in range(1, 101)]))
    suite.add("04_structured", "multiples_of_50", format_lines([50 * i for i in range(1, 101)]))
    suite.add("04_structured", "alternating_extremes", format_lines([1 if i % 2 == 0 else MAX_N for i in range(200)]))
    suite.add("04_structured", "all_equal_max", format_lines([MAX_N] * 200))
    suite.add("04_structured", "mod50_cycle_mid", format_lines([500_000_000 + r for r in range(50)]))

    limb_crossings = [
        499, 500, 501,
        10_000, 12_495, 12_500,
        1_000_000, 1_999_995, 2_000_000,
        10_000_000, 50_000_000,
        196_555_000, 196_555_500, 196_555_600,
        196_555_605, 196_555_610, 196_555_650,
    ]
    adversarial_values = []
    for base in (196_555_000, 500_000_000, 999_999_900):
        for offset in range(50):
            cand = base + offset
            if 1 <= cand <= MAX_N:
                adversarial_values.append(cand)
    suite.add("05_adversarial", "limb_crossings", format_lines(limb_crossings + adversarial_values))
    suite.add("05_adversarial", "max_k_all_remainders", format_lines([MAX_N - 49 + r for r in range(50)]))
    suite.add("05_adversarial", "zero_padded_limbs", format_lines([
        50 * 1000, 50 * 10_000, 50 * 100_000, 50 * 1_000_000,
        50 * 2_000_000, 50 * 10_000_000, 50 * 20_000_000,
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(lambda: [
        ("all_1_to_500", format_lines(list(range(1, 501)))),
    ])

    suite.add("08_max_input", "100k_max_n", f"{MAX_N}\n" * MAX_CASE_COUNT)

    max_out_values = [MAX_N - (idx % 51) for idx in range(MAX_CASE_COUNT)]
    suite.add("09_max_output", "100k_top_window", format_lines(max_out_values))

    suite.add(
        "10_format",
        "blank_lines_and_spaces",
        "   13  \n\n\t100000000\t\n\n  1   \n  50  \n\n1000000000\n",
        raw=True,
    )
    suite.add(
        "10_format",
        "crlf_lines",
        "13\r\n100000000\r\n1\r\n5\r\n10\r\n25\r\n50\r\n1000000000\r\n",
        expected=oracle("13 100000000 1 5 10 25 50 1000000000"),
        raw=True,
    )

    state_block = list(range(1, 51)) + list(range(MAX_N - 49, MAX_N + 1))
    suite.add("11_state", "repeated_mixed_blocks", format_lines(state_block * 20))

    numeric_values = []
    for base in (1, 1000, 100_000, 10_000_000, 100_000_000, 500_000_000, 999_999_950):
        for delta in range(10):
            cand = base + delta * 5
            if 1 <= cand <= MAX_N:
                numeric_values.append(cand)
    numeric_values.extend([
        (1 << 20), (1 << 24), (1 << 28), (1 << 29),
        999_999_999, 1_000_000_000,
    ])
    suite.add("12_numeric", "power_and_max_edges", format_lines(numeric_values))

    long_run_values = [MAX_N - 99 + (idx % 100) for idx in range(MAX_CASE_COUNT)]
    suite.add("13_long_run", "100k_near_max_all_mod50", format_lines(long_run_values))

    extreme_values = [MAX_N - (idx % 101) for idx in range(MAX_CASE_COUNT)]
    suite.add("14_extreme", "100k_combined_maxima", format_lines(extreme_values))

    suite.add(
        "15_envelope",
        "no_trailing_newline",
        "13\n100000000\n1000000000",
        expected=oracle("13 100000000 1000000000"),
        raw=True,
    )
    suite.add(
        "15_envelope",
        "leading_zeros_tabs_crlf",
        "  \t\r\n0000000013\t\r\n\n  00100000000\t \r\n\t0001000000000  ",
        expected=oracle("13 100000000 1000000000"),
        raw=True,
    )
    suite.add(
        "15_envelope",
        "huge_leading_zero_token",
        ("0" * 300_000) + "13\n" + ("0" * 5000) + "1000000000\n",
        expected=oracle("13 1000000000"),
        raw=True,
    )

    suite.skip(
        "16_recursion",
        "Statement asks for independent coin-change counts with no graph, tree, or recursive structure; solution is purely iterative.",
    )
    suite.skip(
        "17_memory",
        "Statement has no array-sized input structure beyond one integer n per line; solution uses fixed constant buffers only.",
    )
    suite.skip(
        "18_precision",
        "Statement defines an exact integer count of coin combinations with no floating-point values, rounding, or tolerances.",
    )
    suite.skip(
        "19_collision",
        "Statement has no keys, strings, or lookup queries requiring hashing; solution indexes a fixed 10-entry table by remainder.",
    )
    suite.skip(
        "20_heuristic_trap",
        "Statement asks for an exact combinatorial count with no optimization objective, greedy choice, or approximation allowed.",
    )

    return suite


if __name__ == "__main__":
    suite = build_suite()
    report = suite.write()
    print(f"wrote {report['case_count']} cases ({report['total_input_bytes']}B in, {report['total_output_bytes']}B out)")
