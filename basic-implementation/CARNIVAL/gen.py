#!/usr/bin/env python3
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_RIDES = 100
MAX_BUDGET = 1000
MAX_HEIGHT = 10000000
MAX_INPUT_BYTES = len("100 1000 10000000\n") + MAX_RIDES * len("10000000 1000 10000000\n")
MAX_OUTPUT_BYTES = len("100\n")

SAMPLE = (
    "5 10 1\n"
    "3 4 5\n"
    "10 1 3\n"
    "2 4 0\n"
    "1 10 7\n"
    "1 2 2\n"
)


def fmt_case(budget, start_height, rides):
    header = f"{len(rides)} {budget} {start_height}"
    body = [f"{req} {cost} {gain}" for req, cost, gain in rides]
    return "\n".join([header] + body) + "\n"


def parse_tokens(text):
    return [int(token) for token in text.split()]


def oracle_bruteforce_permutations(text):
    data = parse_tokens(text)
    ride_count, budget, start_height = data[0], data[1], data[2]
    rides = [(data[3 + 3 * idx], data[4 + 3 * idx], data[5 + 3 * idx])
             for idx in range(ride_count)]
    best = 0
    used = [False] * ride_count

    def search(taken, money_left, height):
        nonlocal best
        if taken > best:
            best = taken
        for idx in range(ride_count):
            if used[idx]:
                continue
            req, cost, gain = rides[idx]
            if height >= req and money_left >= cost:
                used[idx] = True
                search(taken + 1, money_left - cost, height + gain)
                used[idx] = False

    search(0, budget, start_height)
    return f"{best}\n"


def prune_frontier(pairs):
    pairs.sort(key=lambda item: (item[0], -item[1]))
    kept = []
    best_height = -1
    for cost, height in pairs:
        if height > best_height:
            kept.append((cost, height))
            best_height = height
    return kept


def oracle(text):
    data = parse_tokens(text)
    ride_count, budget, start_height = data[0], data[1], data[2]
    rides = [(data[3 + 3 * idx], data[4 + 3 * idx], data[5 + 3 * idx])
             for idx in range(ride_count) if data[4 + 3 * idx] <= budget]
    rides.sort(key=lambda item: item[0])
    max_req = max((item[0] for item in rides), default=0)
    capped_start = min(start_height, max_req)
    frontiers = [[(0, capped_start)]]

    for req, cost, gain in rides:
        new_layers = [None] * (len(frontiers) + 1)
        for taken in range(len(frontiers) - 1, -1, -1):
            additions = []
            for spent, height in frontiers[taken]:
                if height >= req and spent + cost <= budget:
                    next_height = height + gain
                    if next_height > max_req:
                        next_height = max_req
                    additions.append((spent + cost, next_height))
            if additions:
                new_layers[taken + 1] = additions
        for taken in range(1, len(new_layers)):
            if new_layers[taken] is None:
                continue
            if taken == len(frontiers):
                frontiers.append(prune_frontier(new_layers[taken]))
            else:
                frontiers[taken] = prune_frontier(frontiers[taken] + new_layers[taken])

    return f"{len(frontiers) - 1}\n"


def verify_oracle():
    assert oracle(SAMPLE) == "3\n"
    assert oracle(SAMPLE) == oracle_bruteforce_permutations(SAMPLE)
    trap_case = fmt_case(2, 1, [
        (1, 1, 1), (1, 1, 1), (1, 2, 10),
        (10, 0, 0), (10, 0, 0), (10, 0, 0), (10, 0, 0),
    ])
    assert oracle(trap_case) == "5\n"
    assert oracle(trap_case) == oracle_bruteforce_permutations(trap_case)
    free_case = fmt_case(0, 0, [(0, 0, 5), (5, 0, 0), (6, 0, 10)])
    assert oracle(free_case) == "2\n"
    assert oracle(free_case) == oracle_bruteforce_permutations(free_case)
    check_rng = random.Random(42)
    for _ in range(25):
        n_small = check_rng.randint(1, 6)
        budget = check_rng.randint(0, 10)
        start_h = check_rng.randint(0, 6)
        rides = [(check_rng.randint(0, 12), check_rng.randint(0, budget), check_rng.randint(0, 6))
                 for _ in range(n_small)]
        text = fmt_case(budget, start_h, rides)
        assert oracle(text) == oracle_bruteforce_permutations(text)


