#!/usr/bin/env python3
import itertools
import random
import re
import sys
from pathlib import Path

CODE = "UCV2013G"
ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_INPUT_TARGET = 180000
MAX_OUTPUT_TARGET = 11000
BIG_COST = 10_000_000
TOKEN_RE = re.compile(r"\d+")
ORACLE_CACHE = {}

SAMPLE = (
    "4 2 120\n"
    "03:00:00 03:00:59 07:40:00 12:40:04\n"
    "02:59:14 12:41:45\n"
    "3 2 60\n"
    "03:00:59 07:40:00 12:40:04\n"
    "02:59:14 12:41:45\n"
    "0 0 0\n"
)


def fmt_time(total_seconds):
    hours = total_seconds // 3600
    rem = total_seconds % 3600
    minutes = rem // 60
    seconds = rem % 60
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"


def format_block(times_a, times_b, tolerance):
    return (
        f"{len(times_a)} {len(times_b)} {tolerance}\n"
        + " ".join(fmt_time(value) for value in times_a)
        + "\n"
        + " ".join(fmt_time(value) for value in times_b)
        + "\n"
    )


def format_case(blocks):
    return "".join(format_block(times_a, times_b, tol) for times_a, times_b, tol in blocks) + "0 0 0\n"


def hungarian_match(times_a, times_b, tolerance):
    key = (tuple(times_a), tuple(times_b), tolerance)
    cached = ORACLE_CACHE.get(key)
    if cached is not None:
        return cached
    count_a = len(times_a)
    count_b = len(times_b)
    dim = count_a if count_a >= count_b else count_b
    cost = []
    for row_index in range(dim):
        if row_index < count_a:
            value_a = times_a[row_index]
            row = [0]
            for col_index in range(count_b):
                diff = value_a - times_b[col_index]
                if diff < 0:
                    diff = -diff
                row.append(diff if diff <= tolerance else BIG_COST)
            for _ in range(dim - count_b):
                row.append(BIG_COST)
            cost.append(row)
        else:
            cost.append([0] + [BIG_COST] * dim)
    dual_u = [0] * (dim + 1)
    dual_v = [0] * (dim + 1)
    match_row = [0] * (dim + 1)
    prev_col = [0] * (dim + 1)
    limit = BIG_COST * (dim + 1)
    for start_row in range(1, dim + 1):
        match_row[0] = start_row
        curr_col = 0
        min_slack = [limit] * (dim + 1)
        visited = [False] * (dim + 1)
        while True:
            visited[curr_col] = True
            active_row = match_row[curr_col]
            delta = limit
            next_col = 0
            cost_row = cost[active_row - 1]
            u_val = dual_u[active_row]
            for col_index in range(1, dim + 1):
                if not visited[col_index]:
                    slack = cost_row[col_index] - u_val - dual_v[col_index]
                    if slack < min_slack[col_index]:
                        min_slack[col_index] = slack
                        prev_col[col_index] = curr_col
                    if min_slack[col_index] < delta:
                        delta = min_slack[col_index]
                        next_col = col_index
            for col_index in range(dim + 1):
                if visited[col_index]:
                    dual_u[match_row[col_index]] += delta
                    dual_v[col_index] -= delta
                else:
                    min_slack[col_index] -= delta
            curr_col = next_col
            if match_row[curr_col] == 0:
                break
        while True:
            link_col = prev_col[curr_col]
            match_row[curr_col] = match_row[link_col]
            curr_col = link_col
            if curr_col == 0:
                break
    matched = 0
    total_cost = 0
    for col_index in range(1, dim + 1):
        row_index = match_row[col_index]
        edge_cost = cost[row_index - 1][col_index]
        if edge_cost < BIG_COST:
            matched += 1
            total_cost += edge_cost
    outcome = (matched, total_cost)
    if len(ORACLE_CACHE) < 20000:
        ORACLE_CACHE[key] = outcome
    return outcome


