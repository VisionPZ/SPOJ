#!/usr/bin/env python3
from __future__ import annotations

import math
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_T = 50
MAX_DIM = 1000000000
MAX_POW2 = 1 << 29
LOW_RATIO = Fraction(4, 5)
HIGH_RATIO = Fraction(5, 4)


def is_pow2(val: int) -> bool:
    return val > 0 and (val & (val - 1)) == 0


def brute_pair(sheet_h: int, sheet_w: int) -> tuple[int, int]:
    best_key = (-1, -1)
    best_pair = (0, 0)
    for height in range(1, sheet_h + 1):
        height_pow2 = is_pow2(height)
        for width in range(1, sheet_w + 1):
            if not (height_pow2 or is_pow2(width)):
                continue
            ratio = Fraction(height, width)
            if LOW_RATIO <= ratio <= HIGH_RATIO:
                key = (height * width, height)
                if key > best_key:
                    best_key = key
                    best_pair = (height, width)
    return best_pair


def oracle_pair(sheet_h: int, sheet_w: int) -> tuple[int, int]:
    best_key = (-1, -1)
    best_pair = (0, 0)
    exp = 0
    while (1 << exp) <= max(sheet_h, sheet_w):
        power = 1 << exp
        if power <= sheet_h:
            low_w = math.ceil(LOW_RATIO * power)
            high_w = min(sheet_w, math.floor(HIGH_RATIO * power))
            if low_w <= high_w:
                cand_w = high_w
                assert is_pow2(power)
                assert LOW_RATIO <= Fraction(power, cand_w) <= HIGH_RATIO
                key = (power * cand_w, power)
                if key > best_key:
                    best_key = key
                    best_pair = (power, cand_w)
        if power <= sheet_w:
            low_h = math.ceil(LOW_RATIO * power)
            high_h = min(sheet_h, math.floor(HIGH_RATIO * power))
            if low_h <= high_h:
                cand_h = high_h
                assert is_pow2(power)
                assert LOW_RATIO <= Fraction(cand_h, power) <= HIGH_RATIO
                key = (cand_h * power, cand_h)
                if key > best_key:
                    best_key = key
                    best_pair = (cand_h, power)
        exp += 1
    return best_pair


def oracle_text(text: str) -> str:
    tokens = text.split()
    test_count = int(tokens[0])
    out_lines = []
    pos = 1
    for _ in range(test_count):
        sheet_h = int(tokens[pos])
        sheet_w = int(tokens[pos + 1])
        pos += 2
        best_h, best_w = oracle_pair(sheet_h, sheet_w)
        out_lines.append(f"{best_h} {best_w}")
    return "\n".join(out_lines) + "\n"


def format_pairs(pairs: list[tuple[int, int]]) -> str:
    lines = [str(len(pairs))]
    for sheet_h, sheet_w in pairs:
        lines.append(f"{sheet_h} {sheet_w}")
    return "\n".join(lines) + "\n"


def verify_oracle() -> None:
    assert oracle_pair(2, 1) == (1, 1)
    assert oracle_pair(2, 2) == (2, 2)
    assert oracle_pair(5, 5) == (5, 4)
    assert oracle_pair(8, 6) == (5, 4)
    assert oracle_pair(10, 8) == (10, 8)
    assert oracle_pair(MAX_DIM, MAX_DIM) == (671088640, 536870912)
    for height in range(1, 45):
        for width in range(1, 45):
            assert oracle_pair(height, width) == brute_pair(height, width), (height, width)


