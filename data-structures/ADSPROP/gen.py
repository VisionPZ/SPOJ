#!/usr/bin/env python3
from collections import defaultdict
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

SAMPLE_INPUT = """2
2 4 3
1 12 13
2 23 41
1 21 46
1 22 31
1
2
3
6 15 3
5 2677139 731358928
2 347112028 239095183
6 27407970 85994789
6 767687908 734935764
6 255454855 110193353
3 39860954 813158671
5 617524049 55413590
3 338773814 7907652
6 810348880 736644178
2 777664288 63811422
6 590330120 616490361
5 552407488 136492190
1 416295130 448298060
5 811513162 232437061
4 43273262 874901209
4
9
13
"""

SAMPLE_OUTPUT = """Case #1:
72
118
131
Case #2:
5801137622
5887132411
5887132411
"""

MAX_INPUT_TARGET = 13_500_000
MAX_OUTPUT_TARGET = 1_600_000
MAX_VAL = 999_999_999


def oracle(text):
    tokens = list(map(int, text.split()))
    if not tokens:
        return ""
    pos = 0
    test_count = tokens[pos]
    pos += 1
    out = []
    for case_id in range(1, test_count + 1):
        _customers = tokens[pos]
        ad_count = tokens[pos + 1]
        query_count = tokens[pos + 2]
        pos += 3
        by_owner = defaultdict(list)
        for _ in range(ad_count):
            owner = tokens[pos]
            clicks = tokens[pos + 1]
            length = tokens[pos + 2]
            pos += 3
            by_owner[owner].append((clicks, length))
        queries = tokens[pos:pos + query_count]
        pos += query_count
        rank_totals = []
        for ads in by_owner.values():
            ads.sort(key=lambda item: item[0], reverse=True)
            if len(ads) > len(rank_totals):
                rank_totals.extend([0] * (len(ads) - len(rank_totals)))
            for idx, (_clicks, length) in enumerate(ads):
                rank_totals[idx] += length
        prefix = [0]
        running = 0
        for total in rank_totals:
            running += total
            prefix.append(running)
        max_rank = len(rank_totals)
        out.append(f"Case #{case_id}:")
        for top_k in queries:
            out.append(str(prefix[top_k if top_k < max_rank else max_rank]))
    return "\n".join(out) + "\n"


def format_case(n, ads, queries):
    lines = [f"{n} {len(ads)} {len(queries)}"]
    lines.extend(f"{u} {c} {l}" for u, c, l in ads)
    lines.extend(str(k) for k in queries)
    return "\n".join(lines)


def format_multi(cases):
    body = [str(len(cases))]
    for n, ads, queries in cases:
        body.append(format_case(n, ads, queries))
    return "\n".join(body) + "\n"


def make_distinct_clicks(rng, count, low=1, high=MAX_VAL):
    if high - low + 1 <= count * 4:
        pool = list(range(low, high + 1))
        rng.shuffle(pool)
        return pool[:count]
    chosen = set()
    while len(chosen) < count:
        chosen.add(rng.randint(low, high))
    return list(chosen)


def make_random_block(rng, per_seed):
    sub_cases = []
    remaining = per_seed
    case_idx = 0
    while remaining > 0:
        ad_count = min(remaining, rng.randint(15, 60))
        remaining -= ad_count
        if case_idx % 4 == 0:
            n = rng.randint(1, 100_000)
            owners = [rng.randint(1, min(n, 50)) for _ in range(ad_count)]
            click_high = 2000
            len_high = 500
        elif case_idx % 4 == 1:
            n = rng.randint(1, 20)
            owners = [rng.randint(1, n) for _ in range(ad_count)]
            click_high = MAX_VAL
            len_high = MAX_VAL
        elif case_idx % 4 == 2:
            n = 100_000
            owners = [rng.randint(1, 100_000) for _ in range(ad_count)]
            click_high = MAX_VAL
            len_high = MAX_VAL
        else:
            n = rng.randint(1, 8)
            owners = [rng.randint(1, n) for _ in range(ad_count)]
            click_high = 10_000_000
            len_high = 1_000_000
        clicks = make_distinct_clicks(rng, ad_count, 1, click_high)
        ads = [(owners[i], clicks[i], rng.randint(1, len_high)) for i in range(ad_count)]
        q_count = rng.randint(5, 25)
        queries = [rng.choice([1, 2, 3, rng.randint(1, ad_count + 5), MAX_VAL]) for _ in range(q_count)]
        sub_cases.append((n, ads, queries))
        case_idx += 1
    return format_multi(sub_cases)


