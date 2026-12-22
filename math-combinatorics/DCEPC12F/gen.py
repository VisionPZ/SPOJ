#!/usr/bin/env python3
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT.parents[1] / "skills" / "spoj" / "tools"
sys.path.insert(0, str(TOOLS))
from spoj_hardcases import Suite


def bfs_parity(start, end, jump_a, jump_g, jump_v, max_half=7):
    target_a = end[0] - start[0]
    target_g = end[1] - start[1]
    target_v = end[2] - start[2]
    even_moves = list({(jump_a[idx], jump_g[idx], jump_v[idx]) for idx in range(0, len(jump_a), 2)})
    odd_moves = list({(jump_a[idx], jump_g[idx], jump_v[idx]) for idx in range(1, len(jump_a), 2)})
    even_cur = {(0, 0, 0)}
    odd_cur = {(0, 0, 0)}
    for half in range(max_half + 1):
        for coord_a, coord_g, coord_v in even_cur:
            if (target_a - coord_a, target_g - coord_g, target_v - coord_v) in odd_cur:
                return half * 2
        if half == max_half:
            break
        even_next = {
            (coord_a + step_a, coord_g + step_g, coord_v + step_v)
            for coord_a, coord_g, coord_v in even_cur
            for step_a, step_g, step_v in even_moves
        }
        odd_next = {
            (coord_a + step_a, coord_g + step_g, coord_v + step_v)
            for coord_a, coord_g, coord_v in odd_cur
            for step_a, step_g, step_v in odd_moves
        }
        if len(even_next) > 200000 or len(odd_next) > 200000:
            return None
        for coord_a, coord_g, coord_v in even_next:
            if (target_a - coord_a, target_g - coord_g, target_v - coord_v) in odd_cur:
                return half * 2 + 1
        for coord_a, coord_g, coord_v in odd_next:
            if (target_a - coord_a, target_g - coord_g, target_v - coord_v) in even_cur:
                return half * 2 + 1
        even_cur = even_next
        odd_cur = odd_next
    return None


def run_milp_for_diff(matrix, matrix_int, costs, integrality, target_a, target_g, target_v, diff, best, time_limit):
    count = matrix.shape[1]
    if best is None:
        bounds = Bounds(np.zeros(count), np.full(count, np.inf))
        rhs = np.array([target_a, target_g, target_v, diff], dtype=float)
        constraints = LinearConstraint(matrix, rhs, rhs)
    else:
        limit = float(best - 1)
        if limit < 0:
            return ("infeas", None)
        bounds = Bounds(np.zeros(count), np.full(count, limit))
        aug = np.vstack([matrix, np.ones((1, count), dtype=float)])
        lb = np.array([target_a, target_g, target_v, diff, 0.0], dtype=float)
        ub = np.array([target_a, target_g, target_v, diff, limit], dtype=float)
        constraints = LinearConstraint(aug, lb, ub)
    result = milp(
        c=costs,
        integrality=integrality,
        bounds=bounds,
        constraints=constraints,
        options={"mip_rel_gap": 0.0, "time_limit": time_limit},
    )
    if result.status == 0 and result.success:
        vector = np.rint(result.x).astype(int)
        rhs_int = np.array([target_a, target_g, target_v, diff], dtype=int)
        if not (np.all(vector >= 0) and np.all(matrix_int @ vector == rhs_int)):
            raise RuntimeError("MILP returned non-exact integer vector")
        return ("opt", int(vector.sum()))
    if result.status == 2:
        return ("infeas", None)
    if result.status == 1:
        return ("timeout", None)
    raise RuntimeError(f"MILP failed with status {result.status}: {result.message}")


