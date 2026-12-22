#!/usr/bin/env python3
from __future__ import annotations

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

INF = 10**30
MAX_INPUT_TARGET = 1200000
MAX_OUTPUT_TARGET = 350000


def compress_demands(pairs: list[tuple[int, int]]) -> tuple[list[int], list[int]]:
    by_demand: dict[int, tuple[int, int]] = {}
    for demand, price in pairs:
        if demand in by_demand:
            count, stored_price = by_demand[demand]
            if stored_price != price:
                raise ValueError(f"inconsistent price for demand {demand}: {stored_price} vs {price}")
            by_demand[demand] = (count + 1, stored_price)
        else:
            by_demand[demand] = (1, price)
    prices: list[int] = []
    counts: list[int] = []
    prev_price = -1
    for demand in sorted(by_demand):
        count, price = by_demand[demand]
        if price < prev_price:
            raise ValueError(f"prices not non-decreasing at demand {demand}: {price} < {prev_price}")
        prev_price = price
        if prices and prices[-1] == price:
            counts[-1] += count
        else:
            prices.append(price)
            counts.append(count)
    return prices, counts


_CACHE: dict[tuple[tuple[int, ...], tuple[int, ...], int], int] = {}


def solve_oracle_case(pairs: list[tuple[int, int]], max_types: int) -> int:
    prices, counts = compress_demands(pairs)
    group_count = len(prices)
    if max_types >= group_count:
        return sum(count * price for count, price in zip(counts, prices))
    if max_types == 1:
        return sum(counts) * prices[-1]
    key = (tuple(prices), tuple(counts), max_types)
    cached = _CACHE.get(key)
    if cached is not None:
        return cached
    prefix = [0] * (group_count + 1)
    for idx in range(group_count):
        prefix[idx + 1] = prefix[idx] + counts[idx]
    prev_dp = [prefix[idx] * prices[idx - 1] for idx in range(group_count + 1)]
    prev_dp[0] = 0
    prev_opt = [0] * (group_count + 1)
    for layer in range(2, max_types + 1):
        cur_dp = [INF] * (group_count + 1)
        cur_opt = [0] * (group_count + 1)
        cur_dp[0] = 0
        upper = group_count
        for idx in range(group_count, layer - 1, -1):
            low = prev_opt[idx]
            high = upper if upper < idx else idx - 1
            price_i = prices[idx - 1]
            pref_i = prefix[idx]
            best_cost = INF
            best_split = low
            for split in range(low, high + 1):
                candidate = prev_dp[split] + (pref_i - prefix[split]) * price_i
                if candidate < best_cost:
                    best_cost = candidate
                    best_split = split
            cur_dp[idx] = best_cost
            cur_opt[idx] = best_split
            upper = best_split
        prev_dp = cur_dp
        prev_opt = cur_opt
    answer = prev_dp[group_count]
    if len(_CACHE) < 128:
        _CACHE[key] = answer
    return answer


def solve_bruteforce(pairs: list[tuple[int, int]], max_types: int) -> int:
    prices, counts = compress_demands(pairs)
    group_count = len(prices)
    if max_types >= group_count:
        return sum(count * price for count, price in zip(counts, prices))
    prefix = [0] * (group_count + 1)
    for idx in range(group_count):
        prefix[idx + 1] = prefix[idx] + counts[idx]
    best = INF
    for cuts in itertools.combinations(range(1, group_count), max_types - 1):
        prev = 0
        total = 0
        for cut in cuts:
            total += (prefix[cut] - prefix[prev]) * prices[cut - 1]
            prev = cut
        total += (prefix[group_count] - prefix[prev]) * prices[group_count - 1]
        if total < best:
            best = total
    return best


def oracle(text: str) -> str:
    tokens = list(map(int, text.split()))
    pos = 0
    lines: list[str] = []
    while pos + 1 < len(tokens):
        server_count = tokens[pos]
        max_types = tokens[pos + 1]
        pos += 2
        if server_count == 0 and max_types == 0:
            break
        pairs: list[tuple[int, int]] = []
        for _ in range(server_count):
            pairs.append((tokens[pos], tokens[pos + 1]))
            pos += 2
        lines.append(str(solve_oracle_case(pairs, max_types)))
    return "\n".join(lines) + ("\n" if lines else "")