def oracle(text):
    tokens = [int(value) for value in TOKEN_RE.findall(text)]
    pos = 0
    total_tokens = len(tokens)
    lines = []
    while pos + 2 < total_tokens:
        count_a = tokens[pos]
        count_b = tokens[pos + 1]
        tolerance = tokens[pos + 2]
        pos += 3
        if count_a == 0 and count_b == 0 and tolerance == 0:
            break
        times_a = []
        for _ in range(count_a):
            times_a.append(tokens[pos] * 3600 + tokens[pos + 1] * 60 + tokens[pos + 2])
            pos += 3
        times_b = []
        for _ in range(count_b):
            times_b.append(tokens[pos] * 3600 + tokens[pos + 1] * 60 + tokens[pos + 2])
            pos += 3
        matched, total_cost = hungarian_match(times_a, times_b, tolerance)
        if matched == 0:
            lines.append("No matches")
        else:
            lines.append(f"{matched} {total_cost / matched:.1f}")
    return "\n".join(lines) + ("\n" if lines else "")


assert hungarian_match([10800, 10859, 27600, 45604], [10754, 45705], 120) == (2, 147)
assert hungarian_match([10859, 27600, 45604], [10754, 45705], 60) == (0, 0)
assert hungarian_match([0, 10, 20], [8, 18], 10) == (2, 4)
assert hungarian_match([0, 10], [9, 19], 10) == (2, 18)


def make_random_block(rng, per_seed):
    blocks = []
    for item_index in range(per_seed):
        mode = item_index % 5
        if mode == 0:
            count_a = rng.randint(1, 10)
            count_b = rng.randint(1, 10)
            tolerance = rng.randint(0, 200)
            center = rng.randint(0, 86000)
            times_a = [max(0, min(86399, center + rng.randint(-150, 150))) for _ in range(count_a)]
            times_b = [max(0, min(86399, center + rng.randint(-150, 150))) for _ in range(count_b)]
        elif mode == 1:
            count_a = rng.randint(1, 12)
            count_b = rng.randint(1, 12)
            tolerance = rng.choice([0, 1, 2, 5, 10, 60, 120, 3600, 7200])
            times_a = [rng.randint(0, 86399) for _ in range(count_a)]
            times_b = [rng.randint(0, 86399) for _ in range(count_b)]
        elif mode == 2:
            count_a = rng.randint(1, 15)
            count_b = rng.randint(1, 15)
            tolerance = rng.randint(0, 30)
            base = rng.randint(100, 86000)
            times_a = [base + rng.randint(-40, 40) for _ in range(count_a)]
            times_b = [base + rng.randint(-40, 40) for _ in range(count_b)]
        elif mode == 3:
            count_a = rng.randint(1, 8)
            count_b = rng.randint(1, 8)
            tolerance = rng.randint(0, 7200)
            anchors = [rng.randint(0, 86399) for _ in range(rng.randint(1, 3))]
            times_a = [max(0, min(86399, rng.choice(anchors) + rng.randint(-tolerance, tolerance))) for _ in range(count_a)]
            times_b = [max(0, min(86399, rng.choice(anchors) + rng.randint(-tolerance, tolerance))) for _ in range(count_b)]
        else:
            count_a = rng.randint(1, 20)
            count_b = rng.randint(1, 20)
            tolerance = rng.randint(0, 7200)
            times_a = [rng.randint(0, 86399) for _ in range(count_a)]
            times_b = [rng.randint(0, 86399) for _ in range(count_b)]
        blocks.append((times_a, times_b, tolerance))
    return format_case(blocks)


