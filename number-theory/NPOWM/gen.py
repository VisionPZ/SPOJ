#!/usr/bin/env python3
from collections import deque
import heapq
from pathlib import Path
import random
import re
import sys

sys.path.insert(0, "/home/pingz/Code/SPOJ/skills/spoj/tools")
from spoj_hardcases import Suite

INF_COST = 1000000000
DIRS = ((-1, 0), (1, 0), (0, -1), (0, 1))
MAX_INPUT_BYTES = 1050
MAX_OUTPUT_BYTES = 307

SAMPLE_1 = """3 3 2
1 2 3
1 2 3
1 2 3
1 2
3 3
"""
SAMPLE_1_OUT = """9
.X.
.X.
.XX
"""
SAMPLE_2 = """4 5 4
1 4 5 1 2
2 2 2 2 7
2 4 1 4 5
3 2 1 7 1
1 1
1 5
4 1
4 4
"""
SAMPLE_2_OUT = """26
X..XX
XXXX.
X.X..
X.XX.
"""


def parse_case(text):
    nums = [int(tok) for tok in re.findall(r"\d+", text)]
    rows = nums[0]
    cols = nums[1]
    term_count = nums[2]
    total = rows * cols
    weights = nums[3 : 3 + total]
    terms = []
    pos = 3 + total
    for _ in range(term_count):
        terms.append((nums[pos] - 1, nums[pos + 1] - 1))
        pos += 2
    return rows, cols, weights, terms


def format_case(rows, cols, grid, terms, sep=" ", line_end="\n"):
    lines = [f"{rows}{sep}{cols}{sep}{len(terms)}"]
    for row in grid:
        lines.append(sep.join(str(val) for val in row))
    for r, c in terms:
        lines.append(f"{r + 1}{sep}{c + 1}")
    return line_end.join(lines) + line_end


def build_adj(rows, cols):
    total = rows * cols
    adj = [[] for _ in range(total)]
    for r in range(rows):
        for c in range(cols):
            u = r * cols + c
            for dr, dc in DIRS:
                nr = r + dr
                nc = c + dc
                if 0 <= nr < rows and 0 <= nc < cols:
                    adj[u].append(nr * cols + nc)
    return adj


def verify_plan(rows, cols, weights, terms, cost, grid_lines):
    assert len(grid_lines) == rows
    chosen = []
    total_weight = 0
    for r, line in enumerate(grid_lines):
        assert len(line) == cols
        for c, ch in enumerate(line):
            assert ch in (".", "X")
            if ch == "X":
                u = r * cols + c
                chosen.append(u)
                total_weight += weights[u]
    chosen_set = set(chosen)
    for tr, tc in terms:
        assert (tr * cols + tc) in chosen_set
    assert total_weight == cost
    adj = build_adj(rows, cols)
    seen = {chosen[0]}
    queue = deque([chosen[0]])
    while queue:
        u = queue.popleft()
        for v in adj[u]:
            if v in chosen_set and v not in seen:
                seen.add(v)
                queue.append(v)
    assert len(seen) == len(chosen_set)


def brute_cost(rows, cols, weights, terms):
    total = rows * cols
    adj = build_adj(rows, cols)
    req_mask = 0
    for tr, tc in terms:
        req_mask |= 1 << (tr * cols + tc)
    first_term = terms[0][0] * cols + terms[0][1]
    best = INF_COST
    for subset in range(1, 1 << total):
        if (subset & req_mask) != req_mask:
            continue
        cur_sum = 0
        for u in range(total):
            if (subset >> u) & 1:
                cur_sum += weights[u]
        if cur_sum >= best:
            continue
        visited = 1 << first_term
        queue = deque([first_term])
        while queue:
            u = queue.popleft()
            for v in adj[u]:
                bit = 1 << v
                if (subset & bit) and not (visited & bit):
                    visited |= bit
                    queue.append(v)
        if visited == subset:
            best = cur_sum
    return best