def solve_one(start, end, jump_a, jump_g, jump_v):
    target_a = end[0] - start[0]
    target_g = end[1] - start[1]
    target_v = end[2] - start[2]
    if target_a == 0 and target_g == 0 and target_v == 0:
        return 0
    count = len(jump_a)
    matrix = np.array(
        [
            jump_a,
            jump_g,
            jump_v,
            [1 if idx % 2 == 0 else -1 for idx in range(count)],
        ],
        dtype=float,
    )
    matrix_int = matrix.astype(int)
    costs = np.ones(count, dtype=float)
    integrality = np.ones(count, dtype=int)
    best = None
    timed_out_diffs = []
    for diff in (-1, 0, 1):
        status, moves = run_milp_for_diff(
            matrix, matrix_int, costs, integrality, target_a, target_g, target_v, diff, best, 0.8
        )
        if status == "opt":
            if best is None or moves < best:
                best = moves
        elif status == "timeout":
            timed_out_diffs.append(diff)
    if timed_out_diffs:
        if best is None:
            bfs_ans = bfs_parity(start, end, jump_a, jump_g, jump_v, max_half=5)
            if bfs_ans is not None:
                return bfs_ans
        for diff in timed_out_diffs:
            status, moves = run_milp_for_diff(
                matrix, matrix_int, costs, integrality, target_a, target_g, target_v, diff, best, 20.0
            )
            if status == "opt":
                if best is None or moves < best:
                    best = moves
            elif status == "timeout":
                raise RuntimeError(f"MILP timed out on diff={diff} best={best} n={count}")
    return -1 if best is None else best


def oracle(text):
    tokens = [int(tok) for tok in text.split()]
    cursor = 0
    case_count = tokens[cursor]
    cursor += 1
    lines = []
    for _ in range(case_count):
        start = tuple(tokens[cursor:cursor + 3])
        cursor += 3
        end = tuple(tokens[cursor:cursor + 3])
        cursor += 3
        jump_count = tokens[cursor]
        cursor += 1
        jump_a = tokens[cursor:cursor + jump_count]
        cursor += jump_count
        jump_g = tokens[cursor:cursor + jump_count]
        cursor += jump_count
        jump_v = tokens[cursor:cursor + jump_count]
        cursor += jump_count
        lines.append(str(solve_one(start, end, jump_a, jump_g, jump_v)))
    return "\n".join(lines) + "\n"


def format_case(start, end, jump_a, jump_g, jump_v):
    return "\n".join(
        [
            f"{start[0]} {start[1]} {start[2]}",
            f"{end[0]} {end[1]} {end[2]}",
            str(len(jump_a)),
            " ".join(str(val) for val in jump_a),
            " ".join(str(val) for val in jump_g),
            " ".join(str(val) for val in jump_v),
        ]
    )


def pack(cases):
    return f"{len(cases)}\n" + "\n".join(format_case(*item) for item in cases) + "\n"


def verify_oracle_constants():
    sample = ((1, 2, 3), (2, 3, 5), [1, 3], [1, 2], [2, 1])
    assert solve_one(*sample) == 1
    assert solve_one((5, -5, 10), (5, -5, 10), [1, 2], [3, 4], [5, 6]) == 0
    trap = ((0, 0, 0), (0, 0, 100), [1, 0, -10, 0, 0], [0, 0, 1, 0, -10], [0, 0, 0, 0, 1])
    assert solve_one(*trap) == 22199
    assert solve_one((0, 0, 0), (10, 0, 0), [5], [0], [0]) == -1


def random_case(rng, min_n=1, max_n=20, coord_lo=-50, coord_hi=50, jump_lo=-10, jump_hi=10):
    start = tuple(rng.randint(coord_lo, coord_hi) for _ in range(3))
    end = tuple(rng.randint(coord_lo, coord_hi) for _ in range(3))
    jump_count = rng.randint(min_n, max_n)
    jump_a = [rng.randint(jump_lo, jump_hi) for _ in range(jump_count)]
    jump_g = [rng.randint(jump_lo, jump_hi) for _ in range(jump_count)]
    jump_v = [rng.randint(jump_lo, jump_hi) for _ in range(jump_count)]
    return (start, end, jump_a, jump_g, jump_v)


