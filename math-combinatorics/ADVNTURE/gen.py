#!/usr/bin/env python3
import math
import pathlib
import random
import sys

MOD = 1000000007
MAX_COORD = 50000
MAX_T = 1000
MAX_K = 10
MAX_INPUT_BYTES = 5 + MAX_T * 21
MAX_OUTPUT_BYTES = MAX_T * 11

ROOT = pathlib.Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def brute_single(limit_a, limit_b, limit_c, activity):
    total = 0
    for x in range(limit_a + 1):
        for y in range(limit_b + 1):
            xy = math.gcd(x, y)
            for z in range(limit_c + 1):
                if x == 0 and y == 0 and z == 0:
                    continue
                g = math.gcd(xy, z)
                total = (total + pow(activity, g, MOD)) % MOD
    return total


def inclusion_exclusion_single(limit_a, limit_b, limit_c, activity):
    max_side = max(limit_a, limit_b, limit_c)
    if max_side == 0:
        return 0
    if activity == 1:
        return ((limit_a + 1) * (limit_b + 1) * (limit_c + 1) - 1) % MOD
    counts = [0] * (max_side + 1)
    for g in range(max_side, 0, -1):
        exact = ((limit_a // g + 1) * (limit_b // g + 1) * (limit_c // g + 1) - 1)
        multiple = g + g
        while multiple <= max_side:
            exact -= counts[multiple]
            multiple += g
        counts[g] = exact
    total = 0
    power = 1
    for g in range(1, max_side + 1):
        power = (power * activity) % MOD
        if counts[g]:
            total = (total + (counts[g] % MOD) * power) % MOD
    return total


def geometric_1d(length, activity):
    if length == 0:
        return 0
    if activity == 1:
        return length % MOD
    num = (pow(activity, length + 1, MOD) - activity) % MOD
    den = pow(activity - 1, MOD - 2, MOD)
    return (num * den) % MOD


def build_div_exclusion_prefix(max_limit):
    rows = [None] * (MAX_K + 1)
    for activity in range(2, MAX_K + 1):
        weights = [0] * (max_limit + 1)
        power = 1
        for d in range(1, max_limit + 1):
            power = (power * activity) % MOD
            weights[d] = (weights[d] + power) % MOD
            val = weights[d]
            if val:
                m = d + d
                while m <= max_limit:
                    w = weights[m] - val
                    if w < 0:
                        w += MOD
                    weights[m] = w
                    m += d
        running = 0
        for d in range(1, max_limit + 1):
            running += weights[d]
            if running >= MOD:
                running -= MOD
            weights[d] = running
        rows[activity] = weights
    return rows


_PREFIX_CACHE = None


def get_prefix():
    global _PREFIX_CACHE
    if _PREFIX_CACHE is None:
        _PREFIX_CACHE = build_div_exclusion_prefix(MAX_COORD)
    return _PREFIX_CACHE


def fast_oracle_single(limit_a, limit_b, limit_c, activity):
    max_side = max(limit_a, limit_b, limit_c)
    if max_side == 0:
        return 0
    if activity == 1:
        return ((limit_a + 1) * (limit_b + 1) * (limit_c + 1) - 1) % MOD
    row = get_prefix()[activity]
    total = 0
    left = 1
    while left <= max_side:
        qa = limit_a // left
        qb = limit_b // left
        qc = limit_c // left
        right = max_side
        if qa > 0:
            na = limit_a // qa
            if na < right:
                right = na
        if qb > 0:
            nb = limit_b // qb
            if nb < right:
                right = nb
        if qc > 0:
            nc = limit_c // qc
            if nc < right:
                right = nc
        diff = row[right] - row[left - 1]
        if diff < 0:
            diff += MOD
        triples = ((qa + 1) * (qb + 1) * (qc + 1) - 1) % MOD
        total = (total + triples * diff) % MOD
        left = right + 1
    return total


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    case_count = int(tokens[0])
    out = []
    pos = 1
    for _ in range(case_count):
        limit_a = int(tokens[pos])
        limit_b = int(tokens[pos + 1])
        limit_c = int(tokens[pos + 2])
        activity = int(tokens[pos + 3])
        pos += 4
        out.append(str(fast_oracle_single(limit_a, limit_b, limit_c, activity)))
    return "\n".join(out) + ("\n" if out else "")


def format_cases(cases):
    lines = [str(len(cases))]
    for a, b, c, k in cases:
        lines.append(f"{a} {b} {c} {k}")
    return "\n".join(lines) + "\n"


def self_check():
    assert brute_single(0, 0, 5, 2) == 62
    assert brute_single(0, 2, 2, 5) == 100
    assert brute_single(4, 4, 4, 9) == 53388
    assert brute_single(0, 0, 0, 7) == 0
    for a, b, c, k in [(0, 0, 5, 2), (0, 2, 2, 5), (4, 4, 4, 9), (3, 5, 7, 10), (6, 4, 2, 1), (0, 0, 0, 10)]:
        bval = brute_single(a, b, c, k)
        ival = inclusion_exclusion_single(a, b, c, k)
        fval = fast_oracle_single(a, b, c, k)
        assert bval == ival == fval, (a, b, c, k, bval, ival, fval)
    for k in range(1, 11):
        assert fast_oracle_single(0, 0, MAX_COORD, k) == geometric_1d(MAX_COORD, k)
        assert fast_oracle_single(0, 12345, 0, k) == geometric_1d(12345, k)
        assert fast_oracle_single(999, 0, 0, k) == geometric_1d(999, k)
    rng = random.Random(42)
    for _ in range(10):
        a = rng.randint(0, 200)
        b = rng.randint(0, 200)
        c = rng.randint(0, 200)
        k = rng.randint(1, 10)
        assert inclusion_exclusion_single(a, b, c, k) == fast_oracle_single(a, b, c, k)


def make_random_block(rng, count):
    cases = []
    for idx in range(count):
        mode = idx % 8
        if mode == 0:
            a = rng.randint(0, 20)
            b = rng.randint(0, 20)
            c = rng.randint(0, 20)
        elif mode == 1:
            a = 0
            b = 0
            c = rng.randint(0, MAX_COORD)
        elif mode == 2:
            a = 0
            b = rng.randint(0, MAX_COORD)
            c = rng.randint(0, MAX_COORD)
        elif mode == 3:
            a = rng.randint(MAX_COORD - 500, MAX_COORD)
            b = rng.randint(MAX_COORD - 500, MAX_COORD)
            c = rng.randint(MAX_COORD - 500, MAX_COORD)
        else:
            a = rng.randint(0, MAX_COORD)
            b = rng.randint(0, MAX_COORD)
            c = rng.randint(0, MAX_COORD)
        k = rng.randint(1, MAX_K)
        cases.append((a, b, c, k))
    return format_cases(cases)


def main():
    self_check()
    suite = Suite(
        "ADVNTURE",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    sample_in = "3\n0 0 5 2\n0 2 2 5\n4 4 4 9\n"
    suite.sample(sample_in)

    tiny_cases = [
        ("zero_origin_k1", [(0, 0, 0, 1)]),
        ("zero_origin_k10", [(0, 0, 0, 10)]),
        ("unit_z_k1", [(0, 0, 1, 1)]),
        ("unit_x_k10", [(1, 0, 0, 10)]),
        ("unit_y_k2", [(0, 1, 0, 2)]),
        ("unit_cube_k1", [(1, 1, 1, 1)]),
        ("unit_cube_k2", [(1, 1, 1, 2)]),
        ("unit_cube_k10", [(1, 1, 1, 10)]),
    ]
    for label, cases in tiny_cases:
        suite.add("02_tiny", label, format_cases(cases))

    boundary_cases = [
        ("line_z_max_k1", [(0, 0, MAX_COORD, 1)]),
        ("line_z_max_k2", [(0, 0, MAX_COORD, 2)]),
        ("line_z_max_k10", [(0, 0, MAX_COORD, 10)]),
        ("line_x_max_k10", [(MAX_COORD, 0, 0, 10)]),
        ("line_y_max_k10", [(0, MAX_COORD, 0, 10)]),
        ("plane_yz_max_k10", [(0, MAX_COORD, MAX_COORD, 10)]),
        ("plane_xz_max_k10", [(MAX_COORD, 0, MAX_COORD, 10)]),
        ("plane_xy_max_k10", [(MAX_COORD, MAX_COORD, 0, 10)]),
        ("cube_max_k1", [(MAX_COORD, MAX_COORD, MAX_COORD, 1)]),
        ("cube_max_k10", [(MAX_COORD, MAX_COORD, MAX_COORD, 10)]),
        ("near_max_cube", [(MAX_COORD - 1, MAX_COORD, MAX_COORD, 9)]),
        ("thin_slice_max", [(1, MAX_COORD, MAX_COORD, 10)]),
    ]
    for label, cases in boundary_cases:
        suite.add("03_boundary", label, format_cases(cases))

    sym = [(17, 42, 99, 7), (17, 99, 42, 7), (42, 17, 99, 7), (42, 99, 17, 7), (99, 17, 42, 7), (99, 42, 17, 7)]
    suite.add("04_structured", "axis_symmetry", format_cases(sym))
    suite.add("04_structured", "powers_of_two", format_cases([(1 << i, 1 << i, 1 << i, (i % 10) + 1) for i in range(16)]))
    primes_box = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 97, 997, 9973, 49999]
    suite.add("04_structured", "primes_sorted", format_cases([(p, p, p, (idx % 10) + 1) for idx, p in enumerate(primes_box)]))
    suite.add("04_structured", "highly_composite", format_cases([(d, d, d, k) for d in (60, 360, 2520, 27720, 46200) for k in (1, 2, 5, 10)]))
    suite.add("04_structured", "all_k_same_box", format_cases([(1000, 2000, 3000, k) for k in range(1, 11)]))
    suite.add("04_structured", "alternating_zero_max", format_cases([(0, 0, 0, 10) if i % 2 == 0 else (MAX_COORD, MAX_COORD, MAX_COORD, 10) for i in range(20)]))

    adv_distinct = [(MAX_COORD - i, MAX_COORD - i - 1, MAX_COORD - i - 2, (i % 9) + 2) for i in range(300)]
    suite.add("05_adversarial", "distinct_near_max", format_cases(adv_distinct))
    adv_primes = [49999, 49993, 49991, 49957, 49943, 49939, 49937, 49927, 49921, 49919]
    suite.add("05_adversarial", "prime_triples_near_max", format_cases([(adv_primes[i % 10], adv_primes[(i + 1) % 10], adv_primes[(i + 2) % 10], (i % 9) + 2) for i in range(250)]))
    adv_spread = [(MAX_COORD - (i * 3) % 500, MAX_COORD // 2 + i * 7, MAX_COORD // 3 + i * 11, 10 if i % 2 else 1) for i in range(300)]
    suite.add("05_adversarial", "spread_quotient_jumps", format_cases(adv_spread))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    exh_cases = []
    for a in range(4):
        for b in range(a, 4):
            for c in range(b, 4):
                for k in (1, 2, 3, 10):
                    exh_cases.append((a, b, c, k))
    suite.add("07_exhaustive", "sorted_0_to_3", format_cases(exh_cases))
    exh_perm = [(a, b, c, k) for a in range(3) for b in range(3) for c in range(3) for k in range(1, 4)]
    suite.add("07_exhaustive", "all_perms_0_to_2", format_cases(exh_perm))

    max_input_cases = [(MAX_COORD, MAX_COORD, MAX_COORD, MAX_K) for _ in range(MAX_T)]
    suite.add("08_max_input", "thousand_max_lines", format_cases(max_input_cases))

    max_out_cases = []
    for a in range(MAX_COORD, 10000, -1):
        val = ((a + 1) * (MAX_COORD + 1) * (MAX_COORD + 1) - 1) % MOD
        if val >= 100000000:
            max_out_cases.append((a, MAX_COORD, MAX_COORD, 1))
            if len(max_out_cases) == MAX_T:
                break
    suite.add("09_max_output", "thousand_long_answers", format_cases(max_out_cases))

    suite.add("10_format", "extra_blank_lines", "3\n\n0 0 5 2\n\n\n0 2 2 5\n\n4 4 4 9\n\n")
    suite.add("10_format", "extra_spaces", "  3  \n  0   0   5   2  \n\t0\t2\t2\t5\n 4  4\t4  9 \n")
    suite.add("10_format", "crlf_lines", "3\r\n0 0 5 2\r\n0 2 2 5\r\n4 4 4 9\r\n", expected=oracle(sample_in), raw=True)

    state_block = [(0, 0, 0, 1), (0, 0, 5, 2), (0, 2, 2, 5), (4, 4, 4, 9), (MAX_COORD, MAX_COORD, MAX_COORD, 10), (0, 0, MAX_COORD, 3)]
    suite.add("11_state", "repeated_mixed_blocks", format_cases(state_block * 20))
    suite.add("11_state", "max_then_zero_then_k1", format_cases([(MAX_COORD, MAX_COORD, MAX_COORD, k) if i % 3 == 0 else ((0, 0, 0, 10) if i % 3 == 1 else (12345, 23456, 34567, 1)) for i in range(60)]))

    numeric_cases = [
        (MAX_COORD, MAX_COORD, MAX_COORD, 1),
        (MAX_COORD, MAX_COORD, MAX_COORD, 2),
        (MAX_COORD, MAX_COORD, MAX_COORD, 3),
        (MAX_COORD, MAX_COORD, MAX_COORD, 4),
        (MAX_COORD, MAX_COORD, MAX_COORD, 5),
        (MAX_COORD, MAX_COORD, MAX_COORD, 6),
        (MAX_COORD, MAX_COORD, MAX_COORD, 7),
        (MAX_COORD, MAX_COORD, MAX_COORD, 8),
        (MAX_COORD, MAX_COORD, MAX_COORD, 9),
        (MAX_COORD, MAX_COORD, MAX_COORD, 10),
        (49999, 49999, 49999, 10),
        (31622, 31622, 31622, 1),
        (0, 0, 49999, 10),
    ]
    suite.add("12_numeric", "int64_and_mod_edges", format_cases(numeric_cases))
    suite.add("12_numeric", "one_below_mod_k1", format_cases([(1000, 1000, 1000, 1), (10000, 10000, 10000, 1), (20000, 30000, 40000, 1), (45000, 46000, 47000, 1)]))

    long_run_cases = [(MAX_COORD - (i % 3), MAX_COORD - 1 - (i % 3), MAX_COORD - 2 - (i % 3), (i % 9) + 2) for i in range(MAX_T)]
    suite.add("13_long_run", "thousand_max_work", format_cases(long_run_cases))

    extreme_cases = [(MAX_COORD - (i % 17), MAX_COORD - ((i * 3) % 29) - 1, MAX_COORD - ((i * 7) % 41) - 2, (i % 9) + 2) for i in range(MAX_T)]
    suite.add("14_extreme", "thousand_distinct_near_max", format_cases(extreme_cases))

    suite.add("15_envelope", "no_trailing_newline", "3\n0 0 5 2\n0 2 2 5\n4 4 4 9", expected=oracle(sample_in), raw=True)
    suite.add("15_envelope", "leading_zeros", "00003\n00000 00000 00005 02\n00000 00002 00002 05\n00004 00004 00004 09\n")
    suite.add("15_envelope", "crlf_no_trailing_newline", "3\r\n0 0 5 2\r\n0 2 2 5\r\n4 4 4 9", expected=oracle(sample_in), raw=True)
    suite.add("15_envelope", "leading_blank_and_tabs", "\n\t \n3\t\n0\t0\t5\t2\n \t\n0\t2\t2\t5\n4\t4\t4\t9\n\t\n")

    suite.skip(
        "16_recursion",
        "ADVNTURE uses flat iterative sieves, convolutions, and divisor-block loops over integer bounds (A, B, C <= 50000) with no graph, tree, or recursive structure.",
    )
    suite.add("17_memory", "all_k_tables_at_max", format_cases([(MAX_COORD, MAX_COORD, MAX_COORD, k) for k in range(1, MAX_K + 1)]))
    suite.skip(
        "18_precision",
        "ADVNTURE requires exact integer lattice counting modulo 1000000007 with zero floating-point inputs, outputs, or rounding rules.",
    )
    suite.skip(
        "19_collision",
        "ADVNTURE indexes dense arrays directly by integers 1..50000 and activity counts 1..10 with no hash table or string keys.",
    )
    suite.skip(
        "20_heuristic_trap",
        "ADVNTURE is an exact closed-sum counting problem with no greedy, approximate, or optimization choice.",
    )

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B")


if __name__ == "__main__":
    main()