def make_random_block(rng, per_seed):
    mode = rng.randrange(4)
    if mode == 0:
        ride_count = min(MAX_RIDES, max(1, rng.randint(1, MAX_RIDES)))
        budget = rng.randint(0, MAX_BUDGET)
        start_h = rng.randint(0, 30)
        rides = [(rng.randint(0, 120), rng.randint(0, budget), rng.randint(0, 25))
                 for _ in range(ride_count)]
    elif mode == 1:
        ride_count = rng.randint(20, MAX_RIDES)
        budget = rng.randint(50, MAX_BUDGET)
        start_h = rng.randint(0, MAX_HEIGHT)
        rides = [(rng.randint(0, MAX_HEIGHT), rng.randint(0, budget), rng.randint(0, MAX_HEIGHT))
                 for _ in range(ride_count)]
    elif mode == 2:
        ride_count = MAX_RIDES
        budget = MAX_BUDGET
        start_h = rng.randint(0, 100)
        rides = [(rng.randint(0, 500), rng.choice([0, rng.randint(1, 40)]), rng.randint(0, 30))
                 for _ in range(ride_count)]
    else:
        ride_count = rng.randint(5, 40)
        budget = rng.randint(0, 40)
        start_h = rng.randint(0, 10)
        rides = [(rng.randint(0, 40), rng.randint(0, min(budget, 15)), rng.randint(0, 10))
                 for _ in range(ride_count)]
    pool_count = max(ride_count, per_seed)
    if pool_count > ride_count:
        _ = rng.randint(0, pool_count)
    return fmt_case(budget, start_h, rides)


def make_exhaustive():
    cases = []
    for req in (0, 1, 2):
        for cost in (0, 1, 2):
            for gain in (0, 1, 2):
                label = f"n1_t{req}_m{cost}_h{gain}"
                cases.append((label, fmt_case(2, 1, [(req, cost, gain)])))
    return cases


