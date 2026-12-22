#!/usr/bin/env python3
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent
while ROOT != ROOT.parent and not (ROOT / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    ROOT = ROOT.parent
sys.path.insert(0, str(ROOT / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_T = 100
MAX_VAL = 1_000_000
MAX_INPUT_BYTES = len(f"{MAX_T}\n") + MAX_T * len("1000000 1000000 250000 1000000\n")
MAX_OUTPUT_BYTES = MAX_T * len("Yes\n")


def build_prime_list(limit):
    sieve = bytearray(b"\x01") * (limit + 1)
    sieve[0] = sieve[1] = 0
    for p in range(2, math.isqrt(limit) + 1):
        if sieve[p]:
            sieve[p * p :: p] = b"\x00" * ((limit - p * p) // p + 1)
    return [p for p in range(2, limit + 1) if sieve[p]]


def build_totient_table(max_k):
    primes = build_prime_list(max_k + 1)
    is_tot = bytearray(max_k + 1)

    def dfs(start_idx, cur_phi):
        is_tot[cur_phi] = 1
        rem = max_k // cur_phi
        for i in range(start_idx, len(primes)):
            p = primes[i]
            pm1 = p - 1
            if pm1 > rem:
                break
            val = cur_phi * pm1
            while val <= max_k:
                dfs(i + 1, val)
                if val > max_k // p:
                    break
                val *= p

    dfs(0, 1)
    return is_tot, primes


IS_TOTIENT, PRIMES_UP_TO_MAX = build_totient_table(MAX_VAL)


def verify_oracle_by_forward_phi():
    limit = 50000
    phi = list(range(limit + 1))
    for i in range(2, limit + 1):
        if phi[i] == i:
            for j in range(i, limit + 1, i):
                phi[j] -= phi[j] // i
    seen = set()
    for n in range(1, limit + 1):
        if phi[n] <= limit // 6:
            seen.add(phi[n])
    for k in range(1, limit // 6 + 1):
        assert bool(IS_TOTIENT[k]) == (k in seen), f"oracle mismatch at k={k}"


assert IS_TOTIENT[1] == 1
assert IS_TOTIENT[4] == 1
assert IS_TOTIENT[10] == 1
assert IS_TOTIENT[14] == 0
verify_oracle_by_forward_phi()


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    case_count = int(tokens[0])
    out_lines = []
    pos = 1
    for _ in range(case_count):
        coef_a = int(tokens[pos])
        coef_b = int(tokens[pos + 1])
        coef_c = int(tokens[pos + 2])
        target_k = int(tokens[pos + 3])
        pos += 4
        assert coef_a > 0 and coef_b > 0 and coef_c > 0 and target_k > 0
        assert coef_a <= MAX_VAL and coef_b <= MAX_VAL and coef_c <= MAX_VAL and target_k <= MAX_VAL
        assert coef_b * coef_b >= 4 * coef_a * coef_c
        out_lines.append("Yes" if IS_TOTIENT[target_k] else "No")
    return "\n".join(out_lines) + "\n"


def valid_abc(rng, coef_a=None, coef_c=None):
    if coef_a is None:
        coef_a = rng.randint(1, 500)
    if coef_c is None:
        coef_c = rng.randint(1, 500)
    min_b = math.isqrt(4 * coef_a * coef_c)
    if min_b * min_b < 4 * coef_a * coef_c:
        min_b += 1
    coef_b = rng.randint(min_b, MAX_VAL)
    return coef_a, coef_b, coef_c


def format_block(rows):
    lines = [str(len(rows))]
    for coef_a, coef_b, coef_c, target_k in rows:
        lines.append(f"{coef_a} {coef_b} {coef_c} {target_k}")
    return "\n".join(lines) + "\n"


def make_rows_for_ks(ks, coef_a=1, coef_b=2000, coef_c=1000):
    rows = []
    for k in ks:
        a, b, c = coef_a, coef_b, coef_c
        if b * b < 4 * a * c:
            b = math.isqrt(4 * a * c) + 1
        rows.append((a, b, c, k))
    return rows


def main():
    here = pathlib.Path(__file__).resolve().parent
    suite = Suite(
        "DCEPC804",
        oracle,
        here,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("2\n1 4 3 4\n1 21 11 10\n")

    suite.add("02_tiny", "k1_eq", format_block([(1, 2, 1, 1)]))
    suite.add("02_tiny", "k2", format_block([(1, 2, 1, 2)]))
    suite.add("02_tiny", "k3_odd", format_block([(1, 2, 1, 3)]))
    suite.add("02_tiny", "k4", format_block([(1, 4, 3, 4)]))
    suite.add("02_tiny", "k14_nontot", format_block([(1, 3, 2, 14)]))

    boundary_rows = [
        (1, 2, 1, 1),
        (1, 2, 1, 2),
        (1, 2, 1, 3),
        (1, 2, 1, 4),
        (1, 2, 1, 5),
        (1, 2, 1, 6),
        (1, 2, 1, 12),
        (1, 2, 1, 14),
        (1, 2, 1, 26),
        (1, 2, 1, 34),
        (1, 2, 1, 38),
        (1, 2, 1, 50),
        (250000, 1000000, 1000000, 1000000),
        (1000000, 1000000, 250000, 1000000),
        (500000, 1000000, 500000, 999999),
        (1000000, 1000000, 1, 999998),
        (1, 1000000, 1000000, 999982),
        (1, 1000000, 1, 999983),
        (1000, 1000000, 250000, 999978),
        (1000, 2000, 1, 999996),
    ]
    suite.add("03_boundary", "minmax_and_edges", format_block(boundary_rows))

    powers_of_two = [1 << e for e in range(20)]
    suite.add("04_structured", "powers_of_two", format_block(make_rows_for_ks(powers_of_two)))
    even_block = list(range(2, 202, 2))
    odd_block = list(range(1, 201, 2))
    suite.add("04_structured", "first_100_even", format_block(make_rows_for_ks(even_block)))
    suite.add("04_structured", "first_100_odd", format_block(make_rows_for_ks(odd_block)))
    all_yes_ks = [k for k in range(1, 400) if IS_TOTIENT[k]][:100]
    all_no_ks = [k for k in range(2, 400, 2) if not IS_TOTIENT[k]][:100]
    suite.add("04_structured", "all_yes", format_block(make_rows_for_ks(all_yes_ks)))
    suite.add("04_structured", "all_no", format_block(make_rows_for_ks(all_no_ks)))
    alt_ks = [val for pair in zip(all_yes_ks[:50], all_no_ks[:50]) for val in pair]
    suite.add("04_structured", "alternating", format_block(make_rows_for_ks(alt_ks)))
    suite.add("04_structured", "all_equal_720720", format_block(make_rows_for_ks([720720] * 100)))
    suite.add("04_structured", "all_equal_1000000", format_block(make_rows_for_ks([1000000] * 100)))
    suite.add("04_structured", "desc_primes_minus_1", format_block(make_rows_for_ks([p - 1 for p in PRIMES_UP_TO_MAX[-100:][::-1]])))

    hard_nontot = [810810, 990990, 974610, 941850, 935550, 921690, 859950, 727650, 696150, 630630, 510510]
    hard_tot = [720720, 831600, 942480, 982800, 997920, 92160, 921600, 30030, 1000000]
    large_prime_doubles = [2 * p for p in PRIMES_UP_TO_MAX[-1000:-980] if 2 * p <= MAX_VAL]
    adv_ks = (hard_nontot * 3 + hard_tot * 3 + large_prime_doubles + [999970, 999974, 999976, 999980, 999986, 999988, 999990, 999992, 999994, 999998])[:100]
    suite.add("05_adversarial", "high_divisor_and_ratio", format_block(make_rows_for_ks(adv_ks)))
    suite.add("05_adversarial", "all_810810_nontot", format_block(make_rows_for_ks([810810] * 100)))

    def make_random_block(rng, per_seed):
        rows = []
        mode = rng.randrange(4)
        for _ in range(per_seed):
            a, b, c = valid_abc(rng)
            if mode == 0:
                k = rng.randint(1, MAX_VAL)
            elif mode == 1:
                k = rng.randint(1, MAX_VAL // 2) * 2
            elif mode == 2:
                k = rng.randint(1, 5000)
            else:
                pick = rng.randrange(4)
                if pick == 0:
                    k = PRIMES_UP_TO_MAX[rng.randrange(len(PRIMES_UP_TO_MAX))] - 1
                    if k < 1 or k > MAX_VAL:
                        k = rng.randint(1, MAX_VAL)
                elif pick == 1:
                    k = rng.randint(1, MAX_VAL // 2) * 2
                else:
                    k = rng.randint(1, MAX_VAL)
            rows.append((a, b, c, k))
        return format_block(rows)

    suite.random_cases(make_random_block, seeds=32, per_seed=MAX_T)

    def make_exhaustive():
        for chunk_idx in range(5):
            lo = chunk_idx * 100 + 1
            hi = lo + 100
            yield f"k_{lo:03d}_{hi - 1:03d}", format_block(make_rows_for_ks(list(range(lo, hi))))

    suite.exhaustive_cases(make_exhaustive)

    max_in_rows = [(1000000, 1000000, 250000, 1000000) for _ in range(MAX_T)]
    suite.add("08_max_input", "max_100_lines_3104b", format_block(max_in_rows))

    max_out_ks = [k for k in range(MAX_VAL, 1, -1) if IS_TOTIENT[k]][:MAX_T]
    max_out_rows = [(1000000, 1000000, 250000, k) for k in max_out_ks]
    suite.add("09_max_output", "all_100_yes", format_block(max_out_rows))

    fmt_text = (
        "\n   4   \n\n"
        "  1   4   3   4  \n"
        "\n"
        "1    21\t11   10\n"
        "   250000  1000000  1000000  14  \n"
        "\n"
        "1\t2\t1\t1\n\n"
    )
    suite.add("10_format", "blanks_and_spaces", fmt_text, raw=True)

    state_seq = [810810, 720720, 14, 10, 1, 3, 990990, 1000000, 2, 999998] * 10
    suite.add("11_state", "mixed_repeat_100", format_block(make_rows_for_ks(state_seq)))

    num_rows = [
        (1000000, 1000000, 250000, 1),
        (250000, 1000000, 1000000, 999982),
        (500000, 1000000, 500000, 1000000),
        (997, 1994, 997, 997 * 996),
        (1000, 2000, 1000, 994008),
        (1, 2000, 1000000, 999998),
        (1, 2000, 999999, 999999),
        (999999, 1000000, 250000, 999970),
        (1, 2, 1, 997 * 997),
        (1, 2, 1, 999960),
    ]
    suite.add("12_numeric", "disc_and_sqrt_bounds", format_block(num_rows))

    long_ks = [hard_nontot[i % len(hard_nontot)] for i in range(MAX_T)]
    suite.add("13_long_run", "hardest_100_nontot", format_block(make_rows_for_ks(long_ks)))
    suite.add("13_long_run", "mixed_hard_100", format_block(make_rows_for_ks((hard_nontot + hard_tot) * 5)))

    extreme_ks = (hard_tot + [k for k in range(MAX_VAL, 900000, -1) if IS_TOTIENT[k]])[:MAX_T]
    extreme_rows = [(1000000, 1000000, 250000, k) for k in extreme_ks]
    suite.add("14_extreme", "max_in_max_out_eq_disc", format_block(extreme_rows))

    suite.add("15_envelope", "no_trailing_nl", "2\n1 4 3 4\n1 21 11 10", raw=True)
    suite.add("15_envelope", "crlf_lines", "3\r\n1 4 3 4\r\n1 3 2 14\r\n1 21 11 10\r\n", raw=True)
    suite.add("15_envelope", "leading_zeros", "0003\n0001 0004 0003 0004\n0001 0021 0011 000014\n0001000000 0001000000 0000250000 0001000000\n", raw=True)
    suite.add("15_envelope", "tabs_and_trailing_spaces", "2   \n1\t4\t3\t4   \n1\t2\t1\t14\t  \n", raw=True)

    suite.skip(
        "16_recursion",
        "Each test case is an independent scalar query k <= 10^6 solved iteratively with divisor DP; the statement has no trees, graphs, or recursive structures.",
    )
    suite.skip(
        "17_memory",
        "Constraints bound T <= 100 and scalar values <= 10^6 with at most 240 divisors and 169 trial primes; the statement defines no large arrays, strings, or matrices.",
    )
    suite.skip(
        "18_precision",
        "All inputs are positive integers and the output is exact Yes or No; b^2 >= 4ac guarantees a real root for every positive integer value without floating-point math.",
    )
    suite.skip(
        "19_collision",
        "The algorithm uses sorted flat arrays of at most 240 divisors with binary search and zero hash tables or dictionary lookups on input keys.",
    )

    trap_ks = [
        42, 54, 110, 162, 242, 294, 342, 462, 506, 630,
        14, 26, 34, 38, 50, 62, 68, 74, 76, 86,
        90, 94, 98, 114, 118, 122, 134, 146, 154, 158,
    ]
    suite.add("20_heuristic_trap", "greedy_and_prime_power_traps", format_block(make_rows_for_ks(trap_ks)))

    suite.write()


if __name__ == "__main__":
    main()
