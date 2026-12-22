#!/usr/bin/env python3
from fractions import Fraction
import math
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

POW10_CACHE = {}


def pow10(exp):
    val = POW10_CACHE.get(exp)
    if val is None:
        val = 10 ** exp
        POW10_CACHE[exp] = val
    return val


def solve_one(first_pos, second_pos, multiplier):
    repunit = pow10(second_pos - first_pos) - 1
    base_den = (multiplier - 1) * pow10(second_pos)
    p10_first = pow10(first_pos)
    p10_second = pow10(second_pos)
    for delta in range(1, 10):
        num = delta * repunit
        if multiplier * num >= base_den:
            continue
        digit_first = (num * p10_first // base_den) % 10
        digit_second = (num * p10_second // base_den) % 10
        if digit_second - digit_first == delta:
            frac = Fraction(num, base_den)
            return f"{frac.numerator} {frac.denominator}"
    return "NO SOLUTION"


def oracle(text):
    tokens = re.findall(r"\d+", text)
    if not tokens:
        return ""
    test_count = int(tokens[0])
    out_lines = []
    pos = 1
    for _ in range(test_count):
        first_pos = int(tokens[pos])
        second_pos = int(tokens[pos + 1])
        multiplier = int(tokens[pos + 2])
        pos += 3
        out_lines.append(solve_one(first_pos, second_pos, multiplier))
    return "\n".join(out_lines) + ("\n" if out_lines else "")


def fmt_block(triples):
    lines = [str(len(triples))]
    for first_pos, second_pos, multiplier in triples:
        lines.append(f"{first_pos} {second_pos} {multiplier}")
    return "\n".join(lines) + "\n"


def find_max_out_ks(count, start_k=10**9, require_delta=None, require_len_min=2009):
    found = []
    k = start_k
    while len(found) < count and k >= 2:
        k1 = k - 1
        mod10 = 10 * k1
        rem = (pow(10, 999, mod10) - 1) % mod10
        for delta in range(1, 10):
            dj = (delta * rem % mod10) // k1
            if dj == delta:
                if require_delta is not None and delta not in require_delta:
                    break
                d1 = math.gcd(delta, k1)
                k1p = k1 // d1
                g = math.gcd(rem % k1p, k1p)
                if d1 == 1 and g == 1:
                    num_len = 999 + (1 if delta >= 2 else 0)
                    den_len = 1000 + len(str(k1))
                    if num_len + 1 + den_len + 1 >= require_len_min:
                        found.append((1, 1000, k))
                break
        k -= 1
    return found


def verify_oracle_constants():
    assert solve_one(1, 4, 13) == "2997 40000"
    assert solve_one(1, 3, 3) == "99 400"
    assert solve_one(1, 2, 8) == "9 700"
    assert solve_one(1, 2, 2) == "NO SOLUTION"


def build_suite():
    verify_oracle_constants()
    suite = Suite(
        "GNUM",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=20005,
        max_output_bytes=2011000,
    )

    suite.sample("1\n1 4 13\n")

    suite.add("02_tiny", "zero_cases", "0\n")
    suite.add("02_tiny", "single_nosol", fmt_block([(1, 2, 2)]))
    suite.add("02_tiny", "single_mult10", fmt_block([(1, 2, 10)]))
    suite.add("02_tiny", "single_di_pos", fmt_block([(1, 3, 3)]))
    suite.add("02_tiny", "single_small_mix", fmt_block([
        (1, 2, 2), (1, 2, 3), (1, 2, 4), (1, 2, 5),
        (1, 2, 6), (1, 2, 7), (1, 2, 8), (1, 2, 9), (1, 2, 10),
    ]))

    suite.add("03_boundary", "extremes", fmt_block([
        (1, 2, 2), (1, 2, 10**9),
        (999, 1000, 2), (999, 1000, 10**9),
        (1, 1000, 2), (1, 1000, 10**9),
        (1, 2, 5), (1, 2, 6), (1, 2, 9), (1, 2, 11),
        (1, 3, 9), (1, 3, 10), (1, 3, 11),
        (1, 10, 10**9 - 1), (990, 1000, 10**9),
    ]))
    suite.add("03_boundary", "kx_limit_edges", fmt_block([
        (1, 2, k) for k in range(2, 25)
    ] + [
        (1, 3, k) for k in range(2, 25)
    ] + [
        (1, 11, k) for k in range(2, 15)
    ]))

    suite.add("04_structured", "shifted_di_pos", fmt_block([
        (i, i + 2, 3) for i in range(1, 30)
    ] + [
        (i, i + 3, 3) for i in range(1, 20)
    ]))
    suite.add("04_structured", "mult9_lengths", fmt_block([
        (1, 1 + 9 * m, k) for m in range(1, 12) for k in (10, 13, 37, 101, 999999999)
    ]))
    suite.add("04_structured", "powers_of_ten", fmt_block([
        (1, 1 + d, 10 ** e) for e in range(1, 10) for d in (1, 2, 3, 9, 10, 999) if 1 + d <= 1000
    ]))
    suite.add("04_structured", "repeating_decimals", fmt_block([
        (1, 2, 8), (1, 3, 15), (1, 3, 28), (1, 4, 15), (1, 4, 33),
        (2, 3, 8), (2, 4, 15), (5, 7, 28), (50, 52, 8), (998, 999, 8),
    ]))

    suite.add("05_adversarial", "large_prime_k1", fmt_block([
        (1, 1000, 999999938), (1, 999, 999999938), (2, 1000, 999999938),
        (1, 1000, 999999930), (1, 1000, 999999894), (1, 1000, 999999798),
        (1, 1000, 999999762), (1, 1000, 999999758), (1, 1000, 999999734),
        (1, 1000, 999999594), (1, 1000, 999999588), (1, 1000, 999999542),
    ]))
    suite.add("05_adversarial", "divisors_of_repunit", fmt_block([
        (1, 10, 10**9), (1, 19, 10**9), (1, 1000, 10**9),
        (1, 1000, 1000000), (1, 1000, 1000), (1, 999, 1000),
        (1, 10, 333668), (1, 10, 90091), (1, 10, 999999999),
        (1, 7, 239 * 4649 + 1), (1, 13, 9901 + 1),
    ]))
    suite.add("05_adversarial", "factor_2_5_cancellation", fmt_block([
        (1, 2, 17), (1, 3, 17), (1, 4, 17), (1, 5, 17),
        (2, 3, 2), (2, 4, 2), (2, 3, 3), (2, 4, 5),
        (1, 1000, 999999982), (1, 1000, 999999978),
        (1, 1000, 999999976), (1, 1000, 999999966),
    ]))

    def make_random_block(rng, count):
        triples = []
        for idx in range(count):
            mode = idx % 5
            if mode == 0:
                first_pos = rng.randint(1, 999)
                second_pos = rng.randint(first_pos + 1, 1000)
                multiplier = rng.randint(2, 10**9)
            elif mode == 1:
                first_pos = 1
                second_pos = rng.randint(2, 1000)
                multiplier = rng.randint(2, 10**9)
            elif mode == 2:
                first_pos = rng.randint(1, 15)
                second_pos = rng.randint(first_pos + 1, 30)
                multiplier = rng.randint(2, 50)
            elif mode == 3:
                first_pos = 1
                second_pos = rng.randint(2, 15)
                multiplier = rng.randint(2, 20)
            else:
                first_pos = rng.randint(1, 200)
                second_pos = rng.randint(800, 1000)
                multiplier = rng.randint(10**8, 10**9)
            triples.append((first_pos, second_pos, multiplier))
        return fmt_block(triples)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        block_a = []
        block_b = []
        for i in range(1, 5):
            for j in range(i + 1, 6):
                for k in range(2, 16):
                    if k <= 8:
                        block_a.append((i, j, k))
                    else:
                        block_b.append((i, j, k))
        yield ("small_k2_8", fmt_block(block_a))
        yield ("small_k9_15", fmt_block(block_b))

    suite.exhaustive_cases(make_exhaustive)

    max_in_triples = []
    for idx in range(1000):
        first_pos = 100 + (idx % 899)
        second_pos = 1000
        multiplier = 10**9 - (idx % 1000)
        max_in_triples.append((first_pos, second_pos, multiplier))
    suite.add("08_max_input", "t1000_max_tokens", fmt_block(max_in_triples))

    max_out_triples = find_max_out_ks(1000, start_k=10**9, require_len_min=2011)
    assert len(max_out_triples) == 1000, f"only found {len(max_out_triples)} max-out cases"
    suite.add("09_max_output", "t1000_max_digits", fmt_block(max_out_triples))

    fmt_text = (
        "  4  \r\n"
        "\r\n"
        "   1    4    13   \r\n"
        "\n"
        "1\t2\t10\n"
        "\n\n"
        "  1   3   3  \r\n"
        "1  2  2\r\n"
    )
    suite.add("10_format", "blank_crlf_spaces", fmt_text, raw=True, expected=oracle(fmt_text))

    state_triples = []
    pattern = [
        (1, 1000, max_out_triples[0][2]),
        (1, 2, 2),
        (1, 4, 13),
        (1, 3, 3),
        (1, 2, 10),
        (1, 1000, max_out_triples[1][2]),
        (999, 1000, 10**9),
        (1, 2, 8),
    ]
    for _ in range(25):
        state_triples.extend(pattern)
    suite.add("11_state", "mixed_repeat", fmt_block(state_triples))

    numeric_triples = [
        (1, 1000, 10**9),
        (1, 999, 10**9),
        (1, 2, 10**9),
        (1, 10, 10**9),
        (1, 11, 10**9),
        (1, 998, 999999938),
        (1, 1000, 999999938),
        (1, 1000, 2),
        (1, 999, 2),
        (2, 1000, 2),
        (1, 10, 999999999),
        (1, 19, 10**9),
        (1, 28, 10**9),
    ]
    num_extra = find_max_out_ks(20, start_k=999990000, require_delta={8, 9}, require_len_min=2009)
    suite.add("12_numeric", "int64_and_limb_edges", fmt_block(numeric_triples + num_extra))

    long_run_a = [(1, 1000, 999999938 - idx * 2) for idx in range(1000)]
    suite.add("13_long_run", "t1000_i1_j1000_scan", fmt_block(long_run_a))
    long_run_b = find_max_out_ks(1000, start_k=999900000, require_len_min=2010)
    suite.add("13_long_run", "t1000_all_max_solvable", fmt_block(long_run_b))

    extreme_triples = find_max_out_ks(1000, start_k=999950000, require_delta={3, 7, 9}, require_len_min=2011)
    suite.add("14_extreme", "combined_maxima", fmt_block(extreme_triples))

    env_no_nl = "3\n001 004 00013\n0001\t0002\t00010\n  01  03  03"
    suite.add("15_envelope", "no_newline_leading_zeros", env_no_nl, raw=True, expected=oracle(env_no_nl))
    env_crlf = "2\r\n0001\t\t0999\t\t0999999938\r\n\r\n   0001   0004   00013   "
    suite.add("15_envelope", "crlf_tabs_no_trailing_nl", env_crlf, raw=True, expected=oracle(env_crlf))

    suite.skip(
        "16_recursion",
        "Each GNUM query performs fixed closed-form arithmetic on three integers with no recursive tree, graph, or depth parameter.",
    )

    mem_triples = find_max_out_ks(1000, start_k=999800000, require_len_min=2010)
    suite.add("17_memory", "output_buffer_flushes", fmt_block(mem_triples))

    prec_triples = find_max_out_ks(100, start_k=999700000, require_len_min=2009) + [
        (1, 1000, 10**9 - 1),
        (1, 1000, 999999997),
        (1, 999, 999999991),
        (1, 500, 999999989),
        (1, 200, 999999973),
        (1, 50, 999999937),
    ]
    suite.add("18_precision", "exact_floor_no_float", fmt_block(prec_triples))

    suite.skip(
        "19_collision",
        "GNUM solves independent three-integer queries with scalar arithmetic and never stores keys in a hash table or associative container.",
    )

    suite.add("20_heuristic_trap", "traps_bundle", fmt_block([
        (1, 3, 3),
        (1, 4, 3),
        (1, 1000, 3),
        (1, 2, 4),
        (1, 3, 7),
        (1, 3, 9),
        (1, 2, 5),
        (1, 2, 6),
        (1, 2, 10),
        (1, 2, 8),
        (2, 3, 2),
        (2, 4, 5),
    ]))

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    build_suite()
