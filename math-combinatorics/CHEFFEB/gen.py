#!/usr/bin/env python3
from __future__ import annotations

from fractions import Fraction
import itertools
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def brute_force_expected(size: int) -> Fraction:
    counts = [0] * (size + 1)
    total = 0
    for perm in itertools.permutations(range(size)):
        total += 1
        left = 0
        while left < size and perm[left] == left:
            left += 1
        if left == size:
            counts[0] += 1
            continue
        right = size - 1
        while right >= 0 and perm[right] == right:
            right -= 1
        rem = right - left + 1
        counts[rem] += 1
    expected = [Fraction(0)] * (size + 1)
    for cur in range(2, size + 1):
        stay_counts = [0] * (cur + 1)
        cur_total = 0
        for perm in itertools.permutations(range(cur)):
            cur_total += 1
            left = 0
            while left < cur and perm[left] == left:
                left += 1
            if left == cur:
                stay_counts[0] += 1
                continue
            right = cur - 1
            while right >= 0 and perm[right] == right:
                right -= 1
            stay_counts[right - left + 1] += 1
        rhs = Fraction(1)
        for nxt in range(2, cur):
            rhs += Fraction(stay_counts[nxt], cur_total) * expected[nxt]
        expected[cur] = rhs / (Fraction(1) - Fraction(stay_counts[cur], cur_total))
    return expected[size]


def build_oracle_table(limit_n: int = 175) -> list[str]:
    fact = [1] * (limit_n + 1)
    for idx in range(1, limit_n + 1):
        fact[idx] = fact[idx - 1] * idx
    stay_mid = [0] * (limit_n + 1)
    for k in range(2, limit_n + 1):
        stay_mid[k] = fact[k] - 2 * fact[k - 1] + fact[k - 2]
    expected = [Fraction(0)] * (limit_n + 1)
    for cur in range(2, limit_n + 1):
        denom_all = fact[cur]
        acc = Fraction(1)
        for nxt in range(2, cur):
            weight = (cur - nxt + 1) * stay_mid[nxt]
            acc += Fraction(weight, denom_all) * expected[nxt]
        expected[cur] = acc / (Fraction(1) - Fraction(stay_mid[cur], denom_all))
    formatted = [""] * (limit_n + 1)
    for cur in range(2, limit_n + 1):
        value = expected[cur]
        if value.denominator == 1:
            formatted[cur] = str(value.numerator)
        else:
            formatted[cur] = f"{value.numerator}/{value.denominator}"
    return formatted


ORACLE_TABLE = build_oracle_table(175)

assert ORACLE_TABLE[2] == "2"
assert ORACLE_TABLE[3] == "10/3"
assert ORACLE_TABLE[6] == "1826/189"
assert ORACLE_TABLE[10] == "877318/35343"
for check_n in (2, 3, 4, 5, 6):
    brute = brute_force_expected(check_n)
    expected_str = str(brute.numerator) if brute.denominator == 1 else f"{brute.numerator}/{brute.denominator}"
    assert ORACLE_TABLE[check_n] == expected_str


def oracle(text: str) -> str:
    tokens = text.split()
    case_count = int(tokens[0])
    out_lines = []
    for idx in range(1, case_count + 1):
        size_value = int(tokens[idx])
        out_lines.append(ORACLE_TABLE[size_value])
    return "\n".join(out_lines) + "\n"


def format_case(values: list[int], sep: str = "\n", end: str = "\n") -> str:
    return f"{len(values)}{sep}" + sep.join(str(v) for v in values) + end


