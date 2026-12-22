#!/usr/bin/env python3
from pathlib import Path
import random
import sys
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def parse_case(text):
    tokens = list(map(int, text.split()))
    plot_count, budget_limit, span = tokens[0], tokens[1], tokens[2]
    heights = []
    elevations = []
    costs = []
    pos = 3
    for _ in range(plot_count):
        heights.append(tokens[pos])
        elevations.append(tokens[pos + 1])
        costs.append(tokens[pos + 2])
        pos += 3
    return plot_count, budget_limit, span, heights, elevations, costs


def brute_force_solve(plot_count, budget_limit, span, heights, elevations, costs):
    best_height = min(heights)
    total_subsets = 1 << plot_count
    for subset in range(total_subsets):
        total_cost = 0
        for op_index in range(plot_count):
            if (subset >> op_index) & 1:
                total_cost += costs[op_index]
        if total_cost > budget_limit:
            continue
        min_height = None
        for plot_index in range(plot_count):
            height = heights[plot_index]
            start_op = max(0, plot_index - span + 1)
            for op_index in range(start_op, plot_index + 1):
                if (subset >> op_index) & 1:
                    height += elevations[op_index]
            if min_height is None or height < min_height:
                min_height = height
        if min_height > best_height:
            best_height = min_height
    return best_height


def milp_solve(plot_count, budget_limit, span, heights, elevations, costs):
    var_count = plot_count + 1
    objective = np.zeros(var_count, dtype=float)
    objective[plot_count] = -1.0

    rows = []
    lower_bounds = []
    upper_bounds = []

    budget_row = np.zeros(var_count, dtype=float)
    for op_index in range(plot_count):
        budget_row[op_index] = float(costs[op_index])
    rows.append(budget_row)
    lower_bounds.append(-np.inf)
    upper_bounds.append(float(budget_limit))

    max_height = heights[0] + elevations[0]
    for plot_index in range(plot_count):
        plot_row = np.zeros(var_count, dtype=float)
        plot_row[plot_count] = 1.0
        start_op = max(0, plot_index - span + 1)
        plot_cap = heights[plot_index]
        for op_index in range(start_op, plot_index + 1):
            plot_row[op_index] = -float(elevations[op_index])
            if costs[op_index] <= budget_limit:
                plot_cap += elevations[op_index]
        if plot_cap < max_height:
            max_height = plot_cap
        rows.append(plot_row)
        lower_bounds.append(-np.inf)
        upper_bounds.append(float(heights[plot_index]))

    matrix = np.vstack(rows)
    constraint = LinearConstraint(matrix, lower_bounds, upper_bounds)
    var_lb = np.zeros(var_count, dtype=float)
    var_lb[plot_count] = float(min(heights))
    var_ub = np.ones(var_count, dtype=float)
    var_ub[plot_count] = float(max_height)
    integrality = np.ones(var_count, dtype=int)

    result = milp(
        c=objective,
        integrality=integrality,
        bounds=Bounds(var_lb, var_ub),
        constraints=constraint,
        options={"mip_rel_gap": 0.0, "presolve": True},
    )
    if not result.success:
        raise RuntimeError(f"MILP failed: {result.message}")

    chosen = [int(round(result.x[i])) for i in range(plot_count)]
    total_cost = sum(costs[i] for i in range(plot_count) if chosen[i] == 1)
    if total_cost > budget_limit:
        raise RuntimeError(f"MILP violated budget: {total_cost} > {budget_limit}")
    achieved = min(
        heights[j]
        + sum(
            elevations[i]
            for i in range(max(0, j - span + 1), j + 1)
            if chosen[i] == 1
        )
        for j in range(plot_count)
    )
    reported = int(round(result.x[plot_count]))
    if reported != achieved:
        raise RuntimeError(f"MILP height mismatch: {reported} != {achieved}")
    return achieved


def oracle(text):
    plot_count, budget_limit, span, heights, elevations, costs = parse_case(text)
    if plot_count <= 10:
        answer = brute_force_solve(plot_count, budget_limit, span, heights, elevations, costs)
    else:
        answer = milp_solve(plot_count, budget_limit, span, heights, elevations, costs)
    return f"{answer}\n"


