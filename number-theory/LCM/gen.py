#!/usr/bin/env python3
from bisect import bisect_left
from math import lcm
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def brute_distribution(max_pointer):
    counts = {}
    for mask in range(1, 1 << max_pointer):
        value = 1
        for bit in range(max_pointer):
            if (mask >> bit) & 1:
                value = lcm(value, bit + 1)
        counts[value] = counts.get(value, 0) + 1
    return counts


def build_dict_tables(limit_n=40):
    tables = {}
    dp = {1: 1}
    for n in range(1, limit_n + 1):
        next_dp = dict(dp)
        for cur_lcm, ways in dp.items():
            nxt_lcm = lcm(cur_lcm, n)
            next_dp[nxt_lcm] = next_dp.get(nxt_lcm, 0) + ways
        dp = next_dp
        items = sorted(dp.items())
        values = []
        raw_ways = []
        for val, ways in items:
            adj = ways - 1 if val == 1 else ways
            if adj > 0:
                values.append(val)
                raw_ways.append(adj)
        suffix = list(raw_ways)
        for idx in range(len(suffix) - 2, -1, -1):
            suffix[idx] += suffix[idx + 1]
        tables[n] = (values, suffix)
    return tables


TABLES = build_dict_tables(40)


def query_oracle(n, m):
    values, suffix = TABLES[n]
    idx = bisect_left(values, m)
    if idx >= len(values):
        return 0
    return suffix[idx]


def self_check():
    for n in (1, 2, 3, 5, 10, 12):
        brute = brute_distribution(n)
        values, suffix = TABLES[n]
        for idx, val in enumerate(values):
            exact_ways = suffix[idx] - (suffix[idx + 1] if idx + 1 < len(suffix) else 0)
            assert brute.get(val, 0) == exact_ways
        assert suffix[0] == (1 << n) - 1
    assert query_oracle(5, 5) == 22
    assert query_oracle(10, 1) == 1023
    assert query_oracle(10, 128) == 586
    values40, suffix40 = TABLES[40]
    assert values40[-1] == 5342931457063200
    assert suffix40[0] == (1 << 40) - 1
    divisor_target = 360360
    div_count = sum(1 for x in range(1, 41) if divisor_target % x == 0)
    div_ways = 0
    for idx, val in enumerate(values40):
        if divisor_target % val == 0:
            exact_ways = suffix40[idx] - (suffix40[idx + 1] if idx + 1 < len(suffix40) else 0)
            div_ways += exact_ways
    assert div_ways == (1 << div_count) - 1


def oracle(text):
    tokens = text.split()
    case_count = int(tokens[0])
    out_lines = []
    pos = 1
    for case_idx in range(1, case_count + 1):
        n = int(tokens[pos])
        m = int(tokens[pos + 1])
        pos += 2
        ans = query_oracle(n, m)
        out_lines.append(f"Case #{case_idx}: {ans}")
    return ("\n".join(out_lines) + "\n") if out_lines else ""


def format_cases(pairs):
    return f"{len(pairs)}\n" + "\n".join(f"{n} {m}" for n, m in pairs) + "\n"


def make_random_block(rng, per_seed):
    pairs = []
    values40 = TABLES[40][0]
    max_bound = (1 << 63) - 1
    for idx in range(per_seed):
        mode = idx % 5
        n = rng.randint(1, 40)
        if mode == 0:
            m = rng.randint(1, min(1000, TABLES[n][0][-1] + 5))
        elif mode == 1:
            n_vals = TABLES[n][0]
            base = n_vals[rng.randrange(len(n_vals))]
            m = max(1, base + rng.choice((-1, 0, 1)))
        elif mode == 2:
            m = rng.randint(1, max_bound)
        elif mode == 3:
            n = rng.randint(30, 40)
            base = values40[rng.randrange(len(values40))]
            m = max(1, base + rng.randint(-5, 5))
        else:
            exp = rng.randint(0, 62)
            m = rng.randint(1 << exp, min(max_bound, (1 << (exp + 1)) - 1))
        pairs.append((n, m))
    return format_cases(pairs)