def main():
    verify_oracle_constants()
    trap_3d = ((0, 0, 0), (0, 0, 100), [1, 0, -10, 0, 0], [0, 0, 1, 0, -10], [0, 0, 0, 0, 1])
    trap_2d = ((0, 0, 0), (-100, 0, 0), [10, 0, -9], [9, 0, -8], [0, 0, 0])
    hadamard_case = (
        (-50, -50, -50),
        (50, 50, 50),
        [-10, 10, -10, -10, 10, -10, 10, -10, 10, 10, -10, -10, 10, 10, -10, -10, 10, -10, 10, -10],
        [10, 10, -10, 10, -10, -10, 10, 10, 10, -10, 10, 10, -10, -10, 10, -10, 10, 10, -10, 10],
        [-10, -10, -10, 10, 10, 10, -10, -10, -10, 10, 10, -10, 10, 10, -10, 10, -10, -10, 10, 10],
    )
    hard_r309 = (
        (-38, -27, -24),
        (18, -45, 33),
        [8, -7, -7, 8, 7, 9, -10, -4, -2, 1, -3, -10, 5, -2, 3, -2, 9, -8, -7, -2],
        [-3, -6, -2, -4, -9, 10, -5, -4, -9, -7, 7, 5, -5, -10, 5, 9, -5, -4, 6, -7],
        [3, -5, 5, 8, 6, -6, -1, 4, 1, -7, 7, -4, 9, -9, 7, 10, 0, 8, -3, -1],
    )
    hard_r403 = (
        (32, 5, 35),
        (-40, 32, -45),
        [8, -2, 1, -10, 6, -9, -1, 8, -7, 3, 2, -6, 10, -4, 5, -8, 9, 4, -5],
        [-3, 7, -8, 2, -5, 6, 9, -1, 4, -10, 3, 8, -6, 5, -2, 7, -4, 1, 6],
        [5, -9, 4, 6, -2, -7, 8, 3, -10, 1, -5, 9, 2, -8, 7, -4, 6, -3, 10],
    )
    hard_139 = (
        (-6, 50, 47),
        (47, -25, 45),
        [10, 3, -4, 0, -1, 8, -5, 3, -1, -9, 6],
        [7, 2, -5, -7, 0, -1, 5, 5, -7, -6, 10],
        [5, -1, 2, -6, -6, -7, -9, -5, -6, 9, 6],
    )
    hard_152 = (
        (48, -30, -45),
        (-26, -47, -34),
        [-3, -6, 0, 5, -9, 6, 4, -1, -10, 5, -2, -10, 4, 7, 5],
        [-5, 6, -6, 7, 0, 4, -6, -4, 8, 5, -4, -3, -8, -6, -8],
        [9, 2, -10, -8, -4, -2, -10, -1, 1, 5, 2, 1, 3, 6, 6],
    )
    hard_455 = (
        (-13, 11, -12),
        (-10, -26, -17),
        [-1, 0, -6, -6, -5, 8, 5, 8, 7, -6, 8, 6],
        [2, 3, -7, 3, 3, -3, -2, 0, 3, 4, 6, 4],
        [-6, -9, 8, -8, -7, 5, 3, -4, -3, 3, 7, -6],
    )
    hard_472 = (
        (3, 28, 3),
        (-31, -23, 28),
        [9, 5, -9, -2, 0, -6, -3, 0, -4, 9, -6, -6, -1],
        [6, -4, -6, 10, -8, -2, -3, -6, 0, 6, 7, 6, -5],
        [-1, -4, -6, -2, -8, 8, -6, -4, -2, 7, 7, 2, -9],
    )

    max_input_case = ((-50, -50, -50), (-50, -50, -50), [-10] * 20, [-10] * 20, [-10] * 20)
    max_input_text = pack([max_input_case] * 5)
    max_output_text = pack([trap_3d] * 5)
    max_input_bytes = len(max_input_text.encode("utf-8"))
    max_output_bytes = len(oracle(max_output_text).encode("utf-8"))

    suite = Suite(
        "DCEPC12F",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=max_input_bytes,
        max_output_bytes=max_output_bytes,
    )

    suite.sample("1\n1 2 3\n2 3 5\n2\n1 3\n1 2\n2 1\n")

    suite.add("02_tiny", "same_pos", pack([((0, 0, 0), (0, 0, 0), [1], [1], [1])]))
    suite.add("02_tiny", "n1_hit", pack([((0, 0, 0), (5, -5, 10), [5], [-5], [10])]))
    suite.add("02_tiny", "n1_miss_two_steps", pack([((0, 0, 0), (10, -10, 20), [5], [-5], [10])]))
    suite.add("02_tiny", "all_zero_miss", pack([((0, 0, 0), (1, 0, 0), [0, 0, 0], [0, 0, 0], [0, 0, 0])]))
    suite.add("02_tiny", "odd_first_only", pack([((0, 0, 0), (3, -2, 1), [0, 3], [0, -2], [0, 1])]))

    suite.add("03_boundary", "neg50_to_pos50", pack([((-50, -50, -50), (50, 50, 50), [10, 10], [10, 10], [10, 10])]))
    suite.add("03_boundary", "pos50_to_neg50", pack([((50, 50, 50), (-50, -50, -50), [-10, -10], [-10, -10], [-10, -10])]))
    suite.add("03_boundary", "parity_blocked", pack([((0, 0, 0), (20, 0, 0), [10, 0], [0, 1], [0, 0])]))
    suite.add("03_boundary", "n20_single_match", pack([((-50, 50, -50), (-40, 40, -40), [0] * 19 + [10], [0] * 19 + [-10], [0] * 19 + [10])]))

    suite.add("04_structured", "sorted_jumps", pack([((0, 0, 0), (30, 30, 30), list(range(-9, 11)), list(range(-9, 11)), list(range(-9, 11)))]))
    suite.add("04_structured", "reversed_jumps", pack([((0, 0, 0), (30, 30, 30), list(range(10, -10, -1)), list(range(10, -10, -1)), list(range(10, -10, -1)))]))
    suite.add("04_structured", "all_equal_jumps", pack([((0, 0, 0), (10, 20, 30), [1] * 20, [2] * 20, [3] * 20)]))
    suite.add("04_structured", "alternating_signs", pack([((0, 0, 0), (1, -1, 1), [1 if i % 2 == 0 else -1 for i in range(20)], [-1 if i % 2 == 0 else 1 for i in range(20)], [1 if i % 2 == 0 else -1 for i in range(20)])]))

    suite.add("05_adversarial", "unimodular_3d", pack([trap_3d]))
    suite.add("05_adversarial", "unimodular_2d", pack([trap_2d]))
    suite.add("05_adversarial", "hadamard_det16000", pack([hadamard_case]))
    suite.add("05_adversarial", "loose_lp_12", pack([hard_r309]))
    suite.add("05_adversarial", "loose_lp_18", pack([hard_r403]))
    suite.add("05_adversarial", "bnb_tight_batch", pack([hard_139, hard_152, hard_455, hard_472]))

    def make_random(rng, per_seed):
        count = 5 if per_seed >= 5 else per_seed
        items = []
        for idx in range(count):
            if idx < 3:
                items.append(random_case(rng, min_n=1, max_n=6, coord_lo=-30, coord_hi=30, jump_lo=-10, jump_hi=10))
            elif idx == 3:
                items.append(random_case(rng, min_n=2, max_n=8, coord_lo=-40, coord_hi=40, jump_lo=-10, jump_hi=10))
            else:
                items.append(random_case(rng, min_n=1, max_n=6, coord_lo=-50, coord_hi=50, jump_lo=-10, jump_hi=10))
        return pack(items)

    suite.random_cases(make_random, seeds=32, per_seed=5)

    for idx in range(6):
        dx = idx - 2
        suite.add(
            "07_exhaustive",
            f"dx_{idx}",
            pack([((0, 0, 0), (dx, 1, 0), [1, -1], [0, 1], [0, 0])]),
        )

    suite.add("08_max_input", "max_bytes", max_input_text)
    suite.add("09_max_output", "max_bytes", max_output_text)

    suite.add("10_format", "blank_lines", "2\n\n1 2 3\n2 3 5\n2\n1 3\n1 2\n2 1\n\n\n0 0 0\n0 0 0\n1\n0\n0\n0\n")
    suite.add("10_format", "crlf_spaces", "1\r\n  1   2   3  \r\n 2  3  5 \r\n 2 \r\n 1  3 \r\n 1  2 \r\n 2  1 \r\n", raw=True, expected="1\n")

    suite.add("11_state", "repeated_same", pack([trap_2d, trap_2d, trap_2d, trap_2d, trap_2d]))
    suite.add("11_state", "mixed_zero_fail_ok", pack([
        ((5, 5, 5), (5, 5, 5), [1, 2], [3, 4], [5, 6]),
        ((0, 0, 0), (1, 0, 0), [0, 0], [0, 0], [0, 0]),
        ((1, 2, 3), (2, 3, 5), [1, 3], [1, 2], [2, 1]),
        trap_3d,
        ((0, 0, 0), (10, -10, 20), [5], [-5], [10]),
    ]))

    suite.add("12_numeric", "neg100_delta", pack([((50, 50, 50), (-50, -50, -50), [-10, -5, -10, -5], [-10, -5, -10, -5], [-10, -5, -10, -5])]))
    suite.add("12_numeric", "gcd_infeasible", pack([((0, 0, 0), (1, 2, 3), [2, 4, 6, 8], [2, 4, 6, 8], [2, 4, 6, 8])]))

    suite.add("13_long_run", "five_hard_lp", pack([hard_r309, hard_r403, hard_139, hard_455, hard_472]))
    suite.add("13_long_run", "five_high_moves", pack([
        trap_3d,
        ((0, 0, 0), (0, 0, 99), [1, 0, -10, 0, 0], [0, 0, 1, 0, -10], [0, 0, 0, 0, 1]),
        ((0, 0, 0), (0, 0, 98), [1, 0, -10, 0, 0], [0, 0, 1, 0, -10], [0, 0, 0, 0, 1]),
        trap_2d,
        ((0, 0, 0), (-99, 0, 0), [10, 0, -9], [9, 0, -8], [0, 0, 0]),
    ]))

    suite.add("14_extreme", "combined_maxima", pack([
        hadamard_case,
        hard_r309,
        ((-50, 50, -50), (50, -50, 50), [-10, 10] * 10, [10, -10] * 10, [-10, 9] * 10),
        ((-50, -50, 50), (50, 50, -50), [1, 0, -10, 0, 0] * 4, [0, 0, 1, 0, -10] * 4, [0, 0, 0, 0, 1] * 4),
        ((50, -50, 50), (-50, 50, -50), [9, -10, 8, -9] * 5, [-9, 10, -7, 8] * 5, [10, -10, 9, -8] * 5),
    ]))

    suite.add("15_envelope", "no_trailing_nl", "1\n1 2 3\n2 3 5\n2\n1 3\n1 2\n2 1", raw=True, expected="1\n")
    suite.add("15_envelope", "tabs_leading_zeros", "001\t\r\n+1\t002\t03\r\n02\t003\t005\r\n02\t\r\n01\t03\r\n01\t02\r\n02\t01", raw=True, expected="1\n")

    suite.skip(
        "16_recursion",
        "Iterative state solver uses no recursion and input specifies at most twenty jumps per case.",
    )
    suite.add("17_memory", "full_group_and_mitm", pack([hadamard_case, hard_r309, hard_152, hard_139, trap_3d]))
    suite.skip(
        "18_precision",
        "All coordinates, jumps, and move counts are exact integers with no floating-point input or output.",
    )
    suite.add("19_collision", "duplicate_vectors", pack([
        ((0, 0, 0), (3, 6, 9), [1, 1, 1, 1, 2, 2, 2, 2, -1, -1] * 2, [2, 2, 2, 2, 4, 4, 4, 4, -2, -2] * 2, [3, 3, 3, 3, 6, 6, 6, 6, -3, -3] * 2),
        ((0, 0, 0), (5, 5, 5), [1, -1, 1, -1, 2, -2, 2, -2, 0, 0] * 2, [1, -1, 1, -1, 2, -2, 2, -2, 0, 0] * 2, [1, -1, 1, -1, 2, -2, 2, -2, 0, 0] * 2),
    ]))
    suite.add("20_heuristic_trap", "greedy_overshoot_trap", pack([trap_3d, trap_2d, hard_152]))

    suite.write()


if __name__ == "__main__":
    main()