def format_case(pairs: list[tuple[int, int]], max_types: int) -> str:
    out = [f"{len(pairs)} {max_types}"]
    for demand, price in pairs:
        out.append(f"{demand} {price}")
    return "\n".join(out)


def pack_cases(cases: list[tuple[list[tuple[int, int]], int]], sep: str = "\n", terminator: str = "0 0\n") -> str:
    return sep.join(format_case(pairs, max_types) for pairs, max_types in cases) + "\n" + terminator


def make_monotone_case(rng: random.Random, server_count: int, max_demand: int, max_price: int, max_types: int | None = None, shuffle: bool = True) -> tuple[list[tuple[int, int]], int]:
    demands = sorted(rng.randint(1, max_demand) for _ in range(server_count))
    prices = sorted(rng.randint(1, max_price) for _ in range(server_count))
    price_map: dict[int, int] = {}
    pairs: list[tuple[int, int]] = []
    for demand, price in zip(demands, prices):
        if demand not in price_map:
            price_map[demand] = price
        pairs.append((demand, price_map[demand]))
    if shuffle:
        rng.shuffle(pairs)
    chosen_types = rng.randint(1, server_count) if max_types is None else max_types
    return pairs, chosen_types


def make_distinct_case(server_count: int, max_types: int, price_fn, reverse: bool = False) -> tuple[list[tuple[int, int]], int]:
    pairs = [(idx, price_fn(idx)) for idx in range(1, server_count + 1)]
    if reverse:
        pairs.reverse()
    return pairs, max_types


def run_self_checks() -> None:
    sample_pairs = [(1, 1), (2, 4), (3, 5), (4, 7), (5, 8), (6, 12), (7, 13), (8, 18), (9, 19), (10, 21)]
    assert solve_oracle_case(sample_pairs, 3) == 129
    assert solve_bruteforce(sample_pairs, 3) == 129
    statement_example = [(3, 1500), (7, 5500), (16, 19200)]
    assert solve_oracle_case(statement_example, 2) == 30200
    assert solve_bruteforce(statement_example, 2) == 30200
    rng = random.Random(123456)
    for _ in range(40):
        count = rng.randint(1, 10)
        pairs, max_types = make_monotone_case(rng, count, 10, 25)
        assert solve_oracle_case(pairs, max_types) == solve_bruteforce(pairs, max_types)


