#!/usr/bin/env python3
from itertools import product
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MOD = 247383691
MAX_A = 1000000
MAX_B = 100
TARGET_INPUT_BYTES = 120000
TARGET_OUTPUT_BYTES = 95000

CHAR_POLY_CACHE = {}
BASE_ROW_CACHE = {}
ANSWER_CACHE = {}


def stirling_dp_base(cells):
    if cells in BASE_ROW_CACHE:
        return BASE_ROW_CACHE[cells]
    prev = [0] * (cells + 1)
    prev[0] = 1
    out = [0] * (cells + 1)
    if cells == 0:
        out[0] = 1
    for balls in range(1, cells + 1):
        curr = [0] * (cells + 1)
        limit = min(balls, cells)
        for k in range(1, limit + 1):
            curr[k] = (k * (prev[k] + prev[k - 1])) % MOD
        prev = curr
        out[balls] = prev[cells]
    BASE_ROW_CACHE[cells] = out
    return out


def char_poly(cells):
    if cells in CHAR_POLY_CACHE:
        return CHAR_POLY_CACHE[cells]
    poly = [1]
    for root in range(cells + 1):
        nxt = [0] * (len(poly) + 1)
        for idx, coeff in enumerate(poly):
            nxt[idx] = (nxt[idx] - coeff * root) % MOD
            nxt[idx + 1] = (nxt[idx + 1] + coeff) % MOD
        poly = nxt
    CHAR_POLY_CACHE[cells] = poly
    return poly


def poly_mul_mod(left, right, mod_poly):
    degree = len(mod_poly) - 1
    prod = [0] * (len(left) + len(right) - 1)
    for i, lv in enumerate(left):
        if lv:
            for j, rv in enumerate(right):
                prod[i + j] += lv * rv
    for i in range(len(prod) - 1, degree - 1, -1):
        lead = prod[i] % MOD
        if lead:
            base = i - degree
            for j in range(degree):
                prod[base + j] -= lead * mod_poly[j]
    return [prod[i] % MOD for i in range(degree)]


def count_surjections(balls, cells):
    if balls == 0:
        return 1 if cells == 0 else 0
    if balls < cells or cells == 0:
        return 0
    key = (balls, cells)
    if key in ANSWER_CACHE:
        return ANSWER_CACHE[key]
    base = stirling_dp_base(cells)
    if balls <= cells:
        ANSWER_CACHE[key] = base[balls]
        return base[balls]
    mod_poly = char_poly(cells)
    res = [0] * (cells + 1)
    res[0] = 1
    power = [0] * (cells + 1)
    power[1] = 1
    exp = balls
    while exp:
        if exp & 1:
            res = poly_mul_mod(res, power, mod_poly)
        exp >>= 1
        if exp:
            power = poly_mul_mod(power, power, mod_poly)
    total = 0
    for idx in range(cells + 1):
        total += res[idx] * base[idx]
    ans = total % MOD
    ANSWER_CACHE[key] = ans
    return ans


def brute_surjections(balls, cells):
    if cells == 0:
        return 1 if balls == 0 else 0
    total = 0
    for assign in product(range(cells), repeat=balls):
        if len(set(assign)) == cells:
            total += 1
    return total


def dp_table(max_balls, max_cells):
    dp = [[0] * (max_cells + 1) for _ in range(max_balls + 1)]
    dp[0][0] = 1
    for balls in range(1, max_balls + 1):
        for cells in range(1, min(balls, max_cells) + 1):
            dp[balls][cells] = (cells * (dp[balls - 1][cells] + dp[balls - 1][cells - 1])) % MOD
    return dp


def oracle(text):
    tokens = text.split()
    out = []
    for idx in range(0, len(tokens) - 1, 2):
        balls = int(tokens[idx])
        cells = int(tokens[idx + 1])
        out.append(str(count_surjections(balls, cells)))
    return "\n".join(out) + ("\n" if out else "")


def format_pairs(pairs):
    return "\n".join(f"{balls} {cells}" for balls, cells in pairs)


