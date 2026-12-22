#!/usr/bin/env python3
from __future__ import annotations

import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_VALUE = 10**15
MAX_CASES = 100


def build_precomputed_table(limit: int) -> dict[int, list[tuple[int, int]]]:
    table: dict[int, list[tuple[int, int]]] = {}
    choose = 3
    while True:
        row = choose * 2
        val = math.comb(row, choose)
        if val > limit:
            break
        while val <= limit:
            table.setdefault(val, []).append((row, choose))
            row += 1
            val = val * row // (row - choose)
        choose += 1
    return table


TABLE = build_precomputed_table(MAX_VALUE)


def solve_value(target: int) -> list[tuple[int, int]]:
    pairs: list[tuple[int, int]] = [(target, 1)]
    if target > 2:
        pairs.append((target, target - 1))
    discriminant = 1 + 8 * target
    root = math.isqrt(discriminant)
    if root * root == discriminant and (1 + root) % 2 == 0:
        row_two = (1 + root) // 2
        if row_two >= 4:
            pairs.append((row_two, 2))
            if row_two != 4:
                pairs.append((row_two, row_two - 2))
    for row, choose in TABLE.get(target, ()):
        pairs.append((row, choose))
        if choose * 2 != row:
            pairs.append((row, row - choose))
    pairs.sort()
    return pairs


def format_case(target: int) -> str:
    pairs = solve_value(target)
    joined = " ".join(f"({row},{choose})" for row, choose in pairs)
    return f"{len(pairs)}\n{joined}"


def oracle(text: str) -> str:
    tokens = text.split()
    if not tokens:
        return ""
    count = int(tokens[0])
    values = [int(tokens[idx + 1]) for idx in range(count)]
    return "\n".join(format_case(val) for val in values) + "\n"


def pack_cases(values: list[int]) -> str:
    return f"{len(values)}\n" + "\n".join(str(val) for val in values) + "\n"


def largest_row_for_choose(choose: int, limit: int) -> int:
    low = choose * 2
    high = low
    while math.comb(high, choose) <= limit:
        high *= 2
    best = low
    while low <= high:
        mid = (low + high) // 2
        if math.comb(mid, choose) <= limit:
            best = mid
            low = mid + 1
        else:
            high = mid - 1
    return best


def verify_oracle() -> None:
    assert solve_value(2) == [(2, 1)]
    assert solve_value(15) == [(6, 2), (6, 4), (15, 1), (15, 14)]
    assert solve_value(6) == [(4, 2), (6, 1), (6, 5)]
    assert solve_value(3003) == [
        (14, 6), (14, 8), (15, 5), (15, 10),
        (78, 2), (78, 76), (3003, 1), (3003, 3002),
    ]
    assert math.comb(52, 26) == 495918532948104
    assert math.comb(52, 26) <= MAX_VALUE < math.comb(54, 27)
    assert solve_value(math.comb(52, 26))[0] == (52, 26)
    assert len(solve_value(math.comb(52, 26))) == 3