def spfa_oracle_cost(rows, cols, weights, terms):
    total = rows * cols
    term_count = len(terms)
    full_mask = (1 << term_count) - 1
    adj = build_adj(rows, cols)
    dp = [[INF_COST] * total for _ in range(full_mask + 1)]
    for i, (tr, tc) in enumerate(terms):
        u = tr * cols + tc
        dp[1 << i][u] = weights[u]
    for mask in range(1, full_mask + 1):
        low = mask & -mask
        row_dp = dp[mask]
        sub = (mask - 1) & mask
        while sub > 0:
            if sub & low:
                other = mask ^ sub
                if other > 0:
                    left = dp[sub]
                    right = dp[other]
                    for u in range(total):
                        lv = left[u]
                        rv = right[u]
                        if lv < INF_COST and rv < INF_COST:
                            cand = lv + rv - weights[u]
                            if cand < row_dp[u]:
                                row_dp[u] = cand
            sub = (sub - 1) & mask
        in_queue = [False] * total
        queue = deque()
        for u in range(total):
            if row_dp[u] < INF_COST:
                queue.append(u)
                in_queue[u] = True
        while queue:
            u = queue.popleft()
            in_queue[u] = False
            du = row_dp[u]
            for v in adj[u]:
                nd = du + weights[v]
                if nd < row_dp[v]:
                    row_dp[v] = nd
                    if not in_queue[v]:
                        in_queue[v] = True
                        queue.append(v)
    return min(dp[full_mask])


def solve_canonical(rows, cols, weights, terms):
    total = rows * cols
    term_count = len(terms)
    full_mask = (1 << term_count) - 1
    adj = build_adj(rows, cols)
    dp = [[INF_COST] * total for _ in range(full_mask + 1)]
    pkind = [[0] * total for _ in range(full_mask + 1)]
    pprev = [[-1] * total for _ in range(full_mask + 1)]
    for i, (tr, tc) in enumerate(terms):
        u = tr * cols + tc
        dp[1 << i][u] = weights[u]
        pkind[1 << i][u] = 0
    for mask in range(1, full_mask + 1):
        row_dp = dp[mask]
        row_pk = pkind[mask]
        row_pp = pprev[mask]
        sub = (mask - 1) & mask
        while sub > 0:
            other = mask ^ sub
            if sub < other:
                left = dp[sub]
                right = dp[other]
                for u in range(total):
                    lv = left[u]
                    rv = right[u]
                    if lv < INF_COST and rv < INF_COST:
                        cand = lv + rv - weights[u]
                        if cand < row_dp[u]:
                            row_dp[u] = cand
                            row_pk[u] = 2
                            row_pp[u] = sub
            sub = (sub - 1) & mask
        if mask < full_mask:
            heap = []
            for u in range(total):
                if row_dp[u] < INF_COST:
                    heapq.heappush(heap, (row_dp[u] << 8) | u)
            while heap:
                key = heapq.heappop(heap)
                du = key >> 8
                u = key & 255
                if du != row_dp[u]:
                    continue
                for v in adj[u]:
                    nd = du + weights[v]
                    if nd < row_dp[v]:
                        row_dp[v] = nd
                        row_pk[v] = 1
                        row_pp[v] = u
                        heapq.heappush(heap, (nd << 8) | v)
    best_u = 0
    best_cost = dp[full_mask][0]
    for u in range(1, total):
        if dp[full_mask][u] < best_cost:
            best_cost = dp[full_mask][u]
            best_u = u
    chosen = [False] * total
    stack = [(full_mask, best_u)]
    while stack:
        cm, cu = stack.pop()
        chosen[cu] = True
        kind = pkind[cm][cu]
        if kind == 1:
            stack.append((cm, pprev[cm][cu]))
        elif kind == 2:
            sub = pprev[cm][cu]
            stack.append((sub, cu))
            stack.append((cm ^ sub, cu))
    grid_lines = []
    for r in range(rows):
        line = "".join("X" if chosen[r * cols + c] else "." for c in range(cols))
        grid_lines.append(line)
    return best_cost, grid_lines


