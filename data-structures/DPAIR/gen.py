#!/usr/bin/env python3
from bisect import bisect_left, bisect_right
from itertools import accumulate
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_N = 800000
MAX_Q = 200000
MAX_V = 1000000
MAX_INPUT_BYTES = len(f"{MAX_N}\n") + MAX_N * 8 + len(f"{MAX_Q}\n") + MAX_Q * len(f"{MAX_N} {MAX_N}\n")
MAX_OUTPUT_BYTES = MAX_Q * len(f"{MAX_N * (MAX_N + 1) // 2}\n")


def brute_oracle(values, queries):
    count = len(values)
    by_length = [0] * (count + 1)
    for start in range(count):
        seen = set()
        for end in range(start, count):
            item = values[end]
            if item in seen:
                break
            seen.add(item)
            by_length[end - start + 1] += 1
    out = []
    for min_len, max_len in queries:
        total = 0
        for length in range(min_len, max_len + 1):
            total += by_length[length]
        out.append(str(total))
    return "\n".join(out) + "\n"


def window_bisect_oracle(values, queries):
    count = len(values)
    active = set()
    right = 0
    window_lens = [0] * count
    for left in range(count):
        while right < count and values[right] not in active:
            active.add(values[right])
            right += 1
        window_lens[left] = right - left
        active.remove(values[left])
    window_lens.sort()
    prefix = [0]
    prefix.extend(accumulate(window_lens))
    out = []
    for min_len, max_len in queries:
        low_idx = bisect_left(window_lens, min_len)
        high_idx = bisect_right(window_lens, max_len)
        mid_sum = prefix[high_idx] - prefix[low_idx] - (high_idx - low_idx) * (min_len - 1)
        above_sum = (count - high_idx) * (max_len - min_len + 1)
        out.append(str(mid_sum + above_sum))
    return "\n".join(out) + "\n"


def parse_int_token(token):
    stripped = token.lstrip("0")
    return int(stripped) if stripped else 0


def parse_case(text):
    tokens = text.split()
    pos = 0
    count = parse_int_token(tokens[pos])
    pos += 1
    values = [parse_int_token(x) for x in tokens[pos:pos + count]]
    pos += count
    query_count = parse_int_token(tokens[pos])
    pos += 1
    queries = []
    for _ in range(query_count):
        min_len = parse_int_token(tokens[pos])
        max_len = parse_int_token(tokens[pos + 1])
        pos += 2
        queries.append((min_len, max_len))
    return values, queries


def oracle(text):
    values, queries = parse_case(text)
    if len(values) <= 250:
        return brute_oracle(values, queries)
    return window_bisect_oracle(values, queries)


def format_case(values, queries):
    lines = [str(len(values)), " ".join(str(x) for x in values), str(len(queries))]
    lines.extend(f"{min_len} {max_len}" for min_len, max_len in queries)
    return "\n".join(lines) + "\n"


def verify_oracles():
    assert brute_oracle([1, 2, 3, 4, 5], [(1, 1)]) == "5\n"
    assert brute_oracle([1, 2, 1, 3], [(1, 1), (2, 2), (3, 3), (4, 4)]) == "4\n3\n1\n0\n"
    assert brute_oracle([1, 2, 2, 1], [(1, 1), (2, 2), (3, 3), (1, 4)]) == "4\n2\n0\n6\n"
    assert brute_oracle([0, 0], [(1, 1), (2, 2)]) == "2\n0\n"
    rng = random.Random(20261222)
    for _ in range(80):
        count = rng.randint(1, 30)
        alphabet = rng.choice([2, 5, 10, 50, MAX_V])
        values = [rng.randint(0, alphabet) for _ in range(count)]
        queries = []
        for _ in range(25):
            min_len = rng.randint(1, count)
            max_len = rng.randint(min_len, count)
            queries.append((min_len, max_len))
        assert brute_oracle(values, queries) == window_bisect_oracle(values, queries)


def all_queries(count):
    return [(a, b) for a in range(1, count + 1) for b in range(a, count + 1)]


