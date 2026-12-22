#!/usr/bin/env python3
import sys
from pathlib import Path
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import csc_matrix

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_T = 50
MAX_P = 10
MAX_PRICE = 100000
MAX_INPUT_BYTES = 511803
MAX_OUTPUT_BYTES = 991

SAMPLE_INPUT = """2
2
1 1 0 1
1 1
1
3
1 2 3 2 1 0 1 3
100 150 50 90
500 400
800
"""

_MATRIX_CACHE = {}


def _tree_matrix(rounds):
    cached = _MATRIX_CACHE.get(rounds)
    if cached is not None:
        return cached
    team_count = 1 << rounds
    match_count = team_count - 1
    rows = []
    cols = []
    vals = []
    offset = 0
    for round_idx in range(rounds):
        count = 1 << (rounds - 1 - round_idx)
        span = 1 << (round_idx + 1)
        for match_idx in range(count):
            col = offset + match_idx
            start_team = match_idx * span
            for team_idx in range(start_team, start_team + span):
                rows.append(team_idx)
                cols.append(col)
                vals.append(1.0)
        offset += count
    matrix = csc_matrix((vals, (rows, cols)), shape=(team_count, match_count))
    _MATRIX_CACHE[rounds] = matrix
    return matrix


def solve_milp(rounds, miss_limits, prices):
    team_count = 1 << rounds
    match_count = team_count - 1
    assert len(miss_limits) == team_count
    assert len(prices) == match_count
    matrix = _tree_matrix(rounds)
    costs = np.array(prices, dtype=np.float64)
    lower = np.array([rounds - limit for limit in miss_limits], dtype=np.float64)
    upper = np.full(team_count, np.inf)
    res = milp(
        c=costs,
        integrality=np.ones(match_count),
        bounds=Bounds(np.zeros(match_count), np.ones(match_count)),
        constraints=LinearConstraint(matrix, lower, upper),
        options={"mip_rel_gap": 0.0},
    )
    if not res.success:
        raise RuntimeError(f"MILP failed: {res.message}")
    return int(round(res.fun))


def solve_bruteforce(rounds, miss_limits, prices):
    team_count = 1 << rounds
    match_count = team_count - 1
    paths = [[] for _ in range(team_count)]
    offset = 0
    for round_idx in range(rounds):
        count = 1 << (rounds - 1 - round_idx)
        span = 1 << (round_idx + 1)
        for match_idx in range(count):
            mid = offset + match_idx
            start = match_idx * span
            for team_idx in range(start, start + span):
                paths[team_idx].append(mid)
        offset += count
    best = None
    for mask in range(1 << match_count):
        cost = 0
        for mid in range(match_count):
            if (mask >> mid) & 1:
                cost += prices[mid]
        if best is not None and cost >= best:
            continue
        ok = True
        for team_idx in range(team_count):
            missed = 0
            for mid in paths[team_idx]:
                if not ((mask >> mid) & 1):
                    missed += 1
            if missed > miss_limits[team_idx]:
                ok = False
                break
        if ok:
            best = cost
    return best


def greedy_skip_expensive(rounds, miss_limits, prices):
    team_count = 1 << rounds
    match_count = team_count - 1
    leaves = []
    offset = 0
    for round_idx in range(rounds):
        count = 1 << (rounds - 1 - round_idx)
        span = 1 << (round_idx + 1)
        for match_idx in range(count):
            start = match_idx * span
            leaves.append((start, start + span))
        offset += count
    rem = list(miss_limits)
    order = sorted(range(match_count), key=lambda idx: (-prices[idx], idx))
    total = sum(prices)
    for mid in order:
        start, end = leaves[mid]
        if all(rem[team_idx] > 0 for team_idx in range(start, end)):
            for team_idx in range(start, end):
                rem[team_idx] -= 1
            total -= prices[mid]
    return total


