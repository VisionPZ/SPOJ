#!/usr/bin/env python3
import itertools
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_N = 15
MAX_VAL = 1000000000
MAX_INPUT_BYTES = len("15\n") + len(" ".join(str(MAX_VAL - 14 + i) for i in range(MAX_N)) + "\n") + len(" ".join([str(MAX_VAL)] * MAX_N) + "\n")
MAX_OUTPUT_BYTES = len(f"{2 * MAX_VAL}\n")


def eval_order(waiter, order):
    prev = 0
    best = 0
    for w, t in zip(waiter, order):
        arr = w + t
        if arr < prev:
            arr = prev
        idle = arr - prev
        if idle > best:
            best = idle
        prev = arr
    return best


def brute_solve(waiter, prep):
    best = None
    for order in set(itertools.permutations(prep)):
        val = eval_order(waiter, order)
        if best is None or val < best:
            best = val
    return best


def dp_can(waiter, prep_sorted, limit_idle):
    n = len(waiter)
    full = (1 << n) - 1
    states = {0: 0}
    for slot in range(n):
        order_time = waiter[slot]
        nxt = {}
        for mask, cur_arr in states.items():
            max_finish = cur_arr + limit_idle
            for dish in range(n):
                finish = order_time + prep_sorted[dish]
                if finish > max_finish:
                    break
                bit = 1 << dish
                if mask & bit:
                    continue
                next_mask = mask | bit
                if next_mask == full:
                    return True
                arr = cur_arr if cur_arr > finish else finish
                prev_best = nxt.get(next_mask, -1)
                if arr > prev_best:
                    nxt[next_mask] = arr
        if not nxt:
            return False
        states = nxt
    return full in states


def dp_solve(waiter, prep):
    prep_sorted = sorted(prep)
    lo = waiter[0] + prep_sorted[0]
    hi = waiter[-1] + prep_sorted[-1]
    while lo < hi:
        mid = lo + (hi - lo) // 2
        if dp_can(waiter, prep_sorted, mid):
            hi = mid
        else:
            lo = mid + 1
    return lo


def solve_case(waiter, prep):
    assert 1 <= len(waiter) <= MAX_N
    assert len(waiter) == len(prep)
    assert all(1 <= w <= MAX_VAL for w in waiter)
    assert all(waiter[i] < waiter[i + 1] for i in range(len(waiter) - 1))
    assert all(1 <= t <= MAX_VAL for t in prep)
    if len(waiter) <= 7:
        return brute_solve(waiter, prep)
    return dp_solve(waiter, prep)


def greedy_largest_feasible(waiter, prep, limit_idle):
    remaining = sorted(prep)
    prev = 0
    for w in waiter:
        limit = prev + limit_idle
        pick = -1
        for i in range(len(remaining) - 1, -1, -1):
            if w + remaining[i] <= limit:
                pick = i
                break
        if pick < 0:
            return False
        t = remaining.pop(pick)
        arr = w + t
        if arr > prev:
            prev = arr
    return True


def oracle(text):
    tokens = text.split()
    n = int(tokens[0])
    assert len(tokens) == 1 + 2 * n
    waiter = [int(tokens[1 + i]) for i in range(n)]
    prep = [int(tokens[1 + n + i]) for i in range(n)]
    return f"{solve_case(waiter, prep)}\n"


def fmt(waiter, prep):
    return (
        f"{len(waiter)}\n"
        + " ".join(str(x) for x in waiter)
        + "\n"
        + " ".join(str(x) for x in prep)
        + "\n"
    )


def run_self_checks():
    assert brute_solve([1, 5, 6], [4, 2, 3]) == 4
    assert dp_solve([1, 5, 6], [4, 2, 3]) == 4
    assert not greedy_largest_feasible([6, 13, 17], [1, 3, 11], 12)
    assert dp_solve([6, 13, 17], [1, 3, 11]) == 12
    assert brute_solve([6, 13, 17], [1, 3, 11]) == 12
    assert not greedy_largest_feasible([5, 10, 13, 18], [5, 13, 2, 4], 11)
    assert dp_solve([5, 10, 13, 18], [5, 13, 2, 4]) == 11
    assert brute_solve([5, 10, 13, 18], [5, 13, 2, 4]) == 11

    rng = random.Random(123456)
    for _ in range(120):
        n = rng.randint(1, 6)
        w = sorted(rng.sample(range(1, 60), n))
        t = [rng.randint(1, 60) for _ in range(n)]
        assert brute_solve(w, t) == dp_solve(w, t)


def make_strict_waiters(rng, n, lo, hi):
    return sorted(rng.sample(range(lo, hi + 1), n))


