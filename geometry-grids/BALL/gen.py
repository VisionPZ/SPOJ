#!/usr/bin/env python3
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_N = 100000
MAX_Q = 100000
MAX_COORD = 999999999
MAX_INPUT_BYTES = 7 + MAX_N * 30 + 7 + MAX_Q * 10
MAX_OUTPUT_BYTES = MAX_Q * 7


def parse_case(text):
    tokens = text.split()
    idx = 0
    belt_count = int(tokens[idx])
    idx += 1
    belts = []
    for _ in range(belt_count):
        left_x = int(tokens[idx])
        right_x = int(tokens[idx + 1])
        height_y = int(tokens[idx + 2])
        idx += 3
        belts.append((left_x, right_x, height_y))
    query_count = int(tokens[idx])
    idx += 1
    queries = [int(tokens[idx + pos]) for pos in range(query_count)]
    return belts, queries


def oracle_bruteforce(belts, queries):
    order = sorted(range(len(belts)), key=lambda idx: belts[idx][2])
    dp = [0] * len(belts)
    for belt_idx in order:
        left_x, right_x, height_y = belts[belt_idx]
        left_best = 0
        left_best_y = -1
        right_best = 0
        right_best_y = -1
        for other_idx in order:
            other_l, other_r, other_y = belts[other_idx]
            if other_y >= height_y:
                break
            if other_l <= left_x - 1 <= other_r and other_y > left_best_y:
                left_best_y = other_y
                left_best = dp[other_idx]
            if other_l <= right_x + 1 <= other_r and other_y > right_best_y:
                right_best_y = other_y
                right_best = dp[other_idx]
        dp[belt_idx] = 1 + (left_best if left_best >= right_best else right_best)
    answers = []
    for drop_x in queries:
        best_y = -1
        best_val = 0
        for belt_idx, (left_x, right_x, height_y) in enumerate(belts):
            if left_x <= drop_x <= right_x and height_y > best_y:
                best_y = height_y
                best_val = dp[belt_idx]
        answers.append(str(best_val))
    return "\n".join(answers) + "\n"


def oracle_xsweep(text):
    belts, queries = parse_case(text)
    belt_count = len(belts)
    query_count = len(queries)
    unique_heights = sorted({belt[2] for belt in belts})
    height_to_rank = {h: idx for idx, h in enumerate(unique_heights)}
    rank_count = len(unique_heights)
    base = 1
    while base < rank_count:
        base <<= 1
    tree = [0] * (base * 2)

    events = []
    for idx, (left_x, right_x, height_y) in enumerate(belts):
        rank = height_to_rank[height_y]
        belt_id = idx + 1
        events.append((left_x, 0, rank, belt_id))
        events.append((right_x + 1, 0, rank, 0))
        if left_x - 1 > 0:
            events.append((left_x - 1, 1, rank, belt_id))
        if right_x + 1 <= MAX_COORD:
            events.append((right_x + 1, 2, rank, belt_id))

    inf_rank = rank_count
    for idx, drop_x in enumerate(queries):
        if 0 < drop_x <= MAX_COORD:
            events.append((drop_x, 3, inf_rank, idx))

    events.sort(key=lambda item: (item[0], item[1]))

    left_child = [0] * (belt_count + 1)
    right_child = [0] * (belt_count + 1)
    query_hit = [0] * query_count
    rank_active_belt = [0] * rank_count

    for _, kind, rank, payload in events:
        if kind == 0:
            rank_active_belt[rank] = payload
            pos = rank + base
            tree[pos] = rank + 1 if payload > 0 else 0
            pos >>= 1
            while pos > 0:
                left_val = tree[pos << 1]
                right_val = tree[(pos << 1) | 1]
                tree[pos] = left_val if left_val >= right_val else right_val
                pos >>= 1
        else:
            right_node = rank - 1 + base
            left_node = base
            best_rank_plus1 = 0
            if rank > 0:
                while left_node <= right_node:
                    if left_node & 1:
                        val = tree[left_node]
                        if val > best_rank_plus1:
                            best_rank_plus1 = val
                        left_node += 1
                    if not (right_node & 1):
                        val = tree[right_node]
                        if val > best_rank_plus1:
                            best_rank_plus1 = val
                        right_node -= 1
                    left_node >>= 1
                    right_node >>= 1
            best_belt = rank_active_belt[best_rank_plus1 - 1] if best_rank_plus1 > 0 else 0
            if kind == 1:
                left_child[payload] = best_belt
            elif kind == 2:
                right_child[payload] = best_belt
            else:
                query_hit[payload] = best_belt

    order = sorted(range(1, belt_count + 1), key=lambda bid: belts[bid - 1][2])
    dp = [0] * (belt_count + 1)
    for bid in order:
        l_val = dp[left_child[bid]]
        r_val = dp[right_child[bid]]
        dp[bid] = 1 + (l_val if l_val >= r_val else r_val)

    return "\n".join(str(dp[hit]) for hit in query_hit) + "\n"


