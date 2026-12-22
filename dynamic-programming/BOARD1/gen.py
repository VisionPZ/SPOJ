#!/usr/bin/env python3
from __future__ import annotations

import itertools
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

INT32_MAX = (1 << 31) - 1
INT32_MIN = -(1 << 31)
INT64_MAX = (1 << 63) - 1
INT64_MIN = -(1 << 63)
MAX_INPUT_BYTES = 20000
MAX_OUTPUT_BYTES = 2500


def solve_case_dp(field_count: int, max_step: int, values: list[int]) -> int:
    if field_count == 1:
        return 0
    dp = [0] * (field_count + 1)
    for idx in range(1, field_count):
        low = idx - max_step if idx > max_step else 0
        dp[idx] = values[idx - 1] + min(dp[low:idx])
    low = field_count - max_step if field_count > max_step else 0
    min_cleared = min(dp[low:field_count])
    return sum(values) - min_cleared


def solve_case_bruteforce(field_count: int, max_step: int, values: list[int]) -> int:
    if field_count == 1:
        return 0
    best = None
    interior_count = field_count - 1
    for mask in range(1 << interior_count):
        visited = [0]
        cleared_sum = 0
        for pos in range(interior_count):
            if (mask >> pos) & 1:
                visited.append(pos + 1)
                cleared_sum += values[pos]
        visited.append(field_count)
        reachable = True
        for idx in range(len(visited) - 1):
            if visited[idx + 1] - visited[idx] > max_step:
                reachable = False
                break
        if reachable:
            if best is None or cleared_sum < best:
                best = cleared_sum
    assert best is not None
    return sum(values) - best


def greedy_farthest(field_count: int, max_step: int, values: list[int]) -> int:
    pos = 0
    cleared = 0
    while pos < field_count:
        nxt = pos + max_step if pos + max_step <= field_count else field_count
        if nxt < field_count:
            cleared += values[nxt - 1]
        pos = nxt
    return sum(values) - cleared


def greedy_smallest_in_window(field_count: int, max_step: int, values: list[int]) -> int:
    pos = 0
    cleared = 0
    while pos + max_step < field_count:
        upper = pos + max_step
        best_idx = pos + 1
        best_val = values[best_idx - 1]
        for cand in range(pos + 2, upper + 1):
            if values[cand - 1] < best_val:
                best_val = values[cand - 1]
                best_idx = cand
        cleared += best_val
        pos = best_idx
    return sum(values) - cleared


def oracle(text: str) -> str:
    tokens = text.split()
    out: list[str] = []
    idx = 0
    total = len(tokens)
    while idx < total:
        field_count = int(tokens[idx])
        max_step = int(tokens[idx + 1])
        idx += 2
        values = [int(tok) for tok in tokens[idx:idx + field_count - 1]]
        idx += field_count - 1
        out.append(str(solve_case_dp(field_count, max_step, values)))
    return "\n".join(out) + ("\n" if out else "")


def format_case(field_count: int, max_step: int, values: list[int]) -> str:
    parts = [str(field_count), str(max_step)]
    parts.extend(str(val) for val in values)
    return "\n".join(parts) + "\n"


def format_cases(cases: list[tuple[int, int, list[int]]]) -> str:
    return "".join(format_case(n, k, vals) for n, k, vals in cases)


def verify_oracles() -> None:
    assert solve_case_dp(5, 5, [15, 5, 8, 15]) == 43
    assert solve_case_dp(5, 2, [15, 5, 8, 15]) == 30
    assert solve_case_dp(1, 1, []) == 0
    assert solve_case_dp(2, 1, [-7]) == 0
    assert solve_case_dp(2, 2, [11]) == 11
    assert solve_case_dp(2, 2, [-11]) == 0
    rng = random.Random(20261222)
    for _ in range(120):
        field_count = rng.randint(1, 8)
        max_step = rng.randint(1, field_count)
        values = [rng.randint(-20, 20) for _ in range(field_count - 1)]
        assert solve_case_dp(field_count, max_step, values) == solve_case_bruteforce(field_count, max_step, values)
    trap1 = (6, 3, [100, 1, 100, 1, 100])
    assert greedy_farthest(*trap1) < solve_case_dp(*trap1)
    trap2 = (5, 3, [1, 100, 100, 100])
    assert greedy_smallest_in_window(*trap2) < solve_case_dp(*trap2)