def oracle(text):
    tokens = text.split()
    case_count = int(tokens[0])
    pos = 1
    lines = []
    for case_idx in range(1, case_count + 1):
        rounds = int(tokens[pos])
        pos += 1
        team_count = 1 << rounds
        miss_limits = [int(tokens[pos + idx]) for idx in range(team_count)]
        pos += team_count
        match_count = team_count - 1
        prices = [int(tokens[pos + idx]) for idx in range(match_count)]
        pos += match_count
        ans = solve_milp(rounds, miss_limits, prices)
        lines.append(f"Case #{case_idx}: {ans}")
    return "\n".join(lines) + "\n"


def format_case(rounds, miss_limits, prices):
    lines = [str(rounds), " ".join(str(val) for val in miss_limits)]
    offset = 0
    for round_idx in range(rounds):
        count = 1 << (rounds - 1 - round_idx)
        lines.append(" ".join(str(val) for val in prices[offset:offset + count]))
        offset += count
    return "\n".join(lines)


def format_file(cases):
    return f"{len(cases)}\n" + "\n".join(format_case(r, m, p) for r, m, p in cases) + "\n"


def check_oracle_invariants():
    assert oracle(SAMPLE_INPUT) == "Case #1: 2\nCase #2: 1350\n"
    assert solve_milp(1, [0, 0], [0]) == 0
    assert solve_milp(1, [1, 1], [100000]) == 0
    assert solve_milp(2, [1, 1, 1, 1], [60, 60, 100]) == 100
    assert solve_bruteforce(2, [1, 1, 1, 1], [60, 60, 100]) == 100
    assert greedy_skip_expensive(2, [1, 1, 1, 1], [60, 60, 100]) == 120
    assert solve_bruteforce(3, [1, 2, 3, 2, 1, 0, 1, 3], [100, 150, 50, 90, 500, 400, 800]) == 1350
    for mask in range(16):
        limits = [(mask >> bit) & 1 for bit in range(4)]
        for prices in ([1, 1, 1], [60, 60, 100], [10, 90, 50]):
            assert solve_milp(2, limits, prices) == solve_bruteforce(2, limits, prices)