def make_random_block(rng, per_seed):
    mode = rng.randrange(8)
    if mode == 0:
        n = rng.randint(1, 7)
        waiter = make_strict_waiters(rng, n, 1, 50)
        prep = [rng.randint(1, 50) for _ in range(n)]
    elif mode == 1:
        n = rng.randint(8, 12)
        waiter = make_strict_waiters(rng, n, 1, 1000)
        prep = [rng.randint(1, 1000) for _ in range(n)]
    elif mode == 2:
        n = MAX_N
        waiter = make_strict_waiters(rng, n, 1, MAX_VAL)
        prep = [rng.randint(1, MAX_VAL) for _ in range(n)]
    elif mode == 3:
        n = MAX_N
        base = rng.randint(1, MAX_VAL - 200)
        waiter = make_strict_waiters(rng, n, base, base + 200)
        prep = [rng.randint(1, 200) for _ in range(n)]
    elif mode == 4:
        n = MAX_N
        left = make_strict_waiters(rng, 7, 1, 100)
        right = make_strict_waiters(rng, 8, MAX_VAL - 100, MAX_VAL)
        waiter = left + right
        prep = [rng.randint(1, MAX_VAL) for _ in range(n)]
    elif mode == 5:
        n = MAX_N
        waiter = make_strict_waiters(rng, n, 1, 100000)
        prep = [rng.choice([rng.randint(1, 50), rng.randint(MAX_VAL - 50, MAX_VAL)]) for _ in range(n)]
    elif mode == 6:
        n = MAX_N
        start = rng.randint(1, 500)
        step = rng.randint(1, 100000)
        waiter = [start + i * step for i in range(n)]
        prep = [rng.randint(1, step * 5) for _ in range(n)]
    else:
        n = rng.randint(10, MAX_N)
        waiter = make_strict_waiters(rng, n, 1, MAX_VAL)
        pool = [rng.randint(1, MAX_VAL) for _ in range(rng.randint(2, 5))]
        prep = [rng.choice(pool) for _ in range(n)]
    return fmt(waiter, prep)


