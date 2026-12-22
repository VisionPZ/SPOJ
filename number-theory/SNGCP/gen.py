#!/usr/bin/env python3
from bisect import bisect_left, bisect_right
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_NUM = 1_000_000
MAX_INPUT_TARGET = 4_000_000
MAX_OUTPUT_TARGET = 5_200_000

SAMPLE_INPUT = "2\n3\n1\n5 20\n2\n1 30\n3\n10 18\n2\n4\n1 10\n5\n1 10\n"
SAMPLE_OUTPUT = (
    "Test Case :#1:\n"
    "Query :#1: 1\n"
    "Query :#2: 1\n"
    "Query :#3: 1\n"
    "Test Case :#2:\n"
    "Query :#1: 1\n"
    "Query :#2: 1\n"
)


def is_prime_trial(value):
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


def build_magic_lists():
    form_n = {}
    first = 0
    while True:
        num = first * first + 2 * first
        if num > MAX_NUM:
            break
        form_n[num] = first
        first += 1

    form_m = {}
    second = 0
    while True:
        num = second * second - 2 * second
        if num > MAX_NUM:
            break
        form_m.setdefault(num, []).append(second)
        second += 1

    by_case = {kind: [] for kind in range(1, 6)}
    for num in sorted(form_n.keys()):
        if num not in form_m:
            continue
        first_val = form_n[num]
        first_prime = is_prime_trial(first_val)
        second_vals = form_m[num]
        if any(first_prime and not is_prime_trial(sv) for sv in second_vals):
            by_case[1].append(num)
        if any(not first_prime and is_prime_trial(sv) for sv in second_vals):
            by_case[2].append(num)
        if any(first_prime and is_prime_trial(sv) for sv in second_vals):
            by_case[3].append(num)
        if first_prime:
            by_case[4].append(num)
        if any(is_prime_trial(sv) for sv in second_vals):
            by_case[5].append(num)
    return by_case


MAGIC_BY_CASE = build_magic_lists()
assert 0 in MAGIC_BY_CASE[2] and 0 in MAGIC_BY_CASE[5]
assert 0 not in MAGIC_BY_CASE[1] and 0 not in MAGIC_BY_CASE[3] and 0 not in MAGIC_BY_CASE[4]
assert MAGIC_BY_CASE[3][:4] == [15, 35, 143, 323]
assert len(MAGIC_BY_CASE[5]) == 168


def brute_count(kind, low, high):
    total = 0
    for first in range(0, 1001):
        num = first * first + 2 * first
        if num > high:
            break
        if num < low:
            continue
        second = first + 2
        fp = is_prime_trial(first)
        sp = is_prime_trial(second)
        if kind == 1 and fp and not sp:
            total += 1
        elif kind == 2 and not fp and sp:
            total += 1
        elif kind == 3 and fp and sp:
            total += 1
        elif kind == 4 and fp:
            total += 1
        elif kind == 5 and sp:
            total += 1
    return total


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    case_total = int(tokens[0])
    pos = 1
    out_lines = []
    for case_idx in range(1, case_total + 1):
        query_total = int(tokens[pos])
        pos += 1
        out_lines.append(f"Test Case :#{case_idx}:")
        for query_idx in range(1, query_total + 1):
            kind = int(tokens[pos])
            low = int(tokens[pos + 1])
            high = int(tokens[pos + 2])
            pos += 3
            if low > high or kind < 1 or kind > 5:
                ans = 0
            else:
                values = MAGIC_BY_CASE[kind]
                ans = bisect_right(values, high) - bisect_left(values, low)
            out_lines.append(f"Query :#{query_idx}: {ans}")
    return "\n".join(out_lines) + ("\n" if out_lines else "")


assert oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT
for check_case in range(1, 6):
    assert oracle(f"1\n1\n{check_case}\n0 1000\n").strip().endswith(
        f": {brute_count(check_case, 0, 1000)}"
    )
    assert oracle(f"1\n1\n{check_case}\n0 1000000\n").strip().endswith(
        f": {brute_count(check_case, 0, 1000000)}"
    )


def format_cases(cases):
    lines = [str(len(cases))]
    for queries in cases:
        lines.append(str(len(queries)))
        for kind, low, high in queries:
            lines.append(str(kind))
            lines.append(f"{low} {high}")
    return "\n".join(lines) + "\n"


def format_uniform_block(case_total, queries_per_case, queries):
    assert len(queries) == queries_per_case
    block = f"{queries_per_case}\n" + "".join(
        f"{kind}\n{low} {high}\n" for kind, low, high in queries
    )
    return f"{case_total}\n" + block * case_total