def main():
    self_check()
    max_bound = (1 << 63) - 1
    lcm40 = TABLES[40][0][-1]
    values40 = TABLES[40][0]
    stress_count = 20000

    max_input_pairs = [(40, max_bound - (i % 9973)) for i in range(stress_count)]
    max_input_text = format_cases(max_input_pairs)
    max_output_pairs = [(40, 1 if (i % 2 == 0) else 2) for i in range(stress_count)]
    max_output_text = format_cases(max_output_pairs)
    max_output_target = len(oracle(max_output_text).encode("utf-8"))

    suite = Suite(
        "LCM",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=len(max_input_text.encode("utf-8")),
        max_output_bytes=max_output_target,
    )

    suite.sample("3\n5 5\n10 1\n10 128\n")

    suite.add("02_tiny", "n1_m1", format_cases([(1, 1)]))
    suite.add("02_tiny", "n1_m2", format_cases([(1, 2)]))
    suite.add("02_tiny", "n2_small", format_cases([(2, 1), (2, 2), (2, 3)]))
    suite.add("02_tiny", "n3_small", format_cases([(1, 1), (2, 2), (3, 3), (3, 6), (3, 7)]))

    suite.add("03_boundary", "all_n_m1", format_cases([(n, 1) for n in range(1, 41)]))
    suite.add("03_boundary", "all_n_m2", format_cases([(n, 2) for n in range(1, 41)]))
    suite.add(
        "03_boundary",
        "all_n_max_lcm_edges",
        format_cases(
            [(n, TABLES[n][0][-1] + delta) for n in range(1, 41) for delta in (-1, 0, 1)]
        ),
    )
    suite.add("03_boundary", "all_n_int64_max", format_cases([(n, max_bound) for n in range(1, 41)]))
    suite.add(
        "03_boundary",
        "prime_jumps",
        format_cases(
            [(p, p + d) for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37) for d in (-1, 0, 1)]
        ),
    )

    suite.add(
        "04_structured",
        "ascending_n",
        format_cases([(n, TABLES[n][0][len(TABLES[n][0]) // 2]) for n in range(1, 41)]),
    )
    suite.add(
        "04_structured",
        "descending_n",
        format_cases([(n, TABLES[n][0][len(TABLES[n][0]) // 2]) for n in range(40, 0, -1)]),
    )
    suite.add("04_structured", "all_equal", format_cases([(40, 1000000)] * 250))
    suite.add(
        "04_structured",
        "alternating_extremes",
        format_cases([(1, 1) if i % 2 == 0 else (40, lcm40) for i in range(400)]),
    )

    adv_sample_indices = sorted(
        {
            0,
            1,
            2,
            len(values40) // 4,
            len(values40) // 2,
            (3 * len(values40)) // 4,
            len(values40) - 2,
            len(values40) - 1,
        }
        | set(range(0, len(values40), 137))
    )
    suite.add(
        "05_adversarial",
        "n40_bucket_edges",
        format_cases([(40, max(1, values40[i] + d)) for i in adv_sample_indices for d in (-1, 0, 1)]),
    )
    suite.add(
        "05_adversarial",
        "n40_first_half_jumps",
        format_cases([(40, values40[i]) for i in range(0, 600)]),
    )
    suite.add(
        "05_adversarial",
        "n40_last_half_jumps",
        format_cases([(40, values40[i]) for i in range(len(values40) - 600, len(values40))]),
    )
    suite.add(
        "05_adversarial",
        "above_max_lcm_sweep",
        format_cases([(40, lcm40 + i) for i in range(1, 501)]),
    )

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    for n in range(1, 5):
        max_m = TABLES[n][0][-1] + 2
        suite.add("07_exhaustive", f"n{n}_all_m", format_cases([(n, m) for m in range(1, max_m + 1)]))

    suite.add("08_max_input", "max_20k_int64", max_input_text)
    suite.add("09_max_output", "max_20k_12digit", max_output_text)

    suite.add(
        "10_format",
        "blank_lines",
        "3\n\n5 5\n\n10 1\n\n10 128\n\n",
        raw=True,
        expected="Case #1: 22\nCase #2: 1023\nCase #3: 586\n",
    )
    suite.add(
        "10_format",
        "extra_spaces",
        "   3   \n  5    5  \n\t10\t1  \n  10   128   \n",
        raw=True,
        expected="Case #1: 22\nCase #2: 1023\nCase #3: 586\n",
    )
    suite.add(
        "10_format",
        "crlf_lines",
        "3\r\n5 5\r\n10 1\r\n10 128\r\n",
        raw=True,
        expected="Case #1: 22\nCase #2: 1023\nCase #3: 586\n",
    )

    block = [(5, 5), (10, 1), (10, 128), (40, 1), (40, lcm40), (40, lcm40 + 1), (1, 1), (1, 2)]
    suite.add("11_state", "repeated_blocks", format_cases(block * 50))
    mixed = [(n, 1 << min(62, n)) for n in list(range(1, 41)) + list(range(40, 0, -1))]
    suite.add("11_state", "mixed_up_down", format_cases(mixed * 5))

    numeric_pairs = [
        (40, max_bound),
        (40, max_bound - 1),
        (40, 1 << 62),
        (40, (1 << 62) + 1),
        (40, (1 << 62) - 1),
        (40, 1 << 52),
        (40, 1 << 53),
        (40, lcm40 - 1),
        (40, lcm40),
        (40, lcm40 + 1),
        (39, lcm40 - 1),
        (39, lcm40),
        (39, lcm40 + 1),
        (38, lcm40 - 1),
        (38, lcm40),
        (38, lcm40 + 1),
        (37, lcm40),
        (40, 1),
        (32, 1),
        (31, 1),
    ]
    suite.add("12_numeric", "int64_and_lcm40", format_cases(numeric_pairs))
    suite.add(
        "12_numeric",
        "powers_of_two_n40",
        format_cases([(40, (1 << e) + d) for e in range(1, 63) for d in (-1, 0, 1)]),
    )
    suite.add(
        "12_numeric",
        "powers_of_ten_n40",
        format_cases([(40, (10 ** e) + d) for e in range(1, 19) for d in (-1, 0, 1)]),
    )

    long_run_pairs = [(40, values40[(i * 733) % len(values40)]) for i in range(stress_count)]
    suite.add("13_long_run", "n40_20k_bsearch", format_cases(long_run_pairs))

    extreme_cycle = [1, 2, lcm40 - 1, lcm40, lcm40 + 1, max_bound]
    extreme_pairs = [(40, extreme_cycle[i % len(extreme_cycle)]) for i in range(stress_count)]
    suite.add("14_extreme", "n40_20k_combined", format_cases(extreme_pairs))

    suite.add(
        "15_envelope",
        "no_trailing_newline",
        "3\n5 5\n10 1\n10 128",
        raw=True,
        expected="Case #1: 22\nCase #2: 1023\nCase #3: 586\n",
    )
    suite.add(
        "15_envelope",
        "leading_zeros",
        "0003\n05 000005\n010 0001\n00040 0009223372036854775807\n",
        raw=True,
        expected="Case #1: 22\nCase #2: 1023\nCase #3: 0\n",
    )
    suite.add(
        "15_envelope",
        "tabs_and_trailing_spaces",
        "3\t \r\n\t5\t5 \r\n10\t \t1\t\r\n10   128   \r\n",
        raw=True,
        expected="Case #1: 22\nCase #2: 1023\nCase #3: 586\n",
    )
    suite.add(
        "15_envelope",
        "single_line_stream",
        "4 5 5 10 1 10 128 40 9223372036854775807",
        raw=True,
        expected="Case #1: 22\nCase #2: 1023\nCase #3: 586\nCase #4: 0\n",
    )

    suite.skip(
        "16_recursion",
        "The clock-pointer LCM counting problem uses iterative bottom-up DP over prime exponents and binary search with no recursive graph or tree structure in the statement.",
    )
    suite.add(
        "17_memory",
        "full_n40_table_sweep",
        format_cases(
            [(40, values40[i]) for i in range(0, len(values40), 100)]
            + [(n, TABLES[n][0][-1]) for n in range(1, 41)]
        ),
    )
    suite.skip(
        "18_precision",
        "All pointer periods, LCM values up to 5.34e15, lower bounds M up to 2^63-1, and subset counts up to 2^40-1 are exact integers with no floating-point values or rounding in the statement.",
    )
    suite.skip(
        "19_collision",
        "Pointer indices run from 1 to 40 with exact mixed-radix prime-exponent indexing and no arbitrary keys or hash containers required by the statement.",
    )
    suite.skip(
        "20_heuristic_trap",
        "The statement asks for the exact count of non-empty subsets whose LCM is at least M, not an optimization choice where a greedy heuristic applies.",
    )

    report = suite.write()
    print(f"LCM suite generated: {report['case_count']} cases, {report['total_input_bytes']}B in, {report['total_output_bytes']}B out")


if __name__ == "__main__":
    main()
