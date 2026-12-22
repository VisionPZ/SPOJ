#!/usr/bin/env python3
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_NORM = 1729
MAX_INPUT_BYTES = 5
MAX_OUTPUT_BYTES = 48


def build_eisenstein_table(max_norm=MAX_NORM):
    by_norm = {}
    limit = int(math.isqrt(max_norm)) + 2
    for diff_low in range(1, limit):
        for diff_high in range(1, limit):
            norm = diff_low * diff_low + diff_low * diff_high + diff_high * diff_high
            if norm <= max_norm:
                by_norm.setdefault(norm, []).append((diff_low, diff_high))
    return sorted((norm, pairs) for norm, pairs in by_norm.items() if len(pairs) >= 4)


EISENSTEIN_TABLE = build_eisenstein_table()


def verify_rows(glass_count, rows):
    assert len(rows) == 4
    seen = set()
    square_sums = set()
    for first, second, third in rows:
        assert 1 <= first < second < third <= glass_count
        assert first + second + third == glass_count
        seen.add(first)
        seen.add(second)
        seen.add(third)
        square_sums.add(first * first + second * second + third * third)
    assert len(seen) == 12
    assert len(square_sums) == 1


def search_disjoint_quad(triples):
    ordered = sorted(triples)
    total = len(ordered)

    def backtrack(start_idx, used, picked):
        if len(picked) == 4:
            return picked
        if total - start_idx < 4 - len(picked):
            return None
        for idx in range(start_idx, total):
            first, second, third = ordered[idx]
            if first in used or second in used or third in used:
                continue
            used.add(first)
            used.add(second)
            used.add(third)
            picked.append(ordered[idx])
            found = backtrack(idx + 1, used, picked)
            if found is not None:
                return found
            picked.pop()
            used.remove(third)
            used.remove(second)
            used.remove(first)
        return None

    return backtrack(0, set(), [])