def verify_oracle():
    assert count_surjections(12, 4) == 14676024
    assert count_surjections(6, 3) == 540
    assert count_surjections(0, 0) == 1
    assert count_surjections(1000000, 100) == 184897661
    for balls in range(7):
        for cells in range(6):
            assert count_surjections(balls, cells) == brute_surjections(balls, cells)
    table = dp_table(30, 12)
    for balls in range(31):
        for cells in range(13):
            assert count_surjections(balls, cells) == table[balls][cells]


def make_random_block(rng, count):
    pairs = []
    mode = rng.randrange(3)
    for _ in range(count):
        if mode == 0:
            cells = rng.randint(0, MAX_B)
            balls = rng.randint(0, MAX_A)
        elif mode == 1:
            cells = rng.randint(1, MAX_B)
            balls = rng.randint(cells, MAX_A)
        else:
            cells = rng.randint(0, 20)
            balls = rng.randint(0, 25)
        pairs.append((balls, cells))
    return format_pairs(pairs)


def main():
    verify_oracle()
    suite = Suite(
        "BALLS",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=TARGET_INPUT_BYTES,
        max_output_bytes=TARGET_OUTPUT_BYTES,
    )

    suite.sample("12 4 \n6 3\n")

    suite.add("02_tiny", "zeros", format_pairs([(0, 0), (0, 1), (1, 0), (0, 2), (2, 0), (0, 100), (100, 0)]))
    suite.add("02_tiny", "ones", format_pairs([(1, 1), (2, 1), (1, 2), (5, 1), (1, 5), (2, 2), (3, 2)]))
    suite.add("02_tiny", "small_empty", format_pairs([(2, 3), (3, 4), (4, 5), (9, 10), (99, 100)]))

    suite.add("03_boundary", "min_max_combos", format_pairs([
        (0, 0), (0, 1), (0, MAX_B), (1, 0), (1, 1), (1, MAX_B),
        (MAX_B - 1, MAX_B), (MAX_B, MAX_B), (MAX_B + 1, MAX_B),
        (MAX_A - 1, MAX_B), (MAX_A, MAX_B), (MAX_A, MAX_B - 1),
        (MAX_A, 1), (MAX_A, 0), (MAX_A, 2),
    ]))
    suite.add("03_boundary", "just_around_diag", format_pairs(
        [(k - 1, k) for k in range(1, MAX_B + 1)]
        + [(k, k) for k in range(0, MAX_B + 1)]
        + [(k + 1, k) for k in range(1, MAX_B + 1)]
    ))
    suite.add("03_boundary", "high_a_low_b", format_pairs(
        [(MAX_A - d, b) for d in (0, 1, 2, 7, 100) for b in (0, 1, 2, 3, 4, 5, 10)]
    ))
    suite.add("03_boundary", "powers_of_two_a", format_pairs(
        [(1 << p, b) for p in range(0, 20) for b in (1, 2, 5, 17, 50, 100)]
    ))

    suite.add("04_structured", "ascending_b_fixed_a", format_pairs(
        [(500, b) for b in range(0, MAX_B + 1)]
    ))
    suite.add("04_structured", "descending_b_fixed_a", format_pairs(
        [(MAX_A, b) for b in range(MAX_B, -1, -1)]
    ))
    suite.add("04_structured", "all_equal", format_pairs([(1000, 10)] * 200))
    suite.add("04_structured", "alternating", format_pairs(
        [(0, 0) if i % 2 == 0 else (MAX_A, MAX_B) for i in range(200)]
    ))

    suite.add("05_adversarial", "all_ones_exp", format_pairs(
        [(524287, b) for b in (97, 98, 99, 100)] * 100
    ))
    suite.add("05_adversarial", "prime_cells_max_a", format_pairs(
        [(MAX_A - i, p) for i in range(20) for p in (2, 3, 5, 7, 11, 53, 89, 97)]
    ))
    suite.add("05_adversarial", "dense_bits_exp", format_pairs(
        [(983039 - i, 100) for i in range(60)] + [(786431, 99), (655359, 98), (999999, 100)]
    ))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    for chunk_idx, start_a in enumerate(range(0, 11, 2)):
        end_a = min(start_a + 1, 10)
        pairs = [(a, b) for a in range(start_a, end_a + 1) for b in range(0, 11)]
        suite.add("07_exhaustive", f"grid_{start_a}_{end_a}", format_pairs(pairs))

    suite.add("08_max_input", "ten_k_max_pairs", format_pairs([(MAX_A, MAX_B)] * 10000))

    max_out_pairs = [(MAX_A - (i % 40), 100) for i in range(10000)]
    suite.add("09_max_output", "ten_k_nine_digit", format_pairs(max_out_pairs))

    suite.add("10_format", "blank_lines", "\n\n12 4\n\n\n6 3\n\n0 0\n\n", raw=True)
    suite.add("10_format", "extra_spaces", "   12    4   \n  6   3\t\n   100   100   \n", raw=True)
    suite.add("10_format", "repeated_sample", "12 4 \n6 3\n" * 50, raw=True)

    suite.add("11_state", "repeated_mixed", format_pairs(
        [(1000000, 100), (0, 0), (5, 6), (12, 4), (6, 3), (100, 100), (1, 0), (0, 1)] * 25
    ))
    suite.add("11_state", "shrinking_b", format_pairs(
        [(500, 100), (500, 1), (500, 99), (500, 0), (500, 100), (500, 2)] * 20
    ))
    suite.add("11_state", "growing_after_zero", format_pairs(
        [(0, 0), (0, 100), (100, 0), (100, 100), (101, 100), (99, 100)] * 20
    ))

    suite.add("12_numeric", "mod_edges", format_pairs([
        (MAX_A, 2), (MAX_A - 1, 2), (100, 100), (99, 99), (12, 12), (13, 13),
        (20, 20), (50, 50), (MAX_A, 10), (MAX_A, 50), (MAX_A, 97), (MAX_A, 99),
    ]))
    suite.add("12_numeric", "cancellation", format_pairs(
        [(a, b) for b in (20, 40, 60, 80, 100) for a in (b, b + 1, b + 2, b + 10, b + 100)]
    ))
    suite.add("12_numeric", "large_smooth_exp", format_pairs(
        [(1000000, b) for b in (1, 2, 4, 8, 16, 32, 64, 96, 100)]
        + [(999983, b) for b in (1, 2, 4, 8, 16, 32, 64, 96, 100)]
    ))

    suite.add("13_long_run", "ten_k_worst_exp", format_pairs([(524287, 100)] * 10000))

    extreme_pairs = [(MAX_A - (i % 20), 100 - (i % 2)) for i in range(10000)]
    suite.add("14_extreme", "combined_max", format_pairs(extreme_pairs))

    suite.add("15_envelope", "no_trailing_nl", "12 4\n6 3\n1000000 100", raw=True)
    suite.add("15_envelope", "leading_zeros", "000012 0004\n000000 0000\n0001000000 000100\n", raw=True)
    suite.add("15_envelope", "crlf_tabs", "12\t4\r\n6\t3\r\n\r\n0\t0\r\n5\t5\r\n", raw=True)
    suite.add("15_envelope", "trailing_and_blanks", "12 4   \t\r\n   \r\n6 3   \r\n1000000 100", raw=True)

    suite.add("17_memory", "ten_k_high_b_sweep", format_pairs(
        [(999960 + (i % 41), 90 + (i % 11)) for i in range(10000)]
    ))

    suite.skip(
        "16_recursion",
        "No graphs, trees, or nested expressions exist; each line gives two flat integers A and B computed iteratively.",
    )
    suite.skip(
        "18_precision",
        "All outputs are exact integer counts modulo 247383691; no floating-point values or rounding exist in the statement.",
    )
    suite.skip(
        "19_collision",
        "The only index range is B from 0 to 100 stored in fixed flat arrays; no hash tables or string keys are used.",
    )
    suite.skip(
        "20_heuristic_trap",
        "The problem asks for an exact combinatorial count modulo 247383691 with no optimization objective or greedy choice.",
    )

    report = suite.write()
    print(f"wrote {report['case_count']} cases, {report['unique_inputs']} unique, "
          f"seeds={report['random_seed_count']}, "
          f"in={report['max_input_bytes']}B, out={report['max_output_bytes']}B")


if __name__ == "__main__":
    main()