def make_exhaustive_cases():
    cases = []
    values = [0, 1, 2, 3]
    for tolerance in (0, 1, 2):
        blocks = []
        for pair_a in itertools.combinations_with_replacement(values, 2):
            for pair_b in itertools.combinations_with_replacement(values, 2):
                blocks.append((list(pair_a), list(pair_b), tolerance))
        cases.append((f"pairs_s{tolerance}", format_case(blocks)))
    blocks_tri = []
    for triple_a in itertools.product((0, 1), repeat=3):
        for triple_b in itertools.product((0, 1), repeat=3):
            blocks_tri.append((list(triple_a), list(triple_b), 0))
    cases.append(("binary_triples_s0", format_case(blocks_tri)))
    return cases


def make_precision_block(target_sum, match_count):
    step = 200
    tolerance = 80
    base_add, extra = divmod(target_sum, match_count)
    assert base_add + (1 if extra > 0 else 0) <= tolerance
    times_a = [1000 + index * step for index in range(match_count)]
    times_b = [
        times_a[index] + base_add + (1 if index < extra else 0)
        for index in range(match_count)
    ]
    return (times_a, times_b, tolerance)


def make_max_case(seed, mode):
    rng = random.Random(seed)
    blocks = []
    for block_index in range(50):
        if mode == "full_random":
            times_a = [rng.randint(0, 86399) for _ in range(200)]
            times_b = [rng.randint(0, 86399) for _ in range(200)]
            blocks.append((times_a, times_b, 7200))
        elif mode == "dense_window":
            center = 10000 + block_index * 1200
            times_a = [center + rng.randint(-3600, 3600) for _ in range(200)]
            times_b = [center + rng.randint(-3600, 3600) for _ in range(200)]
            blocks.append((times_a, times_b, 7200))
        elif mode == "extreme_max_sum":
            if block_index % 2 == 0:
                offset = block_index // 2
                times_a = [79199 - offset for _ in range(200)]
                times_b = [86399 - offset for _ in range(200)]
            else:
                offset = block_index // 2
                times_a = [offset for _ in range(200)]
                times_b = [7200 + offset for _ in range(200)]
            blocks.append((times_a, times_b, 7200))
        else:
            tolerance = 7200 if block_index % 3 == 0 else (3600 if block_index % 3 == 1 else 1800)
            times_a = [rng.randint(0, 86399) for _ in range(200)]
            times_b = [rng.randint(0, 86399) for _ in range(200)]
            blocks.append((times_a, times_b, tolerance))
    return format_case(blocks)