def main() -> None:
    verify_oracle()
    largest_tri_row = largest_row_for_choose(2, MAX_VALUE)
    max_input_bytes = len(pack_cases([MAX_VALUE] * MAX_CASES).encode("utf-8"))
    max_out_values = [math.comb(largest_tri_row - idx, 2) for idx in range(MAX_CASES)]
    max_output_bytes = len(oracle(pack_cases(max_out_values)).encode("utf-8"))

    suite = Suite(
        "NWERC11A",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=max_input_bytes,
        max_output_bytes=max_output_bytes,
    )

    suite.sample("2\n2\n15\n")

    suite.add("02_tiny", "min_two", pack_cases([2]))
    suite.add("02_tiny", "three", pack_cases([3]))
    suite.add("02_tiny", "first_triangular", pack_cases([6]))
    suite.add("02_tiny", "small_mix", pack_cases([2, 3, 4, 5, 6, 7, 8, 9, 10]))

    central_values = [math.comb(2 * k, k) for k in range(1, 27)]
    central_neighbors = []
    for val in central_values:
        if val - 1 >= 2:
            central_neighbors.append(val - 1)
        central_neighbors.append(val)
        if val + 1 <= MAX_VALUE:
            central_neighbors.append(val + 1)
    suite.add("03_boundary", "extremes", pack_cases([2, 3, 4, 5, 6, 10, 20, 70, MAX_VALUE - 2, MAX_VALUE - 1, MAX_VALUE]))
    suite.add("03_boundary", "central_binom", pack_cases(central_values))
    suite.add("03_boundary", "central_neighbors", pack_cases(central_neighbors))
    suite.add("03_boundary", "max_row_k3_to_k26", pack_cases([math.comb(largest_row_for_choose(k, MAX_VALUE), k) for k in range(2, 27)]))

    powers_of_two = [1 << shift for shift in range(1, 50)]
    powers_of_ten = [10 ** exp for exp in range(1, 16)]
    suite.add("04_structured", "powers_of_two", pack_cases(powers_of_two))
    suite.add("04_structured", "powers_of_ten", pack_cases(powers_of_ten))
    suite.add("04_structured", "all_equal_3003", pack_cases([3003] * MAX_CASES))
    suite.add("04_structured", "all_equal_max", pack_cases([MAX_VALUE] * MAX_CASES))
    suite.add("04_structured", "alternating", pack_cases([2 if idx % 2 == 0 else MAX_VALUE for idx in range(MAX_CASES)]))
    suite.add("04_structured", "descending_large", pack_cases([MAX_VALUE - idx for idx in range(MAX_CASES)]))

    high_mult = [120, 210, 1540, 7140, 11628, 24310, 3003]
    near_max_hits = []
    for k in range(2, 27):
        row = largest_row_for_choose(k, MAX_VALUE)
        val = math.comb(row, k)
        near_max_hits.extend([val - 1, val])
        if val + 1 <= MAX_VALUE:
            near_max_hits.append(val + 1)
    suite.add("05_adversarial", "all_high_mult", pack_cases(high_mult))
    suite.add("05_adversarial", "near_max_hits_and_misses", pack_cases(near_max_hits))
    suite.add("05_adversarial", "mid_row_hits", pack_cases([math.comb(100, k) for k in range(2, 11)] + [math.comb(200, k) for k in range(2, 9)] + [math.comb(500, k) for k in range(2, 7)]))
    suite.add("05_adversarial", "overflow_k3_k4_k5", pack_cases([
        math.comb(largest_row_for_choose(3, MAX_VALUE) - d, 3) for d in range(20)
    ] + [
        math.comb(largest_row_for_choose(4, MAX_VALUE) - d, 4) for d in range(20)
    ] + [
        math.comb(largest_row_for_choose(5, MAX_VALUE) - d, 5) for d in range(20)
    ]))

    exact_pool = list(TABLE.keys())
    tri_rows = [largest_row_for_choose(2, MAX_VALUE) - idx for idx in range(5000)]

    def make_random_block(rng, per_seed: int) -> str:
        vals: list[int] = []
        for idx in range(per_seed):
            bucket = idx % 5
            if bucket == 0:
                vals.append(rng.randint(2, MAX_VALUE))
            elif bucket == 1:
                vals.append(rng.randint(2, 10000))
            elif bucket == 2:
                base = exact_pool[rng.randrange(len(exact_pool))]
                delta = rng.choice((-1, 0, 0, 1))
                vals.append(max(2, min(MAX_VALUE, base + delta)))
            elif bucket == 3:
                row = rng.randint(4, largest_tri_row)
                val = row * (row - 1) // 2
                delta = rng.choice((-1, 0, 0, 1))
                vals.append(max(2, min(MAX_VALUE, val + delta)))
            else:
                row = rng.choice(tri_rows)
                vals.append(row * (row - 1) // 2)
        return pack_cases(vals)

    suite.random_cases(make_random_block, seeds=32, per_seed=MAX_CASES)

    suite.exhaustive_cases(lambda: [
        ("2_to_101", pack_cases(list(range(2, 102)))),
        ("102_to_201", pack_cases(list(range(102, 202)))),
        ("202_to_301", pack_cases(list(range(202, 302)))),
    ])

    suite.add("08_max_input", "distinct_near_1e15", pack_cases([MAX_VALUE - idx for idx in range(MAX_CASES - 1)] + [1000000000000000 - 123]))
    suite.add("08_max_input", "alternating_16digit", pack_cases([MAX_VALUE - (idx * 97) for idx in range(MAX_CASES)]))

    suite.add("09_max_output", "top_100_triangular", pack_cases(max_out_values))
    suite.add("09_max_output", "next_100_triangular", pack_cases([math.comb(largest_tri_row - 100 - idx, 2) for idx in range(MAX_CASES)]))

    suite.add("10_format", "blank_lines", "5\n\n2\n\n15\n\n3003\n\n120\n\n1000000000000000\n\n")
    suite.add("10_format", "spare_spaces", "  4  \n   6   \n 15  \n   210 \n  7140   \n")
    suite.add("10_format", "trailing_blanks", "3\n11628\n24310\n999999997764120\n\n\n")

    suite.add("11_state", "repeated_high_and_min", pack_cases([3003, 2, 1540, 3, 24310, 4, 11628, 2, 7140, MAX_VALUE] * 10))
    suite.add("11_state", "monotonic_and_reset", pack_cases([MAX_VALUE, 2, 3003, 6, 999999997764120, 2, 120, 20, 210, 15] * 10))

    k2_edges = [math.comb(largest_tri_row - idx, 2) + delta for idx in range(10) for delta in (-1, 0, 1)]
    k3_row = largest_row_for_choose(3, MAX_VALUE)
    k3_edges = [math.comb(k3_row - idx, 3) + delta for idx in range(10) for delta in (-1, 0, 1)]
    suite.add("12_numeric", "k2_overflow_boundary", pack_cases(k2_edges))
    suite.add("12_numeric", "k3_overflow_boundary", pack_cases(k3_edges))
    suite.add("12_numeric", "k26_and_1e15", pack_cases([
        math.comb(52, 26) - 1, math.comb(52, 26), math.comb(52, 26) + 1,
        math.comb(53, 26) - 1, math.comb(53, 26), math.comb(53, 26) + 1,
        math.comb(50, 25), math.comb(51, 25), math.comb(52, 25),
        MAX_VALUE - 1, MAX_VALUE,
    ]))

    primes_near_max = [
        999999999999989, 999999999999947, 999999999999937, 999999999999923, 999999999999907,
        999999999999899, 999999999999883, 999999999999853, 999999999999847, 999999999999829,
    ]
    suite.add("13_long_run", "all_26_k_searches", pack_cases(primes_near_max * 10))
    suite.add("13_long_run", "mixed_large_non_hits", pack_cases([MAX_VALUE - idx * 1000003 for idx in range(MAX_CASES)]))

    extreme_mix = [math.comb(largest_row_for_choose(k, MAX_VALUE), k) for k in range(2, 27)]
    extreme_mix += [math.comb(largest_row_for_choose(k, MAX_VALUE), k) - 1 for k in range(2, 27)]
    extreme_mix += [math.comb(largest_tri_row - idx, 2) for idx in range(25)]
    extreme_mix += high_mult + [3003] * 10 + [MAX_VALUE] * 8
    suite.add("14_extreme", "combined_maxima", pack_cases(extreme_mix[:MAX_CASES]))
    suite.add("14_extreme", "largest_k_values", pack_cases([math.comb(52, 26), math.comb(53, 26)] * 25 + [MAX_VALUE - idx for idx in range(50)]))

    plain_sample = "4\n2\n6\n15\n3003"
    suite.add("15_envelope", "no_trailing_newline", plain_sample, expected=oracle(plain_sample), raw=True)
    crlf_sample = "4\r\n2\r\n15\r\n120\r\n999999997764120\r\n"
    suite.add("15_envelope", "crlf_lines", crlf_sample, expected=oracle(crlf_sample), raw=True)
    leading_tabs = "\t3\t\n  00000000015 \t\n000000003003\n\t001000000000000000  "
    suite.add("15_envelope", "leading_zeros_tabs_eof", leading_tabs, expected=oracle(leading_tabs), raw=True)
    mixed_env = "\r\n  2  \r\n\r\n00006\t\r\n  1540  \r\n"
    suite.add("15_envelope", "mixed_crlf_blanks", mixed_env, expected=oracle(mixed_env), raw=True)

    suite.skip("16_recursion", "The statement specifies independent integer inputs m with no tree, graph, or recursive structure; direct iteration over k up to 26 suffices.")
    suite.skip("17_memory", "The statement caps t at 100 and m at 10^15 with no large array input; every test case needs only constant memory for at most 52 output pairs.")
    suite.skip("18_precision", "The statement specifies exact integers m from 2 to 10^15 and exact integer binomial coefficients with no floating-point values or rounding.")
    suite.skip("19_collision", "The statement asks for exact pairs (n, k) matching a single integer m per case; no hash table or key-based lookup is required.")
    suite.skip("20_heuristic_trap", "The statement defines an exact enumeration of all binomial pairs (n, k) equaling m with no optimization objective or greedy choice.")

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    main()