def main():
    run_self_checks()
    suite = Suite(
        "RDINNER",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("3\n1 5 6\n4 2 3\n")

    suite.add("02_tiny", "n1_min", fmt([1], [1]))
    suite.add("02_tiny", "n1_max", fmt([MAX_VAL], [MAX_VAL]))
    suite.add("02_tiny", "n2_equal_t", fmt([1, 2], [5, 5]))
    suite.add("02_tiny", "n2_hold_up", fmt([1, 2], [10, 1]))
    suite.add("02_tiny", "n2_swap_better", fmt([1, 4], [5, 2]))

    suite.add("03_boundary", "n15_all_min", fmt(list(range(1, 16)), [1] * 15))
    suite.add("03_boundary", "n15_min_w_max_t", fmt(list(range(1, 16)), [MAX_VAL] * 15))
    suite.add("03_boundary", "n15_max_w_min_t", fmt([MAX_VAL - 14 + i for i in range(15)], [1] * 15))
    suite.add(
        "03_boundary",
        "n15_max_w_spread_t",
        fmt([MAX_VAL - 14 + i for i in range(15)], [MAX_VAL - 14 + i for i in range(15)]),
    )
    suite.add(
        "03_boundary",
        "n15_wide_waiter_span",
        fmt([1] + [i * 70000000 for i in range(1, 14)] + [MAX_VAL], [1] + [MAX_VAL] * 14),
    )

    suite.add("04_structured", "sorted_t", fmt([i * 10 for i in range(1, 16)], [i * 7 for i in range(1, 16)]))
    suite.add("04_structured", "reverse_t", fmt([i * 10 for i in range(1, 16)], [i * 7 for i in range(15, 0, -1)]))
    suite.add("04_structured", "all_equal_t", fmt([i * 13 for i in range(1, 16)], [50] * 15))
    suite.add(
        "04_structured",
        "duplicate_blocks",
        fmt([1, 2, 4, 8, 12, 16, 20, 25, 30, 35, 42, 49, 56, 63, 70], [10] * 5 + [30] * 5 + [60] * 5),
    )
    suite.add(
        "04_structured",
        "alternating_t",
        fmt(list(range(1, 30, 2)), [100 if i % 2 == 0 else 2 for i in range(15)]),
    )
    suite.add(
        "04_structured",
        "geometric_w",
        fmt([1 << i for i in range(15)], [1 << i for i in range(15)]),
    )
    suite.add(
        "04_structured",
        "arithmetic_w_big_t",
        fmt([1000000 + i * 50000000 for i in range(15)], [100000000 + i * 60000000 for i in range(15)]),
    )

    suite.add(
        "05_adversarial",
        "one_huge_t",
        fmt([i * 100 for i in range(1, 16)], [1] * 14 + [MAX_VAL]),
    )
    suite.add(
        "05_adversarial",
        "fourteen_huge_t",
        fmt([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15], [1] + [MAX_VAL] * 14),
    )
    suite.add(
        "05_adversarial",
        "big_gap_middle",
        fmt([1, 2, 3, 4, 5, 6, 7, 500000000, 500000001, 500000002, 500000003, 500000004, 500000005, 500000006, 500000007], [100000000 * (i + 1) // 2 for i in range(15)]),
    )
    suite.add(
        "05_adversarial",
        "stair_step_exact",
        fmt([1, 3, 6, 10, 15, 21, 28, 36, 45, 55, 66, 78, 91, 105, 120], [10, 12, 14, 16, 18, 20, 22, 24, 26, 28, 30, 32, 34, 36, 38]),
    )
    suite.add(
        "05_adversarial",
        "odd_large_answer",
        fmt([100000000 + i * 31415927 for i in range(15)], [99999989 - i * 1234567 for i in range(15)]),
    )
    suite.add(
        "05_adversarial",
        "tight_hold_up_chain",
        fmt([1, 5, 6, 10, 11, 15, 16, 20, 21, 25, 26, 30, 31, 35, 36], [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75]),
    )

    suite.random_cases(make_random_block, seeds=40, per_seed=1)

    def make_exhaustive():
        idx = 0
        for a, b, c in itertools.combinations_with_replacement((1, 2, 3, 4), 3):
            yield f"w123_{idx:02d}", fmt([1, 2, 3], [a, b, c])
            idx += 1
        for a, b, c in itertools.combinations_with_replacement((1, 2, 3), 3):
            yield f"w136_{idx:02d}", fmt([1, 3, 6], [a, b, c])
            idx += 1

    suite.exhaustive_cases(make_exhaustive)

    max_w = [MAX_VAL - 14 + i for i in range(MAX_N)]
    suite.add("08_max_input", "all_max_15", fmt(max_w, [MAX_VAL] * MAX_N))

    suite.add(
        "09_max_output",
        "max_11_bytes",
        fmt([MAX_VAL - 1, MAX_VAL], [MAX_VAL, MAX_VAL]),
    )

    suite.add(
        "10_format",
        "blanks_and_spaces",
        "\n  3  \n\n  1    5   6  \n\n   4  2    3   \n\n",
        raw=True,
    )

    suite.skip(
        "11_state",
        "The statement defines a single test case per input file with no multi-case loop where state could leak between cases.",
    )

    suite.add(
        "12_numeric",
        "int32_overflow_dp_plus_l",
        fmt([MAX_VAL - 14 + i for i in range(15)], [MAX_VAL - 1000000 + i * 70000 for i in range(15)]),
    )
    suite.add(
        "12_numeric",
        "int32_boundary_sum",
        fmt(
            [1, 100000000, 200000000, 300000000, 400000000, 500000000, 600000000, 700000000,
             800000000, 900000000, 999999995, 999999996, 999999997, 999999998, MAX_VAL],
            [MAX_VAL - 140000000 + i * 10000000 for i in range(15)],
        ),
    )

    suite.add(
        "13_long_run",
        "dense_states_a",
        fmt([100 + i * 100 for i in range(15)], [100 + i * 250 for i in range(15)]),
    )
    suite.add(
        "13_long_run",
        "dense_states_b",
        fmt([1 + i * 65000000 for i in range(15)], [10000000 + i * 60000000 for i in range(15)]),
    )
    suite.add(
        "13_long_run",
        "dense_states_c",
        fmt([1 + i * 3 for i in range(15)], [100000000 + i * 1234567 for i in range(15)]),
    )

    suite.add(
        "14_extreme",
        "combined_max_distinct",
        fmt(
            [MAX_VAL - 14 + i for i in range(15)],
            [MAX_VAL - 14 + i * 1 for i in range(15)][::-1],
        ),
    )

    suite.add(
        "15_envelope",
        "crlf_tabs_leading_zeros_no_eof",
        "0003\r\n001\t+005\t0006   \r\n0004\t02\t003",
        expected="4\n",
        raw=True,
    )

    suite.skip(
        "16_recursion",
        "Purely iterative bitmask dynamic programming and iterative binary search; the problem has no recursive tree, graph, or expression structure.",
    )

    suite.add(
        "17_memory",
        "full_32768_mask_table",
        fmt(list(range(1, 16)), list(range(1, 16))),
    )

    suite.skip(
        "18_precision",
        "All inputs, arrival times, and idle durations are exact integers bounded by 2e9 in int64 with zero floating-point arithmetic.",
    )

    suite.skip(
        "19_collision",
        "No hash table or map is used in solution.nim; DP states are indexed directly by a 15-bit integer mask in a flat static array.",
    )

    suite.add("20_heuristic_trap", "greedy_largest_fails_n3", fmt([6, 13, 17], [1, 3, 11]))
    suite.add("20_heuristic_trap", "greedy_largest_fails_n4", fmt([5, 10, 13, 18], [5, 13, 2, 4]))
    suite.add("20_heuristic_trap", "sort_t_desc_fails", fmt([1, 2, 3, 100], [1, 2, 3, 1000]))
    suite.add("20_heuristic_trap", "sort_t_asc_fails", fmt([1, 50, 51], [100, 1, 2]))
    suite.add(
        "20_heuristic_trap",
        "n15_greedy_trap",
        fmt(
            [1, 2, 5, 6, 9, 10, 13, 14, 17, 18, 21, 22, 25, 26, 29],
            [4, 6, 10, 4, 6, 10, 4, 6, 10, 4, 6, 10, 4, 6, 10],
        ),
    )

    report = suite.write()
    print(
        f"generated {report['case_count']} cases "
        f"(max_in={report['max_input_bytes']}B/{report['max_input_target']}B, "
        f"max_out={report['max_output_bytes']}B/{report['max_output_target']}B)"
    )


if __name__ == "__main__":
    main()