def build_suite() -> None:
    run_self_checks()
    suite = Suite(
        "CLOUDMG",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )

    sample_text = (
        "10 3\n"
        "1 1\n"
        "2 4\n"
        "3 5\n"
        "4 7\n"
        "5 8\n"
        "6 12\n"
        "7 13\n"
        "8 18\n"
        "9 19\n"
        "10 21\n"
        "0 0\n"
    )
    suite.sample(sample_text)

    suite.add("02_tiny", "single_min", pack_cases([([(1, 1)], 1)]))
    suite.add("02_tiny", "single_max", pack_cases([([(2000, 100000)], 1)]))
    suite.add("02_tiny", "two_same_l1", pack_cases([([(5, 10), (5, 10)], 1)]))
    suite.add("02_tiny", "two_same_l2", pack_cases([([(5, 10), (5, 10)], 2)]))
    suite.add("02_tiny", "two_diff_equal_price", pack_cases([([(1, 7), (2, 7)], 1)]))
    suite.add("02_tiny", "two_diff_l1_l2", pack_cases([
        ([(1, 1), (2, 100000)], 1),
        ([(1, 1), (2, 100000)], 2),
        ([(2, 100000), (1, 1)], 1),
    ]))

    suite.add("03_boundary", "max_k_l1_max_price", pack_cases([([(2000, 100000)] * 2000, 1)]))
    suite.add("03_boundary", "max_k_distinct_l1", pack_cases([make_distinct_case(2000, 1, lambda idx: idx * 50)]))
    suite.add("03_boundary", "max_k_distinct_lmax", pack_cases([make_distinct_case(2000, 2000, lambda idx: idx * 50)]))
    suite.add("03_boundary", "max_k_distinct_lmax_m1", pack_cases([make_distinct_case(2000, 1999, lambda idx: idx * 50)]))
    suite.add("03_boundary", "max_k_distinct_l2", pack_cases([make_distinct_case(2000, 2, lambda idx: idx * 50)]))
    suite.add("03_boundary", "max_k_equal_prices", pack_cases([make_distinct_case(2000, 1000, lambda idx: 100000)]))
    suite.add("03_boundary", "sort_threshold", pack_cases([
        make_distinct_case(255, 20, lambda idx: idx * 3, reverse=True),
        make_distinct_case(256, 20, lambda idx: idx * 3, reverse=True),
        make_distinct_case(257, 20, lambda idx: idx * 3, reverse=True),
        make_distinct_case(258, 20, lambda idx: idx * 3, reverse=True),
    ]))
    suite.add("03_boundary", "l_vs_distinct_groups", pack_cases([
        ([(idx, (idx + 1) // 2 * 10) for idx in range(1, 21)], max_types)
        for max_types in (1, 9, 10, 11, 20)
    ]))

    suite.add("04_structured", "sorted_and_reversed", pack_cases([
        make_distinct_case(100, 10, lambda idx: idx * 10, reverse=False),
        make_distinct_case(100, 10, lambda idx: idx * 10, reverse=True),
        ([(idx // 5 + 1, (idx // 5 + 1) * 7) for idx in range(100)], 5),
        ([(20 - idx // 5, (20 - idx // 5) * 7) for idx in range(100)], 5),
    ]))
    suite.add("04_structured", "step_and_clusters", pack_cases([
        ([(idx, 1 if idx <= 100 else (50000 if idx <= 150 else 100000)) for idx in range(1, 201)], 2),
        ([(idx, 1 if idx <= 100 else (50000 if idx <= 150 else 100000)) for idx in range(1, 201)], 3),
        ([(idx, (idx // 10) * 100 + 1) for idx in range(1, 201)], 7),
        ([(idx, idx * idx) for idx in range(1, 201)], 12),
    ]))
    suite.add("04_structured", "alternating_orders", pack_cases([
        ([((idx // 2 + 1) if idx % 2 == 0 else (200 - idx // 2), ((idx // 2 + 1) if idx % 2 == 0 else (200 - idx // 2)) * 13) for idx in range(200)], 15),
        ([(idx, 1 + (idx * 3) // 2) for idx in range(1, 150)], 25),
    ]))

    suite.add("05_adversarial", "linear_plateau_ties", pack_cases([
        make_distinct_case(40, max_types, lambda idx: idx * 10)
        for max_types in (2, 3, 5, 10, 20, 39)
    ]))
    suite.add("05_adversarial", "convex_exponential_jumps", pack_cases([
        make_distinct_case(17, max_types, lambda idx: min(100000, 1 << (idx - 1)), reverse=True)
        for max_types in (1, 2, 3, 5, 8, 12, 16)
    ]))
    suite.add("05_adversarial", "concave_slow_growth", pack_cases([
        make_distinct_case(400, max_types, lambda idx: int(idx ** 0.5 * 5000) + idx, reverse=True)
        for max_types in (2, 5, 15, 50)
    ]))
    suite.add("05_adversarial", "max_n_mid_l_distinct", pack_cases([
        make_distinct_case(2000, 1000, lambda idx: idx * 50, reverse=True),
    ]))

    def make_random_block(rng: random.Random, per_seed: int) -> str:
        cases = []
        for idx in range(per_seed):
            if idx < 120:
                server_count = rng.randint(1, 12)
                max_demand = rng.randint(1, 20)
                max_price = rng.randint(1, 200)
            elif idx < 180:
                server_count = rng.randint(13, 35)
                max_demand = rng.randint(1, 200)
                max_price = rng.randint(1, 10000)
            else:
                server_count = rng.randint(36, 70)
                max_demand = rng.randint(1, 2000)
                max_price = rng.randint(1, 100000)
            cases.append(make_monotone_case(rng, server_count, max_demand, max_price))
        return pack_cases(cases)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    exhaustive_batch_1 = []
    for length in (1, 2, 3):
        for prices in itertools.combinations_with_replacement((1, 2, 3, 4), length):
            pairs = [(idx + 1, prices[idx]) for idx in range(length)]
            for max_types in range(1, length + 1):
                exhaustive_batch_1.append((pairs, max_types))
    suite.add("07_exhaustive", "len1_to_3_p1_to_4", pack_cases(exhaustive_batch_1))

    exhaustive_batch_2 = []
    for prices in itertools.combinations_with_replacement((1, 2, 3), 4):
        pairs = [(idx + 1, prices[idx]) for idx in range(4)]
        for max_types in range(1, 5):
            exhaustive_batch_2.append((pairs, max_types))
    suite.add("07_exhaustive", "len4_p1_to_3", pack_cases(exhaustive_batch_2))

    exhaustive_batch_3 = []
    for demands in itertools.combinations_with_replacement((1, 2, 3), 4):
        unique_demands = sorted(set(demands))
        for price_vals in itertools.combinations_with_replacement((1, 5, 20), len(unique_demands)):
            price_map = dict(zip(unique_demands, price_vals))
            pairs = [(demand, price_map[demand]) for demand in demands]
            for max_types in range(1, 5):
                exhaustive_batch_3.append((pairs, max_types))
    suite.add("07_exhaustive", "dup_demands_len4", pack_cases(exhaustive_batch_3))

    max_input_cases = []
    for case_idx in range(50):
        offset = case_idx * 3
        if case_idx < 8:
            pairs = [(idx, min(100000, idx * 49 + offset)) for idx in range(1, 2001)]
            max_types = 800 + case_idx * 50
        elif case_idx < 28:
            stride = (case_idx % 5) + 1
            pairs = [(1000 + (idx % 1000), min(100000, 50000 + ((idx % 1000) // stride) * 40 + offset)) for idx in range(2000)]
            max_types = 5 + (case_idx * 17) % 120
        else:
            demand_hi = 2000 - (case_idx - 28)
            pairs = [(demand_hi, 100000 - (case_idx - 28)) for _ in range(2000)]
            max_types = 1 + (case_idx % 2000)
        max_input_cases.append((pairs, max_types))
    suite.add("08_max_input", "fifty_max_k_cases", pack_cases(max_input_cases))

    max_output_lines = []
    for idx in range(52000):
        demand = 1500 + (idx % 501)
        price = 100000
        max_output_lines.append(f"1 1\n{demand} {price}\n")
    max_output_lines.append("0 0\n")
    suite.add("09_max_output", "fifty_two_thousand_max_price", "".join(max_output_lines))

    format_text = (
        "\n\n   10   3  \n"
        "  1   1\n"
        "2    4\n"
        " 3 5  \n"
        "4 7\n"
        "5 8\n"
        "6 12\n"
        "7 13\n"
        "8 18\n"
        "9 19\n"
        "10 21\n\n"
        "3  2\n"
        "3   1500\n"
        "7 5500\n"
        "16 19200\n\n"
        "  0   0  \n"
    )
    suite.add("10_format", "blank_lines_and_spaces", format_text)

    state_rng = random.Random(998877)
    state_cases = [
        make_distinct_case(2000, 1, lambda idx: 100000),
        ([(1, 1)], 1),
        make_distinct_case(2000, 2000, lambda idx: idx),
        ([(2000, 100000)], 1),
        make_distinct_case(300, 15, lambda idx: idx * 300, reverse=True),
        ([(500, 42)] * 50, 25),
        make_distinct_case(10, 3, lambda idx: idx * 10),
    ]
    for _ in range(30):
        state_cases.append(make_monotone_case(state_rng, state_rng.randint(1, 60), 2000, 100000))
    suite.add("11_state", "mixed_sizes_and_resets", pack_cases(state_cases))

    numeric_cases = [
        ([(2000, 100000)] * 2000, 1),
        ([(idx, 100000 - (2000 - idx)) for idx in range(1, 2001)], 2),
        ([(idx, 100000 - (2000 - idx)) for idx in range(1, 2001)], 1000),
        ([(idx, 100000 - (2000 - idx)) for idx in range(1, 2001)], 1999),
        ([(idx, 1 if idx <= 1999 else 100000) for idx in range(1, 2001)], 1),
        ([(idx, 1 if idx <= 1999 else 100000) for idx in range(1, 2001)], 2),
        ([(idx, idx * 50) for idx in range(1, 2001)], 500),
    ]
    suite.add("12_numeric", "max_cost_and_packed_hull", pack_cases(numeric_cases))

    base_long_pairs = [(idx, min(100000, idx * 50)) for idx in range(1, 2001)]
    suite.add("13_long_run", "repeated_max_k_l1000", pack_cases([(base_long_pairs, 1000)] * 50))

    extreme_cases = []
    for case_idx in range(50):
        if case_idx < 10:
            base = 100000 - 2000 - case_idx
            pairs = [(idx, base + idx) for idx in range(1, 2001)]
            pairs.reverse()
            max_types = 995 + case_idx
        else:
            pairs = [(1000 + (idx % 1000), 99000 + (idx % 1000)) for idx in range(2000)]
            max_types = 1 + (case_idx % 999)
        extreme_cases.append((pairs, max_types))
    suite.add("14_extreme", "combined_maxima_50_cases", pack_cases(extreme_cases))

    no_nl_text = "3 2\n3 1500\n7 5500\n16 19200\n0 0"
    suite.add("15_envelope", "no_trailing_newline", no_nl_text, expected=oracle(no_nl_text), raw=True)

    crlf_text = "10 3\r\n1 1\r\n2 4\r\n3 5\r\n4 7\r\n5 8\r\n6 12\r\n7 13\r\n8 18\r\n9 19\r\n10 21\r\n0 0\r\n"
    suite.add("15_envelope", "crlf_lines", crlf_text, expected=oracle(crlf_text), raw=True)

    tabs_zeros_text = "\t00003\t00002  \r\n  00003\t001500\r\n00007\t\t005500 \r\n\t00016 019200\t\r\n   \t  \r\n0000\t0000"
    suite.add("15_envelope", "tabs_leading_zeros_no_eof_nl", tabs_zeros_text, expected=oracle(tabs_zeros_text), raw=True)

    suite.skip(
        "16_recursion",
        "The statement defines a flat list of independent demand-price pairs with no tree, graph, or recursive structure.",
    )

    suite.add("17_memory", "full_capacity_arrays", pack_cases([
        ([(idx, idx * 49 + 1) for idx in range(1, 2001)], 1000),
        ([(idx, 100000 - (2000 - idx) * 2) for idx in range(1, 2001)], 500),
    ]))

    suite.skip(
        "18_precision",
        "All demands, prices, server counts, and minimum total costs are exact integers with no floating-point values.",
    )

    pow2_demands = [1 << shift for shift in range(11)]
    collision_cases = [
        ([(demand, demand * 40) for demand in pow2_demands for _ in range(20)], 4),
        ([(1024 + (idx % 64), 10000 + (idx % 64) * 100) for idx in range(500)], 10),
        ([(1024, 99999)] * 500, 1),
        ([(idx, 50000) for idx in range(1, 501)], 5),
    ]
    suite.add("19_collision", "power_of_two_and_clusters", pack_cases(collision_cases))

    trap_gap_greedy = (
        [(1, 10), (2, 20), (3, 30), (4, 40)]
        + [(5, 50)] * 100
        + [(6, 51)]
        + [(7, 70)]
    )
    trap_equal_split = (
        [(1, 1)] * 50
        + [(2, 1000)]
        + [(3, 1001)]
        + [(4, 1002)]
    )
    trap_cost_drop = (
        [(1, 1)] * 10
        + [(2, 11)] * 10
        + [(3, 12)] * 10
        + [(4, 100)]
    )
    suite.add("20_heuristic_trap", "greedy_counterexamples", pack_cases([
        ([(3, 1500), (7, 5500), (16, 19200)], 2),
        (trap_gap_greedy, 2),
        (trap_equal_split, 2),
        (trap_cost_drop, 2),
    ]))

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, "
        f"{report['random_seed_count']} seeds, "
        f"max_in={report['max_input_bytes']}B, "
        f"max_out={report['max_output_bytes']}B"
    )


if __name__ == "__main__":
    build_suite()