def oracle(text):
    rows, cols, weights, terms = parse_case(text)
    cost, grid_lines = solve_canonical(rows, cols, weights, terms)
    verify_plan(rows, cols, weights, terms, cost, grid_lines)
    if rows * cols <= 10:
        assert cost == brute_cost(rows, cols, weights, terms)
    elif rows * cols <= 80 or len(terms) <= 4:
        assert cost == spfa_oracle_cost(rows, cols, weights, terms)
    return f"{cost}\n" + "\n".join(grid_lines) + "\n"


def rand_terms(rng, rows, cols, k):
    all_cells = [(r, c) for r in range(rows) for c in range(cols)]
    return rng.sample(all_cells, k)


def make_snake_grid(rows, cols, high=1000, low=1):
    grid = [[high] * cols for _ in range(rows)]
    for r in range(rows):
        if r % 2 == 0:
            for c in range(cols):
                grid[r][c] = low
        else:
            edge = cols - 1 if (r // 2) % 2 == 0 else 0
            grid[r][edge] = low
    return grid


def main():
    assert oracle(SAMPLE_1) == SAMPLE_1_OUT
    assert oracle(SAMPLE_2) == SAMPLE_2_OUT

    root = Path(__file__).resolve().parent
    suite = Suite(
        "NPOWM",
        oracle,
        root,
        min_random_seeds=32,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample(SAMPLE_1)
    suite.add("01_sample", "sample2", SAMPLE_2)

    suite.add("02_tiny", "1x1_k1_min", format_case(1, 1, [[1]], [(0, 0)]))
    suite.add("02_tiny", "1x1_k1_maxval", format_case(1, 1, [[1000]], [(0, 0)]))
    suite.add("02_tiny", "1x2_k1", format_case(1, 2, [[5, 9]], [(0, 1)]))
    suite.add("02_tiny", "1x2_k2", format_case(1, 2, [[5, 9]], [(0, 0), (0, 1)]))
    suite.add("02_tiny", "2x1_k2", format_case(2, 1, [[7], [3]], [(0, 0), (1, 0)]))
    suite.add("02_tiny", "2x2_k4", format_case(2, 2, [[1, 2], [3, 4]], [(0, 0), (0, 1), (1, 0), (1, 1)]))

    suite.add("03_boundary", "1x100_k1", format_case(1, 100, [[1 + (c % 1000) for c in range(100)]], [(0, 50)]))
    suite.add("03_boundary", "1x100_k2_ends", format_case(1, 100, [[1 + (c * 10) for c in range(100)]], [(0, 0), (0, 99)]))
    suite.add("03_boundary", "1x100_k7", format_case(1, 100, [[1000 - c for c in range(100)]], [(0, 0), (0, 16), (0, 33), (0, 49), (0, 66), (0, 82), (0, 99)]))
    suite.add("03_boundary", "100x1_k2_ends", format_case(100, 1, [[1000] for _ in range(100)], [(0, 0), (99, 0)]))
    suite.add("03_boundary", "100x1_k7", format_case(100, 1, [[1 + (r * 7) % 1000] for r in range(100)], [(0, 0), (15, 0), (31, 0), (47, 0), (63, 0), (79, 0), (99, 0)]))
    suite.add("03_boundary", "2x100_k7", format_case(2, 100, [[1 + (c % 9) for c in range(100)], [1 + ((c + 4) % 9) for c in range(100)]], [(0, 0), (1, 0), (0, 33), (1, 50), (0, 66), (1, 99), (0, 99)]))
    suite.add("03_boundary", "100x2_k7_corners", format_case(100, 2, [[1 + (r % 13) for _ in range(2)] for r in range(100)], [(0, 0), (0, 1), (33, 0), (50, 1), (66, 0), (99, 0), (99, 1)]))
    suite.add("03_boundary", "14x14_k7", format_case(14, 14, [[1 + ((r * 14 + c) % 1000) for c in range(14)] for r in range(14)], [(0, 0), (0, 13), (13, 0), (13, 13), (6, 6), (2, 11), (11, 2)]))

    suite.add("04_structured", "equal_10x10_k7", format_case(10, 10, [[5] * 10 for _ in range(10)], [(0, 0), (0, 9), (9, 0), (9, 9), (4, 4), (4, 5), (5, 4)]))
    suite.add("04_structured", "checkerboard_8x8_k6", format_case(8, 8, [[1 if (r + c) % 2 == 0 else 1000 for c in range(8)] for r in range(8)], [(0, 0), (0, 7), (7, 0), (7, 7), (3, 3), (4, 4)]))
    suite.add("04_structured", "row_inc_10x10_k5", format_case(10, 10, [[(r + 1) * 100 for _ in range(10)] for r in range(10)], [(9, 0), (9, 3), (9, 6), (9, 9), (0, 5)]))
    suite.add("04_structured", "col_inc_10x10_k5", format_case(10, 10, [[(c + 1) * 100 for c in range(10)] for _ in range(10)], [(0, 9), (3, 9), (6, 9), (9, 9), (5, 0)]))
    rings = [[min(r, c, 8 - r, 8 - c) * 200 + 1 for c in range(9)] for r in range(9)]
    suite.add("04_structured", "rings_9x9_k5", format_case(9, 9, rings, [(0, 0), (0, 8), (8, 0), (8, 8), (4, 4)]))

    suite.add("05_adversarial", "wall_detour_10x20_k2", format_case(10, 20, [[1 if (r == 0 or r == 9 or c == 0 or c == 19) else 1000 for c in range(20)] for r in range(10)], [(4, 1), (4, 18)]))
    suite.add("05_adversarial", "equal_ties_10x20_k7", format_case(10, 20, [[1000] * 20 for _ in range(10)], [(0, 0), (0, 19), (9, 0), (9, 19), (4, 6), (5, 13), (2, 10)]))
    suite.add("05_adversarial", "equal_ties_20x10_k7", format_case(20, 10, [[1] * 10 for _ in range(20)], [(0, 0), (0, 9), (19, 0), (19, 9), (7, 3), (12, 6), (10, 4)]))
    snake = make_snake_grid(14, 14, high=1000, low=1)
    suite.add("05_adversarial", "snake_14x14_k7", format_case(14, 14, snake, [(0, 0), (2, 7), (4, 2), (6, 12), (8, 4), (10, 11), (12, 0)]))

    shapes = [
        (3, 3, 2), (3, 4, 3), (4, 5, 4), (5, 5, 5), (6, 6, 6), (8, 8, 7),
        (10, 10, 7), (10, 20, 7), (20, 10, 7), (14, 14, 7), (100, 2, 7), (2, 100, 7),
        (1, 100, 7), (100, 1, 7), (5, 40, 7), (40, 5, 7), (8, 25, 7), (25, 8, 7),
    ]
    for seed in range(36):
        rng = random.Random(20260000 + seed * 7919)
        rows, cols, k = shapes[seed % len(shapes)]
        if seed % 6 == 0:
            grid = [[rng.choice([1, 2, 10, 500, 1000]) for _ in range(cols)] for _ in range(rows)]
        elif seed % 6 == 1:
            grid = [[rng.randint(1, 1000) for _ in range(cols)] for _ in range(rows)]
        elif seed % 6 == 2:
            grid = [[rng.randint(1, 5) for _ in range(cols)] for _ in range(rows)]
        elif seed % 6 == 3:
            grid = [[rng.randint(900, 1000) for _ in range(cols)] for _ in range(rows)]
        elif seed % 6 == 4:
            grid = [[1 if rng.random() < 0.35 else 1000 for _ in range(cols)] for _ in range(rows)]
        else:
            grid = [[rng.randint(1, 1000) for _ in range(cols)] for _ in range(rows)]
        terms = rand_terms(rng, rows, cols, k)
        suite.add("06_random", f"s{seed:02d}", format_case(rows, cols, grid, terms), seed=seed)

    exh_grid = [[3, 7], [5, 2]]
    cells_2x2 = [(0, 0), (0, 1), (1, 0), (1, 1)]
    for mask in range(1, 16):
        terms = [cells_2x2[b] for b in range(4) if (mask >> b) & 1]
        suite.add("07_exhaustive", f"m{mask:02d}", format_case(2, 2, exh_grid, terms))

    max_in_20x10 = format_case(
        20, 10, [[1000] * 10 for _ in range(20)],
        [(19, 9), (18, 9), (17, 9), (16, 9), (15, 9), (14, 9), (13, 9)],
    )
    assert len(max_in_20x10.encode("utf-8")) == MAX_INPUT_BYTES
    suite.add("08_max_input", "20x10_k7_all1000", max_in_20x10)
    suite.add(
        "08_max_input", "10x20_k7_all1000",
        format_case(
            10, 20, [[1000] * 20 for _ in range(10)],
            [(9, 19), (9, 18), (9, 17), (9, 16), (9, 15), (9, 14), (9, 13)],
        ),
    )

    max_out_case = format_case(
        100, 2, [[1000, 1000] for _ in range(100)],
        [(0, 0), (0, 1), (49, 0), (49, 1), (98, 0), (99, 0), (99, 1)],
    )
    max_out_text = oracle(max_out_case)
    assert len(max_out_text.encode("utf-8")) == MAX_OUTPUT_BYTES
    suite.add("09_max_output", "100x2_k7_all1000", max_out_case)

    suite.add(
        "10_format", "extra_spaces_blanks",
        "\n  3   3   2  \n\n 1  2  3\n\n1   2   3 \n1 2 3\n\n 1  2\n3   3\n\n",
        raw=True,
        expected=oracle(SAMPLE_1),
    )
    suite.add(
        "10_format", "leading_spaces",
        "   4 5 4\n   1 4 5 1 2\n   2 2 2 2 7\n   2 4 1 4 5\n   3 2 1 7 1\n   1 1\n   1 5\n   4 1\n   4 4\n",
        raw=True,
        expected=oracle(SAMPLE_2),
    )

    suite.add(
        "11_state", "sample2_reversed_terms",
        format_case(4, 5, [[1, 4, 5, 1, 2], [2, 2, 2, 2, 7], [2, 4, 1, 4, 5], [3, 2, 1, 7, 1]], [(3, 3), (3, 0), (0, 4), (0, 0)]),
    )
    suite.add(
        "11_state", "sample2_transposed",
        format_case(5, 4, [[1, 2, 2, 3], [4, 2, 4, 2], [5, 2, 1, 1], [1, 2, 4, 7], [2, 7, 5, 1]], [(0, 0), (4, 0), (0, 3), (3, 3)]),
    )

    suite.add("12_numeric", "all_ones_10x20_k7", format_case(10, 20, [[1] * 20 for _ in range(10)], [(0, 0), (0, 19), (9, 0), (9, 19), (5, 5), (5, 14), (2, 10)]))
    suite.add("12_numeric", "all_1000_100x2_k2", format_case(100, 2, [[1000, 1000] for _ in range(100)], [(0, 0), (99, 1)]))
    suite.add("12_numeric", "ratio_1000x_10x10_k4", format_case(10, 10, [[1 if r == 5 or c == 5 else 1000 for c in range(10)] for r in range(10)], [(0, 5), (9, 5), (5, 0), (5, 9)]))

    rng_lr = random.Random(20269991)
    for idx, (rows, cols) in enumerate(((10, 20), (20, 10), (14, 14), (100, 2), (2, 100))):
        grid = [[rng_lr.randint(1, 1000) for _ in range(cols)] for _ in range(rows)]
        terms = rand_terms(rng_lr, rows, cols, 7)
        suite.add("13_long_run", f"lr{idx}_{rows}x{cols}_k7", format_case(rows, cols, grid, terms))

    suite.add(
        "14_extreme", "max_20x10_k7_full_weight",
        format_case(20, 10, [[1000] * 10 for _ in range(20)], [(0, 0), (0, 9), (19, 0), (19, 9), (10, 0), (10, 9), (9, 4)]),
    )
    suite.add(
        "14_extreme", "max_100x2_k7_high_cost",
        format_case(100, 2, [[1000, 1000] for _ in range(100)], [(0, 0), (25, 1), (50, 0), (75, 1), (99, 0), (99, 1), (0, 1)]),
    )

    crlf_case = format_case(3, 3, [[1, 2, 3], [1, 2, 3], [1, 2, 3]], [(0, 1), (2, 2)], sep="\t", line_end="\r\n")
    suite.add("15_envelope", "crlf_tabs", crlf_case, raw=True, expected=oracle(SAMPLE_1))
    no_eof_nl = "03 03 02\n0001 0002 0003\n0001 0002 0003\n0001 0002 0003\n01 02\n03 03"
    suite.add("15_envelope", "leading_zeros_no_eof_nl", no_eof_nl, raw=True, expected=oracle(SAMPLE_1))
    trailing_sp = "3 3 2   \n1 2 3   \n1 2 3   \n1 2 3   \n1 2   \n3 3   \n"
    suite.add("15_envelope", "trailing_spaces", trailing_sp, raw=True, expected=oracle(SAMPLE_1))

    deep_snake_10x20 = make_snake_grid(10, 20, high=1000, low=1)
    suite.add("16_recursion", "deep_snake_10x20_k2", format_case(10, 20, deep_snake_10x20, [(0, 0), (8, 19)]))
    deep_snake_20x10 = make_snake_grid(20, 10, high=1000, low=1)
    suite.add("16_recursion", "deep_snake_20x10_k7", format_case(20, 10, deep_snake_20x10, [(0, 0), (4, 5), (8, 2), (12, 8), (16, 1), (18, 9), (2, 9)]))

    suite.add("17_memory", "max_states_10x20_k7", format_case(10, 20, [[(r * 20 + c) % 997 + 1 for c in range(20)] for r in range(10)], [(0, 0), (0, 10), (0, 19), (9, 0), (9, 10), (9, 19), (4, 9)]))

    suite.skip("18_precision", "All cell weights and answers are exact integers in [1, 200000] with no floating-point, division, or modulo operations.")
    suite.skip("19_collision", "Grid cells and terminal masks use dense array indexing 0..199 and 0..127 with no hash table or modular key mapping.")

    hub_grid = [
        [100, 100, 100, 100, 100],
        [100, 10, 2, 10, 100],
        [100, 2, 1, 2, 100],
        [100, 10, 2, 10, 100],
        [100, 100, 100, 100, 100],
    ]
    suite.add("20_heuristic_trap", "steiner_hub_4term", format_case(5, 5, hub_grid, [(1, 2), (2, 1), (2, 3), (3, 2)]))
    star_grid = [
        [999, 999, 1, 999, 999],
        [999, 999, 1, 999, 999],
        [1, 1, 1, 1, 1],
        [999, 999, 1, 999, 999],
        [999, 999, 1, 999, 999],
    ]
    suite.add("20_heuristic_trap", "star_center_hub", format_case(5, 5, star_grid, [(0, 2), (2, 0), (2, 4), (4, 2)]))
    detour_grid = [
        [1, 1000, 1000, 1000, 1],
        [1, 1000, 1, 1000, 1],
        [1, 1, 1, 1, 1],
    ]
    suite.add("20_heuristic_trap", "direct_vs_detour", format_case(3, 5, detour_grid, [(0, 0), (0, 4)]))
    overlap_grid = [
        [1, 1000, 1, 1000, 1],
        [1, 1, 1, 1, 1],
        [1, 1000, 1, 1000, 1],
    ]
    suite.add("20_heuristic_trap", "shared_merge_node", format_case(3, 5, overlap_grid, [(0, 0), (2, 0), (0, 4), (2, 4)]))

    report = suite.write()
    print(f"generated {report['case_count']} cases, max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B")


if __name__ == "__main__":
    main()