def make_random_case(rng, rounds_range, mode):
    rounds = rng.randint(rounds_range[0], rounds_range[1])
    team_count = 1 << rounds
    match_count = team_count - 1
    if mode == 0:
        limits = [rng.randint(0, rounds) for _ in range(team_count)]
        prices = [rng.randint(0, MAX_PRICE) for _ in range(match_count)]
    elif mode == 1:
        price_val = rng.randint(0, MAX_PRICE)
        limits = [rng.randint(0, rounds) for _ in range(team_count)]
        prices = [price_val] * match_count
    elif mode == 2:
        limits = [rng.choice([0, 1, rounds - 1, rounds]) for _ in range(team_count)]
        prices = [rng.choice([0, 1, 50, 500, MAX_PRICE - 1, MAX_PRICE]) for _ in range(match_count)]
    else:
        limits = [rng.randint(0, max(1, rounds // 2)) for _ in range(team_count)]
        prices = [rng.randint(0, 1000) for _ in range(match_count)]
        offset = 0
        for round_idx in range(rounds):
            count = 1 << (rounds - 1 - round_idx)
            scale = 1 << round_idx
            for idx in range(count):
                prices[offset + idx] = min(MAX_PRICE, prices[offset + idx] * scale)
            offset += count
    return (rounds, limits, prices)


def make_random_block(rng, per_seed):
    _ = [rng.random() for _ in range(per_seed)]
    case_count = rng.randint(8, 20)
    cases = []
    for idx in range(case_count):
        if idx == 0:
            cases.append(make_random_case(rng, (8, 10), rng.randint(0, 3)))
        elif idx < 4:
            cases.append(make_random_case(rng, (1, 4), rng.randint(0, 3)))
        else:
            cases.append(make_random_case(rng, (1, 10), rng.randint(0, 3)))
    return format_file(cases)


def build_suite():
    check_oracle_invariants()
    suite = Suite(
        "GCJ102B",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "p1_zero_price", format_file([(1, [0, 0], [0])]))
    suite.add("02_tiny", "p1_must_buy", format_file([(1, [0, 0], [1])]))
    suite.add("02_tiny", "p1_all_skip", format_file([(1, [1, 1], [MAX_PRICE])]))
    suite.add("02_tiny", "p1_left_zero", format_file([(1, [0, 1], [5])]))
    suite.add("02_tiny", "p1_right_zero", format_file([(1, [1, 0], [7])]))
    suite.add("02_tiny", "p2_all_free", format_file([(2, [2, 2, 2, 2], [0, 0, 0])]))

    suite.add(
        "03_boundary",
        "all_p_zero_miss_zero_price",
        format_file([(r, [0] * (1 << r), [0] * ((1 << r) - 1)) for r in range(1, MAX_P + 1)]),
    )
    suite.add(
        "03_boundary",
        "all_p_full_miss_max_price",
        format_file([(r, [r] * (1 << r), [MAX_PRICE] * ((1 << r) - 1)) for r in range(1, MAX_P + 1)]),
    )
    single_strict_cases = []
    for pos in (0, 511, 512, 1023):
        limits = [MAX_P] * (1 << MAX_P)
        limits[pos] = 0
        prices = [100 + (idx * 73) % 99000 for idx in range((1 << MAX_P) - 1)]
        single_strict_cases.append((MAX_P, limits, prices))
    suite.add("03_boundary", "p10_single_strict_leaf", format_file(single_strict_cases))
    one_expensive_cases = []
    for hot in (0, 511, 512, 1021, 1022):
        limits = [0] * (1 << MAX_P)
        prices = [0] * ((1 << MAX_P) - 1)
        prices[hot] = MAX_PRICE
        one_expensive_cases.append((MAX_P, limits, prices))
    suite.add("03_boundary", "p10_single_max_edge", format_file(one_expensive_cases))
    suite.add(
        "03_boundary",
        "p10_single_miss_allowed",
        format_file([(MAX_P, [1] * (1 << MAX_P), [1000] * ((1 << MAX_P) - 1))]),
    )
    suite.add(
        "03_boundary",
        "p10_miss_p_minus_1",
        format_file([(MAX_P, [MAX_P - 1] * (1 << MAX_P), [1000] * ((1 << MAX_P) - 1))]),
    )

    equal_cases = []
    for r in range(1, MAX_P + 1):
        limits = [(idx * 3 + r) % (r + 1) for idx in range(1 << r)]
        equal_cases.append((r, limits, [137] * ((1 << r) - 1)))
    suite.add("04_structured", "equal_prices", format_file(equal_cases))

    inc_cases = []
    dec_cases = []
    for r in range(1, MAX_P + 1):
        limits = [r // 2 for _ in range(1 << r)]
        inc_prices = []
        dec_prices = []
        for round_idx in range(r):
            cnt = 1 << (r - 1 - round_idx)
            inc_prices.extend([10 * (1 << round_idx)] * cnt)
            dec_prices.extend([10 * (1 << (r - 1 - round_idx))] * cnt)
        inc_cases.append((r, limits, inc_prices))
        dec_cases.append((r, limits, dec_prices))
    suite.add("04_structured", "increasing_by_round", format_file(inc_cases))
    suite.add("04_structured", "decreasing_by_round", format_file(dec_cases))

    alt_cases = [
        (MAX_P, [0 if i % 2 == 0 else MAX_P for i in range(1 << MAX_P)], [100 + i % 500 for i in range((1 << MAX_P) - 1)]),
        (MAX_P, [MAX_P if i % 2 == 0 else 0 for i in range(1 << MAX_P)], [100 + i % 500 for i in range((1 << MAX_P) - 1)]),
    ]
    suite.add("04_structured", "alternating_miss", format_file(alt_cases))

    stair_cases = [
        (MAX_P, [i % (MAX_P + 1) for i in range(1 << MAX_P)], [500 + (i * 37) % 10000 for i in range((1 << MAX_P) - 1)]),
        (MAX_P, [(MAX_P - i) % (MAX_P + 1) for i in range(1 << MAX_P)], [500 + (i * 37) % 10000 for i in range((1 << MAX_P) - 1)]),
    ]
    suite.add("04_structured", "staircase_miss", format_file(stair_cases))

    clustered_limits = [0] * (1 << (MAX_P - 1)) + [MAX_P] * (1 << (MAX_P - 1))
    clustered_prices = [1000] * ((1 << MAX_P) - 1)
    clustered_prices[-1] = 1
    suite.add("04_structured", "clustered_halves", format_file([(MAX_P, clustered_limits, clustered_prices)]))

    tie_prices = []
    for round_idx in range(MAX_P):
        cnt = 1 << (MAX_P - 1 - round_idx)
        tie_prices.extend([100 * (1 << round_idx)] * cnt)
    suite.add(
        "05_adversarial",
        "exact_buy_skip_ties",
        format_file([(MAX_P, [i % 6 for i in range(1 << MAX_P)], tie_prices)]),
    )

    checker_prices = []
    for round_idx in range(MAX_P):
        cnt = 1 << (MAX_P - 1 - round_idx)
        base = 50000 if round_idx % 2 == 0 else 49999
        checker_prices.extend([base + (j % 3) for j in range(cnt)])
    suite.add(
        "05_adversarial",
        "checkerboard_levels",
        format_file([(MAX_P, [1 + (i % 5) for i in range(1 << MAX_P)], checker_prices)]),
    )

    zero_trap_prices = [MAX_PRICE if (i % 3 != 0) else 0 for i in range((1 << MAX_P) - 1)]
    zero_trap_prices[-1] = 0
    suite.add(
        "05_adversarial",
        "zero_cost_traps",
        format_file([(MAX_P, [(i * 5) % 8 for i in range(1 << MAX_P)], zero_trap_prices)]),
    )

    root_vs_leaves = []
    for r in range(2, MAX_P + 1):
        leaves = 1 << r
        r1 = 1 << (r - 1)
        prices = [100] * r1 + [100000] * (leaves - 1 - r1)
        prices[-1] = min(MAX_PRICE, r1 * 100 - 1)
        root_vs_leaves.append((r, [1] * leaves, prices))
        prices2 = list(prices)
        prices2[-1] = min(MAX_PRICE, r1 * 100 + 1)
        root_vs_leaves.append((r, [1] * leaves, prices2))
    suite.add("05_adversarial", "root_vs_round1_threshold", format_file(root_vs_leaves))

    asym_prices = [((idx * 9973 + 17) % MAX_PRICE) for idx in range((1 << MAX_P) - 1)]
    asym_limits = [(bin(i).count("1")) % (MAX_P + 1) for i in range(1 << MAX_P)]
    suite.add("05_adversarial", "popcount_asymmetric", format_file([(MAX_P, asym_limits, asym_prices)]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    p1_cases = []
    for m0 in (0, 1):
        for m1 in (0, 1):
            for price in (0, 1, 5):
                p1_cases.append((1, [m0, m1], [price]))
    suite.add("07_exhaustive", "p1_all_binary_pairs", format_file(p1_cases))

    for label, price_vec in (
        ("p2_all_equal", [1, 1, 1]),
        ("p2_expensive_root", [60, 60, 100]),
        ("p2_cheap_root", [60, 60, 80]),
        ("p2_mixed", [10, 90, 50]),
    ):
        cases = []
        for mask in range(16):
            limits = [(mask >> bit) & 1 for bit in range(4)]
            cases.append((2, limits, price_vec))
        suite.add("07_exhaustive", label, format_file(cases))

    suite.add(
        "08_max_input",
        "max_bytes_all_10_max_price",
        format_file([(MAX_P, [MAX_P] * (1 << MAX_P), [MAX_PRICE] * ((1 << MAX_P) - 1)) for _ in range(MAX_T)]),
    )
    max_work_cases = []
    for c_idx in range(MAX_T):
        limits = [10 if (i + c_idx) % 4 != 0 else 1 for i in range(1 << MAX_P)]
        prices = [10000 + ((i * 7919 + c_idx * 104729) % 90001) for i in range((1 << MAX_P) - 1)]
        max_work_cases.append((MAX_P, limits, prices))
    suite.add("08_max_input", "near_max_bytes_mixed_work", format_file(max_work_cases))

    suite.add(
        "09_max_output",
        "max_output_all_zero_max_price",
        format_file([(MAX_P, [0] * (1 << MAX_P), [MAX_PRICE] * ((1 << MAX_P) - 1)) for _ in range(MAX_T)]),
    )

    suite.add("10_format", "blank_lines", "\n" + SAMPLE_INPUT.replace("\n\n", "\n").replace("\n", "\n\n") + "\n")
    suite.add("10_format", "extra_spaces", "  2   \n  2  \n  1   1   0   1  \n  1   1  \n  1  \n\n  3  \n 1  2  3  2  1  0  1  3 \n 100  150  50  90 \n 500  400 \n 800 \n")
    suite.add("10_format", "crlf", SAMPLE_INPUT.replace("\n", "\r\n"), raw=True, expected="Case #1: 2\nCase #2: 1350\n")
    suite.add("10_format", "repeated_sample", format_file([
        (2, [1, 1, 0, 1], [1, 1, 1]),
        (3, [1, 2, 3, 2, 1, 0, 1, 3], [100, 150, 50, 90, 500, 400, 800]),
        (2, [1, 1, 0, 1], [1, 1, 1]),
        (3, [1, 2, 3, 2, 1, 0, 1, 3], [100, 150, 50, 90, 500, 400, 800]),
    ]))

    state_mix = []
    for idx in range(MAX_T):
        if idx % 2 == 0:
            state_mix.append((MAX_P, [0] * (1 << MAX_P), [MAX_PRICE] * ((1 << MAX_P) - 1)))
        else:
            state_mix.append((1, [1, 1], [0]))
    suite.add("11_state", "alternate_p10_max_p1_zero", format_file(state_mix))
    state_desc = [(r, [r % 3] * (1 << r), [100 + r] * ((1 << r) - 1)) for r in range(MAX_P, 0, -1)]
    state_asc = [(r, [0] * (1 << r), [500 - r] * ((1 << r) - 1)) for r in range(1, MAX_P + 1)]
    suite.add("11_state", "descending_then_ascending_p", format_file(state_desc + state_asc))

    suite.add(
        "12_numeric",
        "exact_max_single_answer",
        format_file([(MAX_P, [0] * (1 << MAX_P), [MAX_PRICE] * ((1 << MAX_P) - 1))]),
    )
    one_less = [MAX_PRICE] * ((1 << MAX_P) - 1)
    one_less[0] = MAX_PRICE - 1
    suite.add(
        "12_numeric",
        "max_minus_one",
        format_file([(MAX_P, [0] * (1 << MAX_P), one_less)]),
    )
    alt_max_prices = [MAX_PRICE if i % 2 == 0 else MAX_PRICE - 1 for i in range((1 << MAX_P) - 1)]
    suite.add(
        "12_numeric",
        "alternating_99999_100000",
        format_file([(MAX_P, [1] * (1 << MAX_P), alt_max_prices)]),
    )
    suite.add(
        "12_numeric",
        "zero_cost_with_max_prices",
        format_file([(MAX_P, [MAX_P] * (1 << MAX_P), [MAX_PRICE] * ((1 << MAX_P) - 1))]),
    )

    for group_idx in range(3):
        long_cases = []
        for c_idx in range(MAX_T):
            limits = [1 + ((i * 13 + c_idx * 7 + group_idx * 3) % 9) for i in range(1 << MAX_P)]
            prices = [((i * 2654435761 + c_idx * 40503 + group_idx * 1013) % (MAX_PRICE + 1)) for i in range((1 << MAX_P) - 1)]
            long_cases.append((MAX_P, limits, prices))
        suite.add("13_long_run", f"t50_p10_full_{group_idx}", format_file(long_cases))

    extreme_cases = []
    for c_idx in range(MAX_T):
        limits = [0 if (i + c_idx) % 2 == 0 else 1 for i in range(1 << MAX_P)]
        prices = [MAX_PRICE if (i + c_idx) % 7 != 0 else MAX_PRICE - 1 for i in range((1 << MAX_P) - 1)]
        extreme_cases.append((MAX_P, limits, prices))
    suite.add("14_extreme", "max_t_p_price_tight_m", format_file(extreme_cases))

    suite.add("15_envelope", "no_trailing_newline", SAMPLE_INPUT.rstrip("\n"), raw=True, expected="Case #1: 2\nCase #2: 1350\n")
    suite.add(
        "15_envelope",
        "leading_zeros",
        "0002\n0002\n001 001 000 001\n000001 000001\n000001\n0003\n01 02 03 02 01 00 01 03\n000100 000150 000050 000090\n000500 000400\n000800\n",
    )
    suite.add(
        "15_envelope",
        "tabs_and_crlf",
        "2\t\r\n2\t\r\n1\t1\t0\t1\r\n1\t1\r\n1\r\n3\r\n1\t2\t3\t2\t1\t0\t1\t3\r\n100\t150\t50\t90\r\n500\t400\r\n800\r\n",
        raw=True,
        expected="Case #1: 2\nCase #2: 1350\n",
    )
    suite.add(
        "15_envelope",
        "blank_only_separators",
        "1\n   \n\t\n2\n \n1 1 0 1\n   \n1 1\n\t\n1\n   ",
        raw=True,
        expected="Case #1: 2\n",
    )

    suite.skip(
        "16_recursion",
        "Binary tournament has at most P = 10 rounds, so tree height is at most 10 and the solution is fully iterative bottom-up DP with zero recursion.",
    )

    mem_cases = [
        (MAX_P, [MAX_P - 1] * (1 << MAX_P), [1 + (i * 997 + c_idx * 131) % MAX_PRICE for i in range((1 << MAX_P) - 1)])
        for c_idx in range(MAX_T)
    ]
    suite.add("17_memory", "full_dp_table_t50_p10", format_file(mem_cases))

    suite.skip(
        "18_precision",
        "All inputs, ticket prices, miss limits, and optimal answers are exact non-negative integers with no floating-point arithmetic or rounding.",
    )
    suite.skip(
        "19_collision",
        "The tree DP indexes fixed flat arrays by round parity, match index, and missed count with no hash table or unordered key lookup.",
    )

    trap_p2 = (2, [1, 1, 1, 1], [60, 60, 100])
    assert greedy_skip_expensive(*trap_p2) > solve_milp(*trap_p2)
    suite.add("20_heuristic_trap", "skip_most_expensive_fails_p2", format_file([trap_p2]))

    trap_cov = (2, [1, 1, 1, 1], [1, 1, MAX_PRICE])
    suite.add("20_heuristic_trap", "buy_root_first_fails_p2", format_file([trap_cov]))

    trap_p10_prices = []
    for round_idx in range(MAX_P):
        cnt = 1 << (MAX_P - 1 - round_idx)
        val = 1000 * (1 << round_idx) if round_idx < 9 else 100000
        trap_p10_prices.extend([min(MAX_PRICE, val)] * cnt)
    trap_p10 = (MAX_P, [1] * (1 << MAX_P), trap_p10_prices)
    assert greedy_skip_expensive(*trap_p10) > solve_milp(*trap_p10)
    suite.add("20_heuristic_trap", "skip_most_expensive_fails_p10", format_file([trap_p10]))

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    build_suite()