def build_random_block(rng: random.Random, per_seed: int) -> str:
    cases: list[tuple[int, int, list[int]]] = []
    for item in range(per_seed):
        mode = item % 5
        if mode == 0:
            field_count = rng.randint(1, 20)
            max_step = rng.randint(1, field_count)
            values = [rng.randint(-100, 100) for _ in range(field_count - 1)]
        elif mode == 1:
            field_count = rng.randint(2, 30)
            max_step = rng.randint(1, max(1, field_count // 3))
            values = [rng.randint(-10**9, 10**9) for _ in range(field_count - 1)]
        elif mode == 2:
            field_count = rng.randint(2, 25)
            max_step = rng.randint(1, field_count)
            values = [rng.randint(INT64_MIN, INT64_MAX) for _ in range(field_count - 1)]
        elif mode == 3:
            field_count = rng.randint(2, 25)
            max_step = rng.randint(1, field_count)
            values = [rng.randint(0, 10**6) for _ in range(field_count - 1)]
        else:
            field_count = rng.randint(2, 25)
            max_step = rng.randint(1, field_count)
            values = [rng.randint(-10**6, 0) for _ in range(field_count - 1)]
        cases.append((field_count, max_step, values))
    big_n = rng.randint(100, 250)
    big_k = rng.randint(1, big_n)
    big_vals = [rng.randint(-10**12, 10**12) for _ in range(big_n - 1)]
    cases.append((big_n, big_k, big_vals))
    return format_cases(cases)


def build_exhaustive() -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    for field_count in range(1, 5):
        for max_step in range(1, field_count + 1):
            cases: list[tuple[int, int, list[int]]] = []
            for combo in itertools.product((-1, 0, 1), repeat=field_count - 1):
                cases.append((field_count, max_step, list(combo)))
            out.append((f"n{field_count}k{max_step}", format_cases(cases)))
    return out


def main() -> None:
    verify_oracles()
    suite = Suite(
        "BOARD1",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample(format_case(5, 5, [15, 5, 8, 15]))
    suite.add("01_sample", "sample2", format_case(5, 2, [15, 5, 8, 15]))

    suite.add("02_tiny", "n1_n2_pair", format_cases([
        (1, 1, []),
        (2, 1, [0]),
    ]))
    suite.add("02_tiny", "n2_all", format_cases([
        (2, 1, [0]),
        (2, 1, [5]),
        (2, 1, [-5]),
        (2, 2, [0]),
        (2, 2, [5]),
        (2, 2, [-5]),
    ]))
    suite.add("02_tiny", "n3_all", format_cases([
        (3, 1, [10, 20]),
        (3, 2, [10, 20]),
        (3, 2, [-10, 20]),
        (3, 2, [10, -20]),
        (3, 2, [-10, -20]),
        (3, 3, [10, -20]),
    ]))

    suite.add("03_boundary", "n1000_k1", format_case(1000, 1, [10**9] * 999))
    suite.add("03_boundary", "n1000_k2", format_case(1000, 2, [10**9] * 999))
    suite.add("03_boundary", "n1000_k999", format_case(1000, 999, [10**9] * 999))
    suite.add("03_boundary", "n1000_k1000_pos", format_case(1000, 1000, [10**9] * 999))
    suite.add("03_boundary", "n1000_k1000_neg", format_case(1000, 1000, [-10**9] * 999))

    suite.add("04_structured", "ascending", format_case(200, 17, list(range(-100, 99))))
    suite.add("04_structured", "descending", format_case(200, 17, list(range(99, -100, -1))))
    suite.add("04_structured", "all_zero", format_case(500, 25, [0] * 499))
    suite.add("04_structured", "alternating", format_case(500, 10, [1000 if idx % 2 == 0 else -1000 for idx in range(499)]))
    suite.add("04_structured", "clustered_neg", format_case(500, 30, [-500 if (idx // 20) % 2 == 1 else 500 for idx in range(499)]))

    suite.add("05_adversarial", "sawtooth_deque", format_case(
        1000,
        250,
        [(idx % 250) * 100000 if (idx // 250) % 2 == 0 else -(idx % 250) * 100000 for idx in range(999)],
    ))
    suite.add("05_adversarial", "monotone_inc", format_case(1000, 500, [idx * 1000 + 1 for idx in range(999)]))
    suite.add("05_adversarial", "monotone_dec", format_case(1000, 500, [1000000 - idx * 1000 for idx in range(999)]))
    suite.add("05_adversarial", "exact_step_bridge", format_case(
        999,
        37,
        [0 if (idx + 1) % 37 == 0 else 10**9 for idx in range(998)],
    ))
    suite.add("05_adversarial", "neg_just_outside", format_case(
        1000,
        50,
        [-10**12 if idx % 51 == 0 else 10**9 for idx in range(999)],
    ))

    suite.random_cases(build_random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(build_exhaustive)

    suite.add("08_max_input", "single_int64_min", format_case(1000, 500, [INT64_MIN] * 999))
    suite.add("08_max_input", "single_int64_mix", format_case(
        1000,
        333,
        [INT64_MIN if idx % 2 == 0 else INT64_MAX for idx in range(999)],
    ))

    max_out_cases = [(1000, 1000, [INT64_MAX] * 999) for _ in range(120)]
    suite.add("09_max_output", "many_int64_max", format_cases(max_out_cases))

    suite.add("10_format", "blank_and_spaces", "\n\n  5   5\n\n 15\t5 \n\n  8  \n 15 \n\n5 2 15 5 8 15\n")
    suite.add("10_format", "single_line_cases", "1 1 5 5 15 5 8 15 5 2 15 5 8 15\n")

    suite.add("11_state", "repeated_mixed", format_cases([
        (1000, 1000, [10**12] * 999),
        (1, 1, []),
        (1000, 1, [10**12] * 999),
        (5, 2, [15, 5, 8, 15]),
        (1000, 1000, [-10**12] * 999),
        (5, 5, [15, 5, 8, 15]),
        (2, 2, [-999]),
        (2, 2, [999]),
        (1000, 500, [idx - 500 for idx in range(999)]),
    ]))

    suite.add("12_numeric", "int32_edges", format_cases([
        (5, 2, [INT32_MAX, INT32_MIN, INT32_MAX, INT32_MIN]),
        (5, 5, [INT32_MAX, INT32_MAX, INT32_MAX, INT32_MAX]),
        (5, 1, [INT32_MIN, INT32_MIN, INT32_MIN, INT32_MIN]),
    ]))
    suite.add("12_numeric", "int64_edges", format_cases([
        (3, 2, [5 * 10**18, 5 * 10**18]),
        (4, 2, [INT64_MAX, INT64_MIN, INT64_MAX]),
        (4, 4, [INT64_MAX, INT64_MIN, INT64_MAX]),
        (1000, 1000, [INT64_MAX] * 999),
        (1000, 1000, [INT64_MIN] * 999),
        (1000, 500, [INT64_MAX] * 999),
        (1000, 500, [INT64_MIN] * 999),
        (1000, 1, [INT64_MAX] * 999),
        (1000, 2, [INT64_MAX if idx % 2 == 0 else -INT64_MAX for idx in range(999)]),
    ]))

    long_rng = random.Random(20269999)
    long_cases = [
        (1000, 500 if idx % 2 == 0 else 250, [long_rng.randint(-10**15, 10**15) for _ in range(999)])
        for idx in range(120)
    ]
    suite.add("13_long_run", "many_n1000", format_cases(long_cases))

    ext_rng = random.Random(20268888)
    ext_cases = [
        (1000, 1000 if idx % 3 == 0 else 500, [ext_rng.choice((INT64_MIN, INT64_MAX, 0, -1, 1)) for _ in range(999)])
        for idx in range(120)
    ]
    suite.add("14_extreme", "combined_max", format_cases(ext_cases))

    suite.add(
        "15_envelope",
        "crlf_tabs_zeros_no_eof_nl",
        "\t0005\r\n  +002\r\n0015\t0005\r\n   8\r\n+15\r\n\r\n0005\r\n0005\r\n"
        + ("0" * 180 + "15")
        + "\r\n5\r\n8\r\n00015",
        raw=True,
        expected="30\n43\n",
    )
    suite.add(
        "15_envelope",
        "neg_leading_zeros_no_nl",
        "0004\t0002\r\n-0005\r\n+00007\r\n-0000000012",
        raw=True,
        expected="7\n",
    )

    suite.skip(
        "16_recursion",
        "Iterative bottom-up DP uses a flat array with no recursion and linear board indices 0 to n up to 1000.",
    )

    suite.add("17_memory", "full_table_n1000", format_case(
        1000,
        1000,
        [INT64_MAX - idx if idx % 2 == 0 else INT64_MIN + idx for idx in range(999)],
    ))

    suite.skip(
        "18_precision",
        "Statement specifies integer field values ai in Z and exact integer sum output with no floating point.",
    )

    suite.skip(
        "19_collision",
        "Fields are densely numbered 0 to n with n at most 1000 and no hash tables or string keys are used.",
    )

    suite.add("20_heuristic_trap", "greedy_farthest_fails", format_case(6, 3, [100, 1, 100, 1, 100]))
    suite.add("20_heuristic_trap", "greedy_smallest_fails", format_case(5, 3, [1, 100, 100, 100]))
    suite.add("20_heuristic_trap", "neg_bridge_trap", format_case(
        9,
        3,
        [5, 50, -100, 50, 5, 50, -100, 50],
    ))

    suite.write()


if __name__ == "__main__":
    main()
