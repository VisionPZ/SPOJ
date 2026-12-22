#!/usr/bin/env python3
from __future__ import annotations

import itertools
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SEARCH = ROOT
while SEARCH != SEARCH.parent and not (SEARCH / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    SEARCH = SEARCH.parent
sys.path.insert(0, str(SEARCH / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_N = 10_000_000
MAX_T = 9999
MAX_INPUT_BYTES = 5 + MAX_T * 8
MAX_OUTPUT_BYTES = MAX_T * 4


def build_prime_counts() -> dict[str, int]:
    is_prime = bytearray(b"\x01") * MAX_N
    is_prime[0] = 0
    is_prime[1] = 0
    limit = math.isqrt(MAX_N - 1) + 1
    for p in range(2, limit):
        if is_prime[p]:
            start = p * p
            count = ((MAX_N - 1 - start) // p) + 1
            is_prime[start:MAX_N:p] = bytearray(count)
    counts: dict[str, int] = {}
    for num in range(2, MAX_N):
        if is_prime[num]:
            sig = "".join(sorted(str(num)))
            counts[sig] = counts.get(sig, 0) + 1
    return counts


COUNTS = build_prime_counts()


def is_prime_trial(value: int) -> bool:
    if value < 2:
        return False
    if value == 2:
        return True
    if value % 2 == 0:
        return False
    divisor = 3
    while divisor * divisor <= value:
        if value % divisor == 0:
            return False
        divisor += 2
    return True


def brute_count(value: int) -> int:
    seen: set[int] = set()
    digits = str(value)
    for perm in itertools.permutations(digits):
        if perm[0] == "0":
            continue
        candidate = int("".join(perm))
        if candidate not in seen:
            seen.add(candidate)
    return sum(1 for candidate in seen if is_prime_trial(candidate))


def solve_one(value: int) -> int:
    return COUNTS.get("".join(sorted(str(value))), 0)


def self_check() -> None:
    for probe in (1, 2, 3, 4, 5, 10, 11, 13, 17, 100, 101, 103, 107, 109, 110, 1009, 1123, 12345):
        got = solve_one(probe)
        want = brute_count(probe)
        assert got == want, f"oracle mismatch for {probe}: {got} != {want}"
    assert solve_one(13) == 2
    assert solve_one(110) == 1
    assert solve_one(1235789) == 731
    assert max(COUNTS.values()) == 731


def oracle(text: str) -> str:
    tokens = text.split()
    if not tokens:
        return ""
    test_count = int(tokens[0])
    out_lines = [str(solve_one(int(tokens[i + 1]))) for i in range(test_count)]
    return "\n".join(out_lines) + ("\n" if out_lines else "")


def format_case(values: list[int]) -> str:
    return f"{len(values)}\n" + "\n".join(str(v) for v in values) + "\n"


def distinct_perms_list(digits: str, limit: int) -> list[int]:
    result: list[int] = []
    seen: set[str] = set()
    for perm in itertools.permutations(digits):
        if perm[0] == "0":
            continue
        s = "".join(perm)
        if s not in seen:
            seen.add(s)
            result.append(int(s))
            if len(result) >= limit:
                break
    return result


def main() -> None:
    self_check()
    suite = Suite(
        "PRIMPERM",
        oracle,
        ROOT,
        level=2,
        min_random_seeds=32,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("2\n13\n110\n")

    for label, val in [
        ("one", 1),
        ("two", 2),
        ("three", 3),
        ("four", 4),
        ("five", 5),
        ("nine", 9),
        ("ten", 10),
        ("eleven", 11),
    ]:
        suite.add("02_tiny", label, format_case([val]))

    suite.add("03_boundary", "all_single", format_case(list(range(1, 10))))
    suite.add("03_boundary", "powers_of_ten", format_case([10**k for k in range(7)]))
    suite.add("03_boundary", "nines", format_case([10**k - 1 for k in range(1, 8)]))
    suite.add("03_boundary", "near_cap", format_case(list(range(9_999_990, 10_000_000))))
    suite.add(
        "03_boundary",
        "chunk_edges",
        format_case([9998, 9999, 10000, 10001, 10007, 19999, 20000, 20011, 99991, 100003, 999983, 1000003, 9999991]),
    )

    suite.add("04_structured", "sorted_asc_7", format_case([1000000 + i for i in range(200)]))
    suite.add("04_structured", "sorted_desc_7", format_case([9999999 - i for i in range(200)]))
    suite.add("04_structured", "all_equal_max", format_case([1235789] * 200))
    suite.add(
        "04_structured",
        "alternating_zeros",
        format_case([101, 110, 1010, 1001, 1100, 10101, 101010, 1010101, 1001001, 1100110, 1000001, 1000010]),
    )
    suite.add(
        "04_structured",
        "repunits_and_zeros",
        format_case([11, 111, 1111, 11111, 111111, 1111111, 10, 101, 1001, 10001, 100001, 1000001, 1110, 11100, 111000, 1110000]),
    )
    suite.add("04_structured", "same_digits_1379", format_case(distinct_perms_list("1379", 24)))

    top_sigs = sorted(COUNTS.items(), key=lambda kv: (-kv[1], kv[0]))[:50]
    top_reps: list[int] = []
    for sig, _ in top_sigs:
        digits = list(sig)
        if digits[0] == "0":
            for i, d in enumerate(digits):
                if d != "0":
                    digits[0], digits[i] = digits[i], digits[0]
                    break
        top_reps.append(int("".join(digits)))
    suite.add("05_adversarial", "top_multisets", format_case(top_reps))
    suite.add(
        "05_adversarial",
        "zero_heavy_primes",
        format_case([
            1000003, 1000033, 1000037, 1000039, 1000081, 1000099,
            3000007, 3000017, 7000001, 7000003, 9000001, 9000011,
            2000003, 5000011, 1000001, 1000010, 1001000, 1010000,
        ]),
    )
    suite.add(
        "05_adversarial",
        "div3_traps",
        format_case([
            3, 6, 9, 12, 15, 21, 30, 33, 111, 123, 300, 333, 1110, 1230,
            111111, 123456, 3000000, 1111110, 9999999, 6666666, 3333333,
            1234566, 1234599, 2222220, 4444444, 5555555, 7777777, 8888888,
        ]),
    )
    suite.add(
        "05_adversarial",
        "even_and_five_only",
        format_case([
            2, 4, 5, 6, 8, 20, 22, 24, 25, 26, 28, 40, 50, 52, 54, 55,
            205, 502, 2468, 24680, 2222222, 5555555, 2456802, 8642052,
        ]),
    )
    subset_reps: list[int] = []
    for comb in itertools.combinations("0123456789", 7):
        digits = list(comb)
        if digits[0] == "0":
            digits[0], digits[1] = digits[1], digits[0]
        subset_reps.append(int("".join(digits)))
    suite.add("05_adversarial", "all_distinct_7_digits", format_case(subset_reps))

    def make_random_block(rng, per_seed: int) -> str:
        vals: list[int] = []
        for idx in range(per_seed):
            bucket = idx % 5
            if bucket == 0:
                vals.append(rng.randint(1, 999))
            elif bucket == 1:
                vals.append(rng.randint(1000, 99999))
            elif bucket == 2:
                base = list(str(rng.randint(100000, 999999)))
                base.insert(rng.randint(1, len(base)), "0")
                vals.append(int("".join(base)))
            elif bucket == 3:
                vals.append(rng.choice(top_reps))
            else:
                vals.append(rng.randint(1, MAX_N - 1))
        return format_case(vals)

    suite.random_cases(make_random_block, seeds=32, per_seed=64)

    suite.add("07_exhaustive", "all_1_to_99", format_case(list(range(1, 100))))
    suite.add("07_exhaustive", "all_100_to_999", format_case(list(range(100, 1000))))
    suite.add("07_exhaustive", "all_1000_to_1999", format_case(list(range(1000, 2000))))

    suite.add("08_max_input", "t9999_distinct_7d", format_case([9_999_999 - i for i in range(MAX_T)]))
    suite.add("08_max_input", "t9999_spread_7d", format_case([1_000_000 + i * 900 for i in range(MAX_T)]))

    perms_max = distinct_perms_list("1235789", 5040)
    perms_2 = distinct_perms_list("1234789", 5040)
    perms_3 = distinct_perms_list("1345879", 5040)
    suite.add("09_max_output", "t9999_max_perm", format_case([perms_max[i % len(perms_max)] for i in range(MAX_T)]))
    suite.add(
        "09_max_output",
        "t9999_top3_perms",
        format_case(
            [
                perms_max[i // 3] if i % 3 == 0 else (perms_2[i // 3] if i % 3 == 1 else perms_3[i // 3])
                for i in range(MAX_T)
            ]
        ),
    )

    suite.add(
        "10_format",
        "spaces_and_blanks",
        "  5  \n\n  13   \n\n  110 \n  101  \n\n  1235789   \n  9999991\n",
        raw=True,
    )
    suite.add(
        "10_format",
        "tabs_and_crlf",
        "\t4\t\r\n13\r\n\t110\t\r\n  1009  \r\n9999999\r\n",
        raw=True,
    )
    suite.add("10_format", "single_line", "6 1 2 13 110 107 1235789\n")

    rep_block = [1, 1235789, 100, 1234789, 9999999, 1345879] * 200
    suite.add("11_state", "repeated_zero_then_max", format_case(rep_block))
    pair_block = [11, 110, 101, 13, 31, 103, 130, 107, 170, 109, 190] * 100
    suite.add("11_state", "repeated_pairs_and_zeros", format_case(pair_block))

    suite.add("12_numeric", "near_ten_million", format_case(list(range(9_999_900, 10_000_000))))
    suite.add("12_numeric", "single_odd_plus_zeros", format_case([d * (10**k) for d in range(1, 10) for k in range(7)]))
    suite.add("12_numeric", "large_primes", format_case([997, 9973, 99991, 999983, 1000003, 9999971, 9999973, 9999991]))
    suite.add("12_numeric", "all_same_digit", format_case([int(str(d) * k) for d in range(1, 10) for k in range(1, 8)]))

    long_vals = [top_reps[i % len(top_reps)] for i in range(MAX_T)]
    suite.add("13_long_run", "t9999_top_multisets", format_case(long_vals))
    mixed_cycle = [1, 2, 13, 110, 1009, 10007, 100003, 1235789]
    suite.add("13_long_run", "t9999_mixed_lengths", format_case([mixed_cycle[i % len(mixed_cycle)] for i in range(MAX_T)]))

    extreme_vals = [perms_max[i] if i < len(perms_max) else perms_2[i - len(perms_max)] for i in range(MAX_T)]
    suite.add("14_extreme", "t9999_max_in_and_out", format_case(extreme_vals))

    suite.add(
        "15_envelope",
        "no_trailing_newline",
        "3\n13\n110\n1235789",
        expected="2\n1\n731\n",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "leading_zeros_input",
        "6\n0013\n000110\n01\n0000002\n000101\n0001235789\n",
        expected="2\n1\n0\n1\n1\n731\n",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "crlf_tabs_trailing_spaces",
        "\t3 \r\n\r\n  013\t\r\n 0110   \r\n\t09999991\t",
        expected="2\n1\n1\n",
        raw=True,
    )

    suite.skip(
        "16_recursion",
        "Problem maps each integer independently to its prime-permutation count with no graph, tree, or recursive state.",
    )

    suite.add("17_memory", "full_domain_stride", format_case([1 + i * 1000 for i in range(MAX_T)]))

    suite.skip(
        "18_precision",
        "Problem uses exact integer counting of digit multisets below 10^7 with maximum answer 731 and no floating-point arithmetic.",
    )

    all_sig_reps: list[int] = []
    for sig in sorted(COUNTS.keys()):
        digits = list(sig)
        if digits[0] == "0":
            for i, d in enumerate(digits):
                if d != "0":
                    digits[0], digits[i] = digits[i], digits[0]
                    break
        all_sig_reps.append(int("".join(digits)))
        if len(all_sig_reps) == MAX_T:
            break
    suite.add("19_collision", "t9999_distinct_sigs", format_case(all_sig_reps))

    suite.add(
        "20_heuristic_trap",
        "zeros_dups_div3_small",
        format_case([
            2, 3, 5, 11, 12, 21, 101, 110, 1001, 1010, 103, 130, 13, 31,
            107, 170, 17, 71, 109, 190, 19, 91, 113, 1130, 1103, 1013, 1003,
            111, 1111, 11111, 111111, 1111111, 123, 300, 1002, 2001, 1005, 5001,
            1133, 3311, 1000000, 1000003, 1000030, 1000300, 1003000, 1030000,
        ]),
    )

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    main()
