#!/usr/bin/env python3
import itertools
import math
import operator
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite


def parse_case(text):
    tokens = text.split()
    brick_count = int(tokens[0])
    left_count = int(tokens[1])
    right_count = int(tokens[2])
    cursor = 3
    left_towers = []
    for _ in range(left_count):
        left_towers.append([int(tokens[cursor + i]) for i in range(brick_count)])
        cursor += brick_count
    right_towers = []
    for _ in range(right_count):
        right_towers.append([int(tokens[cursor + i]) for i in range(brick_count)])
        cursor += brick_count
    return brick_count, left_towers, right_towers


def oracle_solve(text):
    brick_count, left_towers, right_towers = parse_case(text)
    if not left_towers and not right_towers:
        return "0\n"
    if brick_count == 0:
        return "0\n"

    total_left = sum(sum(tower) for tower in left_towers)
    total_right = sum(sum(tower) for tower in right_towers)
    if total_left == total_right:
        return "0\n"

    def min_moves_for_zero(tower):
        running = 0
        best_keep = 0
        for index, weight in enumerate(tower, 1):
            running += weight
            if running == 0:
                best_keep = index
        return brick_count - best_keep

    left_min_all = 0
    left_max_all = 0
    for tower in left_towers:
        running = 0
        t_min = 0
        t_max = 0
        for weight in tower:
            running += weight
            if running < t_min:
                t_min = running
            if running > t_max:
                t_max = running
        left_min_all += t_min
        left_max_all += t_max

    right_min_all = 0
    right_max_all = 0
    for tower in right_towers:
        running = 0
        t_min = 0
        t_max = 0
        for weight in tower:
            running += weight
            if running < t_min:
                t_min = running
            if running > t_max:
                t_max = running
        right_min_all += t_min
        right_max_all += t_max

    if max(left_min_all, right_min_all) == 0 and min(left_max_all, right_max_all) == 0:
        moves = sum(min_moves_for_zero(t) for t in left_towers)
        moves += sum(min_moves_for_zero(t) for t in right_towers)
        return f"{moves}\n"

    g = 0
    for tower in left_towers:
        for weight in tower:
            g = math.gcd(g, weight)
    for tower in right_towers:
        for weight in tower:
            g = math.gcd(g, weight)
    if g > 1:
        left_towers = [[w // g for w in t] for t in left_towers]
        right_towers = [[w // g for w in t] for t in right_towers]

    all_towers = [(1, tower) for tower in left_towers] + [(-1, tower) for tower in right_towers]
    groups = [all_towers[0::2], all_towers[1::2]]
    inf = (len(left_towers) + len(right_towers)) * brick_count + 100
    add_op = operator.add
    repeat_fn = itertools.repeat
    min_fn = min

    tables = []
    for group in groups:
        dp = [0]
        base_sum = 0
        for sign, tower in group:
            total = sign * sum(tower)
            suffix_sum = 0
            options = {total: 0}
            for removed_count in range(1, brick_count + 1):
                suffix_sum += tower[brick_count - removed_count]
                value = total - sign * suffix_sum
                prev = options.get(value)
                if prev is None or removed_count < prev:
                    options[value] = removed_count
            min_opt = min(options)
            max_opt = max(options)
            old_len = len(dp)
            next_dp = [inf] * (old_len + max_opt - min_opt)
            for value, cost in options.items():
                offset = value - min_opt
                end = offset + old_len
                if cost == 0:
                    next_dp[offset:end] = map(min_fn, next_dp[offset:end], dp)
                else:
                    next_dp[offset:end] = map(min_fn, next_dp[offset:end], map(add_op, dp, repeat_fn(cost)))
            dp = next_dp
            base_sum += min_opt
        tables.append((base_sum, dp))

    base0, dp0 = tables[0]
    base1, dp1 = tables[1]
    low0 = max(base0, -(base1 + len(dp1) - 1))
    high0 = min(base0 + len(dp0) - 1, -base1)
    best = inf
    for sum0 in range(low0, high0 + 1):
        cand = dp0[sum0 - base0] + dp1[-sum0 - base1]
        if cand < best:
            best = cand
    return f"{best}\n"


def brute_force(text):
    brick_count, left_towers, right_towers = parse_case(text)
    best = (len(left_towers) + len(right_towers)) * brick_count
    left_choices = [range(brick_count + 1) for _ in left_towers]
    right_choices = [range(brick_count + 1) for _ in right_towers]
    for l_keep in itertools.product(*left_choices):
        l_sum = sum(sum(left_towers[i][:l_keep[i]]) for i in range(len(left_towers)))
        l_moves = sum(brick_count - k for k in l_keep)
        for r_keep in itertools.product(*right_choices):
            r_sum = sum(sum(right_towers[i][:r_keep[i]]) for i in range(len(right_towers)))
            if l_sum == r_sum:
                r_moves = sum(brick_count - k for k in r_keep)
                if l_moves + r_moves < best:
                    best = l_moves + r_moves
    return f"{best}\n"


def greedy_moves(text):
    brick_count, left_towers, right_towers = parse_case(text)
    left = [list(tower) for tower in left_towers]
    right = [list(tower) for tower in right_towers]
    left_sum = sum(sum(tower) for tower in left)
    right_sum = sum(sum(tower) for tower in right)
    moves = 0
    while left_sum != right_sum:
        current_gap = abs(left_sum - right_sum)
        best_choice = None
        best_gap = current_gap
        for index, tower in enumerate(left):
            if tower:
                new_gap = abs((left_sum - tower[-1]) - right_sum)
                if new_gap < best_gap:
                    best_gap = new_gap
                    best_choice = (0, index)
        for index, tower in enumerate(right):
            if tower:
                new_gap = abs(left_sum - (right_sum - tower[-1]))
                if new_gap < best_gap:
                    best_gap = new_gap
                    best_choice = (1, index)
        if best_choice is None:
            for index, tower in enumerate(left):
                if tower:
                    left_sum -= tower.pop()
                    moves += 1
                    break
            else:
                for index, tower in enumerate(right):
                    if tower:
                        right_sum -= tower.pop()
                        moves += 1
                        break
        else:
            arm, index = best_choice
            if arm == 0:
                left_sum -= left[index].pop()
            else:
                right_sum -= right[index].pop()
            moves += 1
    return moves


def format_case(brick_count, left_towers, right_towers):
    lines = [f"{brick_count} {len(left_towers)} {len(right_towers)}"]
    for tower in left_towers + right_towers:
        lines.append(" ".join(str(weight) for weight in tower))
    return "\n".join(lines) + "\n"


def self_check():
    sample = "2 2 2\n4 3\n-1 2\n7 3\n1 -2\n"
    assert oracle_solve(sample) == "2\n"
    assert brute_force(sample) == "2\n"
    assert oracle_solve("1 1 1\n5\n-5\n") == "2\n"
    assert brute_force("1 1 1\n5\n-5\n") == "2\n"
    assert oracle_solve("2 1 1\n3 -3\n0 0\n") == "0\n"
    assert brute_force("2 1 1\n3 -3\n0 0\n") == "0\n"
    assert oracle_solve("3 1 1\n10 -5 -5\n0 0 0\n") == "0\n"
    assert brute_force("3 1 1\n10 -5 -5\n0 0 0\n") == "0\n"


def make_random_case(rng, per_seed):
    mode = rng.randrange(5)
    if mode == 0:
        brick_count = rng.randint(10, 50)
        left_count = rng.randint(4, 25)
        right_count = rng.randint(4, 25)
        low, high = -50, 50
        step = 1
    elif mode == 1:
        brick_count = rng.randint(15, 50)
        left_count = rng.randint(5, 25)
        right_count = rng.randint(5, 25)
        low, high = -3, 3
        step = 1
    elif mode == 2:
        brick_count = rng.randint(12, 40)
        left_count = rng.randint(5, 20)
        right_count = rng.randint(5, 20)
        low, high = -25, 25
        step = 2
    elif mode == 3:
        brick_count = rng.randint(20, 50)
        left_count = rng.randint(5, 25)
        right_count = rng.randint(5, 25)
        low, high = -15, 15
        step = 1
    else:
        brick_count = rng.randint(1, 50)
        left_count = rng.randint(0, 25)
        right_count = rng.randint(0, 25)
        if left_count == 0 and right_count == 0:
            left_count = 1
        low, high = -50, 50
        step = 1

    def pick_weight():
        if mode == 2:
            return rng.randrange(low, high + 1) * step
        if mode == 4 and rng.random() < 0.4:
            return 0
        return rng.randint(low, high)

    left_towers = [[pick_weight() for _ in range(brick_count)] for _ in range(left_count)]
    right_towers = [[pick_weight() for _ in range(brick_count)] for _ in range(right_count)]
    return format_case(brick_count, left_towers, right_towers)


def make_exhaustive_cases():
    cases = []
    index = 0
    for b0 in (-2, 2):
        for b1 in (-1, 1):
            for r0 in (-2, 2):
                for r1 in (-1, 1):
                    cases.append((f"e{index:02d}", format_case(2, [[b0, b1]], [[r0, r1]])))
                    index += 1
    return cases


def build_suite():
    self_check()
    suite = Suite(
        "MGCSCLS",
        oracle_solve,
        ROOT,
        level=2,
        max_input_bytes=10009,
        max_output_bytes=5,
    )

    suite.sample("2 2 2\n4 3\n-1 2\n7 3\n1 -2\n")

    suite.add("02_tiny", "zero_all", "0 0 0\n")
    suite.add("02_tiny", "zero_bricks", "0 1 1\n\n\n")
    suite.add("02_tiny", "left_only_pos", format_case(1, [[5]], []))
    suite.add("02_tiny", "left_only_zero", format_case(1, [[0]], []))
    suite.add("02_tiny", "right_only_neg", format_case(1, [], [[-5]]))
    suite.add("02_tiny", "one_balanced_pos", format_case(1, [[5]], [[5]]))
    suite.add("02_tiny", "one_balanced_neg", format_case(1, [[-5]], [[-5]]))
    suite.add("02_tiny", "one_unbalanced", format_case(1, [[5]], [[3]]))
    suite.add("02_tiny", "one_opposite", format_case(1, [[-5]], [[5]]))
    suite.add("02_tiny", "one_zero_and_nonzero", format_case(1, [[0]], [[5]]))
    suite.add("02_tiny", "sample_flipped", format_case(2, [[7, 3], [1, -2]], [[4, 3], [-1, 2]]))

    suite.add("03_boundary", "n50_l1_p1_opp", format_case(50, [[50] * 50], [[-50] * 50]))
    suite.add("03_boundary", "n50_l1_p1_same_neg", format_case(50, [[-50] * 50], [[-50] * 50]))
    suite.add("03_boundary", "n50_l25_p0_zero", format_case(50, [[0] * 50 for _ in range(25)], []))
    suite.add("03_boundary", "n50_l0_p25_pos", format_case(50, [], [[50] * 50 for _ in range(25)]))
    suite.add(
        "03_boundary",
        "n50_l25_p1_asym",
        format_case(50, [[50] * 50 for _ in range(25)], [[50] * 50]),
    )
    suite.add(
        "03_boundary",
        "n50_l1_p25_asym",
        format_case(50, [[-50] * 50], [[50] * 50 for _ in range(25)]),
    )
    suite.add(
        "03_boundary",
        "n1_l25_p25_opp",
        format_case(1, [[-50] for _ in range(25)], [[50] for _ in range(25)]),
    )
    suite.add(
        "03_boundary",
        "n49_l24_p24_off1",
        format_case(
            49,
            [[(i + j) % 50 - 25 for i in range(49)] for j in range(24)],
            [[(i * 3 + j) % 50 - 25 for i in range(49)] for j in range(24)],
        ),
    )

    suite.add(
        "04_structured",
        "sorted_asc_desc",
        format_case(
            50,
            [[i - 25 for i in range(50)] for _ in range(10)],
            [[24 - i for i in range(50)] for _ in range(10)],
        ),
    )
    suite.add(
        "04_structured",
        "all_equal_pos_neg",
        format_case(20, [[7] * 20 for _ in range(8)], [[-7] * 20 for _ in range(8)]),
    )
    suite.add(
        "04_structured",
        "all_zero_max",
        format_case(50, [[0] * 50 for _ in range(25)], [[0] * 50 for _ in range(25)]),
    )
    suite.add(
        "04_structured",
        "alternating_50",
        format_case(
            50,
            [[50 if i % 2 == 0 else -50 for i in range(50)] for _ in range(12)],
            [[-50 if i % 2 == 0 else 50 for i in range(50)] for _ in range(12)],
        ),
    )
    suite.add(
        "04_structured",
        "dup_prefix_cancel",
        format_case(
            30,
            [[10, -10, 5, -5, 1, -1] * 5 for _ in range(10)],
            [[3, -3, 7, -7, 2, -2] * 5 for _ in range(10)],
        ),
    )
    suite.add(
        "04_structured",
        "clustered_halves",
        format_case(
            40,
            [[-50] * 20 + [50] * 20 for _ in range(15)],
            [[50] * 20 + [-50] * 20 for _ in range(15)],
        ),
    )

    suite.add(
        "05_adversarial",
        "coprime_max_span",
        format_case(
            50,
            [[49] + [50] * 49 for _ in range(25)],
            [[49] + [50] * 49 for _ in range(25)],
        ),
    )
    suite.add(
        "05_adversarial",
        "coprime_opp_max_span",
        format_case(
            50,
            [[49] + [50] * 49 for _ in range(25)],
            [[-49] + [-50] * 49 for _ in range(25)],
        ),
    )
    suite.add(
        "05_adversarial",
        "coprime_shifted_match",
        format_case(
            50,
            [[49] + [50] * 49 for _ in range(24)] + [[1] + [50] * 49],
            [[48] + [50] * 49 for _ in range(25)],
        ),
    )
    suite.add(
        "05_adversarial",
        "alternating_coprime",
        format_case(
            50,
            [[49 if i % 2 == 0 else -48 for i in range(50)] for _ in range(25)],
            [[-50 if i % 2 == 0 else 47 for i in range(50)] for _ in range(25)],
        ),
    )

    suite.random_cases(make_random_case, seeds=32, per_seed=200)
    suite.exhaustive_cases(make_exhaustive_cases)

    suite.add(
        "08_max_input",
        "all_neg50_exact_max",
        format_case(50, [[-50] * 50 for _ in range(25)], [[-50] * 50 for _ in range(25)]),
    )
    suite.add(
        "08_max_input",
        "coprime_neg_heavy",
        format_case(
            50,
            [[-50 if (i + j) % 13 else -49 for i in range(50)] for j in range(25)],
            [[-50 if (i * 2 + j) % 11 else -47 for i in range(50)] for j in range(25)],
        ),
    )

    suite.add(
        "09_max_output",
        "ans_2500_gcd50",
        format_case(50, [[50] * 50 for _ in range(25)], [[-50] * 50 for _ in range(25)]),
    )
    suite.add(
        "09_max_output",
        "ans_2500_coprime",
        format_case(
            50,
            [[50 if i != 0 else 49 for i in range(50)] for _ in range(25)],
            [[-50 if i != 1 else -49 for i in range(50)] for _ in range(25)],
        ),
    )

    suite.add(
        "10_format",
        "blank_lines_and_spaces",
        "  2   2   2  \n\n  4   3  \n\n -1   2 \n\n  7 3   \n  1  -2  \n\n",
    )

    suite.add(
        "11_state",
        "identical_tower_dedup",
        format_case(
            12,
            [[1, -1, 2, -2, 3, -3, 1, -1, 2, -2, 3, -3] for _ in range(12)],
            [[1, -1, 2, -2, 3, -3, 1, -1, 2, -2, 3, -3] for _ in range(11)] + [[4, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]],
        ),
    )
    suite.add(
        "11_state",
        "mixed_zero_and_span_towers",
        format_case(
            10,
            [[0] * 10, [50] * 10, [0] * 10, [-50] * 10, [0] * 10],
            [[0] * 10, [25] * 10, [0] * 10, [25] * 10, [0] * 10],
        ),
    )

    suite.add(
        "12_numeric",
        "max_pos_balance",
        format_case(50, [[50] * 50 for _ in range(25)], [[50] * 50 for _ in range(25)]),
    )
    suite.add(
        "12_numeric",
        "neg_pos_extremes_cancel",
        format_case(
            50,
            [[-50] * 25 + [50] * 25 for _ in range(25)],
            [[50] * 25 + [-50] * 25 for _ in range(25)],
        ),
    )
    suite.add(
        "12_numeric",
        "single_cancel_neg50",
        format_case(2, [[-50, 50]], [[0, 0]]),
    )
    suite.add(
        "12_numeric",
        "extreme_bridge_zero",
        format_case(
            50,
            [[-50] * 50 for _ in range(24)] + [[50] * 50],
            [[-50] * 50 for _ in range(23)] + [[0] * 50],
        ),
    )

    suite.add(
        "13_long_run",
        "coprime_distinct_mid",
        format_case(
            50,
            [[48 if i == 0 else (49 if i == j else 50) for i in range(50)] for j in range(25)],
            [[47 if i == 0 else (49 if i == (j + 12) % 50 else 50) for i in range(50)] for j in range(25)],
        ),
    )
    rng_long = random.Random(20261301)
    suite.add(
        "13_long_run",
        "coprime_near_max_random",
        format_case(
            50,
            [[rng_long.randint(46, 50) for _ in range(50)] for _ in range(25)],
            [[rng_long.randint(46, 50) for _ in range(50)] for _ in range(25)],
        ),
    )

    suite.add(
        "14_extreme",
        "max_all_coprime_2500",
        format_case(
            50,
            [[-49 if i == j else -50 for i in range(50)] for j in range(25)],
            [[49 if i == (49 - j) else 50 for i in range(50)] for j in range(25)],
        ),
    )

    envelope_text = (
        "\t+002\t002  +2 \r\n"
        "\r\n"
        " +04\t+03   \r\n"
        " -01\t 002\r\n"
        "  007\t+003\r\n"
        " +01\t-002"
    )
    suite.add("15_envelope", "crlf_tabs_leading_zeros_no_eof_nl", envelope_text, expected="2\n", raw=True)

    suite.skip(
        "16_recursion",
        "MGCSCLS is a bounded iterative prefix-sum DP over at most 50 towers of 50 bricks with no graph, tree, or recursive structure.",
    )

    suite.add(
        "17_memory",
        "max_dp_table_span",
        format_case(
            50,
            [[50] * 49 + [49] for _ in range(25)],
            [[50] * 49 + [49] for _ in range(25)],
        ),
    )

    suite.skip(
        "18_precision",
        "All brick weights and move counts are exact integers in [-50, 50] and [0, 2500] with no floating-point arithmetic or rounding.",
    )

    suite.skip(
        "19_collision",
        "The solution indexes flat integer DP arrays directly by shifted prefix sum and uses no hash table, map, or hash-based container.",
    )

    trap_case = format_case(
        3,
        [[8, -9, -12], [11, -4, -5]],
        [[-5, -8, 11], [-9, 9, 11]],
    )
    assert greedy_moves(trap_case) > int(oracle_solve(trap_case).strip()), "greedy trap did not trap"
    assert brute_force(trap_case) == oracle_solve(trap_case), "oracle mismatch on trap 1"
    suite.add("20_heuristic_trap", "hidden_negative_trap", trap_case)

    trap_case_two = format_case(
        3,
        [[-10, 5, -3], [8, 7, -1]],
        [[6, -6, 10], [-10, -11, 9]],
    )
    assert greedy_moves(trap_case_two) > int(oracle_solve(trap_case_two).strip()), "greedy trap 2 did not trap"
    assert brute_force(trap_case_two) == oracle_solve(trap_case_two), "oracle mismatch on trap 2"
    suite.add("20_heuristic_trap", "double_tower_greedy_trap", trap_case_two)

    return suite


if __name__ == "__main__":
    report = build_suite().write()
    print(f"wrote {report['case_count']} cases")