def main() -> None:
    max_input_bytes = len(format_case([175] * 175))
    max_output_bytes = sum(len(ORACLE_TABLE[175]) + 1 for _ in range(175))
    suite = Suite(
        "CHEFFEB",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=max_input_bytes,
        max_output_bytes=max_output_bytes,
    )

    suite.sample("3\n2\n6\n10\n")

    suite.add("02_tiny", "n2", format_case([2]))
    suite.add("02_tiny", "n3", format_case([3]))
    suite.add("02_tiny", "n4", format_case([4]))
    suite.add("02_tiny", "n2_pair", format_case([2, 2]))
    suite.add("02_tiny", "n2_n3", format_case([2, 3]))

    suite.add("03_boundary", "max_single", format_case([175]))
    suite.add("03_boundary", "min_and_max", format_case([2, 175]))
    suite.add("03_boundary", "near_max", format_case([174, 175]))
    suite.add("03_boundary", "max_t_min_n", format_case([2] * 175))
    suite.add("03_boundary", "edges_set", format_case([2, 3, 4, 173, 174, 175]))

    suite.add("04_structured", "ascending_all", format_case(list(range(2, 176))))
    suite.add("04_structured", "descending_all", format_case(list(range(175, 1, -1))))
    suite.add("04_structured", "evens", format_case(list(range(2, 175, 2))))
    suite.add("04_structured", "odds", format_case(list(range(3, 176, 2))))
    suite.add("04_structured", "alternating_ext", format_case([2 if i % 2 == 0 else 175 for i in range(175)]))
    suite.add("04_structured", "all_equal_100", format_case([100] * 175))
    suite.add("04_structured", "sawtooth", format_case([2 + ((i * 17) % 174) for i in range(175)]))

    suite.add("05_adversarial", "max_first_then_asc", format_case([175] + list(range(2, 176))))
    suite.add("05_adversarial", "high_tail_cluster", format_case([171 + (i % 5) for i in range(175)]))
    suite.add("05_adversarial", "prime_jumps", format_case([2, 3, 4, 5, 6, 7, 8, 10, 12, 16, 20, 22, 30, 52, 84, 100, 167, 170, 175]))
    suite.add("05_adversarial", "min_then_max_block", format_case([2] * 87 + [175] * 88))
    suite.add("05_adversarial", "max_then_min_block", format_case([175] * 88 + [2] * 87))

    def random_block(rng, count):
        values = [rng.randint(2, 175) for _ in range(count)]
        if rng.random() < 0.25:
            values[0] = 175
        return format_case(values)

    suite.random_cases(random_block, seeds=32, per_seed=175)

    for single_n in range(5, 11):
        suite.add("07_exhaustive", f"single_{single_n:02d}", format_case([single_n]))
    for first_n in range(2, 6):
        for second_n in range(2, 6):
            if first_n == 2 and second_n == 2:
                continue
            if first_n == 2 and second_n == 3:
                continue
            suite.add("07_exhaustive", f"pair_{first_n}_{second_n}", format_case([first_n, second_n]))

    suite.add("08_max_input", "all_3digit_cycle", format_case([100 + (i % 76) for i in range(175)]))
    suite.add("09_max_output", "all_175", format_case([175] * 175))

    suite.add("10_format", "blank_lines", "4\n\n2\n\n6\n\n10\n\n175\n")
    suite.add("10_format", "spaces_around", "  3  \n   2   \n\t6\t\n  10  \n")
    suite.add("10_format", "crlf", "5\r\n2\r\n3\r\n6\r\n10\r\n175\r\n", raw=True, expected=oracle("5\n2\n3\n6\n10\n175\n"))
    suite.add("10_format", "single_line", "5 2 4 6 10 175\n")

    suite.add("11_state", "repeat_mixed", format_case([175, 2, 174, 3, 175, 2, 6, 10] * 21 + [175, 2, 6, 10, 174, 3, 4]))
    suite.add("11_state", "ascending_then_desc", format_case(list(range(2, 89)) + list(range(175, 87, -1))))

    suite.add("12_numeric", "integer_and_cancel", format_case([2, 4, 3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20]))
    suite.add("12_numeric", "large_primes_odd", format_case([n for n in range(2, 176) if n >= 150]))
    suite.add("12_numeric", "exact_powers_two", format_case([2, 4, 8, 16, 32, 64, 128, 175]))

    suite.add("13_long_run", "alt_174_175", format_case([174 if i % 2 == 0 else 175 for i in range(175)]))
    suite.add("14_extreme", "near_max_combo", format_case([175] * 170 + [174, 173, 172, 171, 170]))

    suite.add("15_envelope", "no_trailing_nl", "4\n2\n6\n10\n175", raw=True, expected=oracle("4\n2\n6\n10\n175\n"))
    suite.add("15_envelope", "leading_zeros", "4\n00002\n0006\n0010\n000175\n")
    suite.add("15_envelope", "crlf_no_nl", "3\r\n002\r\n\t010\r\n 175 ", raw=True, expected=oracle("3\n2\n10\n175\n"))
    suite.add("15_envelope", "huge_leading_zero_token", "0" * 500 + "2\n" + "0" * 500 + "10\n" + "0" * 500 + "175\n")
    suite.add("15_envelope", "blank_only_separators", "\n   \n\t\n3\n   \n2\n\t\t\n6\n\n10\n   \n")

    suite.skip(
        "16_recursion",
        "CHEFFEB has only scalar integer queries 2 <= n <= 175 with no graph, tree, or recursive input structure; the solution uses flat iterative loops.",
    )
    suite.add("17_memory", "all_distinct_plus_max", format_case(list(range(2, 176)) + [175]))
    suite.skip(
        "18_precision",
        "CHEFFEB asks for exact irreducible integer fractions with no floating-point numbers, decimal rounding, or tolerance comparisons in the statement.",
    )
    suite.skip(
        "19_collision",
        "CHEFFEB queries are bounded integers 2 <= n <= 175 indexed directly in a flat array with no hashing, strings, or key-collision container.",
    )
    suite.skip(
        "20_heuristic_trap",
        "CHEFFEB computes a unique deterministic expected value from a closed Markov recurrence with no optimization, greedy choice, or approximation.",
    )

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B")


if __name__ == "__main__":
    main()