def brute_oracle(glass_count):
    by_sq_sum = {}
    for first in range(1, glass_count // 3):
        upper_second = (glass_count - first - 1) // 2
        for second in range(first + 1, upper_second + 1):
            third = glass_count - first - second
            sq_sum = first * first + second * second + third * third
            by_sq_sum.setdefault(sq_sum, []).append((first, second, third))
    for sq_sum in sorted(by_sq_sum):
        triples = by_sq_sum[sq_sum]
        if len(triples) < 4:
            continue
        quad = search_disjoint_quad(triples)
        if quad is not None:
            verify_rows(glass_count, quad)
            return quad
    return None


def eisenstein_oracle(glass_count):
    remainder = glass_count % 3
    for _norm, pairs in EISENSTEIN_TABLE:
        triples = []
        for diff_low, diff_high in pairs:
            if (diff_high - diff_low) % 3 != remainder:
                continue
            span = 2 * diff_low + diff_high
            if span > glass_count - 3:
                continue
            first = (glass_count - span) // 3
            triples.append((first, first + diff_low, first + diff_low + diff_high))
        if len(triples) < 4:
            continue
        quad = search_disjoint_quad(triples)
        if quad is not None:
            verify_rows(glass_count, quad)
            return quad
    return None


def format_rows(rows):
    if rows is None:
        return "-1\n"
    return "".join(f"{first} {second} {third}\n" for first, second, third in rows)


def oracle(text):
    glass_count = int(text.strip())
    assert 12 <= glass_count <= 1500
    rows = eisenstein_oracle(glass_count)
    return format_rows(rows)


def check_oracle_constants():
    assert oracle("12\n") == "-1\n"
    assert oracle("36\n") == "1 17 18\n2 13 21\n3 11 22\n6 7 23\n"
    assert oracle("84\n") == "17 33 34\n18 29 37\n19 27 38\n22 23 39\n"
    assert oracle("85\n") == "1 38 46\n2 34 49\n4 29 52\n13 16 56\n"
    assert oracle("86\n") == "1 41 44\n5 28 53\n8 23 55\n11 19 56\n"
    for probe in (12, 33, 35, 36, 82, 83, 84, 85, 86):
        assert eisenstein_oracle(probe) == brute_oracle(probe)


def build_suite():
    check_oracle_constants()
    suite = Suite(
        "GLASS",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )
    used_values = set()

    def add_int(cls, label, value):
        assert value not in used_values, f"duplicate integer {value} for {cls}_{label}"
        used_values.add(value)
        suite.add(cls, label, f"{value}\n")

    suite.sample("84\n")
    used_values.add(84)

    for value in (12, 13, 14, 15, 16, 17):
        add_int("02_tiny", f"n{value}", value)

    for value in (33, 34, 35, 36, 37, 38, 81, 82, 83, 85, 86, 87):
        add_int("03_boundary", f"n{value}", value)

    for value in (64, 100, 128, 200, 256, 300, 500, 512, 600, 900, 1000, 1024):
        add_int("04_structured", f"n{value}", value)

    for value in (39, 40, 41, 42, 43, 44, 88, 89, 90, 91, 92, 93):
        add_int("05_adversarial", f"n{value}", value)

    for value in range(18, 32):
        add_int("07_exhaustive", f"n{value}", value)

    add_int("08_max_input", "n1500", 1500)
    add_int("09_max_output", "n1499", 1499)

    suite.add("10_format", "crlf_84", "84\r\n", raw=True)
    suite.add("10_format", "lead_blank_84", "\n84\n", raw=True)
    suite.add("10_format", "padded_84", "   84   \n", raw=True)
    suite.add("10_format", "double_blank_85", "\n\n85\n\n", raw=True)
    suite.add("10_format", "padded_1500", " 1500 \n", raw=True)
    suite.add("10_format", "space_crlf_86", "86 \r\n", raw=True)

    for value in (96, 97, 98, 99, 101, 102):
        add_int("11_state", f"n{value}", value)

    for value in (1470, 1471, 1472, 1485, 1486, 1487):
        add_int("12_numeric", f"n{value}", value)

    for value in (1492, 1493, 1494, 1495, 1496, 1497):
        add_int("13_long_run", f"n{value}", value)

    add_int("14_extreme", "n1498", 1498)
    add_int("14_extreme", "n1491", 1491)

    suite.add("15_envelope", "no_nl_84", "84", raw=True)
    suite.add("15_envelope", "no_nl_1500", "1500", raw=True)
    suite.add("15_envelope", "no_nl_12", "12", raw=True)
    suite.add("15_envelope", "lead_zero_84", "00084\n", raw=True)
    suite.add("15_envelope", "lead_zero_1500", "001500\n", raw=True)
    suite.add("15_envelope", "lead_zero_36", "000036\n", raw=True)
    suite.add("15_envelope", "tab_85", "\t85\t\n", raw=True)
    suite.add("15_envelope", "crlf_86", "86\r\n", raw=True)
    suite.add("15_envelope", "mixed_no_nl_1499", " \t01499\t ", raw=True)
    suite.add("15_envelope", "blank_lead_82", "\n\r\n  82  \r\n", raw=True)

    suite.skip(
        "16_recursion",
        "GLASS takes a single integer N (12 <= N <= 1500) and outputs four fixed triples or -1 with no recursive graph or tree in the statement.",
    )
    suite.skip(
        "17_memory",
        "GLASS takes a single integer N (12 <= N <= 1500) and prints at most twelve integers, so no large table or allocation is required.",
    )
    suite.skip(
        "18_precision",
        "GLASS uses only exact integer dimensions, exact integer sums, and exact integer sums of squares with no floating-point values.",
    )
    suite.skip(
        "19_collision",
        "GLASS gives a single scalar integer N with no string keys, key sets, or hash-container queries in the problem statement.",
    )

    for value in (73, 74, 76, 77, 94, 95):
        add_int("20_heuristic_trap", f"n{value}", value)

    def make_random(rng, _per_seed):
        while True:
            candidate = rng.randint(12, 1500)
            if candidate not in used_values:
                used_values.add(candidate)
                return f"{candidate}\n"

    suite.random_cases(make_random, seeds=32, per_seed=1)

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases "
        f"({report['unique_inputs']} unique, {report['random_seed_count']} seeds) "
        f"max_in={report['max_input_bytes']}B max_out={report['max_output_bytes']}B"
    )


if __name__ == "__main__":
    build_suite()
