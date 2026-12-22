#!/usr/bin/env python3
import itertools
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT
while TOOLS != TOOLS.parent and not (TOOLS / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    TOOLS = TOOLS.parent
sys.path.insert(0, str(TOOLS / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def brute_force_block(capacity, station_count, orders):
    valid = [
        (start, dest, passengers)
        for start, dest, passengers in orders
        if 0 <= start < dest <= station_count and 0 < passengers <= capacity
    ]
    count = len(valid)
    best = 0
    for mask in range(1 << count):
        loads = [0] * station_count
        earning = 0
        ok = True
        for idx in range(count):
            if (mask >> idx) & 1:
                start, dest, passengers = valid[idx]
                for seg in range(start, dest):
                    loads[seg] += passengers
                    if loads[seg] > capacity:
                        ok = False
                        break
                if not ok:
                    break
                earning += passengers * (dest - start)
        if ok and earning > best:
            best = earning
    return best


def oracle_block(capacity, station_count, orders):
    valid = []
    demand = [0] * station_count
    caps = [capacity] * station_count
    for start, dest, passengers in orders:
        if 0 <= start < dest <= station_count and 0 < passengers <= capacity:
            valid.append((start, dest, passengers, passengers * (dest - start)))
            for seg in range(start, dest):
                demand[seg] += passengers

    base_earning = 0
    kept = []
    changed = True
    while changed:
        changed = False
        kept = []
        for item in valid:
            start, dest, passengers, earning = item
            if all(demand[seg] <= caps[seg] for seg in range(start, dest)):
                base_earning += earning
                for seg in range(start, dest):
                    caps[seg] -= passengers
                    demand[seg] -= passengers
                changed = True
            else:
                kept.append(item)
        valid = kept

    if not valid:
        return base_earning

    if len(valid) <= 13:
        brute_ans = brute_force_block(capacity, station_count, [(s, d, p) for s, d, p in orders])
        total = base_earning + branch_bound_solve(caps, demand, station_count, valid)
        assert total == brute_ans, f"oracle mismatch: {total} != {brute_ans}"
        return total

    return base_earning + branch_bound_solve(caps, demand, station_count, valid)


def branch_bound_solve(caps, demand, station_count, items):
    ordered = sorted(
        items,
        key=lambda item: (item[0], item[1], -item[3], -item[2]),
    )
    count = len(ordered)
    starts = [item[0] for item in ordered]
    dests = [item[1] for item in ordered]
    pax = [item[2] for item in ordered]
    earns = [item[3] for item in ordered]
    rem_caps = caps[:]
    rem_dem = demand[:]
    suffix_earn = [0] * (count + 1)
    for idx in range(count - 1, -1, -1):
        suffix_earn[idx] = suffix_earn[idx + 1] + earns[idx]

    init_bound = sum(rem_caps[seg] if rem_caps[seg] < rem_dem[seg] else rem_dem[seg] for seg in range(station_count))

    next_diff = [count] * count
    idx = count - 1
    while idx >= 0:
        end = idx + 1
        while end < count and starts[end] == starts[idx] and dests[end] == dests[idx] and pax[end] == pax[idx]:
            end += 1
        for pos in range(idx, end):
            next_diff[pos] = end
        idx -= 1

    best = 0

    def dfs(idx, cur_earn, upper):
        nonlocal best
        if cur_earn + upper <= best or cur_earn + suffix_earn[idx] <= best:
            return
        if idx == count:
            if cur_earn > best:
                best = cur_earn
            return
        s = starts[idx]
        d = dests[idx]
        p = pax[idx]
        e = earns[idx]
        can_take = True
        for seg in range(s, d):
            if p > rem_caps[seg]:
                can_take = False
                break
        if can_take:
            for seg in range(s, d):
                rem_caps[seg] -= p
                rem_dem[seg] -= p
            dfs(idx + 1, cur_earn + e, upper - e)
            for seg in range(s, d):
                rem_caps[seg] += p
                rem_dem[seg] += p
        nxt = next_diff[idx]
        skip_count = nxt - idx
        skip_load = skip_count * p
        drop = 0
        for seg in range(s, d):
            old_m = rem_caps[seg] if rem_caps[seg] < rem_dem[seg] else rem_dem[seg]
            rem_dem[seg] -= skip_load
            new_m = rem_caps[seg] if rem_caps[seg] < rem_dem[seg] else rem_dem[seg]
            drop += old_m - new_m
        dfs(nxt, cur_earn, upper - drop)
        for seg in range(s, d):
            rem_dem[seg] += skip_load

    dfs(0, 0, init_bound)
    return best


def oracle_block_cached(cache, capacity, station_count, orders):
    key = (capacity, station_count, tuple(orders))
    if key in cache:
        return cache[key]
    ans = oracle_block(capacity, station_count, orders)
    cache[key] = ans
    return ans


def make_oracle():
    cache = {}

    def oracle(text):
        tokens = text.split()
        pos = 0
        total = len(tokens)
        out = []
        while pos + 2 < total:
            capacity = int(tokens[pos])
            station_count = int(tokens[pos + 1])
            order_count = int(tokens[pos + 2])
            pos += 3
            if capacity == 0 and station_count == 0 and order_count == 0:
                break
            orders = []
            for _ in range(order_count):
                if pos + 2 >= total:
                    break
                start = int(tokens[pos])
                dest = int(tokens[pos + 1])
                passengers = int(tokens[pos + 2])
                pos += 3
                orders.append((start, dest, passengers))
            out.append(str(oracle_block_cached(cache, capacity, station_count, orders)))
        return ("\n".join(out) + "\n") if out else ""

    return oracle


def fmt_blocks(blocks, include_end=True):
    lines = []
    for capacity, station_count, orders in blocks:
        lines.append(f"{capacity} {station_count} {len(orders)}")
        for start, dest, passengers in orders:
            lines.append(f"{start} {dest} {passengers}")
    if include_end:
        lines.append("0 0 0")
    return "\n".join(lines) + "\n"


def make_random_block(rng, idx):
    station_count = rng.randint(1, 7)
    order_count = rng.randint(0, 22)
    cap_mode = idx % 5
    if cap_mode == 0:
        capacity = rng.randint(1, 25)
    elif cap_mode == 1:
        capacity = rng.randint(50, 500)
    elif cap_mode == 2:
        capacity = rng.randint(1000, 100000)
    elif cap_mode == 3:
        capacity = rng.randint(10**7, 10**9)
    else:
        capacity = rng.randint(10**11, 10**13)
    orders = []
    for _ in range(order_count):
        start = rng.randint(0, station_count - 1)
        dest = rng.randint(start + 1, station_count)
        passengers = rng.randint(0, max(1, int(capacity * rng.uniform(0.05, 0.75))))
        orders.append((start, dest, passengers))
    return (capacity, station_count, orders)


def main():
    oracle = make_oracle()
    suite = Suite(
        "TRANSJ",
        oracle,
        ROOT,
        level=2,
        min_random_seeds=32,
        max_input_bytes=100000,
        max_output_bytes=5000,
    )

    sample = (
        "10 3 4\n"
        "0 2 1\n"
        "1 3 5\n"
        "1 2 7\n"
        "2 3 10\n"
        "10 5 4\n"
        "3 5 10\n"
        "2 4 9\n"
        "0 2 5\n"
        "2 5 8\n"
        "0 0 0\n"
    )
    suite.sample(sample)

    suite.add("02_tiny", "immediate_end", "0 0 0\n")
    suite.add("02_tiny", "zero_orders", fmt_blocks([(10, 7, []), (0, 5, []), (1, 1, [])]))
    suite.add("02_tiny", "zero_capacity", fmt_blocks([(0, 4, [(0, 2, 1), (1, 3, 0), (0, 4, 5)])]))
    suite.add("02_tiny", "single_order_fit_and_drop", fmt_blocks([
        (5, 1, [(0, 1, 5)]),
        (5, 1, [(0, 1, 6)]),
        (5, 7, [(0, 7, 1)]),
        (5, 7, [(0, 0, 5)]),
    ]))

    suite.add("03_boundary", "single_segment_full", fmt_blocks([
        (100, 1, [(0, 1, i) for i in range(1, 23)]),
        (100, 1, [(0, 1, 100)] * 22),
    ]))
    suite.add("03_boundary", "max_stations_exact_cap", fmt_blocks([
        (11, 7, [(0, 7, 1)] * 22),
        (10, 7, [(0, 7, 11), (0, 7, 10), (0, 7, 1)]),
        (20, 7, [(i, i + 1, 20) for i in range(7)] + [(0, 7, 1)]),
    ]))
    suite.add("03_boundary", "zero_and_overcap_mix", fmt_blocks([
        (15, 6, [(0, 6, 0), (0, 3, 16), (0, 3, 15), (3, 6, 15), (2, 5, 1), (2, 2, 10)]),
        (1, 7, [(i % 7, (i % 7) + 1, 1) for i in range(22)]),
    ]))
    suite.add("03_boundary", "forced_accept_chain", fmt_blocks([
        (100, 7, [(0, 1, 10), (1, 2, 10), (2, 3, 10), (3, 4, 10), (4, 5, 10), (5, 6, 10), (6, 7, 10)]),
        (100, 7, [(0, 2, 60), (0, 2, 60), (5, 7, 100), (2, 5, 50), (2, 5, 50), (2, 5, 1)]),
    ]))

    suite.add("04_structured", "all_equal_full_span", fmt_blocks([
        (50, 7, [(0, 7, 7)] * 22),
        (49, 7, [(0, 7, 7)] * 22),
    ]))
    suite.add("04_structured", "sorted_and_reverse", fmt_blocks([
        (30, 7, [(i % 7, min(7, (i % 7) + 2), 10 + (i % 15)) for i in range(22)]),
        (30, 7, list(reversed([(i % 7, min(7, (i % 7) + 2), 10 + (i % 15)) for i in range(22)]))),
    ]))
    suite.add("04_structured", "duplicate_pairs_diff_pax", fmt_blocks([
        (100, 7, [(0, 4, 10 + i * 3) for i in range(11)] + [(3, 7, 15 + i * 2) for i in range(11)]),
        (100, 5, [(0, 5, 31), (0, 5, 31), (0, 5, 32), (0, 5, 32), (0, 5, 37), (0, 5, 37)]),
    ]))
    suite.add("04_structured", "disjoint_components", fmt_blocks([
        (100, 7, [(0, 2, 30 + i) for i in range(7)] + [(2, 4, 25 + i) for i in range(8)] + [(4, 7, 20 + i) for i in range(7)]),
        (50, 7, [(0, 1, 30), (0, 1, 30), (1, 3, 20), (3, 4, 30), (3, 4, 30), (4, 7, 15), (4, 7, 40)]),
    ]))
    suite.add("04_structured", "alternating_long_short", fmt_blocks([
        (100, 7, [(0, 7, 20) if i % 2 == 0 else (i % 6, (i % 6) + 1, 45) for i in range(22)]),
    ]))

    adv_rng = random.Random(20260501)
    suite.add("05_adversarial", "subset_sum_22", fmt_blocks([
        (5000000123, 7, [(0, 7, 400000000 + adv_rng.randint(1, 500000000)) for _ in range(22)])
        for _ in range(5)
    ]))
    suite.add("05_adversarial", "two_join_dense_22", fmt_blocks([
        (
            1000000,
            7,
            [(0, 4, 150000 + i * 4123) for i in range(7)]
            + [(2, 6, 140000 + i * 3719) for i in range(8)]
            + [(3, 7, 130000 + i * 2971) for i in range(7)],
        )
        for _ in range(5)
    ]))
    suite.add("05_adversarial", "multi_join_7_tight", fmt_blocks([
        (
            1000000,
            7,
            [(i % 3, 7 - ((i // 3) % 3), 160000 + adv_rng.randint(0, 50000)) for i in range(22)],
        )
        for _ in range(5)
    ]))
    suite.add("05_adversarial", "half_infeasible_bvh", fmt_blocks([
        (
            1000000,
            7,
            [
                ([(0, 4), (1, 5), (2, 6), (3, 7), (0, 5), (1, 6), (2, 7), (0, 6), (1, 7), (0, 7), (0, 3)][i % 11][0],
                 [(0, 4), (1, 5), (2, 6), (3, 7), (0, 5), (1, 6), (2, 7), (0, 6), (1, 7), (0, 7), (0, 3)][i % 11][1],
                 150000 + (i % 7) * 1000 + adv_rng.randint(0, 999))
                for i in range(22)
            ],
        )
        for _ in range(5)
    ]))
    suite.add("05_adversarial", "all_22_nearly_identical", fmt_blocks([
        (110000000, 7, [(0, 7, 10000000 + i) for i in range(22)]),
        (110000000, 7, [(i % 2, 7 - ((i // 2) % 2), 10000000 + i * 17) for i in range(22)]),
    ]))

    def make_random_batch(rng, per_seed):
        blocks = [make_random_block(rng, idx) for idx in range(per_seed)]
        return fmt_blocks(blocks)

    suite.random_cases(make_random_batch, seeds=32, per_seed=10)

    def make_exhaustive():
        blocks_a = []
        for p1, p2, p3 in itertools.product((1, 2), repeat=3):
            blocks_a.append((2, 2, [(0, 1, p1), (1, 2, p2), (0, 2, p3)]))
        blocks_b = []
        for cap in (1, 2, 3):
            for p1, p2, p3, p4 in itertools.product((0, 1, 2), repeat=4):
                blocks_b.append((cap, 3, [(0, 2, p1), (1, 3, p2), (0, 1, p3), (2, 3, p4)]))
        blocks_c = []
        for s1, d1 in ((0, 1), (0, 2), (1, 2)):
            for s2, d2 in ((0, 1), (0, 2), (1, 2)):
                for s3, d3 in ((0, 1), (0, 2), (1, 2)):
                    blocks_c.append((3, 2, [(s1, d1, 2), (s2, d2, 2), (s3, d3, 2)]))
        yield "m2_cap2_all", fmt_blocks(blocks_a)
        yield "m3_cap123_all", fmt_blocks(blocks_b)
        yield "m2_all_pairs", fmt_blocks(blocks_c)
        yield "m3_subset_orders", fmt_blocks([
            (3, 3, [(0, 2, 2), (1, 3, 2), (0, 3, 1), (0, 1, 1), (2, 3, 1)]),
            (4, 3, [(0, 2, 2), (1, 3, 2), (0, 3, 2), (0, 1, 2), (1, 2, 2), (2, 3, 2)]),
        ])

    suite.exhaustive_cases(make_exhaustive)

    max_rng = random.Random(20260808)
    max_input_blocks = []
    pool_max = []
    for idx in range(25):
        orders = []
        for j in range(22):
            start = max_rng.randint(0, 3)
            dest = max_rng.randint(start + 1, 7)
            passengers = max_rng.randint(10**11, 2 * 10**12)
            orders.append((start, dest, passengers))
        pool_max.append((5 * 10**12 + idx * 10**9, 7, orders))
    for i in range(230):
        cap, m, orders = pool_max[i % len(pool_max)]
        shifted = orders[i % 22:] + orders[:i % 22]
        max_input_blocks.append((cap, m, shifted))
    suite.add("08_max_input", "large_22_blocks", fmt_blocks(max_input_blocks))

    max_out_blocks = []
    for i in range(380):
        cap = 10**14 + i * 10**11
        orders = [
            (0, 7, cap // 3),
            (0, 4, cap // 2),
            (3, 7, cap // 2),
            (0, 7, cap // 3 + 1),
            (1, 6, cap // 4),
            (0, 2, cap // 2),
            (2, 5, cap // 2),
            (5, 7, cap // 2),
        ]
        max_out_blocks.append((cap, 7, orders))
    suite.add("09_max_output", "many_large_answers", fmt_blocks(max_out_blocks))

    format_text = (
        "\n\n  10   3\t4  \n"
        "  0  2\t1\n\n"
        "1 3 5   1 2 7\n"
        "  2 3 10\n\n"
        "10 5 4\n"
        "3 5 10 2 4 9 0 2 5 2 5 8\n"
        "   0   0   0   \n\n"
    )
    suite.add("10_format", "whitespace_and_reflow", format_text)

    state_blocks = [
        (10, 7, [(0, 7, 10), (0, 7, 10)]),
        (0, 7, [(0, 1, 1)]),
        (10, 0, []),
        (100, 7, [(i, i + 1, 10) for i in range(7)]),
        (100, 7, [(0, 7, 200)]),
        (50, 7, [(0, 3, 30), (0, 3, 30), (4, 7, 30), (4, 7, 30)]),
        (1, 7, [(0, 7, 1)] * 22),
        (50, 4, [(0, 4, 25), (0, 2, 26), (2, 4, 26), (0, 2, 24), (2, 4, 24)]),
        (10, 3, [(0, 2, 1), (1, 3, 5), (1, 2, 7), (2, 3, 10)]),
    ]
    suite.add("11_state", "mixed_state_sequence", fmt_blocks(state_blocks))

    suite.add("12_numeric", "large_int64_values", fmt_blocks([
        (10**15, 7, [(0, 7, 10**14)] * 12),
        (10**16, 7, [(0, 7, 10**15), (0, 4, 6 * 10**15), (4, 7, 6 * 10**15), (1, 6, 5 * 10**15)]),
        (10**18, 7, [(0, 7, 10**18)]),
        (5, 7, [(0, 7, 10**18), (0, 7, 5)]),
    ]))
    suite.add("12_numeric", "int32_boundaries", fmt_blocks([
        (2147483647, 7, [(0, 7, 1073741824), (0, 4, 1073741823), (4, 7, 1073741823), (0, 7, 1073741823)]),
        (4294967296, 7, [(0, 5, 2000000000), (2, 7, 2500000000), (0, 2, 2294967296), (5, 7, 1794967296)]),
    ]))

    long_rng = random.Random(20261313)
    pool_long = []
    for idx in range(20):
        orders = []
        for j in range(22):
            start = long_rng.randint(0, 3)
            dest = long_rng.randint(start + 2, 7)
            passengers = long_rng.randint(20000, 50000)
            orders.append((start, dest, passengers))
        pool_long.append((120000, 7, orders))
    long_blocks = [
        (pool_long[i % len(pool_long)][0], 7,
         pool_long[i % len(pool_long)][2][i % 22:] + pool_long[i % len(pool_long)][2][:i % 22])
        for i in range(220)
    ]
    suite.add("13_long_run", "repeated_22_orders", fmt_blocks(long_blocks))

    extreme_rng = random.Random(20261414)
    extreme_blocks = []
    for i in range(20):
        orders = [(j % 3, 7 - ((j // 3) % 3), 10**13 + extreme_rng.randint(0, 2 * 10**12)) for j in range(22)]
        extreme_blocks.append((6 * 10**13, 7, orders))
    suite.add("14_extreme", "max_all_dimensions", fmt_blocks(extreme_blocks))

    env_text = (
        "00010\t03\t04  \r\n"
        "00\t02\t01   \r\n"
        "01\t03\t05\r\n"
        "   \r\n"
        "01\t02\t07\r\n"
        "02\t03\t10  \r\n"
        "\t\r\n"
        "00000\t00\t00"
    )
    suite.add("15_envelope", "crlf_tabs_leading_zeros_no_eof_nl", env_text, expected="19\n", raw=True)

    exp_orders = [(i % 3, 4 + (i % 4), (1 << (i + 15)) + i * 13) for i in range(22)]
    suite.add("16_recursion", "bvh_skewed_exponential", fmt_blocks([(1 << 35, 7, exp_orders)]))

    mem_blocks = [
        (11 * 10**7 - 1, 7, [(i % 2, 7 - ((i // 2) % 2), 10**7 + i * 1013) for i in range(22)])
        for _ in range(10)
    ]
    suite.add("17_memory", "max_mitm_half_tables", fmt_blocks(mem_blocks))

    suite.skip(
        "18_precision",
        "All passenger counts, capacities, and earnings are exact integers with no floating point output.",
    )

    col_orders = (
        [(0, 4, 100), (0, 5, 100), (0, 6, 100), (0, 7, 100)]
        + [(1, 5, 100), (1, 6, 100), (1, 7, 100)]
        + [(0, 4, 50), (0, 5, 50), (1, 5, 50), (1, 6, 50)]
        + [(0, 3, 150), (2, 7, 150), (0, 7, 100), (0, 7, 100), (0, 7, 100)]
        + [(0, 5, 100), (0, 5, 100), (1, 6, 100), (1, 6, 100), (2, 6, 100), (2, 6, 100)]
    )
    suite.add("19_collision", "identical_loads_diff_earnings", fmt_blocks([(400, 7, col_orders)]))

    suite.add("20_heuristic_trap", "greedy_density_and_earning_traps", fmt_blocks([
        (10, 4, [(0, 4, 7), (0, 2, 10), (2, 4, 10)]),
        (10, 6, [(0, 6, 9), (0, 3, 10), (3, 6, 10)]),
        (10, 5, [(0, 3, 6), (2, 5, 6), (1, 4, 10)]),
        (12, 7, [(0, 7, 8), (0, 2, 12), (2, 5, 12), (5, 7, 12)]),
    ]))
    suite.add("20_heuristic_trap", "greedy_short_and_pax_traps", fmt_blocks([
        (10, 7, [(0, 7, 9), (0, 1, 10), (6, 7, 10)]),
        (10, 7, [(0, 4, 6), (3, 7, 6), (0, 2, 10), (2, 5, 5), (5, 7, 10)]),
        (15, 7, [(0, 3, 10), (2, 5, 10), (4, 7, 10), (0, 7, 11), (0, 2, 15), (5, 7, 15)]),
    ]))

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases ({report['unique_inputs']} unique), "
        f"max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B"
    )


if __name__ == "__main__":
    main()
