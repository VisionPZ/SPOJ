#!/usr/bin/env python3
from __future__ import annotations

import heapq
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite


def parse_case(text: str) -> tuple[int, int, int, int, int, int, int, int]:
    tokens = [int(tok) for tok in text.split()]
    return (
        tokens[0],
        tokens[1],
        tokens[2],
        tokens[3],
        tokens[4],
        tokens[5],
        tokens[6],
        tokens[7],
    )


def build_grid(size: int, mult_a: int, off_b: int, mod_c: int) -> list[int]:
    step = mult_a % mod_c
    val = off_b % mod_c
    stride = size + 2
    heights = [-1] * (stride * stride)
    for row in range(1, size + 1):
        row_off = row * stride
        for col in range(1, size + 1):
            heights[row_off + col] = val
            val += step
            if val >= mod_c:
                val -= mod_c
    return heights


def oracle_floor_dijkstra(
    size: int,
    start_row: int,
    start_col: int,
    target_row: int,
    target_col: int,
    mult_a: int,
    off_b: int,
    mod_c: int,
) -> int:
    heights = build_grid(size, mult_a, off_b, mod_c)
    stride = size + 2
    start_idx = start_row * stride + start_col
    target_idx = target_row * stride + target_col
    start_h = heights[start_idx]
    target_h = heights[target_idx]
    dist: dict[tuple[int, int], int] = {(start_idx, start_h): 0}
    heap: list[tuple[int, int, int]] = [(0, start_idx, start_h)]
    while heap:
        cost, idx, level = heapq.heappop(heap)
        if dist.get((idx, level), 1 << 60) != cost:
            continue
        if idx == target_idx and level == target_h:
            return cost
        if level > 0:
            nxt = (idx, level - 1)
            if cost + 1 < dist.get(nxt, 1 << 60):
                dist[nxt] = cost + 1
                heapq.heappush(heap, (cost + 1, idx, level - 1))
        if level < heights[idx]:
            nxt = (idx, level + 1)
            if cost + 1 < dist.get(nxt, 1 << 60):
                dist[nxt] = cost + 1
                heapq.heappush(heap, (cost + 1, idx, level + 1))
        for delta in (-stride, stride, -1, 1):
            nb = idx + delta
            if heights[nb] >= level:
                nxt = (nb, level)
                if cost < dist.get(nxt, 1 << 60):
                    dist[nxt] = cost
                    heapq.heappush(heap, (cost, nb, level))
    raise AssertionError("unreachable target")


def oracle_bsearch_bfs(
    size: int,
    start_row: int,
    start_col: int,
    target_row: int,
    target_col: int,
    mult_a: int,
    off_b: int,
    mod_c: int,
) -> int:
    if start_row == target_row and start_col == target_col:
        return 0
    stride = size + 2
    heights = build_grid(size, mult_a, off_b, mod_c)
    start_idx = start_row * stride + start_col
    target_idx = target_row * stride + target_col
    start_h = heights[start_idx]
    target_h = heights[target_idx]
    low_cap = start_h if start_h < target_h else target_h
    zero_buf = b"\x00" * (stride * stride)
    seen = bytearray(len(zero_buf))

    def reachable(threshold: int) -> bool:
        if start_h < threshold or target_h < threshold:
            return False
        seen[:] = zero_buf
        seen[start_idx] = 1
        queue = [start_idx]
        for idx in queue:
            if idx == target_idx:
                return True
            nb = idx - stride
            if not seen[nb] and heights[nb] >= threshold:
                seen[nb] = 1
                queue.append(nb)
            nb = idx + stride
            if not seen[nb] and heights[nb] >= threshold:
                seen[nb] = 1
                queue.append(nb)
            nb = idx - 1
            if not seen[nb] and heights[nb] >= threshold:
                seen[nb] = 1
                queue.append(nb)
            nb = idx + 1
            if not seen[nb] and heights[nb] >= threshold:
                seen[nb] = 1
                queue.append(nb)
        return False

    if reachable(low_cap):
        return (start_h - low_cap) + (target_h - low_cap)

    distinct_cap = 256
    if mod_c <= distinct_cap:
        candidates = sorted({val for val in heights if 0 <= val < low_cap})
        lo = 0
        hi = len(candidates) - 1
        while lo < hi:
            mid = (lo + hi + 1) >> 1
            if reachable(candidates[mid]):
                lo = mid
            else:
                hi = mid - 1
        meet = candidates[lo] if candidates else 0
    else:
        lo = 0
        hi = low_cap - 1
        while lo < hi:
            mid = (lo + hi + 1) >> 1
            if reachable(mid):
                lo = mid
            else:
                hi = mid - 1
        meet = lo
    return (start_h - meet) + (target_h - meet)


