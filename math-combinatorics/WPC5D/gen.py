#!/usr/bin/env python3
from pathlib import Path
import itertools
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MOD = 1_000_000_007
MAX_CASES = 150_000
MAX_VAL = 1_000_000_000
MAX_INPUT_BYTES = len(f"{MAX_CASES}\n") + MAX_CASES * len(f"{MAX_VAL} {MAX_VAL}\n")
MAX_OUTPUT_BYTES = MAX_CASES * len(f"{MOD - 1}\n")
TEN_DIGIT_PAIR_A = (2, 474_848_250)
TEN_DIGIT_PAIR_B = (2, 525_151_759)


def brute_count(years, galaxies):
    total = 0
    for seq in itertools.product(range(galaxies), repeat=years):
        if seq[0] == 0:
            continue
        if seq.count(0) % 2 == 0:
            total += 1
    return total % MOD


def matrix_oracle_single(years, galaxies):
    if galaxies <= 1:
        return 0
    exponent = years - 1
    res_diag = 1
    res_off = 0
    base_diag = galaxies - 1
    base_off = 1
    while exponent:
        if exponent & 1:
            next_diag = (res_diag * base_diag + res_off * base_off) % MOD
            next_off = (res_diag * base_off + res_off * base_diag) % MOD
            res_diag, res_off = next_diag, next_off
        exponent >>= 1
        if exponent:
            next_diag = (base_diag * base_diag + base_off * base_off) % MOD
            next_off = (2 * base_diag * base_off) % MOD
            base_diag, base_off = next_diag, next_off
    return (res_diag * (galaxies - 1)) % MOD


def oracle_text(text):
    tokens = text.split()
    case_count = int(tokens[0])
    out = []
    pos = 1
    cache = {}
    for _ in range(case_count):
        years = int(tokens[pos])
        galaxies = int(tokens[pos + 1])
        pos += 2
        key = (years, galaxies)
        ans = cache.get(key)
        if ans is None:
            ans = matrix_oracle_single(years, galaxies)
            cache[key] = ans
        out.append(str(ans))
    return "\n".join(out) + "\n"


def format_cases(pairs):
    return f"{len(pairs)}\n" + "".join(f"{years} {galaxies}\n" for years, galaxies in pairs)


def verify_oracle():
    assert matrix_oracle_single(1, 4) == 3
    assert matrix_oracle_single(1, 1) == 0
    assert matrix_oracle_single(3, 2) == 2
    assert matrix_oracle_single(4, 3) == 28
    assert matrix_oracle_single(TEN_DIGIT_PAIR_A[0], TEN_DIGIT_PAIR_A[1]) == 1_000_000_002
    assert matrix_oracle_single(TEN_DIGIT_PAIR_B[0], TEN_DIGIT_PAIR_B[1]) == 1_000_000_002
    for years in range(1, 6):
        for galaxies in range(1, 5):
            assert matrix_oracle_single(years, galaxies) == brute_count(years, galaxies)


def make_random_block(rng, count):
    pairs = []
    for index in range(count):
        mode = index % 5
        if mode == 0:
            years = rng.randint(1, 20)
            galaxies = rng.randint(1, 20)
        elif mode == 1:
            years = rng.randint(1, 10_000)
            galaxies = rng.randint(1, MAX_VAL)
        elif mode == 2:
            years = rng.randint(1, MAX_VAL)
            galaxies = rng.randint(1, 10)
        elif mode == 3:
            years = rng.randint(MAX_VAL - 10_000, MAX_VAL)
            galaxies = rng.randint(MAX_VAL - 10_000, MAX_VAL)
        else:
            years = rng.randint(1, MAX_VAL)
            galaxies = rng.randint(1, MAX_VAL)
        pairs.append((years, galaxies))
    return format_cases(pairs)