def build_suite():
    verify_oracles()
    suite = Suite(
        "DPAIR",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("5\n1 2 3 4 5\n1\n1 1\n")

    suite.add("02_tiny", "single_zero", format_case([0], [(1, 1)]))
    suite.add("02_tiny", "single_max", format_case([MAX_V], [(1, 1)]))
    suite.add("02_tiny", "pair_equal_zero", format_case([0, 0], all_queries(2)))
    suite.add("02_tiny", "pair_distinct", format_case([0, 1], all_queries(2)))
    suite.add("02_tiny", "triple_abba_like", format_case([1, 2, 2, 1], all_queries(4)))

    suite.add("03_boundary", "extremes_mix", format_case(
        [0, MAX_V, 0, MAX_V, 1, MAX_V - 1, 0, MAX_V, 2, 3],
        [(1, 1), (1, 2), (2, 3), (3, 10), (1, 10), (10, 10)],
    ))
    suite.add("03_boundary", "all_zero_100", format_case([0] * 100, [(1, 1), (2, 2), (2, 100), (1, 100)]))
    suite.add("03_boundary", "all_max_100", format_case([MAX_V] * 100, [(1, 1), (2, 2), (2, 100), (1, 100)]))
    suite.add("03_boundary", "single_dup_ends", format_case(
        [0] + list(range(1, 49)) + [0],
        [(1, 1), (48, 48), (49, 49), (50, 50), (49, 50), (1, 50)],
    ))
    suite.add("03_boundary", "distinct_50", format_case(
        list(range(50)),
        [(1, 1), (25, 25), (49, 50), (50, 50), (1, 50)],
    ))

    suite.add("04_structured", "sorted_inc", format_case(list(range(1, 101)), [(1, 1), (1, 50), (51, 100), (1, 100)]))
    suite.add("04_structured", "sorted_dec", format_case(list(range(100, 0, -1)), [(1, 1), (1, 50), (51, 100), (1, 100)]))
    suite.add("04_structured", "all_equal", format_case([42] * 100, [(1, 1), (2, 100), (1, 100)]))
    suite.add("04_structured", "alternating", format_case([i & 1 for i in range(100)], all_queries(5) + [(1, 100), (3, 100)]))
    suite.add("04_structured", "cycle_7", format_case([i % 7 for i in range(120)], [(1, 1), (7, 7), (8, 8), (1, 7), (1, 120)]))
    suite.add("04_structured", "palindrome", format_case(
        list(range(1, 31)) + list(range(30, 0, -1)),
        [(1, 1), (15, 25), (30, 30), (31, 60), (1, 60)],
    ))
    suite.add("04_structured", "middle_adj_dup", format_case(
        list(range(25)) + [24] + list(range(25, 50)),
        [(1, 1), (25, 25), (26, 26), (1, 51)],
    ))

    adv_vals = [i % 25000 for i in range(50000)]
    adv_rng = random.Random(20260501)
    adv_qs = [(adv_rng.randint(1, 50000), 50000) for _ in range(2000)]
    adv_qs = [(min(a, b), max(a, b)) for a, b in adv_qs]
    suite.add("05_adversarial", "half_period_50k", format_case(adv_vals, adv_qs))

    nest_vals = list(range(1000)) + list(range(999, -1, -1))
    nest_qs = [(1, 1), (500, 500), (1000, 1000), (1001, 2000), (1, 2000)]
    suite.add("05_adversarial", "nested_mirror", format_case(nest_vals, nest_qs))

    def make_random(rng, per_seed):
        count = per_seed
        mode = rng.randrange(4)
        if mode == 0:
            upper = rng.randint(1, 5)
        elif mode == 1:
            upper = rng.randint(6, 30)
        elif mode == 2:
            upper = rng.randint(31, count)
        else:
            upper = MAX_V
        values = [rng.randint(0, upper) for _ in range(count)]
        queries = []
        for _ in range(per_seed):
            min_len = rng.randint(1, count)
            max_len = rng.randint(min_len, count)
            queries.append((min_len, max_len))
        return format_case(values, queries)

    suite.random_cases(make_random, seeds=32, per_seed=200)

    def make_exhaustive():
        for first in range(3):
            for second in range(3):
                for third in range(3):
                    yield f"n3_{first}{second}{third}", format_case([first, second, third], all_queries(3))

    suite.exhaustive_cases(make_exhaustive)

    max_in_values = [MAX_V] * MAX_N
    max_in_queries = [(MAX_N, MAX_N)] * MAX_Q
    suite.add(
        "08_max_input",
        "max_all_million",
        format_case(max_in_values, max_in_queries),
        expected="0\n" * MAX_Q,
    )

    max_out_values = [MAX_V - idx for idx in range(MAX_N)]
    max_out_queries = [(1, MAX_N)] * MAX_Q
    max_out_ans = str(MAX_N * (MAX_N + 1) // 2) + "\n"
    suite.add(
        "09_max_output",
        "max_distinct_all_full",
        format_case(max_out_values, max_out_queries),
        expected=max_out_ans * MAX_Q,
    )

    suite.add(
        "10_format",
        "blank_lines_spaces",
        "\n  6  \n\n 10   20  10\n  30\t40   20  \n\n 4 \n 1  1 \n\n 2   3 \n 1  6 \n 6   6  \n",
    )
    crlf_text = "5\r\n  1\t2  3\r\n4 5  \r\n\r\n3\r\n 1 1 \r\n 2   4\r\n 1  5 \r\n"
    suite.add("10_format", "crlf_extra_space", crlf_text, raw=True, expected=oracle(crlf_text))

    suite.add(
        "11_state",
        "zeros_then_max",
        format_case([0, 0, 1, 0, MAX_V, MAX_V, 0, MAX_V, 1], all_queries(9)),
    )

    n32 = 65536
    suite.add(
        "12_numeric",
        "over_int32_signed",
        format_case(list(range(n32)), [(1, n32), (1, 1), (n32, n32)]),
    )
    nu32 = 92682
    suite.add(
        "12_numeric",
        "over_int32_unsigned",
        format_case(list(range(nu32)), [(1, nu32), (2, nu32), (nu32, nu32)]),
    )

    long_rng = random.Random(20261301)
    long_vals = [long_rng.randint(0, MAX_V) for _ in range(MAX_N)]
    long_qs = []
    for _ in range(MAX_Q):
        min_len = long_rng.randint(1, MAX_N)
        max_len = long_rng.randint(min_len, MAX_N)
        long_qs.append((min_len, max_len))
    suite.add("13_long_run", "random_max_800k_200k", format_case(long_vals, long_qs))

    ext_vals = [MAX_V - MAX_N + 1 + idx for idx in range(MAX_N)]
    ext_qs = [(1, MAX_N)] * (MAX_Q - 2) + [(1, 1), (MAX_N, MAX_N)]
    ext_exp = max_out_ans * (MAX_Q - 2) + f"{MAX_N}\n1\n"
    suite.add("14_extreme", "max_n_v_q_out", format_case(ext_vals, ext_qs), expected=ext_exp)

    no_nl_text = "5\n1 2 3 2 4\n2\n1 2\n2 4"
    suite.add("15_envelope", "no_trailing_newline", no_nl_text, raw=True, expected=oracle(no_nl_text))
    lead_tab_text = "0004\t00001\t00002\t00000\t00001\r\n0003\r\n001\t001\r\n002\t003\r\n001\t004  "
    suite.add("15_envelope", "leading_zeros_tabs", lead_tab_text, raw=True, expected=oracle(lead_tab_text))
    huge_zero_tok = "0" * 20000 + "7"
    huge_zero_text = f"3\n{huge_zero_tok} 8 {huge_zero_tok}\n2\n1 2\n2 3"
    suite.add("15_envelope", "huge_leading_zero_token", huge_zero_text, raw=True, expected=oracle(huge_zero_text))

    suite.skip(
        "16_recursion",
        "The statement defines a flat sequence and length-range queries with no recursive structure or tree depth.",
    )

    mem_rng = random.Random(20261701)
    mem_vals = list(range(MAX_N - 1)) + [MAX_V]
    mem_rng.shuffle(mem_vals)
    mem_qs = [(mem_rng.randint(1, 50), mem_rng.randint(MAX_N - 50, MAX_N)) for _ in range(MAX_Q)]
    suite.add("17_memory", "full_domain_shuffle_800k", format_case(mem_vals, mem_qs))

    suite.skip(
        "18_precision",
        "All inputs, subarray lengths, and output pair counts in the statement are exact integers with no floating-point arithmetic.",
    )

    col_vals = [(idx * 65536) % (MAX_V + 1) for idx in range(10000)] + [
        (idx * 131072) % (MAX_V + 1) for idx in range(10000)
    ]
    col_rng = random.Random(20261901)
    col_qs = []
    for _ in range(2000):
        min_len = col_rng.randint(1, 20000)
        max_len = col_rng.randint(min_len, 20000)
        col_qs.append((min_len, max_len))
    suite.add("19_collision", "power_of_two_stride_keys", format_case(col_vals, col_qs))

    suite.add(
        "20_heuristic_trap",
        "backward_dup_reset",
        format_case([1, 2, 3, 2, 1, 4, 2, 3, 1, 2], all_queries(10)),
    )
    suite.add(
        "20_heuristic_trap",
        "stale_last_seen",
        format_case([1, 2, 2, 1, 3, 1, 2], all_queries(7)),
    )

    report = suite.write()
    print(
        f"generated {report['case_count']} cases, "
        f"in={report['total_input_bytes']}B out={report['total_output_bytes']}B"
    )


if __name__ == "__main__":
    build_suite()