def oracle(text: str) -> str:
    size, sr, sc, tr, tc, mult_a, off_b, mod_c = parse_case(text)
    if size <= 5 and mod_c <= 20:
        ans = oracle_floor_dijkstra(size, sr, sc, tr, tc, mult_a, off_b, mod_c)
    else:
        ans = oracle_bsearch_bfs(size, sr, sc, tr, tc, mult_a, off_b, mod_c)
    return f"{ans}\n"


def manhattan_min_cost(text: str) -> int:
    size, sr, sc, tr, tc, mult_a, off_b, mod_c = parse_case(text)
    heights = build_grid(size, mult_a, off_b, mod_c)
    stride = size + 2
    sh = heights[sr * stride + sc]
    th = heights[tr * stride + tc]
    r_step = 1 if tr >= sr else -1
    c_step = 1 if tc >= sc else -1
    row_min = min(heights[r * stride + sc] for r in range(sr, tr + r_step, r_step))
    row_min = min(row_min, min(heights[tr * stride + c] for c in range(sc, tc + c_step, c_step)))
    col_min = min(heights[sr * stride + c] for c in range(sc, tc + c_step, c_step))
    col_min = min(col_min, min(heights[r * stride + tc] for r in range(sr, tr + r_step, r_step)))
    best_l = max(row_min, col_min)
    return (sh - best_l) + (th - best_l)


def format_case(
    size: int, sr: int, sc: int, tr: int, tc: int, mult_a: int, off_b: int, mod_c: int
) -> str:
    return f"{size}\n{sr} {sc} {tr} {tc}\n{mult_a} {off_b} {mod_c}\n"


