#!/usr/bin/env python3
"""Level-2 hard-case suite generator for SPOJ NSQUARE2."""
from __future__ import annotations

import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_A = 100000
MAX_N = 100
MAX_Q = 100000
MAX_INPUT_BYTES = 1100007
MAX_OUTPUT_BYTES = 20600000


def build_oracle_tables():
    lim = math.isqrt(MAX_A)
    min_c = [-1] * (MAX_A + 1)
    min_d = [0] * (MAX_A + 1)
    for c in range(lim + 1):
        c2 = c * c
        for d in range(c, lim + 1):
            s = c2 + d * d
            if s > MAX_A:
                break
            if min_c[s] == -1:
                min_c[s] = c
                min_d[s] = d

    is_s3 = [True] * (MAX_A + 1)
    p = 1
    while p <= MAX_A:
        m = 7 * p
        step = 8 * p
        while m <= MAX_A:
            is_s3[m] = False
            m += step
        p <<= 2

    tail = [""] * (MAX_A + 1)
    for a_val in range(MAX_A + 1):
        x = 0
        if not is_s3[a_val]:
            t = a_val
            q = 1
            while (t & 3) == 0:
                t >>= 2
                q <<= 1
            x = 1 if q == 1 else (q >> 1)
        r3 = a_val - x * x
        y = x
        while min_c[r3 - y * y] == -1:
            y += 1
        r2 = r3 - y * y
        z = min_c[r2]
        w = min_d[r2]
        tail[a_val] = f"{x} {y} {z} {w}"
    return tail


TAIL_TABLE = build_oracle_tables()
ZERO_PREFIX = ["0 " * k for k in range(MAX_N - 3)]


def verify_small_bruteforce():
    for target in range(1, 201):
        best = None
        lim = math.isqrt(target)
        for a in range(lim + 1):
            ra = target - a * a
            for b in range(a, math.isqrt(ra) + 1):
                rb = ra - b * b
                for c in range(b, math.isqrt(rb) + 1):
                    rc = rb - c * c
                    d = math.isqrt(rc)
                    if d >= c and d * d == rc:
                        best = f"{a} {b} {c} {d}"
                        break
                if best is not None:
                    break
            if best is not None:
                break
        if TAIL_TABLE[target] != best:
            raise AssertionError(
                f"oracle mismatch for A={target}: {TAIL_TABLE[target]} vs {best}"
            )


def solve_query(n: int, a: int) -> str:
    if n < 4 or n > MAX_N or a < 0 or a > MAX_A:
        return "Impossible"
    return ZERO_PREFIX[n - 4] + TAIL_TABLE[a]


def oracle(text: str) -> str:
    tokens = text.split()
    if not tokens:
        return ""
    q = int(tokens[0])
    out = []
    idx = 1
    for _ in range(q):
        n = int(tokens[idx])
        a = int(tokens[idx + 1])
        idx += 2
        out.append(solve_query(n, a))
    return "\n".join(out) + ("\n" if out else "")


def format_case(pairs: list[tuple[int, int]]) -> str:
    lines = [str(len(pairs))]
    lines.extend(f"{n} {a}" for n, a in pairs)
    return "\n".join(lines) + "\n"


def make_random_block(rng, per_seed: int) -> str:
    q = rng.randint(25, per_seed)
    pairs = []
    for _ in range(q):
        mode = rng.random()
        if mode < 0.2:
            n = rng.choice((4, 5, 6, 99, 100))
        else:
            n = rng.randint(4, MAX_N)
        if mode < 0.15:
            k = rng.randint(0, 7)
            a = min(MAX_A, (4 ** k) * (8 * rng.randint(0, 50) + 7))
            if a == 0:
                a = 7
        elif mode < 0.25:
            r = rng.randint(1, 316)
            a = max(1, min(MAX_A, r * r + rng.choice((-1, 0, 1))))
        else:
            a = rng.randint(1, MAX_A)
        pairs.append((n, a))
    return format_case(pairs)