def build_suite():
    suite = Suite(
        CODE,
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )
    suite.sample(SAMPLE)

    suite.add("02_tiny", "exact_zero_tol", format_case([([0], [0], 0)]))
    suite.add("02_tiny", "exact_max_tol", format_case([([43200], [43200], 7200)]))
    suite.add("02_tiny", "diff_eq_tol", format_case([([100], [220], 120)]))
    suite.add("02_tiny", "diff_gt_tol", format_case([([100], [221], 120)]))
    suite.add("02_tiny", "one_by_two_pick_closer", format_case([([1000], [950, 1020], 100)]))
    suite.add("02_tiny", "two_by_one_pick_closer", format_case([([950, 1020], [1000], 100)]))

    suite.add("03_boundary", "midnight_no_wrap", format_case([
        ([0], [86399], 7200),
        ([86399], [0], 7200),
        ([0, 86399], [86399, 0], 7200),
        ([0, 1], [86398, 86399], 7200),
    ]))
    suite.add("03_boundary", "tolerance_edges", format_case([
        ([0], [7200], 7200),
        ([0], [7201], 7200),
        ([79199], [86399], 7200),
        ([79198], [86399], 7200),
        ([500], [500], 0),
        ([500], [501], 0),
    ]))
    suite.add("03_boundary", "asymmetric_1x200", format_case([
        ([43200], [40000 + index * 30 for index in range(200)], 7200),
        ([40000 + index * 30 for index in range(200)], [43200], 7200),
    ]))
    suite.add("03_boundary", "max_n_zero_tol", format_case([
        ([index * 400 for index in range(200)], [(199 - index) * 400 for index in range(200)], 0),
        ([index * 400 for index in range(200)], [index * 400 + 1 for index in range(200)], 0),
    ]))

    suite.add("04_structured", "unsorted_reverse", format_case([
        ([80000 - index * 250 for index in range(50)], [67500 + index * 250 for index in range(50)], 300),
        ([1000 + index * 100 for index in range(40)], [4950 - index * 100 for index in range(40)], 60),
    ]))
    suite.add("04_structured", "alternating_interleaved", format_case([
        ([10000 + index * 20 for index in range(80)], [10010 + index * 20 for index in range(80)], 25),
        ([10000 + index * 20 for index in range(80)], [10010 + index * 20 for index in range(80)], 10),
    ]))
    suite.add("04_structured", "disjoint_blocks", format_case([
        ([index * 10 for index in range(100)], [85000 + index * 10 for index in range(100)], 7200),
        ([index * 5 for index in range(50)] + [80000 + index * 5 for index in range(50)],
         [index * 5 + 3 for index in range(50)] + [80000 + index * 5 + 2 for index in range(50)], 10),
    ]))

    suite.add("05_adversarial", "dense_all_feasible", format_case([
        ([40000 + index * 10 for index in range(200)], [40005 + index * 10 for index in range(200)], 7200),
        ([40000 + index * 30 for index in range(200)], [43600 + index * 30 for index in range(200)], 7200),
    ]))
    suite.add("05_adversarial", "tied_max_cardinality_cost_diff", format_case([
        ([index * 100 for index in range(100)], [index * 100 + 80 for index in range(99)], 100),
        ([index * 100 for index in range(100)], [index * 100 + 1 for index in range(99)], 100),
    ]))
    suite.add("05_adversarial", "zero_match_full_size", format_case([
        ([index for index in range(200)], [86200 + index for index in range(200)], 7200),
        ([index * 200 for index in range(200)], [index * 200 + 100 for index in range(200)], 99),
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(make_exhaustive_cases)

    suite.add("08_max_input", "fifty_max_cases", make_max_case(20260801, "full_random"))
    suite.add("09_max_output", "thousand_no_match", format_case([
        ([index % 50000], [index % 50000 + 8000], 7200) for index in range(1000)
    ]))
    suite.add("09_max_output", "thousand_max_val", format_case([
        ([index % 50000], [index % 50000 + 7200], 7200) for index in range(1000)
    ]))

    suite.add(
        "10_format",
        "blank_lines_and_spaces",
        "\n  4   2   120  \n\n  03:00:00   03:00:59  07:40:00   12:40:04 \n"
        "  02:59:14   12:41:45\n\n\n3 2 60\n03:00:59 07:40:00 12:40:04\n"
        "02:59:14 12:41:45\n\n  0   0   0  \n",
        raw=True,
    )
    suite.add(
        "10_format",
        "crlf_and_repeated",
        SAMPLE.replace("\n", "\r\n")[:-7] + SAMPLE.replace("\n", "\r\n"),
        raw=True,
    )

    suite.add("11_state", "mixed_sizes_and_repeats", format_case([
        ([index * 50 for index in range(200)], [index * 50 + 25 for index in range(200)], 30),
        ([10], [50000], 100),
        ([index * 50 for index in range(200)], [index * 50 + 25 for index in range(200)], 30),
        ([500], [500], 0),
        ([1000], [1000 + index for index in range(200)], 5),
        ([1000 + index for index in range(200)], [1000], 5),
        ([index * 10 for index in range(200)], [86000 + index for index in range(200)], 7200),
        ([100, 200], [100, 200], 0),
    ]))

    suite.add("12_numeric", "max_and_min_total_cost", format_case([
        ([0 for _ in range(200)], [7200 for _ in range(200)], 7200),
        ([43200 for _ in range(200)], [43200 for _ in range(200)], 7200),
        ([0 for _ in range(199)], [7200 for _ in range(199)], 7200),
        ([79199 for _ in range(200)], [86399 for _ in range(200)], 7200),
        ([0], [7200], 7200),
        ([59, 60, 3599, 3600, 86399], [59, 60, 3599, 3600, 86399], 0),
    ]))

    suite.add("13_long_run", "fifty_dense_max", make_max_case(20261301, "dense_window"))
    suite.add("13_long_run", "fifty_mixed_tol_max", make_max_case(20261302, "mixed"))

    suite.add("14_extreme", "combined_max_all", make_max_case(20261401, "extreme_max_sum"))

    suite.add(
        "15_envelope",
        "no_trailing_newline",
        SAMPLE[:-1],
        raw=True,
    )
    suite.add(
        "15_envelope",
        "leading_zeros_tabs_crlf",
        "004\t002\t0120  \r\n"
        "03:00:00\t03:00:59\t07:40:00\t12:40:04\t\r\n"
        "02:59:14\t12:41:45  \r\n"
        "   \t  \r\n"
        "0003\t0002\t0060\r\n"
        "03:00:59\t07:40:00\t12:40:04\r\n"
        "02:59:14\t12:41:45\r\n"
        "00\t00\t00",
        raw=True,
    )

    suite.skip(
        "16_recursion",
        "The input specifies two flat timestamp lists of size at most 200 with no tree, graph, or recursive structure; the DP solution is strictly iterative.",
    )

    suite.add("17_memory", "full_buffers_max_cases", make_max_case(20261701, "full_random"))

    precision_blocks = []
    for numerator in (1, 3, 5, 7, 9, 11, 13, 15, 17, 19):
        precision_blocks.append(make_precision_block(numerator, 20))
    for numerator in (1, 3, 5, 7, 147):
        precision_blocks.append(make_precision_block(numerator, 2))
    for numerator in (1, 2, 3, 4, 5, 6, 7, 15, 21, 99, 100, 101, 199):
        precision_blocks.append(make_precision_block(numerator, 200))
    for denom in (3, 7, 11, 13, 17, 19, 199):
        precision_blocks.append(make_precision_block(denom // 2, denom))
        precision_blocks.append(make_precision_block(denom // 2 + 1, denom))
    precision_blocks.append(([0 for _ in range(200)], [7199 for _ in range(199)] + [7200], 7200))
    precision_blocks.append(([0 for _ in range(200)], [7199 for _ in range(190)] + [7200 for _ in range(10)], 7200))
    precision_blocks.append(([0 for _ in range(200)], [7199 for _ in range(191)] + [7200 for _ in range(9)], 7200))
    suite.add("18_precision", "rounding_ties_and_denominators", format_case(precision_blocks))

    suite.add("19_collision", "all_equal_and_clustered", format_case([
        ([43200 for _ in range(200)], [43200 for _ in range(200)], 7200),
        ([43200 for _ in range(200)], [43200 for _ in range(200)], 0),
        ([43200 + (index % 2) for index in range(200)], [43200 + ((index + 1) % 2) for index in range(200)], 7200),
        ([0 for _ in range(100)] + [86399 for _ in range(100)], [0 for _ in range(100)] + [86399 for _ in range(100)], 7200),
    ]))

    suite.add("20_heuristic_trap", "greedy_failures", format_case([
        ([0, 10, 20], [8, 18], 10),
        ([0, 10], [9, 19], 10),
        ([0, 10, 20, 30, 40], [9, 19, 29, 39], 10),
        ([0, 10, 20, 30], [9, 19, 29, 39], 10),
        ([100 + index * 10 for index in range(21)], [108 + index * 10 for index in range(20)], 10),
        ([100 + index * 10 for index in range(20)], [109 + index * 10 for index in range(20)], 10),
        ([1000, 1009, 1018], [1008, 1019], 10),
    ]))

    suite.write()


if __name__ == "__main__":
    build_suite()