def format_case(belts, queries):
    lines = [str(len(belts))]
    lines.extend(f"{left_x} {right_x} {height_y}" for left_x, right_x, height_y in belts)
    lines.append(str(len(queries)))
    lines.extend(str(drop_x) for drop_x in queries)
    return "\n".join(lines) + "\n"


def make_non_overlapping_random(rng, belt_count, query_count, max_x, max_y, max_len, allow_same_y=True):
    belts = []
    if allow_same_y and max_y <= 60:
        layers = {}
        attempts = 0
        while len(belts) < belt_count and attempts < belt_count * 30:
            attempts += 1
            height_y = rng.randint(1, max_y)
            span = rng.randint(0, min(max_len, max_x - 1))
            left_x = rng.randint(1, max_x - span)
            right_x = left_x + span
            existing = layers.get(height_y, [])
            ok = True
            for ex_l, ex_r in existing:
                if not (right_x + 1 < ex_l or ex_r + 1 < left_x):
                    ok = False
                    break
            if ok:
                existing.append((left_x, right_x))
                layers[height_y] = existing
                belts.append((left_x, right_x, height_y))
    else:
        heights = rng.sample(range(1, max_y + 1), belt_count) if max_y >= belt_count else None
        if heights is None:
            layers = {}
            for _ in range(belt_count):
                while True:
                    height_y = rng.randint(1, max_y)
                    span = rng.randint(0, min(max_len, max_x - 1))
                    left_x = rng.randint(1, max_x - span)
                    right_x = left_x + span
                    existing = layers.get(height_y, [])
                    if all(right_x + 1 < ex_l or ex_r + 1 < left_x for ex_l, ex_r in existing):
                        existing.append((left_x, right_x))
                        layers[height_y] = existing
                        belts.append((left_x, right_x, height_y))
                        break
        else:
            for height_y in heights:
                span = rng.randint(0, min(max_len, max_x - 1))
                left_x = rng.randint(1, max_x - span)
                right_x = left_x + span
                belts.append((left_x, right_x, height_y))
    queries = []
    for _ in range(query_count):
        mode = rng.randrange(5)
        if mode == 0 and belts:
            b = belts[rng.randrange(len(belts))]
            queries.append(b[0])
        elif mode == 1 and belts:
            b = belts[rng.randrange(len(belts))]
            queries.append(b[1])
        elif mode == 2 and belts:
            b = belts[rng.randrange(len(belts))]
            queries.append(max(0, b[0] - 1))
        elif mode == 3 and belts:
            b = belts[rng.randrange(len(belts))]
            queries.append(min(MAX_COORD, b[1] + 1))
        else:
            queries.append(rng.randint(1, max_x))
    return belts, queries


def verify_oracle():
    s1 = "3\n1 4 3\n5 7 2\n2 4 1\n4\n1\n4\n5\n6\n"
    s2 = "3\n5 20 20\n15 30 15\n10 14 11\n3\n5\n30\n516546\n"
    assert oracle_xsweep(s1) == "3\n3\n2\n2\n"
    assert oracle_xsweep(s2) == "3\n2\n0\n"
    rng = random.Random(1234567)
    for trial in range(12):
        belts, queries = make_non_overlapping_random(rng, 25, 40, 20, 12, 6, allow_same_y=True)
        case_text = format_case(belts, queries)
        assert oracle_xsweep(case_text) == oracle_bruteforce(belts, queries), f"mismatch on trial {trial}"