def make_random_block(rng, per_seed):
    queries = []
    for idx in range(per_seed):
        kind = rng.randint(1, 5)
        mode = idx % 5
        if mode == 0:
            low = rng.randint(0, MAX_NUM)
            high = rng.randint(low, MAX_NUM)
        elif mode == 1:
            root = rng.randint(1, 1000)
            center = root * root - 1
            low = max(0, center - rng.randint(0, 2))
            high = min(MAX_NUM, center + rng.randint(0, 2))
        elif mode == 2:
            low = rng.randint(0, 100)
            high = rng.randint(low, 200)
        elif mode == 3:
            low = rng.randint(MAX_NUM - 5000, MAX_NUM)
            high = rng.randint(low, MAX_NUM)
        else:
            val = rng.randint(0, MAX_NUM)
            low = val
            high = val
        queries.append((kind, low, high))
    case_count = 4
    chunk = per_seed // case_count
    cases = [queries[i * chunk : (i + 1) * chunk] for i in range(case_count)]
    return format_cases(cases)


def main():
    suite = Suite(
        "SNGCP",
        oracle,
        ROOT,
        level=2,
        min_random_seeds=32,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )
    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "zero_cases", "0\n", expected="", raw=True)
    suite.add("02_tiny", "zero_queries", "1\n0\n")
    suite.add(
        "02_tiny",
        "single_zero_all_cases",
        format_cases([[(kind, 0, 0) for kind in range(1, 6)]]),
    )
    suite.add(
        "02_tiny",
        "small_ranges",
        format_cases(
            [
                [
                    (kind, low, high)
                    for kind in range(1, 6)
                    for low, high in ((0, 1), (0, 2), (0, 3), (1, 1), (1, 2), (2, 2), (3, 3))
                ]
            ]
        ),
    )

    suite.add(
        "03_boundary",
        "max_t_single_query",
        format_cases([[(idx % 5 + 1, 0, MAX_NUM)] for idx in range(1000)]),
    )
    suite.add(
        "03_boundary",
        "max_q_single_case",
        format_cases(
            [
                [
                    (
                        idx % 5 + 1,
                        (idx * 199) % (MAX_NUM + 1),
                        min(MAX_NUM, ((idx * 199) % (MAX_NUM + 1)) + (idx % 3000)),
                    )
                    for idx in range(5000)
                ]
            ]
        ),
    )
    suite.add(
        "03_boundary",
        "upper_end_neighbors",
        format_cases(
            [
                [
                    (kind, low, high)
                    for kind in range(1, 6)
                    for low, high in (
                        (992014, 992016),
                        (992015, 992015),
                        (996002, 996004),
                        (996003, 996003),
                        (998000, 998000),
                        (998000, MAX_NUM),
                        (999999, MAX_NUM),
                        (MAX_NUM, MAX_NUM),
                    )
                ]
            ]
        ),
    )

    suite.add(
        "04_structured",
        "sorted_and_reverse",
        format_cases(
            [
                [(idx % 5 + 1, idx * 200, idx * 200 + 500) for idx in range(500)],
                [(idx % 5 + 1, MAX_NUM - idx * 200 - 500, MAX_NUM - idx * 200) for idx in range(500)],
            ]
        ),
    )
    suite.add(
        "04_structured",
        "all_equal_and_alternating",
        format_cases(
            [
                [(3, 0, MAX_NUM) for _ in range(400)],
                [(idx % 5 + 1, 0, 0) if idx % 2 == 0 else (idx % 5 + 1, 0, MAX_NUM) for idx in range(400)],
            ]
        ),
    )

    adv_queries = []
    for root in range(1, 1001):
        val = root * root - 1
        kind = (root % 5) + 1
        adv_queries.append((kind, val, val))
        if val > 0:
            adv_queries.append((kind, val - 1, val - 1))
        adv_queries.append((kind, val + 1, val + 1))
    suite.add("05_adversarial", "every_magic_point_and_neighbor", format_cases([adv_queries]))
    suite.add(
        "05_adversarial",
        "all_cases_same_boundary_windows",
        format_cases(
            [
                [
                    (kind, root * root - 1, min(MAX_NUM, (root + 1) * (root + 1) - 1))
                    for root in range(1, 901)
                    for kind in range(1, 6)
                ]
            ]
        ),
    )

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    for kind in range(1, 6):
        ex_queries = [
            (kind, low, high)
            for low in range(0, 16)
            for high in range(low, 16)
        ]
        suite.add("07_exhaustive", f"case_{kind}_0_to_15", format_cases([ex_queries]))

    max_in_queries = [
        (idx % 5 + 1, 100000 + (idx * 37) % 400000, 500000 + (idx * 53) % 500000)
        for idx in range(5000)
    ]
    suite.add("08_max_input", "t60_q5000_six_digit_bounds", format_uniform_block(60, 5000, max_in_queries))

    max_out_queries = [(5, 0, MAX_NUM) for _ in range(5000)]
    suite.add("09_max_output", "t60_q5000_full_range_case5", format_uniform_block(60, 5000, max_out_queries))

    suite.add(
        "10_format",
        "blank_lines_and_spaces",
        "\n  2  \n\n  3\n\n1\n  5   20  \n\n2\n1    30\n3\n  10\t18\n\n2\n4\n1 10\n5\n1 10   \n\n",
        raw=True,
    )
    suite.add(
        "10_format",
        "crlf_sample",
        SAMPLE_INPUT.replace("\n", "\r\n"),
        raw=True,
    )

    suite.add(
        "11_state",
        "mixed_empty_and_repeated_blocks",
        format_cases(
            [
                [],
                [(1, 0, 100), (2, 0, 100), (3, 0, 100), (4, 0, 100), (5, 0, 100)],
                [],
                [(1, 0, 100), (2, 0, 100), (3, 0, 100), (4, 0, 100), (5, 0, 100)],
                [(3, 15, 15)],
                [],
                [(5, 0, 0), (2, 0, 0), (4, 0, 0), (1, 0, 0), (3, 0, 0)],
            ]
            * 10
        ),
    )

    suite.add(
        "12_numeric",
        "exact_square_minus_one_edges",
        format_cases(
            [
                [
                    (kind, low, high)
                    for kind in range(1, 6)
                    for root in (1, 2, 3, 4, 5, 6, 31, 32, 99, 100, 316, 317, 996, 997, 998, 999, 1000)
                    for low, high in (
                        (max(0, root * root - 2), max(0, root * root - 2)),
                        (root * root - 1, root * root - 1),
                        (min(MAX_NUM, root * root), min(MAX_NUM, root * root)),
                    )
                ]
            ]
        ),
    )

    long_run_queries = [
        (idx % 5 + 1, (idx * 97) % 100000, 900000 + (idx * 89) % 100001)
        for idx in range(5000)
    ]
    suite.add("13_long_run", "t60_q5000_wide_queries", format_uniform_block(60, 5000, long_run_queries))

    extreme_queries = [
        (idx % 5 + 1, 0 if idx % 3 == 0 else (999999 if idx % 3 == 1 else 992015), MAX_NUM)
        for idx in range(5000)
    ]
    suite.add("14_extreme", "t60_q5000_combined_extremes", format_uniform_block(60, 5000, extreme_queries))

    suite.add(
        "15_envelope",
        "no_trailing_newline",
        SAMPLE_INPUT.rstrip("\n"),
        raw=True,
    )
    suite.add(
        "15_envelope",
        "leading_zeros_tabs_crlf",
        "0002\r\n\t003\r\n01\r\n00005\t00020 \r\n002\r\n00000 000030\r\n003\r\n00010\t00018\r\n0002\r\n004\r\n00001\t01000000\r\n005\r\n000000 01000000",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "blank_only_separators",
        "1\n   \n2\n\t\n2\n0   1000000\n \t \n5\n000000   1000000\n",
        raw=True,
    )

    suite.add(
        "17_memory",
        "t10_q5000_full_domain_sweep",
        format_uniform_block(10, 5000, [(idx % 5 + 1, 0, MAX_NUM) for idx in range(5000)]),
    )

    suite.skip(
        "16_recursion",
        "SNGCP maps every query directly to an iterative sqrt lookup and prefix difference with zero recursive calls.",
    )
    suite.skip(
        "18_precision",
        "All inputs and magic-number counts are exact non-negative integers with no floating-point arithmetic in the statement or solution.",
    )
    suite.skip(
        "19_collision",
        "The solution indexes dense flat arrays by case, root, and shifted bound and uses no hash table or dictionary.",
    )
    suite.skip(
        "20_heuristic_trap",
        "Every query asks for an exact count of magic numbers in [a, b] under a fixed primality predicate with no greedy or heuristic choice.",
    )

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, "
        f"in={report['total_input_bytes']}B out={report['total_output_bytes']}B "
        f"max_in={report['max_input_bytes']}B max_out={report['max_output_bytes']}B"
    )


if __name__ == "__main__":
    main()