def build_suite() -> Suite:
    assert oracle_floor_dijkstra(3, 1, 1, 3, 3, 5, 5, 7) == 2
    assert oracle_bsearch_bfs(3, 1, 1, 3, 3, 5, 5, 7) == 2
    assert oracle_bsearch_bfs(1, 1, 1, 1, 1, 1, 1, 1) == 0
    assert oracle_floor_dijkstra(4, 1, 1, 4, 4, 3, 2, 11) == oracle_bsearch_bfs(4, 1, 1, 4, 4, 3, 2, 11)

    suite = Suite(
        "SKY",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=58,
        max_output_bytes=11,
    )

    suite.sample("3\n1 1 3 3\n5 5 7\n")

    suite.add("02_tiny", "n1_min", format_case(1, 1, 1, 1, 1, 1, 1, 1))
    suite.add("02_tiny", "n1_max", format_case(1, 1, 1, 1, 1, 1000000000, 999999999, 1000000000))
    suite.add("02_tiny", "n2_same", format_case(2, 1, 1, 1, 1, 3, 2, 5))
    suite.add("02_tiny", "n2_diag", format_case(2, 1, 1, 2, 2, 3, 2, 5))
    suite.add("02_tiny", "n2_adj", format_case(2, 1, 1, 1, 2, 1, 1, 10))

    suite.add("03_boundary", "same_max_corner", format_case(1000, 1, 1000, 1, 1000, 1000000000, 1000000000, 1000000000))
    suite.add("03_boundary", "c_one", format_case(10, 1, 1, 10, 10, 999999999, 999999998, 1))
    suite.add("03_boundary", "a_eq_c", format_case(10, 1, 1, 10, 10, 1000000000, 12345, 1000000000))
    suite.add("03_boundary", "b_eq_c", format_case(10, 1, 1, 10, 10, 7, 1000000000, 1000000000))
    suite.add("03_boundary", "a_one_b_one", format_case(10, 1, 1, 10, 10, 1, 1, 1000000000))
    suite.add("03_boundary", "far_edge_diff", format_case(1000, 1, 1, 1000, 1, 1, 1, 1000000000))
    suite.add("03_boundary", "adj_drop_zero", format_case(5, 1, 1, 1, 2, 999999999, 1, 1000000000))
    suite.add("03_boundary", "reverse_diag", format_case(10, 10, 10, 1, 1, 7, 3, 19))

    suite.add("04_structured", "all_equal", format_case(20, 1, 1, 20, 20, 100, 7, 100))
    suite.add("04_structured", "increasing", format_case(25, 1, 1, 25, 25, 1, 1, 10000))
    suite.add("04_structured", "decreasing", format_case(25, 1, 1, 25, 25, 9999, 9999, 10000))
    suite.add("04_structured", "checkerboard", format_case(21, 1, 1, 21, 21, 5, 9, 10))
    suite.add("04_structured", "period_three", format_case(30, 1, 1, 30, 29, 1, 2, 3))
    suite.add("04_structured", "striped_cols", format_case(20, 1, 1, 1, 20, 10, 1, 20))

    suite.add("05_adversarial", "low_wall_mid", format_case(1000, 1, 1, 1000, 1000, 1, 999999999, 1000000000))
    suite.add("05_adversarial", "prime_step_big_c", format_case(1000, 1, 1, 1000, 1000, 999999937, 999999999, 1000000000))
    suite.add("05_adversarial", "radix_1023", format_case(100, 1, 1, 100, 100, 1, 1, 1024))
    suite.add("05_adversarial", "radix_1024", format_case(100, 1, 1, 100, 100, 1, 1, 1025))
    suite.add("05_adversarial", "radix_1048576", format_case(100, 1, 1, 100, 100, 1000, 1, 1048577))

    def make_random(rng, _per_seed):
        size = rng.randint(1, 80) if rng.random() < 0.7 else rng.randint(81, 180)
        sr = rng.randint(1, size)
        sc = rng.randint(1, size)
        tr = rng.randint(1, size)
        tc = rng.randint(1, size)
        if rng.random() < 0.5:
            mod_c = rng.randint(1, 1000000000)
            mult_a = rng.randint(1, 1000000000)
            off_b = rng.randint(1, 1000000000)
        else:
            mod_c = rng.randint(1, 50)
            mult_a = rng.randint(1, 100)
            off_b = rng.randint(1, 100)
        return format_case(size, sr, sc, tr, tc, mult_a, off_b, mod_c)

    suite.random_cases(make_random, seeds=32, per_seed=1)

    def make_exhaustive():
        for mult_a in (1, 2):
            for off_b in (1, 2):
                for mod_c in (1, 2, 3):
                    yield f"n2_a{mult_a}_b{off_b}_c{mod_c}", format_case(2, 1, 1, 2, 2, mult_a, off_b, mod_c)

    suite.exhaustive_cases(make_exhaustive)

    suite.add("08_max_input", "all_max_digits", format_case(1000, 1000, 1000, 1000, 1000, 1000000000, 1000000000, 1000000000))
    suite.add("08_max_input", "distinct_max_digits", format_case(1000, 1000, 1000, 1000, 999, 999999937, 999999999, 1000000000))

    suite.add("09_max_output", "near_two_billion", format_case(1000, 1, 1, 1000, 1000, 999999, 999999999, 1000000000))
    suite.add("09_max_output", "exact_one_billion", format_case(1000, 1, 1, 1000, 999, 500000000, 999999999, 1000000000))

    suite.add("10_format", "blank_lines_spaces", "\n  3   \n\n  1  1   3  3 \n\n  5   5   7  \n\n", expected="2\n", raw=True)
    suite.add("10_format", "crlf_extra", "3\r\n1 1 3 3\r\n5 5 7\r\n", expected="2\n", raw=True)

    suite.add("11_state", "alt_params_one", format_case(15, 2, 3, 14, 13, 17, 29, 101))
    suite.add("11_state", "alt_params_two", format_case(15, 2, 3, 14, 13, 53, 7, 1000000000))

    suite.add("12_numeric", "near_max_prime", format_case(100, 1, 1, 100, 100, 999999999, 999999999, 1000000000))
    suite.add("12_numeric", "coprime_max", format_case(100, 1, 100, 100, 1, 999999937, 999999929, 999999937))
    suite.add("12_numeric", "max_n_product", format_case(1000, 1000, 1, 1, 1000, 999999999, 999999999, 999999998))

    suite.add("13_long_run", "full_sort_prime", format_case(1000, 1, 1, 1000, 1000, 31337, 999999999, 999999937))
    suite.add("13_long_run", "full_sort_mixed", format_case(1000, 1, 1, 1000, 1000, 123456789, 987654321, 1000000000))

    suite.add("14_extreme", "max_n_opp_corners", format_case(1000, 1000, 1000, 1, 1, 999999999, 999999999, 1000000000))
    suite.add("14_extreme", "max_n_adj_corners", format_case(1000, 999, 1000, 1000, 1000, 999999999, 999999999, 1000000000))

    suite.add("15_envelope", "no_newline_tabs_zeros", "0003\n0001\t0001  0003\t0003\r\n0005  0005\t0007", expected="2\n", raw=True)
    suite.add("15_envelope", "single_line_spaces", "3 1 1 3 3 5 5 7", expected="2\n", raw=True)

    suite.add("16_recursion", "deep_monotone_grid", format_case(1000, 1, 1, 1000, 1000, 1, 1000000000, 1000000000))

    suite.add("17_memory", "max_grid_alloc", format_case(1000, 1, 1, 500, 500, 741852963, 852963741, 999999937))

    suite.skip(
        "18_precision",
        "All input heights, coordinates, and the output lift cost are exact integers from modular arithmetic with no floating-point values or rounding.",
    )
    suite.skip(
        "19_collision",
        "Skyscraper positions are dense 1-based grid coordinates from 1 to N, so the problem has no arbitrary hash keys or collision-prone tables.",
    )

    trap_case = None
    for size in (6, 7, 8, 9, 10):
        for mult_a in range(1, 20):
            for off_b in range(1, 20):
                for mod_c in (11, 13, 17, 19, 23):
                    cand = format_case(size, 1, 1, size, size, mult_a, off_b, mod_c)
                    opt = oracle_bsearch_bfs(size, 1, 1, size, size, mult_a, off_b, mod_c)
                    man = manhattan_min_cost(cand)
                    if opt < man:
                        trap_case = cand
                        break
                if trap_case:
                    break
            if trap_case:
                break
        if trap_case:
            break
    assert trap_case is not None
    suite.add("20_heuristic_trap", "detour_beats_l_path", trap_case)

    return suite


def main() -> None:
    report = build_suite().write()
    print(
        f"generated {report['case_count']} cases across "
        f"{len({c['class'] for c in report['cases']})} classes "
        f"(seeds={report['random_seed_count']}, "
        f"max_in={report['max_input_bytes']}B, "
        f"max_out={report['max_output_bytes']}B)"
    )


if __name__ == "__main__":
    main()