def build():
    verify_oracle()
    suite = Suite(
        "BALL",
        oracle_xsweep,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    sample1 = "3\n1 4 3\n5 7 2\n2 4 1\n4\n1\n4\n5\n6\n"
    sample2 = "3\n5 20 20\n15 30 15\n10 14 11\n3\n5\n30\n516546\n"
    suite.sample(sample1)
    suite.add("01_sample", "sample2", sample2)

    suite.add("02_tiny", "single_hit", format_case([(1, 1, 1)], [1]))
    suite.add("02_tiny", "single_miss_left", format_case([(2, 2, 1)], [1]))
    suite.add("02_tiny", "single_miss_right", format_case([(2, 2, 1)], [3]))
    suite.add("02_tiny", "two_disjoint", format_case([(1, 2, 1), (4, 5, 1)], [1, 3, 5]))
    suite.add("02_tiny", "two_stack_miss", format_case([(5, 5, 1), (5, 5, 2)], [5]))
    suite.add("02_tiny", "two_chain_left", format_case([(1, 3, 1), (4, 6, 2)], [4, 6]))

    suite.add(
        "03_boundary",
        "coord_edges",
        format_case(
            [(1, 1, 1), (MAX_COORD, MAX_COORD, 1), (1, 1, MAX_COORD), (MAX_COORD, MAX_COORD, MAX_COORD)],
            [0, 1, 2, MAX_COORD - 1, MAX_COORD],
        ),
    )
    suite.add(
        "03_boundary",
        "wide_full_span",
        format_case(
            [(1, MAX_COORD, 100), (1, 400000000, 50), (600000000, MAX_COORD, 50)],
            [1, 400000000, 500000000, 600000000, MAX_COORD],
        ),
    )
    suite.add(
        "03_boundary",
        "same_height_gap",
        format_case(
            [(1, 2, 10), (4, 5, 10), (7, 8, 10), (3, 6, 11)],
            list(range(1, 9)),
        ),
    )
    suite.add(
        "03_boundary",
        "off_by_one_drops",
        format_case(
            [(10, 20, 5), (9, 9, 4), (21, 21, 4), (8, 8, 6), (22, 22, 6)],
            list(range(8, 23)),
        ),
    )

    stair_asc = [(i * 2 + 1, i * 2 + 2, i + 1) for i in range(1000)]
    suite.add("04_structured", "stair_asc", format_case(stair_asc, [i * 2 + 1 for i in range(1000)]))
    stair_desc = [(i * 2 + 1, i * 2 + 2, 1000 - i) for i in range(1000)]
    suite.add("04_structured", "stair_desc", format_case(stair_desc, [i * 2 + 2 for i in range(1000)]))
    equal_h = [(i * 4 + 1, i * 4 + 2, 500000) for i in range(1000)]
    suite.add("04_structured", "all_equal_height", format_case(equal_h, [i * 2 + 1 for i in range(1000)]))
    pyramid = [(1001 - i, 1001 + i, 1001 - i) for i in range(1, 1001)]
    suite.add("04_structured", "nested_pyramid", format_case(pyramid, [1001, 1000, 1002, 500, 1500, 1, 2001]))
    zigzag = [(10 if i % 2 == 0 else 12, 11 if i % 2 == 0 else 13, i + 1) for i in range(1000)]
    suite.add("04_structured", "alternating_zigzag", format_case(zigzag, [9, 10, 11, 12, 13, 14]))
    clustered = []
    for layer in range(10):
        for slot in range(100):
            left_x = slot * 5 + 1
            clustered.append((left_x, left_x + 2, (layer + 1) * 10))
    suite.add("04_structured", "clustered_heights", format_case(clustered, [slot * 5 + 2 for slot in range(100)]))

    diamond_belts = []
    for layer in range(500):
        base_y = layer * 2 + 1
        diamond_belts.append((1, 4, base_y))
        diamond_belts.append((6, 9, base_y))
        diamond_belts.append((2, 3, base_y + 1))
        diamond_belts.append((5, 5, base_y + 1))
    suite.add("05_adversarial", "deep_diamond_dag", format_case(diamond_belts, [1, 2, 3, 4, 5, 6, 7, 8, 9]))

    wide_cover = [(1000 + i * 3, 900000 - i * 3, i + 1) for i in range(50000)]
    wide_queries = [1000 + (i * 17) % 800000 for i in range(20000)]
    suite.add("05_adversarial", "wide_cover_overwrite", format_case(wide_cover, wide_queries))

    burst_belts = [(i * 4 + 1, i * 4 + 2, 499) for i in range(5000)]
    burst_belts.extend((i * 4 + 2, i * 4 + 3, 500) for i in range(5000))
    burst_belts.extend((i * 4 + 1, i * 4 + 2, 501) for i in range(5000))
    burst_queries = [i * 2 + 1 for i in range(10000)]
    suite.add("05_adversarial", "equal_y_burst", format_case(burst_belts, burst_queries))

    def make_random_block(rng, per_seed):
        seed_mode = rng.randrange(3)
        if seed_mode == 0:
            belts, queries = make_non_overlapping_random(rng, per_seed, per_seed, 60, 40, 8, allow_same_y=True)
        elif seed_mode == 1:
            belts, queries = make_non_overlapping_random(rng, per_seed, per_seed, 5000, 5000, 400, allow_same_y=True)
        else:
            belts, queries = make_non_overlapping_random(
                rng, per_seed, per_seed, MAX_COORD, MAX_COORD, 50000000, allow_same_y=False
            )
        return format_case(belts, queries)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        single_belts = [(l, r) for l in range(1, 4) for r in range(l, 4)]
        items = []
        for l, r in single_belts:
            items.append((f"one_{l}_{r}", format_case([(l, r, 1)], [1, 2, 3])))
        for i, (l1, r1) in enumerate(single_belts):
            for j, (l2, r2) in enumerate(single_belts):
                items.append((f"diff_{i}_{j}", format_case([(l1, r1, 1), (l2, r2, 2)], [1, 2, 3])))
        items.append(("same_1", format_case([(1, 1, 1), (3, 3, 1)], [1, 2, 3])))
        items.append(("same_2", format_case([(1, 1, 2), (3, 3, 2)], [1, 2, 3])))
        return items

    suite.exhaustive_cases(make_exhaustive)

    max_in_belts = []
    for i in range(MAX_N):
        left_x = 100000000 + (i * 7919) % 800000000
        right_x = left_x + 1 + (i % 90000)
        height_y = 999999999 - i
        max_in_belts.append((left_x, right_x, height_y))
    max_in_queries = [100000000 + (i * 10007) % 899999999 for i in range(MAX_Q)]
    suite.add("08_max_input", "full_nine_digit", format_case(max_in_belts, max_in_queries))

    max_out_belts = [
        (100000000 if i % 2 == 0 else 100000002, 100000001 if i % 2 == 0 else 100000003, 100000000 + i)
        for i in range(MAX_N)
    ]
    max_out_queries = [100000002 if i % 2 == 0 else 100000003 for i in range(MAX_Q)]
    suite.add("09_max_output", "full_chain_100k", format_case(max_out_belts, max_out_queries))

    raw_format = (
        "  3 \t \r\n\r\n"
        " 1\t4   3  \r\n"
        "\r\n"
        "5   7\t2\r\n"
        "  2 4 1 \r\n"
        "   4 \r\n"
        "1\r\n\r\n4\t\r\n5  \r\n6\r\n"
    )
    suite.add("10_format", "crlf_tabs_blanks", raw_format, raw=True)

    state_belts = [(10 if i % 2 == 0 else 12, 11 if i % 2 == 0 else 13, i + 1) for i in range(500)]
    state_queries = [10, 11, 12, 13, 9, 14, 1, 500] * 250
    suite.add("11_state", "repeated_queries", format_case(state_belts, state_queries))

    numeric_belts = [
        (1, 1023, 1023),
        (1024, 1024, 1024),
        (1025, 1048575, 1048575),
        (1048576, 1048576, 1048576),
        (1048577, 536870911, 536870911),
        (536870912, 536870912, 536870912),
        (536870913, MAX_COORD - 1, MAX_COORD - 1),
        (MAX_COORD, MAX_COORD, MAX_COORD),
    ]
    numeric_queries = [0, 1, 1023, 1024, 1025, 1048575, 1048576, 1048577, 536870911, 536870912, 536870913, MAX_COORD - 1, MAX_COORD]
    suite.add("12_numeric", "radix_and_bit_bounds", format_case(numeric_belts, numeric_queries))

    long_belts = []
    for i in range(MAX_N):
        left_x = 100000 + i
        right_x = 900000000 - i * 3
        long_belts.append((left_x, right_x, 1000000 + i))
    long_queries = [100000 + (i * 8999) % 500000000 for i in range(MAX_Q)]
    suite.add("13_long_run", "nested_full_scale", format_case(long_belts, long_queries))

    extreme_belts = [
        (999999995 if i % 2 == 0 else 999999997, 999999996 if i % 2 == 0 else 999999998, 999900000 + i)
        for i in range(MAX_N)
    ]
    extreme_queries = [999999997 if i % 2 == 0 else 999999998 for i in range(MAX_Q)]
    suite.add("14_extreme", "max_all_dimensions", format_case(extreme_belts, extreme_queries))

    raw_envelope = (
        "00003\t\r\n"
        "000001\t000004   000003  \r\n"
        "\t  \r\n"
        "0005  0007\t0002\r\n"
        "002 004 001\r\n"
        "  0004\r\n"
        "001\t\r\n"
        "004\r\n"
        "005\r\n"
        "006"
    )
    suite.add("15_envelope", "no_eof_nl_leading_zeros", raw_envelope, raw=True)

    rec_belts = [(i + 1, i + 1, i + 1) for i in range(MAX_N)]
    rec_queries = [MAX_N - (i % 50000) for i in range(50000)]
    suite.add("16_recursion", "diagonal_chain_100k", format_case(rec_belts, rec_queries))

    mem_belts = [(i * 3 + 2, i * 3 + 2, i + 1) for i in range(MAX_N)]
    mem_queries = [i * 3 + 2 for i in range(MAX_Q)]
    suite.add("17_memory", "max_300k_coords", format_case(mem_belts, mem_queries))

    suite.skip(
        "18_precision",
        "All belt coordinates, heights, queries, and answers are exact integers with no floating-point arithmetic, averages, or rounding in the statement.",
    )

    col_belts = [(i * 16384 + 1, i * 16384 + 2, i + 1) for i in range(50000)]
    col_queries = [((i * 4) % 50000) * 16384 + 1 for i in range(50000)]
    suite.add("19_collision", "stride_65536_keys", format_case(col_belts, col_queries))

    trap_belts = [
        (100, 120, 100),
        (50, 99, 90),
        (121, 130, 50),
        (121, 130, 40),
        (120, 120, 45),
        (131, 131, 35),
        (121, 130, 30),
        (131, 131, 25),
        (121, 130, 20),
        (131, 131, 15),
        (121, 130, 10),
        (131, 131, 5),
        (121, 130, 1),
    ]
    trap_queries = [100, 110, 120, 50, 125]
    suite.add("20_heuristic_trap", "greedy_height_and_width_fail", format_case(trap_belts, trap_queries))

    report = suite.write()
    print(
        f"generated level={report['suite_level']} cases={report['case_count']} "
        f"unique={report['unique_inputs']} seeds={report['random_seed_count']} "
        f"in={report['total_input_bytes']}B out={report['total_output_bytes']}B "
        f"max_in={report['max_input_bytes']}B max_out={report['max_output_bytes']}B"
    )


if __name__ == "__main__":
    build()