def build_suite() -> Suite:
    verify_small_bruteforce()
    suite = Suite(
        "NSQUARE2",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("1\n4 16\n")
    suite.add("01_sample", "sample2", "1\n4 15\n")

    suite.add("02_tiny", "min_one", "1\n4 1\n")
    suite.add("02_tiny", "min_two", "1\n4 2\n")
    suite.add("02_tiny", "min_three", "1\n4 3\n")
    suite.add("02_tiny", "n4_a4", "1\n4 4\n")
    suite.add("02_tiny", "n5_a1", "1\n5 1\n")
    suite.add("02_tiny", "n100_a1", "1\n100 1\n")

    suite.add(
        "03_boundary",
        "edges",
        format_case([
            (4, 1),
            (4, 2),
            (4, 3),
            (4, 4),
            (4, 7),
            (4, 8),
            (4, 15),
            (4, 16),
            (4, 28),
            (4, 99999),
            (4, 100000),
            (5, 1),
            (5, 100000),
            (99, 1),
            (99, 100000),
            (100, 1),
            (100, 49152),
            (100, 99999),
            (100, 100000),
        ]),
    )

    suite.add("03_boundary", "a_max_only", "1\n4 100000\n")
    suite.add("03_boundary", "a_max_n100", "1\n100 100000\n")
    suite.add("03_boundary", "worst_49152_n4", "1\n4 49152\n")

    sorted_pairs = [(4 + (i % 97), i + 1) for i in range(200)]
    rev_pairs = [(100 - (i % 97), MAX_A - i) for i in range(200)]
    equal_pairs = [(100, 49152)] * 120
    alt_pairs = [(4 if i % 2 == 0 else 100, 1 if i % 2 == 0 else 100000) for i in range(200)]
    suite.add("04_structured", "sorted", format_case(sorted_pairs))
    suite.add("04_structured", "reverse", format_case(rev_pairs))
    suite.add("04_structured", "all_equal", format_case(equal_pairs))
    suite.add("04_structured", "alternating", format_case(alt_pairs))
    pow4_pairs = [(4 + k, 4 ** k) for k in range(9)] + [(100, 7 * (4 ** k)) for k in range(8) if 7 * (4 ** k) <= MAX_A]
    suite.add("04_structured", "powers_of_4", format_case(pow4_pairs))

    adv_vals = []
    p = 1
    while 3 * p <= MAX_A:
        adv_vals.append(3 * p)
        p *= 4
    p = 1
    while 7 * p <= MAX_A:
        for m in (0, 1, 2, 3, 5, 10, 50, 200, 1000):
            v = p * (8 * m + 7)
            if v <= MAX_A:
                adv_vals.append(v)
        p *= 4
    adv_vals = sorted(set(adv_vals))
    adv_pairs = [(100, v) for v in adv_vals] + [(4, v) for v in adv_vals]
    suite.add("05_adversarial", "four_square_and_three_x_pow4", format_case(adv_pairs))

    suite.random_cases(make_random_block, seeds=32, per_seed=50)

    exh_pairs = [(n, a) for n in range(4, 8) for a in range(1, 33)]
    suite.add("07_exhaustive", "n4_7_a1_32", format_case(exh_pairs))

    suite.add("08_max_input", "max_q_n100_a100000", "100000\n" + "100 100000\n" * MAX_Q)

    suite.add("09_max_output", "max_q_n100_a49152", "100000\n" + "100 49152\n" * MAX_Q)

    fmt_text = (
        "\n  4  \n\n"
        "   4    16   \n"
        "100\t15\n\n"
        "  5   49152  \n"
        "4   100000"
    )
    suite.add("10_format", "spaces_and_blanks", fmt_text)
    suite.add("10_format", "tabs_and_trailing_spaces", "  2  \n\n\t4\t28  \n100   49152   \n\n")

    state_pairs = [
        (100, 49152),
        (4, 15),
        (100, 1),
        (4, 100000),
        (50, 28),
        (100, 49152),
        (4, 1),
        (99, 99999),
        (4, 28),
        (100, 15),
        (4, 49152),
        (100, 100000),
    ] * 10
    suite.add("11_state", "interleaved_cache_and_prefix", format_case(state_pairs))

    num_pairs = []
    for k in (1, 2, 3, 4, 7, 8, 15, 16, 31, 32, 63, 64, 127, 128, 255, 256, 315, 316):
        sq = k * k
        for d in (-1, 0, 1):
            v = sq + d
            if 1 <= v <= MAX_A:
                num_pairs.append((4, v))
                num_pairs.append((100, v))
    for k in range(8):
        v = (4 ** k) * 7
        if v <= MAX_A:
            num_pairs.append((4, v))
            num_pairs.append((100, v))
            if v > 1:
                num_pairs.append((4, v - 1))
            if v < MAX_A:
                num_pairs.append((4, v + 1))
    suite.add("12_numeric", "squares_and_powers", format_case(num_pairs))

    long_lines = ["100000"]
    for i in range(MAX_Q):
        if i % 4 == 0:
            v = 49152
        elif i % 4 == 1:
            v = 100000 - (i % 99999)
        elif i % 4 == 2:
            v = 7 * (4 ** (i % 7))
            if v > MAX_A:
                v = 7
        else:
            v = 99999
        long_lines.append(f"4 {v}")
    suite.add("13_long_run", "max_q_n4_mixed", "\n".join(long_lines) + "\n")

    ext_lines = ["100000"]
    for i in range(MAX_Q):
        ext_lines.append(f"100 {MAX_A - i}")
    suite.add("14_extreme", "max_q_n100_all_distinct_desc", "\n".join(ext_lines) + "\n")

    env_raw = (
        "5\r\n"
        "004\t00016  \r\n"
        "0100   00015\r\n"
        "\r\n"
        "  0005\t049152\t\r\n"
        "004 100000\r\n"
        "0004 00028"
    )
    env_exp = "\n".join([
        solve_query(4, 16),
        solve_query(100, 15),
        solve_query(5, 49152),
        solve_query(4, 100000),
        solve_query(4, 28),
    ]) + "\n"
    suite.add("15_envelope", "crlf_leading_zeros_tabs_eof", env_raw, expected=env_exp, raw=True)

    suite.skip(
        "16_recursion",
        "Independent integer queries use iterative lookup tables with zero recursion or chains.",
    )

    mem_lines = ["10000"] + [f"4 {i}" for i in range(MAX_A - 9999, MAX_A + 1)]
    suite.add("17_memory", "top_10000_distinct_a", "\n".join(mem_lines) + "\n")

    prec_pairs = []
    for k in range(1, 317):
        sq = k * k
        for d in (-1, 0, 1):
            v = sq + d
            if 1 <= v <= MAX_A:
                prec_pairs.append((4, v))
    suite.add("18_precision", "every_square_boundary", format_case(prec_pairs))

    suite.skip(
        "19_collision",
        "Direct array indexing over 0..100000 uses no hash tables or collision resolution.",
    )

    trap_pairs = [
        (4, 12),
        (4, 16),
        (4, 18),
        (4, 23),
        (4, 24),
        (4, 27),
        (4, 28),
        (4, 31),
        (4, 32),
        (4, 48),
        (4, 60),
        (4, 63),
        (4, 96),
        (4, 112),
        (4, 192),
        (4, 240),
        (4, 448),
        (4, 768),
        (4, 960),
        (4, 3072),
        (4, 12288),
        (4, 24576),
        (4, 49152),
        (4, 98304),
        (100, 12),
        (100, 28),
        (100, 112),
        (100, 448),
        (100, 49152),
        (100, 98304),
    ]
    suite.add("20_heuristic_trap", "greedy_and_pow2_traps", format_case(trap_pairs))

    return suite


def main():
    suite = build_suite()
    report = suite.write()
    total = report["total_input_bytes"] + report["total_output_bytes"]
    print(
        f"NSQUARE2 suite: cases={report['case_count']} "
        f"seeds={report['random_seed_count']} "
        f"in={report['total_input_bytes']}B "
        f"out={report['total_output_bytes']}B "
        f"total={total}B"
    )


if __name__ == "__main__":
    main()