def make_exhaustive():
    items = []
    fixed_clicks = [10, 20, 30]
    fixed_lengths = [100, 10, 1]
    for mask in range(8):
        ads = [((mask >> i) & 1) + 1 for i in range(3)]
        ad_rows = [(ads[i], fixed_clicks[i], fixed_lengths[i]) for i in range(3)]
        items.append((f"m3_mask_{mask:03b}", format_multi([(2, ad_rows, [1, 2, 3, 4])])))
    for perm_idx, order in enumerate([(1, 2, 3), (1, 3, 2), (2, 1, 3), (2, 3, 1), (3, 1, 2), (3, 2, 1)]):
        ad_rows = [(1, order[i] * 5, (i + 1) * 7) for i in range(3)]
        items.append((f"m3_perm_{perm_idx}", format_multi([(1, ad_rows, [1, 2, 3])])))
    return items


def build_large_case(n, m, q, owner_fn, click_fn, length_fn, query_fn):
    lines = [f"1\n{n} {m} {q}\n"]
    lines.extend(f"{owner_fn(i)} {click_fn(i)} {length_fn(i)}\n" for i in range(m))
    lines.extend(f"{query_fn(i)}\n" for i in range(q))
    return "".join(lines)


def main():
    assert oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT
    assert oracle("1\n1 1 2\n1 5 7\n1\n99\n") == "Case #1:\n7\n7\n"
    assert oracle("1\n3 2 2\n1 10 100\n1 20 50\n1\n2\n") == "Case #1:\n50\n150\n"
    assert oracle("1\n2 2 2\n1 10 999999999\n2 20 999999999\n1\n2\n") == "Case #1:\n1999999998\n1999999998\n"

    suite = Suite(
        "ADSPROP",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "single_ad", format_multi([(1, [(1, 1, 1)], [1])]))
    suite.add("02_tiny", "single_ad_many_queries", format_multi([(1, [(1, 42, 99)], [1, 2, 3, 100, MAX_VAL])]))
    suite.add("02_tiny", "mostly_empty_customers", format_multi([(100, [(77, 15, 25)], [1, 2])]))
    suite.add("02_tiny", "two_customers_gap", format_multi([(5, [(1, 10, 3), (5, 20, 7), (5, 5, 11)], [1, 2, 3, 5])]))

    suite.add("03_boundary", "click_radix_edges", format_multi([
        (3, [
            (1, 1, 10),
            (1, 1023, 20),
            (1, 1024, 30),
            (1, 1048575, 40),
            (1, 1048576, 50),
            (2, MAX_VAL, 60),
            (3, MAX_VAL - 1, 70),
            (3, 1025, 80),
        ], [1, 2, 3, 4, 5, 6, MAX_VAL]),
    ]))
    suite.add("03_boundary", "owner_and_length_edges", format_multi([
        (100_000, [
            (1, 100, 1),
            (100_000, 200, MAX_VAL),
            (1, 300, MAX_VAL),
            (100_000, 50, 1),
        ], [1, 2, 3, MAX_VAL]),
    ]))
    suite.add("03_boundary", "high_owner_ids_fallback", format_multi([
        (5, [
            (MAX_VAL, 10, 11),
            (MAX_VAL, 30, 13),
            (MAX_VAL - 1, 20, 17),
            (100_005, 40, 19),
            (100_005, 5, 23),
            (1, 50, 29),
        ], [1, 2, 3]),
    ]))
    suite.add("03_boundary", "max_click_under_1024", format_multi([
        (4, [(1 + i % 4, 1 + i * 3, 100 + i) for i in range(50)], [1, 5, 12, 13, 50]),
    ]))
    suite.add("03_boundary", "max_click_under_2p20", format_multi([
        (4, [(1 + i % 4, 1024 + i * 1024, 100 + i) for i in range(50)], [1, 5, 12, 13, 50]),
    ]))

    suite.add("04_structured", "sorted_ascending_clicks", format_multi([
        (5, [(1 + i % 5, i + 1, 10 + i * 3) for i in range(200)], [1, 2, 10, 39, 40, 41]),
    ]))
    suite.add("04_structured", "sorted_descending_clicks", format_multi([
        (5, [(1 + i % 5, 200 - i, 10 + i * 3) for i in range(200)], [1, 2, 10, 39, 40, 41]),
    ]))
    suite.add("04_structured", "all_equal_lengths", format_multi([
        (10, [(1 + (i * 7) % 10, 1000 + i * 13, 777777) for i in range(300)], [1, 5, 15, 29, 30, 31]),
    ]))
    suite.add("04_structured", "single_customer_chain", format_multi([
        (1, [(1, 1 + (i * 997) % 100000, i + 1) for i in range(500) if True], [1, 2, 250, 499, 500, 501]),
    ]))
    suite.add("04_structured", "all_distinct_customers", format_multi([
        (500, [(i + 1, 500 - i, 1000 + i) for i in range(500)], [1, 2, 10, 500]),
    ]))
    suite.add("04_structured", "skewed_sizes", format_multi([
        (50, [(1, 10000 + i, 100 + i) for i in range(200)] + [(2 + i % 49, 1 + i, 50 + i) for i in range(100)],
         [1, 2, 3, 50, 199, 200, 201]),
    ]))

    suite.add("05_adversarial", "organ_pipe_clicks", format_multi([
        (10, [(1 + i % 10, (i * 2 + 1 if i < 250 else (500 - i) * 2), 1 + (i * 37) % 1000) for i in range(500)],
         [1, 5, 25, 49, 50, 51]),
    ]))
    suite.add("05_adversarial", "high_owner_many_distinct", format_multi([
        (1000, [(MAX_VAL - i * 1024, 1 + i * 17, 100000 + i) for i in range(400)] +
               [(MAX_VAL - (i % 50) * 1024, 100000 + i * 19, 200000 + i) for i in range(400)],
         [1, 2, 5, 9, 10, 20, MAX_VAL]),
    ]))
    suite.add("05_adversarial", "alternating_extreme_queries", format_multi([
        (7, [(1 + i % 7, 1000 + i * 7, 1 + (i * 19) % 500) for i in range(350)],
         [1, MAX_VAL] * 25),
    ]))
    suite.add("05_adversarial", "radix_two_pass_high_bits", format_multi([
        (8, [(1 + i % 8, (1 << 20) + i * (1 << 10) + (i % 5), 500 + i) for i in range(400)],
         [1, 10, 49, 50, 51]),
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(make_exhaustive)

    suite.add(
        "08_max_input",
        "max_n_m_q",
        build_large_case(
            100_000, 500_000, 100_000,
            owner_fn=lambda i: 1 + (i * 7919) % 100_000,
            click_fn=lambda i: 100_000_000 + i * 1799,
            length_fn=lambda i: 100_000_000 + ((i * 1299709) % 899_999_999),
            query_fn=lambda i: 100_000_000 + (i % 899_999_999) if i % 2 == 0 else 1 + (i % 20),
        ),
    )

    suite.add(
        "09_max_output",
        "max_q_15digit_sums",
        build_large_case(
            1, 200_000, 100_000,
            owner_fn=lambda i: 1,
            click_fn=lambda i: 100_000_000 + i,
            length_fn=lambda i: MAX_VAL,
            query_fn=lambda i: 200_000 + i,
        ),
    )

    format_text = (
        "\n  2  \n\n"
        "  2   4   3\n"
        "1\t12\t13  \n\n"
        "2  23  41\r\n"
        "1 21 46\n"
        "1 22 31\r\n\n"
        "1\n\n2\n3\n\n"
        "1 1 2\r\n"
        "1 5 9\r\n"
        "1\r\n99\r\n"
    )
    suite.add("10_format", "spaces_tabs_crlf_blanks", format_text)
    suite.add("10_format", "repeated_sample_crlf", SAMPLE_INPUT.replace("\n", "\r\n"), raw=True, expected=SAMPLE_OUTPUT)

    suite.add("11_state", "big_then_tiny_reset", format_multi([
        (100_000, [(1 + i * 97 % 100_000, 10_000_000 + i, 5000 + i) for i in range(5000)], [1, 2, 10, 500]),
        (2, [(1, 10, 5), (2, 20, 7)], [1, 2]),
        (100_000, [(1, 1, 99)], [1, 2]),
    ]))
    suite.add("11_state", "fallback_then_normal", format_multi([
        (2, [(MAX_VAL, 100, 11), (MAX_VAL, 200, 13), (MAX_VAL - 1, 50, 17)], [1, 2]),
        (2, [(1, 10, 3), (2, 20, 5)], [1, 2]),
    ]))
    suite.add("11_state", "large_maxclick_then_small", format_multi([
        (2, [(1, MAX_VAL, 10), (2, MAX_VAL - 1, 20)], [1, 2]),
        (2, [(1, 3, 100), (2, 2, 200), (1, 1, 300)], [1, 2, 3]),
    ]))

    suite.add("12_numeric", "sum_past_int32_and_int64_safe", format_multi([
        (1, [(1, i + 1, MAX_VAL) for i in range(5000)], [1, 3, 5, 100, 5000, MAX_VAL]),
        (10, [(1 + i % 10, 999_000_000 + i, MAX_VAL - i) for i in range(1000)], [1, 10, 50, 100, MAX_VAL]),
    ]))

    sparse_n_cases = [
        (100_000, [(1 + ((c * 13 + i * 31) % 100_000), 1 + i * 11, 1 + (c + i) * 7) for i in range(40)],
         [1, 2, 3, 10, 40])
        for c in range(1000)
    ]
    suite.add("13_long_run", "thousand_sparse_max_n", format_multi(sparse_n_cases))

    repeated_large = [
        (10_000, [(1 + ((c * 7 + i * 17) % 10_000), 1 + ((i * 29 + c) % 999_000_000), 1000 + (i % 50000)) for i in range(25000)],
         [1, 2, 3, 5, 10, 20] + [1 + (i % 100) for i in range(994)])
        for c in range(8)
    ]
    suite.add("13_long_run", "eight_large_cases", format_multi(repeated_large))

    suite.add(
        "14_extreme",
        "combined_max_values",
        build_large_case(
            100_000, 500_000, 100_000,
            owner_fn=lambda i: 100_000 - (i % 100_000),
            click_fn=lambda i: MAX_VAL - i,
            length_fn=lambda i: MAX_VAL - (i % 1000),
            query_fn=lambda i: 1 if i == 0 else (MAX_VAL if i == 99_999 else 1 + (i % 10)),
        ),
    )

    no_nl_input = "2\n2 3 2\n1 10 5\n1 20 7\n2 15 11\n1\n2\n1 1 1\n1 9 4\n5"
    suite.add("15_envelope", "no_trailing_newline", no_nl_input, raw=True, expected=oracle(no_nl_input))
    leading_zeros = "0001\n0002 0003 0003\n0001 000012 000013\n0001 000022 000031\n0002 000023 000041\n0001\n0002\n00099\n"
    suite.add("15_envelope", "leading_zeros", leading_zeros)
    tab_crlf_input = "1\t\r\n  3\t5\t4  \r\n\t1\t100\t10\t\r\n2\t200\t20\r\n1\t300\t30\r\n3\t400\t40\r\n2\t500\t50\r\n\r\n1\r\n2\r\n3\r\n99\r\n"
    suite.add("15_envelope", "tabs_crlf_trailing_spaces", tab_crlf_input)

    suite.skip(
        "16_recursion",
        "Purely iterative radix sort and prefix-sum scan with no graph, tree, or recursive calls in the problem.",
    )

    suite.add(
        "17_memory",
        "max_m_single_customer_rank",
        build_large_case(
            100_000, 500_000, 5,
            owner_fn=lambda i: 1,
            click_fn=lambda i: i + 1,
            length_fn=lambda i: 1 + (i % 9),
            query_fn=lambda i: [1, 1000, 250000, 500000, MAX_VAL][i],
        ),
    )

    suite.skip(
        "18_precision",
        "Exact integer clicks, lengths, and sums only; the statement contains no floating-point values or rounding.",
    )

    suite.add("19_collision", "mod_1024_and_power2_keys", format_multi([
        (100_000, [
            (1 + (i % 10) * 1024, (i + 1) * 1024, 100 + i)
            for i in range(500)
        ] + [
            (1 + (1 << (i % 16)), 10_000_000 + (i * 1024) + (i % 2), 5000 + i)
            for i in range(300)
        ], [1, 2, 5, 10, 50, MAX_VAL]),
        (10, [
            ((i % 20) * 1048576 + 1, (i + 1) * 1024 + 1, 900 + i)
            for i in range(400)
        ], [1, 2, 10, 20, 21]),
    ]))

    suite.add("20_heuristic_trap", "global_top_k_vs_per_customer", format_multi([
        (2, [
            (1, 1000, 1),
            (1, 900, 1),
            (1, 800, 1),
            (2, 10, 1_000_000),
            (2, 5, 500),
        ], [1, 2, 3]),
        (2, [
            (1, 100, 1),
            (1, 1, 999_999),
            (2, 200, 2),
            (2, 2, 888_888),
        ], [1, 2]),
    ]))

    report = suite.write()
    print(f"generated {report['case_count']} cases, total={report['total_input_bytes'] + report['total_output_bytes']} bytes, "
          f"max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    main()