def build_suite():
    verify_oracle()
    suite = Suite(
        "CARNIVAL",
        oracle,
        ROOT,
        level=2,
        min_random_seeds=32,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )
    suite.sample(SAMPLE)

    suite.add("02_tiny", "one_free_zero", fmt_case(0, 0, [(0, 0, 0)]))
    suite.add("02_tiny", "one_unreachable_height", fmt_case(0, 0, [(1, 0, 0)]))
    suite.add("02_tiny", "one_free_big_gain", fmt_case(0, 0, [(0, 0, MAX_HEIGHT)]))
    suite.add("02_tiny", "one_exact_budget", fmt_case(1, 0, [(0, 1, 5)]))
    suite.add("02_tiny", "one_max_all", fmt_case(MAX_BUDGET, MAX_HEIGHT, [(MAX_HEIGHT, MAX_BUDGET, MAX_HEIGHT)]))
    suite.add("02_tiny", "two_both_blocked", fmt_case(5, 0, [(1, 0, 10), (2, 1, 10)]))

    suite.add("03_boundary", "exact_height_match", fmt_case(10, 50, [(50, 5, 10), (60, 5, 0)]))
    suite.add("03_boundary", "height_one_below", fmt_case(10, 49, [(50, 5, 10), (60, 5, 0)]))
    suite.add("03_boundary", "budget_one_short", fmt_case(9, 10, [(10, 5, 0), (10, 5, 0)]))
    suite.add("03_boundary", "budget_exact_sum", fmt_case(10, 10, [(10, 5, 0), (10, 5, 0)]))
    suite.add("03_boundary", "chain_to_max_height", fmt_case(100, 0, [(idx * 1000000, 10, 1000000) for idx in range(11)]))
    suite.add("03_boundary", "all_max_budget_one_free", fmt_case(MAX_BUDGET, MAX_HEIGHT, [(MAX_HEIGHT, MAX_BUDGET, 0), (MAX_HEIGHT, 0, MAX_HEIGHT)]))
    suite.add("03_boundary", "zero_height_all_zero_req", fmt_case(1000, 0, [(0, 10, 0) for _ in range(100)]))

    suite.add("04_structured", "sorted_asc", fmt_case(500, 0, [(idx * 5, 5, 5) for idx in range(100)]))
    suite.add("04_structured", "sorted_desc", fmt_case(500, 0, [(idx * 5, 5, 5) for idx in range(99, -1, -1)]))
    suite.add("04_structured", "all_equal_feasible", fmt_case(100, 50, [(50, 10, 10) for _ in range(20)]))
    suite.add("04_structured", "all_equal_unfeasible", fmt_case(100, 49, [(50, 10, 10) for _ in range(20)]))
    suite.add("04_structured", "alternating_free_costly", fmt_case(50, 0, [(idx, 0 if idx % 2 == 0 else 2, 1) for idx in range(60)]))
    suite.add("04_structured", "clustered_ties", fmt_case(30, 0, [(0, 0, 5), (0, 5, 1), (0, 1, 0), (5, 10, 5), (5, 0, 5), (5, 5, 0), (10, 0, 0), (10, 10, 0)]))

    suite.add("05_adversarial", "reverse_domino_100", fmt_case(1000, 0, [(idx * 100000, 10, 100000) for idx in range(99, -1, -1)]))
    suite.add("05_adversarial", "free_domino_100", fmt_case(0, 0, [(idx, 0, 1) for idx in range(99, -1, -1)]))
    suite.add("05_adversarial", "dense_cost_variety", fmt_case(MAX_BUDGET, 0, [(0, (idx % 20) + 1, (idx % 17) + 1) for idx in range(MAX_RIDES)]))
    suite.add("05_adversarial", "mixed_free_and_paid_ties", fmt_case(100, 0, [(0, 0 if idx % 3 == 0 else (idx % 11), idx % 7) for idx in range(MAX_RIDES)]))
    suite.add("05_adversarial", "single_gate_cascade", fmt_case(100, 0, [(0, 100, 1000)] + [(1000, 0, 0) for _ in range(50)] + [(0, 10, 0) for _ in range(10)]))

    suite.random_cases(make_random_block, seeds=36, per_seed=200)
    suite.exhaustive_cases(make_exhaustive)

    suite.add("08_max_input", "max_bytes_exact", fmt_case(MAX_BUDGET, MAX_HEIGHT, [(MAX_HEIGHT, MAX_BUDGET, MAX_HEIGHT) for _ in range(MAX_RIDES)]))
    suite.add("08_max_input", "max_bytes_all_affordable", fmt_case(MAX_BUDGET, MAX_HEIGHT, [(MAX_HEIGHT, 10, MAX_HEIGHT - (idx % 2)) for idx in range(MAX_RIDES)]))

    suite.add("09_max_output", "all_100_free", fmt_case(MAX_BUDGET, 0, [(idx, 0, 1) for idx in range(MAX_RIDES)]))
    suite.add("09_max_output", "all_100_paid", fmt_case(MAX_BUDGET, MAX_HEIGHT, [(MAX_HEIGHT - 1, 10, MAX_HEIGHT) for _ in range(MAX_RIDES)]))

    suite.add("10_format", "blank_lines", "5   10   1\n\n3 4 5\n\n10 1 3\n\n2 4 0\n\n1 10 7\n\n1 2 2\n")
    suite.add("10_format", "leading_trailing_spaces", "  5  10  1  \n  3  4  5  \n  10  1  3  \n  2  4  0  \n  1  10  7  \n  1  2  2  \n")

    suite.add("11_state", "repeated_identical_blocks", fmt_case(60, 0, [(0, 5, 2), (2, 5, 3), (5, 5, 0)] * 10))
    suite.add("11_state", "mirrored_blocks", fmt_case(500, 10, [(10, 10, 5), (15, 0, 10), (25, 20, 0), (100, 5, 50)] * 15))

    suite.add("12_numeric", "sum_heights_over_1e9", fmt_case(MAX_BUDGET, MAX_HEIGHT, [(MAX_HEIGHT, 9, MAX_HEIGHT) for _ in range(MAX_RIDES)]))
    suite.add("12_numeric", "exact_1e7_staircase", fmt_case(0, 0, [(idx * 100000, 0, 100000) for idx in range(MAX_RIDES)]))
    suite.add("12_numeric", "zero_budget_big_reqs", fmt_case(0, MAX_HEIGHT, [(MAX_HEIGHT, 0, MAX_HEIGHT) for _ in range(MAX_RIDES)]))

    suite.add("13_long_run", "full_dp_fill_powers", fmt_case(MAX_BUDGET, 0, [(0, (idx % 19) + 1, 1) for idx in range(MAX_RIDES)]))
    suite.add("13_long_run", "full_dp_reverse_unlock", fmt_case(MAX_BUDGET, 0, [(idx * 100000, (idx % 13) + 1, 100000 + idx) for idx in range(MAX_RIDES - 1, -1, -1)]))
    suite.add("13_long_run", "full_dp_dense_costs", fmt_case(MAX_BUDGET, 5000000, [(idx * 50000, idx + 1, 100000) for idx in range(MAX_RIDES)]))

    suite.add("14_extreme", "all_max_feasible", fmt_case(MAX_BUDGET, MAX_HEIGHT, [(MAX_HEIGHT, 10, MAX_HEIGHT - (idx % 3)) for idx in range(MAX_RIDES)]))
    suite.add("14_extreme", "all_max_staircase_100", fmt_case(MAX_BUDGET, 0, [(idx * 100000, 10, 100000) for idx in range(MAX_RIDES)]))

    suite.add("15_envelope", "no_trailing_newline", SAMPLE.rstrip("\n"), raw=True, expected="3\n")
    suite.add("15_envelope", "leading_zeros", "005 0010 00001\n0003 0004 0005\n0010 0001 0003\n0002 0004 0000\n0001 0010 0007\n0001 0002 0002\n", expected="3\n")
    suite.add("15_envelope", "crlf_lines", SAMPLE.replace("\n", "\r\n"), raw=True, expected="3\n")
    suite.add("15_envelope", "tabs_and_trailing_spaces", "5\t10\t1  \n3\t4\t5\t\n10\t1\t3  \n2\t4\t0\t\n1\t10\t7 \n1\t2\t2\t \n", raw=True, expected="3\n")
    suite.add("15_envelope", "leading_and_middle_blanks", "\n  \n5 10 1\n\t\n3 4 5\n10 1 3\n  \n2 4 0\n1 10 7\n1 2 2\n\n", raw=True, expected="3\n")

    suite.skip(
        "16_recursion",
        "The CARNIVAL statement defines a flat list of at most 100 rides with no graph, tree, or recursive structure; the solution uses iterative dynamic programming only.",
    )
    suite.add("17_memory", "max_table_all_occupied", fmt_case(MAX_BUDGET, 0, [(0, idx % 21, MAX_HEIGHT) for idx in range(MAX_RIDES)]))
    suite.skip(
        "18_precision",
        "The CARNIVAL statement uses strictly non-negative integer heights, costs, and ride counts with zero division, ratios, or floating-point arithmetic.",
    )
    suite.skip(
        "19_collision",
        "The CARNIVAL statement has bounded integer budget 0..1000 and ride count 0..100 indexed directly in a flat dense array, so the solution uses no hash tables.",
    )

    suite.add("20_heuristic_trap", "breaks_greedy_cheapest_cost", fmt_case(10, 0, [(0, 1, 0), (0, 1, 0), (0, 1, 0), (0, 10, 5), (5, 0, 0), (5, 0, 0), (5, 0, 0), (5, 0, 0)]))
    suite.add("20_heuristic_trap", "breaks_greedy_max_gain", fmt_case(10, 10, [(0, 9, 100), (0, 2, 0), (0, 2, 0), (0, 2, 0), (0, 2, 0), (0, 2, 0)]))
    suite.add("20_heuristic_trap", "breaks_greedy_lowest_req", fmt_case(10, 1, [(0, 6, 0), (1, 5, 10), (11, 0, 0), (11, 0, 0), (11, 0, 0)]))
    suite.add("20_heuristic_trap", "breaks_lex_dp_per_cost", fmt_case(2, 1, [(1, 1, 1), (1, 1, 1), (1, 2, 10), (10, 0, 0), (10, 0, 0), (10, 0, 0), (10, 0, 0)]))
    suite.add("20_heuristic_trap", "breaks_free_ride_reuse", fmt_case(10, 0, [(0, 0, 10), (10, 10, 0)]))
    suite.add("20_heuristic_trap", "breaks_ratio_greedy", fmt_case(6, 0, [(0, 2, 20), (0, 5, 30), (30, 0, 0), (30, 0, 0), (30, 0, 0), (30, 0, 0), (30, 0, 0)]))

    report = suite.write()
    print(f"generated {report['case_count']} cases across {len({c['class'] for c in report['cases']})} active classes, {len(report['skips'])} skipped")


if __name__ == "__main__":
    build_suite()