def make_random_block(rng, count: int) -> str:
    pairs = []
    mode = rng.randrange(4)
    for idx in range(count):
        if mode == 0:
            pairs.append((rng.randint(1, MAX_DIM), rng.randint(1, MAX_DIM)))
        elif mode == 1:
            exp = rng.randint(0, 29)
            base = 1 << exp
            dh = rng.randint(-base // 3, base // 2 + 5)
            dw = rng.randint(-base // 3, base // 2 + 5)
            h_val = max(1, min(MAX_DIM, base + dh))
            w_val = max(1, min(MAX_DIM, base + dw))
            if idx % 3 == 0:
                w_val = max(1, min(MAX_DIM, (h_val * 4) // 5 + rng.randint(-2, 2)))
            pairs.append((h_val, w_val))
        elif mode == 2:
            pairs.append((rng.randint(1, 200), rng.randint(1, 200)))
        else:
            big = rng.randint(MAX_POW2 - 1000, MAX_DIM)
            other = rng.randint(1, MAX_DIM)
            if idx % 2 == 0:
                pairs.append((big, other))
            else:
                pairs.append((other, big))
    return format_pairs(pairs)


def make_exhaustive_blocks() -> list[tuple[str, str]]:
    all_pairs = [(h, w) for h in range(1, 13) for w in range(1, 13)]
    blocks = []
    chunk = 48
    for idx in range(0, len(all_pairs), chunk):
        part = all_pairs[idx:idx + chunk]
        blocks.append((f"grid_{idx // chunk:02d}", format_pairs(part)))
    return blocks


def main() -> None:
    verify_oracle()
    max_in_bytes = len(format_pairs([(MAX_DIM, MAX_DIM)] * MAX_T).encode("utf-8"))
    max_out_bytes = len(oracle_text(format_pairs([(MAX_DIM, MAX_DIM)] * MAX_T)).encode("utf-8"))
    suite = Suite(
        "WPC4C",
        oracle_text,
        ROOT,
        level=2,
        max_input_bytes=max_in_bytes,
        max_output_bytes=max_out_bytes,
    )

    suite.sample("2\n2 1\n2 2\n")

    suite.add("02_tiny", "minimal_one", format_pairs([(1, 1)]))
    suite.add("02_tiny", "small_ratios", format_pairs([
        (1, 2), (2, 1), (1, 3), (3, 1), (2, 3), (3, 2), (3, 3), (3, 4), (4, 3),
        (4, 4), (4, 5), (5, 4), (5, 5), (5, 6), (6, 5),
    ]))
    suite.add("02_tiny", "unit_axis", format_pairs([(1, k) for k in range(1, 26)] + [(k, 1) for k in range(2, 26)]))

    pow_boundaries = []
    for exp in range(0, 30):
        p = 1 << exp
        pow_boundaries.append((p, p))
        if p > 1:
            pow_boundaries.append((p - 1, p))
    suite.add("03_boundary", "powers_of_two", format_pairs(pow_boundaries[:50]))

    high_boundaries = [
        (1, MAX_DIM), (MAX_DIM, 1),
        (2, MAX_DIM), (MAX_DIM, 2),
        (MAX_DIM, MAX_DIM), (MAX_DIM - 1, MAX_DIM), (MAX_DIM, MAX_DIM - 1),
        (MAX_POW2, MAX_DIM), (MAX_DIM, MAX_POW2),
        (MAX_POW2 - 1, MAX_POW2 - 1), (MAX_POW2 + 1, MAX_POW2 + 1),
        (MAX_POW2 - 1, MAX_DIM), (MAX_DIM, MAX_POW2 - 1),
        (671088640, 536870912), (536870912, 671088640),
        (671088639, 536870912), (536870912, 671088639),
        (671088641, 536870912), (536870912, 671088641),
        (429496729, 536870912), (429496730, 536870912),
        (536870912, 429496729), (536870912, 429496730),
        (268435456, 335544320), (335544320, 268435456),
        (214748364, 268435456), (214748365, 268435456),
        (268435456, 214748364), (268435456, 214748365),
    ]
    suite.add("03_boundary", "max_and_ratio_edges", format_pairs(high_boundaries))

    exact_ratios = []
    for exp in range(2, 27):
        p = 1 << exp
        q = p // 4
        exact_ratios.append((5 * q, p))
        exact_ratios.append((p, 5 * q))
    suite.add("03_boundary", "exact_5_to_4", format_pairs(exact_ratios[:50]))

    suite.add("04_structured", "increasing_squares", format_pairs([(k * k, k * k) for k in range(1, 51)]))
    suite.add("04_structured", "decreasing_squares", format_pairs([(k * k, k * k) for k in range(50, 0, -1)]))
    suite.add("04_structured", "alternating_extremes", format_pairs([
        (MAX_DIM, 1) if i % 2 == 0 else (1, MAX_DIM) for i in range(50)
    ]))
    fibs = [1, 2]
    while len(fibs) < 44:
        fibs.append(fibs[-1] + fibs[-2])
    fib_pairs = [(fibs[i], fibs[i + 1]) for i in range(42) if fibs[i + 1] <= MAX_DIM]
    suite.add("04_structured", "fibonacci_pairs", format_pairs(fib_pairs))

    fallback_pairs = []
    for exp in range(3, 28):
        p = 1 << exp
        low_needed = (4 * p + 4) // 5
        fallback_pairs.append((p, low_needed - 1))
        fallback_pairs.append((low_needed - 1, p))
    suite.add("05_adversarial", "fallback_below_ratio", format_pairs(fallback_pairs[:50]))

    tie_pairs = []
    for exp in range(2, 27):
        p = 1 << exp
        five_quarter = (5 * p) // 4
        tie_pairs.append((five_quarter, five_quarter))
        tie_pairs.append((five_quarter + 1, five_quarter))
    suite.add("05_adversarial", "tie_break_squares", format_pairs(tie_pairs[:50]))

    near_miss_pairs = []
    for exp in range(3, 28):
        p = 1 << exp
        low_needed = (4 * p + 4) // 5
        near_miss_pairs.append((p, low_needed))
        near_miss_pairs.append((low_needed, p))
    suite.add("05_adversarial", "exact_lower_bound", format_pairs(near_miss_pairs[:50]))

    suite.random_cases(make_random_block, seeds=32, per_seed=50)
    suite.exhaustive_cases(make_exhaustive_blocks)

    suite.add("08_max_input", "all_max_dim", format_pairs([(MAX_DIM, MAX_DIM)] * MAX_T))
    suite.add("08_max_input", "all_ten_digit_distinct", format_pairs([
        (MAX_DIM - i, MAX_DIM - i // 2) for i in range(MAX_T)
    ]))

    suite.add("09_max_output", "max_output_distinct", format_pairs([
        (MAX_DIM - 100 - i, MAX_DIM - 200 - i) for i in range(MAX_T)
    ]))

    suite.add("10_format", "blank_lines", "3\n\n  2   1  \n\n\n  5   5\n\n10\t8\n")
    suite.add("10_format", "crlf_lines", "4\r\n2 1\r\n2 2\r\n8 6\r\n10 8\r\n", raw=True,
              expected=oracle_text("4\n2 1\n2 2\n8 6\n10 8\n"))
    suite.add("10_format", "single_line_spaces", "5   2 1   2 2   5 4   4 5   100 100   \n")

    suite.add("11_state", "big_then_small", format_pairs(
        [(MAX_DIM, MAX_DIM), (1, 1), (MAX_DIM, MAX_DIM), (2, 1), (671088640, 536870912), (3, 2)] * 8
    ))
    suite.add("11_state", "repeated_identical", format_pairs([(8, 6)] * 50))

    int32_overflow = []
    for k in range(1, 26):
        int32_overflow.append((MAX_POW2 + k * 1000, 671088640 + k * 1000))
        int32_overflow.append((671088640 + k * 1000, MAX_POW2 + k * 1000))
    suite.add("12_numeric", "int32_overflow_area", format_pairs(int32_overflow))

    numeric_boundaries = [
        (MAX_POW2, 429496728), (MAX_POW2, 429496729), (MAX_POW2, 429496730), (MAX_POW2, 429496731),
        (429496728, MAX_POW2), (429496729, MAX_POW2), (429496730, MAX_POW2), (429496731, MAX_POW2),
        (MAX_POW2, 671088638), (MAX_POW2, 671088639), (MAX_POW2, 671088640), (MAX_POW2, 671088641),
        (671088638, MAX_POW2), (671088639, MAX_POW2), (671088640, MAX_POW2), (671088641, MAX_POW2),
        (536870911, 536870911), (536870911, 671088640), (671088640, 536870911),
        (1000000000, 429496729), (429496729, 1000000000),
        (1000000000, 429496730), (429496730, 1000000000),
        (1000000000, 800000000), (800000000, 1000000000),
        (999999999, 799999999), (799999999, 999999999),
    ]
    suite.add("12_numeric", "ratio_and_power_edges", format_pairs(numeric_boundaries))

    suite.add("13_long_run", "full_scan_fifty", format_pairs([
        (MAX_DIM - i * 3, MAX_DIM - i * 5) for i in range(MAX_T)
    ]))
    suite.add("13_long_run", "fallback_full_scan", format_pairs([
        (MAX_POW2 - i, 429496729 - i) for i in range(MAX_T)
    ]))

    suite.add("14_extreme", "combined_maxima", format_pairs([
        (MAX_DIM, MAX_DIM) if i % 5 == 0 else
        (671088640, 536870912) if i % 5 == 1 else
        (536870912, 671088640) if i % 5 == 2 else
        (MAX_DIM, 429496730) if i % 5 == 3 else
        (429496730, MAX_DIM)
        for i in range(MAX_T)
    ]))

    suite.add("15_envelope", "no_trailing_newline", "2\n2 1\n5 5", raw=True,
              expected=oracle_text("2\n2 1\n5 5\n"))
    suite.add("15_envelope", "leading_zeros", "0003\n0000000002 0000000001\n0000000005 0000000005\n0000001024 0000001280\n")
    suite.add("15_envelope", "tabs_crlf_spaces", "  2 \t\r\n\t\r\n  8\t\t6  \r\n \t 1000000000   1000000000  ", raw=True,
              expected=oracle_text("2\n8 6\n1000000000 1000000000\n"))
    suite.add("15_envelope", "blank_separators", "\n\n2\n   \n16 20\n\t\n20 16\n   \n", raw=True,
              expected=oracle_text("2\n16 20\n20 16\n"))

    suite.skip(
        "16_recursion",
        "The statement gives independent integer pairs (x, y) up to 10^9 with no graph, tree, or recursive definition; iterating powers of 2 up to 2^29 is strictly iterative.",
    )
    suite.skip(
        "17_memory",
        "The statement has at most T <= 50 independent integer pairs with no array, matrix, or dynamic structure to store; each pair runs in constant extra memory.",
    )

    precision_pairs = []
    for exp in range(2, 29):
        p = 1 << exp
        exact_lo = (4 * p + 4) // 5
        exact_hi = (5 * p) // 4
        precision_pairs.append((p, exact_lo))
        if exact_lo > 1:
            precision_pairs.append((p, exact_lo - 1))
        if exact_hi <= MAX_DIM:
            precision_pairs.append((exact_hi, p))
    suite.add("18_precision", "exact_four_fifths_and_five_fourths", format_pairs(precision_pairs[:50]))
    precision_high = []
    for exp in range(20, 30):
        p = 1 << exp
        lo = (4 * p + 4) // 5
        hi = (5 * p) // 4
        precision_high.extend([
            (lo, p), (lo - 1, p), (lo + 1, p),
            (p, hi), (p, hi - 1),
        ])
    suite.add("18_precision", "high_magnitude_ratios", format_pairs(precision_high[:50]))

    suite.skip(
        "19_collision",
        "The statement processes T <= 50 integer dimension pairs directly with arithmetic formulas and uses no hash table, dictionary, or key-lookup container.",
    )

    suite.add("20_heuristic_trap", "largest_pow2_infeasible", format_pairs([
        (8, 6), (6, 8), (16, 12), (12, 16), (32, 25), (25, 32),
        (64, 51), (51, 64), (128, 102), (102, 128), (256, 204), (204, 256),
        (512, 409), (409, 512), (1024, 819), (819, 1024),
        (MAX_POW2, 429496729), (429496729, MAX_POW2),
        (268435456, 214748364), (214748364, 268435456),
    ]))
    suite.add("20_heuristic_trap", "square_and_height_tie_traps", format_pairs([
        (5, 5), (10, 8), (8, 10), (10, 10), (20, 16), (16, 20), (20, 20),
        (40, 32), (32, 40), (40, 40), (80, 64), (64, 80), (80, 80),
        (671088640, 671088640), (671088640, 536870912), (536870912, 671088640),
        (335544320, 335544320), (167772160, 167772160), (83886080, 83886080),
        (41943040, 41943040), (20971520, 20971520), (10485760, 10485760),
    ]))

    report = suite.write()
    print(f"WPC4C suite written: {report['case_count']} cases, {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