def format_case(budget_limit, span, triples):
    lines = [f"{len(triples)} {budget_limit} {span}"]
    for height, elevation, cost in triples:
        lines.append(f"{height} {elevation} {cost}")
    return "\n".join(lines) + "\n"


def verify_oracle_asserts():
    assert brute_force_solve(4, 20, 1, [1, 1, 4, 3], [3, 7, 6, 5], [5, 3, 9, 13]) == 3
    assert milp_solve(4, 20, 1, [1, 1, 4, 3], [3, 7, 6, 5], [5, 3, 9, 13]) == 3
    assert brute_force_solve(3, 0, 5, [1, 0, 2], [4, 3, 1], [0, 1, 0]) == 4
    assert milp_solve(3, 0, 5, [1, 0, 2], [4, 3, 1], [0, 1, 0]) == 4
    assert brute_force_solve(3, 10, 2, [0, 0, 0], [5, 10, 10], [5, 5, 5]) == 5
    assert milp_solve(3, 10, 2, [0, 0, 0], [5, 10, 10], [5, 5, 5]) == 5
    assert brute_force_solve(1, 0, 11, [7], [9], [1]) == 7
    assert milp_solve(1, 0, 11, [7], [9], [1]) == 7


def build_suite():
    verify_oracle_asserts()
    suite = Suite(
        "LANDFILL",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=2415,
        max_output_bytes=8,
    )

    suite.sample(
        "4 20 1\n"
        "1 3 5\n"
        "1 7 3\n"
        "4 6 9\n"
        "3 5 13\n"
    )

    suite.add("02_tiny", "n1_k1_unaffordable", format_case(0, 1, [(0, 5, 1)]))
    suite.add("02_tiny", "n1_k1_free", format_case(0, 1, [(0, 5, 0)]))
    suite.add("02_tiny", "n1_k11_clamped", format_case(10, 11, [(3, 7, 10)]))
    suite.add("02_tiny", "n1_zero_all", format_case(0, 1, [(0, 0, 0)]))
    suite.add("02_tiny", "n2_k1_one_bought", format_case(5, 1, [(1, 4, 5), (4, 1, 6)]))
    suite.add("02_tiny", "n2_k2_overlap", format_case(5, 2, [(1, 4, 5), (1, 1, 6)]))
    suite.add("02_tiny", "n2_k5_gt_n", format_case(7, 5, [(2, 3, 4), (0, 6, 3)]))

    suite.add("03_boundary", "k1_n100_tight", format_case(100, 1, [(i % 5, 5, 2) for i in range(100)]))
    suite.add("03_boundary", "k11_n11_exact", format_case(11, 11, [(0, 1, 1) for _ in range(11)]))
    suite.add("03_boundary", "k11_n10_gt_n", format_case(9, 11, [(i, 2, 1) for i in range(10)]))
    suite.add("03_boundary", "budget_zero_mixed_free", format_case(0, 3, [(i % 3, 2, 0 if i % 2 == 0 else 1) for i in range(20)]))
    suite.add("03_boundary", "budget_zero_all_paid", format_case(0, 4, [(100 + i, 500, 1) for i in range(15)]))
    suite.add("03_boundary", "exact_budget_fit", format_case(1000000, 3, [(0, 10, 200000) for _ in range(5)] + [(10, 0, 1)]))
    suite.add("03_boundary", "one_short_budget", format_case(999999, 3, [(0, 10, 200000) for _ in range(5)] + [(10, 0, 1)]))
    suite.add("03_boundary", "zero_elevations", format_case(1000000, 11, [(50 - (i % 7), 0, 100) for i in range(30)]))
    suite.add("03_boundary", "max_single_plot", format_case(1000000, 1, [(1000000, 1000000, 1000000)]))

    suite.add("04_structured", "all_equal", format_case(50, 4, [(10, 5, 5) for _ in range(25)]))
    suite.add("04_structured", "strictly_increasing", format_case(25, 3, [(i, 4, 2 + (i % 3)) for i in range(30)]))
    suite.add("04_structured", "strictly_decreasing", format_case(25, 3, [(30 - i, 4, 2 + (i % 3)) for i in range(30)]))
    suite.add("04_structured", "alternating_heights", format_case(40, 2, [(0 if i % 2 == 0 else 10, 6, 4) for i in range(24)]))
    suite.add("04_structured", "deep_valley", format_case(30, 5, [(20 - abs(15 - i), 8, 5) for i in range(31)]))
    suite.add("04_structured", "single_bottleneck", format_case(15, 6, [(100 if i != 12 else 0, 20, 4 if i >= 7 else 1) for i in range(25)]))

    suite.add("05_adversarial", "dp_full_mask_k11", format_case(500000, 11, [(100 + (i * 37) % 900, 50000 + (i * 1931) % 200000, 9000 + (i * 733) % 15000) for i in range(100)]))
    suite.add("05_adversarial", "dp_borderline_costs", format_case(1000000, 11, [(1000000 if i == 0 else (i * 997) % 50000, 900000 if i == 0 else 10000 + (i * 613) % 150000, 20000 + (i * 401) % 30000) for i in range(100)]))

    def make_random_case(rng, per_seed):
        mode = rng.randrange(4)
        if mode == 0:
            plot_count = rng.randint(1, 10)
            span = rng.randint(1, 11)
            max_val = 12
            budget_limit = rng.randint(0, 30)
        elif mode == 1:
            plot_count = rng.randint(11, 40)
            span = rng.randint(1, 11)
            max_val = 1000
            budget_limit = rng.randint(0, 10000)
        elif mode == 2:
            plot_count = rng.randint(50, 100)
            span = rng.randint(1, 11)
            max_val = 1000000
            budget_limit = rng.randint(0, 1000000)
        else:
            plot_count = 100
            span = 11
            max_val = 1000000
            budget_limit = rng.randint(100000, 1000000)
        triples = [
            (rng.randint(0, max_val), rng.randint(0, max_val), rng.randint(0, max_val))
            for _ in range(plot_count)
        ]
        for _ in range(max(0, per_seed - plot_count)):
            rng.random()
        return format_case(budget_limit, span, triples)

    suite.random_cases(make_random_case, seeds=36, per_seed=200)

    def make_exhaustive():
        items = []
        for span in (1, 2):
            for plot_count in (1, 2, 3):
                for e_val in (0, 1):
                    for c_val in (0, 1):
                        if plot_count == 1:
                            triples = [(1, e_val, c_val)]
                            budget_limit = c_val
                        elif plot_count == 2:
                            triples = [(0, e_val, c_val), (1 - e_val, 1, 1 - c_val)]
                            budget_limit = 1
                        else:
                            triples = [
                                (0, e_val, c_val),
                                (1, 1 - e_val, 1 - c_val),
                                (0, 1, c_val),
                            ]
                            budget_limit = 1 + c_val
                        items.append((
                            f"n{plot_count}_k{span}_e{e_val}_c{c_val}",
                            format_case(budget_limit, span, triples),
                        ))
        return items

    suite.exhaustive_cases(make_exhaustive)

    suite.add(
        "08_max_input",
        "max_bytes_100_11",
        format_case(1000000, 11, [(1000000, 1000000, 1000000) for _ in range(100)]),
    )

    suite.add(
        "09_max_output",
        "max_height_2000000",
        format_case(
            1000000,
            11,
            [(1000000, 1000000, 10000)] + [(1000000, 1000000, 5000) for _ in range(99)],
        ),
    )

    suite.add(
        "10_format",
        "blank_lines_and_spaces",
        "\n  4   20\t1  \n\n 1  3  5 \n\n1   7   3\n   4 6 9\n3\t5\t13  \n\n",
    )
    suite.add(
        "10_format",
        "crlf_lines",
        "4 20 1\r\n1 3 5\r\n1 7 3\r\n4 6 9\r\n3 5 13\r\n",
        raw=True,
        expected="3\n",
    )

    suite.add(
        "11_state",
        "repeated_zero_blocks",
        format_case(0, 11, [(0, 1000, 0) for _ in range(12)] + [(0, 1000, 1) for _ in range(12)]),
    )
    suite.add(
        "11_state",
        "mixed_free_and_paid",
        format_case(10, 4, [(i % 2, 5, 0 if i % 4 == 0 else 6) for i in range(40)]),
    )

    suite.add(
        "12_numeric",
        "max_cost_sum_1e8",
        format_case(1000000, 11, [(1000000, 0, 1000000) for _ in range(100)]),
    )
    suite.add(
        "12_numeric",
        "exact_two_million",
        format_case(1000000, 2, [(1000000, 1000000, 500000), (1000000, 1000000, 500000)]),
    )
    suite.add(
        "12_numeric",
        "one_below_two_million",
        format_case(1000000, 2, [(999999, 1000000, 500000), (1000000, 1000000, 500000)]),
    )
    suite.add(
        "12_numeric",
        "zero_height_max_elev",
        format_case(1000000, 1, [(0, 1000000, 1000000)]),
    )
    suite.add(
        "12_numeric",
        "max_height_zero_elev",
        format_case(1000000, 1, [(1000000, 0, 0)]),
    )

    suite.add(
        "13_long_run",
        "full_binary_search_a",
        format_case(
            1000000,
            11,
            [(1000000 if i == 0 else (i * 17321) % 200000, 1000000 if i == 0 else 50000 + (i * 9127) % 300000, 10000 + (i * 3571) % 40000) for i in range(100)],
        ),
    )
    suite.add(
        "13_long_run",
        "full_binary_search_b",
        format_case(
            500000,
            11,
            [(500000 if i == 0 else (i * 4129) % 100000, 900000 if i == 0 else 80000 + (i * 5399) % 250000, 5000 + (i * 2909) % 25000) for i in range(100)],
        ),
    )

    suite.add(
        "14_extreme",
        "all_max_feasible_2e6",
        format_case(
            1000000,
            11,
            [(1000000, 1000000, 10000) for _ in range(100)],
        ),
    )

    suite.add(
        "15_envelope",
        "no_trailing_newline",
        "4 20 1\n1 3 5\n1 7 3\n4 6 9\n3 5 13",
        raw=True,
        expected="3\n",
    )
    suite.add(
        "15_envelope",
        "leading_zeros_tabs_crlf",
        "004\t000020\t001  \r\n  \r\n01 03 05\t\r\n01\t07\t03\r\n004 006 009\r\n003 005 013   ",
        raw=True,
        expected="3\n",
    )

    suite.skip(
        "16_recursion",
        "LANDFILL uses iterative rolling bitmask DP over N <= 100 and K <= 11 with no recursion or tree traversal.",
    )
    suite.add(
        "17_memory",
        "max_dp_table_n100_k11",
        format_case(
            750000,
            11,
            [(10000 + (i * 1237) % 50000, 100000 + (i * 3331) % 400000, 8000 + (i * 773) % 20000) for i in range(100)],
        ),
    )
    suite.skip(
        "18_precision",
        "LANDFILL uses exact integer heights, elevations, costs, and budget with no floating-point math or rounding.",
    )
    suite.skip(
        "19_collision",
        "LANDFILL indexes dense arrays by bitmask in [0, 2^(K-1)) with no hash maps or hash sets.",
    )
    suite.add(
        "20_heuristic_trap",
        "greedy_cost_and_ratio_fail",
        format_case(
            10,
            3,
            [
                (0, 10, 6),
                (0, 1, 1),
                (0, 1, 1),
                (0, 10, 4),
            ],
        ),
    )
    suite.add(
        "20_heuristic_trap",
        "greedy_local_efficiency_fail",
        format_case(
            10,
            2,
            [
                (0, 5, 5),
                (0, 10, 5),
                (0, 10, 5),
                (10, 0, 1),
            ],
        ),
    )

    suite.write()


if __name__ == "__main__":
    build_suite()