def main():
    verify_oracle()
    suite = Suite(
        "WPC5D",
        oracle_text,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("1\n1 4\n")

    suite.add("02_tiny", "min_all", format_cases([(1, 1)]))
    suite.add("02_tiny", "small_mix", format_cases([
        (1, 1), (1, 2), (1, 3), (1, 4),
        (2, 1), (2, 2), (2, 3),
        (3, 1), (3, 2), (3, 3),
    ]))
    suite.add("02_tiny", "k_one_sweep", format_cases([(years, 1) for years in range(1, 15)]))
    suite.add("02_tiny", "k_two_sweep", format_cases([(years, 2) for years in range(1, 15)]))

    suite.add("03_boundary", "extremes", format_cases([
        (1, 1),
        (1, 2),
        (1, MAX_VAL),
        (2, 1),
        (2, 2),
        (2, MAX_VAL),
        (3, MAX_VAL),
        (MAX_VAL, 1),
        (MAX_VAL, 2),
        (MAX_VAL, 3),
        (MAX_VAL, MAX_VAL - 1),
        (MAX_VAL, MAX_VAL),
    ]))
    suite.add("03_boundary", "around_mod_root", format_cases([
        (2, 31_622),
        (2, 31_623),
        (2, 31_624),
        (2, 31_625),
        TEN_DIGIT_PAIR_A,
        TEN_DIGIT_PAIR_B,
        (2, 500_000_004),
        (2, 500_000_005),
    ]))
    suite.add("03_boundary", "k_two_large_n", format_cases([
        (1, 2), (2, 2), (3, 2), (31, 2), (32, 2), (33, 2),
        (63, 2), (64, 2), (65, 2), (536_870_912, 2), (MAX_VAL - 1, 2), (MAX_VAL, 2),
    ]))
    suite.add("03_boundary", "n_one_large_k", format_cases([
        (1, 1), (1, 2), (1, 3), (1, 100_000_000), (1, 100_000_001),
        (1, 500_000_003), (1, 500_000_004), (1, 999_999_999), (1, MAX_VAL),
    ]))

    suite.add("04_structured", "ascending", format_cases([
        (1 + idx * 1000, 1 + idx * 1000) for idx in range(200)
    ]))
    suite.add("04_structured", "descending", format_cases([
        (MAX_VAL - idx * 1000, MAX_VAL - idx * 1000) for idx in range(200)
    ]))
    suite.add("04_structured", "alternating", format_cases([
        (1 if idx % 2 == 0 else MAX_VAL, 2 if idx % 2 == 0 else MAX_VAL) for idx in range(200)
    ]))
    suite.add("04_structured", "powers_of_two", format_cases([
        ((1 << bit) + offset, 3 + bit * 7)
        for bit in range(0, 30)
        for offset in (0, 1, 2)
        if 1 <= (1 << bit) + offset <= MAX_VAL
    ]))

    suite.add("05_adversarial", "max_popcount_exp", format_cases([
        (536_870_912, MAX_VAL - idx) for idx in range(500)
    ] + [
        (939_524_096, MAX_VAL - idx) for idx in range(500)
    ] + [
        (805_306_368, MAX_VAL - idx) for idx in range(500)
    ]))
    suite.add("05_adversarial", "all_k_one_large_n", format_cases([
        (MAX_VAL - idx, 1) for idx in range(500)
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(lambda: [
        ("grid_1_6", format_cases([
            (years, galaxies)
            for years in range(1, 7)
            for galaxies in range(1, 7)
        ])),
        ("grid_n1_7_k1_5", format_cases([
            (years, galaxies)
            for years in range(1, 8)
            for galaxies in range(1, 6)
        ])),
    ])

    max_input_lines = [f"{MAX_CASES}\n"]
    for idx in range(MAX_CASES):
        max_input_lines.append(f"{MAX_VAL - (idx % 50)} {MAX_VAL - (idx % 5000)}\n")
    suite.add("08_max_input", "full_ten_digit_pairs", "".join(max_input_lines))

    max_output_lines = [f"{MAX_CASES}\n"]
    for idx in range(MAX_CASES):
        pair = TEN_DIGIT_PAIR_A if idx % 2 == 0 else TEN_DIGIT_PAIR_B
        max_output_lines.append(f"{pair[0]} {pair[1]}\n")
    suite.add("09_max_output", "full_ten_digit_outputs", "".join(max_output_lines))

    suite.add(
        "10_format",
        "blanks_and_spaces",
        "   4   \n\n  1   4  \n\n   3\t2   \n  2  3  \n\n  1000000000   1000000000  \n",
    )
    suite.add(
        "10_format",
        "crlf_and_gaps",
        "4\r\n\r\n1 4\r\n5 4\r\n\r\n1 1\r\n3 3\r\n",
        raw=True,
        expected="3\n408\n0\n10\n",
    )

    state_block = [(1, 1), (1, 4), (3, 2), (2, 2), (10, 10), (MAX_VAL, MAX_VAL), (1, 2)]
    suite.add("11_state", "repeated_mixed", format_cases(state_block * 20))
    suite.add("11_state", "zero_then_max", format_cases(
        [(MAX_VAL, 1)] * 50 + [(MAX_VAL, MAX_VAL)] * 50 + [(1, MAX_VAL)] * 50 + [(1, 1)] * 50
    ))

    suite.add("12_numeric", "mod_edges", format_cases([
        (1, MAX_VAL),
        (2, MAX_VAL),
        (2, MAX_VAL - 1),
        (2, MAX_VAL - 7),
        (3, MAX_VAL),
        (4, MAX_VAL),
        (MAX_VAL, MAX_VAL),
        (MAX_VAL - 1, MAX_VAL),
        (MAX_VAL - 2, MAX_VAL - 1),
        TEN_DIGIT_PAIR_A,
        TEN_DIGIT_PAIR_B,
        (2, 1_000_000_000),
        (MOD - 1, 2),
        (MOD - 2, 2),
        (MOD - 1, 3),
        (MOD - 1, 5),
        (MOD - 1, 1_000_000_000),
    ]))
    suite.add("12_numeric", "odd_even_sum_halving", format_cases([
        (years, galaxies)
        for years in (2, 3, 4, 5, 6, 7, 10, 31, 63, 127)
        for galaxies in (2, 3, 4, 5, 1000, 999_999_937, MAX_VAL)
    ]))

    long_run_lines = [f"{MAX_CASES}\n"]
    for idx in range(MAX_CASES):
        long_run_lines.append(f"536870912 {MAX_VAL - (idx % 10000)}\n")
    suite.add("13_long_run", "max_popcount_150k", "".join(long_run_lines))

    extreme_lines = [f"{MAX_CASES}\n"]
    for idx in range(MAX_CASES):
        years = 939_524_096 + (idx % 3)
        galaxies = 900_000_000 + (idx % 100_000_001)
        extreme_lines.append(f"{years} {galaxies}\n")
    suite.add("14_extreme", "combined_max_work", "".join(extreme_lines))

    suite.add(
        "15_envelope",
        "no_trailing_newline",
        "3\n1 4\n3 2\n1000000000 1000000000",
        raw=True,
        expected="3\n2\n137421302\n",
    )
    suite.add(
        "15_envelope",
        "leading_zeros_tabs_crlf",
        "\t00004\r\n   \t\r\n00001\t00004   \r\n0000000003   0000000002\r\n00002\t0474848250\r\n   \r\n0000000001 0000000001   ",
        raw=True,
        expected="3\n2\n1000000002\n0\n",
    )

    suite.skip(
        "16_recursion",
        "The modular exponentiation loop is purely iterative over at most 30 bits, with no tree, graph, or recursive structure in the statement.",
    )
    suite.skip(
        "17_memory",
        "Each test case (n, k) is independent and solved in O(1) memory with fixed-size I/O buffers; the statement defines no arrays, strings, or grids.",
    )
    suite.skip(
        "18_precision",
        "The statement asks for exact integer counts modulo 1000000007, with no floating-point values, fractions, or rounding tolerances.",
    )
    suite.skip(
        "19_collision",
        "The solution uses direct arithmetic without hash tables, maps, or sets, so hash collisions cannot occur for any legal (n, k) input.",
    )
    suite.skip(
        "20_heuristic_trap",
        "The formula computes an exact modular count of valid victory sequences; the statement involves no optimization, greedy choice, or approximation.",
    )

    suite.write()


if __name__ == "__main__":
    main()
