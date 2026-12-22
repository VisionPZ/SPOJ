#!/usr/bin/env python3
from __future__ import annotations

import pathlib
import random
import sys

ROOT = pathlib.Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite


def parse_case(text: str):
    tokens = text.split()
    pos = 0
    grid_size = int(tokens[pos])
    pos += 1
    grid_chars: list[str] = []
    while len(grid_chars) < grid_size * grid_size:
        tok = tokens[pos]
        pos += 1
        grid_chars.extend(tok)
    alts = [int(tokens[pos + idx]) for idx in range(grid_size * grid_size)]
    return grid_size, grid_chars, alts


def bitset_reachable(grid_size: int, start_pos: int, friend_rows: list[int],
                     allowed_rows: list[int], full_mask: int) -> bool:
    sr, sc = divmod(start_pos, grid_size)
    visited = [0] * grid_size
    start_bit = 1 << sc
    if not (allowed_rows[sr] & start_bit):
        return False
    visited[sr] = start_bit
    frontier = [0] * grid_size
    frontier[sr] = start_bit
    while True:
        changed = False
        new_frontier = [0] * grid_size
        for row in range(grid_size):
            row_bits = frontier[row]
            if row_bits == 0:
                continue
            spread = (row_bits | (row_bits << 1) | (row_bits >> 1)) & full_mask
            for nr in (row - 1, row, row + 1):
                if 0 <= nr < grid_size:
                    add_bits = spread & allowed_rows[nr] & ~visited[nr]
                    if add_bits:
                        visited[nr] |= add_bits
                        new_frontier[nr] |= add_bits
                        changed = True
        if not changed:
            break
        frontier = new_frontier
        all_hit = True
        for row in range(grid_size):
            if (visited[row] & friend_rows[row]) != friend_rows[row]:
                all_hit = False
                break
        if all_hit:
            return True
    for row in range(grid_size):
        if (visited[row] & friend_rows[row]) != friend_rows[row]:
            return False
    return True


def oracle_dsu_min_diff(grid_size: int, grid_chars: list[str], alts: list[int]) -> int:
    start_pos = grid_chars.index("S")
    friends = [idx for idx, ch in enumerate(grid_chars) if ch == "F"]
    if not friends:
        return 0
    unique_alts = sorted(set(alts))
    min_req = min(alts[start_pos], *(alts[f] for f in friends))
    max_req = max(alts[start_pos], *(alts[f] for f in friends))
    full_mask = (1 << grid_size) - 1
    friend_rows = [0] * grid_size
    for f in friends:
        friend_rows[f // grid_size] |= 1 << (f % grid_size)

    def build_allowed(low_val: int, high_val: int) -> list[int]:
        rows = [0] * grid_size
        for idx in range(grid_size):
            base = idx * grid_size
            mask = 0
            for col in range(grid_size):
                v = alts[base + col]
                if low_val <= v <= high_val:
                    mask |= 1 << col
            rows[idx] = mask
        return rows

    low_candidates = [v for v in unique_alts if v <= min_req]
    high_candidates = [v for v in unique_alts if v >= max_req]

    def can_with_diff(diff: int) -> bool:
        h_idx = 0
        h_len = len(high_candidates)
        for low_val in low_candidates:
            limit = low_val + diff
            if limit < max_req:
                continue
            while h_idx + 1 < h_len and high_candidates[h_idx + 1] <= limit:
                h_idx += 1
            high_val = high_candidates[h_idx]
            if high_val > limit:
                continue
            allowed = build_allowed(low_val, high_val)
            if bitset_reachable(grid_size, start_pos, friend_rows, allowed, full_mask):
                return True
        return False

    lo = max_req - min_req
    hi = unique_alts[-1] - unique_alts[0]
    while lo < hi:
        mid = (lo + hi) // 2
        if can_with_diff(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo


def oracle(text: str) -> str:
    grid_size, grid_chars, alts = parse_case(text)
    return f"{oracle_dsu_min_diff(grid_size, grid_chars, alts)}\n"


def format_case(grid: list[str], alts: list[list[int]]) -> str:
    n = len(grid)
    lines = [str(n)]
    lines.extend(grid)
    for row in alts:
        lines.append(" ".join(str(x) for x in row))
    return "\n".join(lines) + "\n"


def brute_small(grid_size: int, grid_chars: list[str], alts: list[int]) -> int:
    start_pos = grid_chars.index("S")
    friends = [idx for idx, ch in enumerate(grid_chars) if ch == "F"]
    vals = sorted(set(alts))
    best = vals[-1] - vals[0]
    for i, low_val in enumerate(vals):
        if alts[start_pos] < low_val:
            break
        for high_val in vals[i:]:
            if high_val - low_val >= best:
                break
            if alts[start_pos] > high_val:
                continue
            seen = {start_pos}
            stack = [start_pos]
            while stack:
                cur = stack.pop()
                cr, cc = divmod(cur, grid_size)
                for dr in (-1, 0, 1):
                    for dc in (-1, 0, 1):
                        if dr == 0 and dc == 0:
                            continue
                        nr, nc = cr + dr, cc + dc
                        if 0 <= nr < grid_size and 0 <= nc < grid_size:
                            nxt = nr * grid_size + nc
                            if nxt not in seen and low_val <= alts[nxt] <= high_val:
                                seen.add(nxt)
                                stack.append(nxt)
            if all(f in seen for f in friends):
                best = high_val - low_val
                break
    return best


def verify_oracle_sanity():
    sample = "3\nS..\n.FF\n...\n3 2 4\n7 4 2\n2 3 1\n"
    assert oracle(sample) == "2\n"
    trap_diag = "3\nS..\n...\n..F\n5 99 99\n99 5 99\n99 99 5\n"
    assert oracle(trap_diag) == "0\n"
    trap_low = "3\nS.F\n...\n...\n5 99 5\n4 4 4\n99 99 99\n"
    assert oracle(trap_low) == "1\n"
    trap_high = "3\nS.F\n...\n...\n5 1 5\n6 6 6\n1 1 1\n"
    assert oracle(trap_high) == "1\n"


def make_grid(n: int, start: tuple[int, int], friends: list[tuple[int, int]]) -> list[str]:
    rows = [["." for _ in range(n)] for _ in range(n)]
    rows[start[0]][start[1]] = "S"
    for fr, fc in friends:
        rows[fr][fc] = "F"
    return ["".join(r) for r in rows]


def main():
    verify_oracle_sanity()
    max_input_bytes = 3 + 50 * 51 + 50 * 50 * 7
    max_output_bytes = 7
    suite = Suite(
        "CLZBICYC",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=max_input_bytes,
        max_output_bytes=max_output_bytes,
    )

    suite.sample("3\nS..\n.FF\n...\n3 2 4\n7 4 2\n2 3 1\n")

    suite.add("02_tiny", "n2_equal", format_case(["S.", ".F"], [[7, 7], [7, 7]]))
    suite.add("02_tiny", "n2_diag_min", format_case(["S.", ".F"], [[1, 9], [8, 2]]))
    suite.add("02_tiny", "n2_all_friends", format_case(["SF", "FF"], [[1, 5], [9, 3]]))
    suite.add("02_tiny", "n2_extreme_pair", format_case(["S.", ".F"], [[1, 500000], [500000, 999999]]))

    suite.add("03_boundary", "n2_min_alt_step", format_case(["SF", ".."], [[1, 2], [3, 4]]))
    suite.add("03_boundary", "n50_all_one", format_case(make_grid(50, (0, 0), [(49, 49)]), [[1] * 50 for _ in range(50)]))
    suite.add("03_boundary", "n50_all_max", format_case(make_grid(50, (24, 24), [(0, 49), (49, 0)]), [[999999] * 50 for _ in range(50)]))
    suite.add(
        "03_boundary",
        "n50_all_req_extremes",
        format_case(
            make_grid(50, (0, 0), [(0, 49), (49, 0), (49, 49)]),
            [[1 if (r, c) == (0, 0) else (999999 if (r, c) == (49, 49) else 500000) for c in range(50)] for r in range(50)],
        ),
    )
    suite.add("03_boundary", "n3_diag_shortcut", format_case(["S..", "...", "..F"], [[5, 99, 99], [99, 5, 99], [99, 99, 5]]))

    suite.add(
        "04_structured",
        "n20_sorted",
        format_case(
            make_grid(20, (0, 0), [(19, 19), (10, 10)]),
            [[r * 20 + c + 1 for c in range(20)] for r in range(20)],
        ),
    )
    suite.add(
        "04_structured",
        "n20_reverse",
        format_case(
            make_grid(20, (0, 19), [(19, 0), (9, 9)]),
            [[400 - (r * 20 + c) for c in range(20)] for r in range(20)],
        ),
    )
    suite.add(
        "04_structured",
        "n25_checkerboard",
        format_case(
            make_grid(25, (0, 0), [(24, 24), (12, 12)]),
            [[1 if (r + c) % 2 == 0 else 999999 for c in range(25)] for r in range(25)],
        ),
    )
    suite.add(
        "04_structured",
        "n21_rings",
        format_case(
            make_grid(21, (10, 10), [(0, 0), (0, 20), (20, 0), (20, 20)]),
            [[max(abs(r - 10), abs(c - 10)) * 1000 + 1 for c in range(21)] for r in range(21)],
        ),
    )
    suite.add(
        "04_structured",
        "n25_stripes",
        format_case(
            make_grid(25, (12, 0), [(12, 24)]),
            [[100 if c % 2 == 0 else 200 for c in range(25)] for r in range(25)],
        ),
    )
    all_f_20 = [(r, c) for r in range(20) for c in range(20) if (r, c) != (10, 10)]
    suite.add(
        "04_structured",
        "n20_all_friends",
        format_case(
            make_grid(20, (10, 10), all_f_20),
            [[1000 + (r * 37 + c * 91) % 50000 for c in range(20)] for r in range(20)],
        ),
    )

    n = 15
    moat_alts = [[500 for _ in range(n)] for _ in range(n)]
    for i in range(n):
        moat_alts[i][n - 1 - i] = 999999
    moat_alts[7][7] = 501
    suite.add("05_adversarial", "diag_cross_8dir", format_case(make_grid(n, (0, 0), [(14, 14)]), moat_alts))

    n = 30
    spiral_alts = [[999999 for _ in range(n)] for _ in range(n)]
    for r in range(0, n, 4):
        for c in range(n):
            spiral_alts[r][c] = 100 + r + c
        if r + 4 < n:
            bridge_col = n - 1 if (r // 4) % 2 == 0 else 0
            for dr in range(1, 4):
                spiral_alts[r + dr][bridge_col] = 100 + r + dr + bridge_col
    suite.add("05_adversarial", "spiral_corridor", format_case(make_grid(n, (0, 0), [(28, 29)]), spiral_alts))

    n = 50
    checker_alts = [[0] * n for _ in range(n)]
    low_v = 2
    high_v = 1252
    for r in range(n):
        for c in range(n):
            if (r, c) == (0, 0):
                checker_alts[r][c] = 1250
            elif (r, c) == (n - 1, n - 1):
                checker_alts[r][c] = 1251
            elif (r, c) == (n - 2, n - 2):
                checker_alts[r][c] = 1
            elif (r, c) in ((n - 2, n - 1), (n - 1, n - 2)):
                checker_alts[r][c] = 2500 if (r, c) == (n - 2, n - 1) else 2499
            elif (r + c) % 2 == 0 and low_v <= 1249:
                checker_alts[r][c] = low_v
                low_v += 1
            elif high_v <= 2498:
                checker_alts[r][c] = high_v
                high_v += 1
            else:
                checker_alts[r][c] = low_v
                low_v += 1
    suite.add("05_adversarial", "n50_distinct_checker", format_case(make_grid(n, (0, 0), [(n - 1, n - 1)]), checker_alts))

    n = 50
    bridge_alts = [[200000 + r * n + c for c in range(n)] for r in range(n)]
    f_set = set()
    for r in [4, 10, 16, 22, 28, 34, 40]:
        for c in range(0, 49):
            f_set.add((r, c))
    for r in range(4, 41):
        f_set.add((r, 49))
    for r in range(n):
        for c in range(n):
            if (r, c) in f_set:
                bridge_alts[r][c] = 250001 + r * n + c
            elif any((r + dr, c + dc) in f_set for dr in (-1, 0, 1) for dc in (-1, 0, 1)):
                bridge_alts[r][c] = 900000 + r * n + c
    bridge_idx = 1
    for r in [4, 10, 16, 22, 28, 34, 40]:
        for c in range(1, 46, 3):
            bridge_alts[r - 2][c] = 2 * bridge_idx
            bridge_alts[r - 1][c] = 500000 + bridge_idx
            bridge_alts[r - 2][c - 1] = 950000 + 2 * bridge_idx
            bridge_alts[r - 2][c + 1] = 950001 + 2 * bridge_idx
            bridge_idx += 1
    bridge_alts[0][0] = 250000
    bridge_alts[40][49] = 250002
    suite.add("05_adversarial", "n50_multi_bridges", format_case(make_grid(n, (0, 0), [(40, 49)]), bridge_alts))

    def make_random(rng: random.Random, _per_seed: int) -> str:
        mode = rng.randrange(4)
        if mode == 0:
            size = rng.randint(2, 12)
            max_v = rng.choice([3, 10, 30, 100])
        elif mode == 1:
            size = rng.randint(10, 28)
            max_v = rng.choice([50, 500, 2500, 999999])
        elif mode == 2:
            size = rng.randint(25, 45)
            max_v = rng.choice([20, 200, 5000, 999999])
        else:
            size = 50
            max_v = rng.choice([15, 250, 2500, 999999])
        cells = [(r, c) for r in range(size) for c in range(size)]
        start_pt = rng.choice(cells)
        other_cells = [pt for pt in cells if pt != start_pt]
        if rng.random() < 0.15:
            f_cnt = len(other_cells)
        else:
            f_cnt = rng.randint(1, min(len(other_cells), max(2, size * 2)))
        friends = rng.sample(other_cells, f_cnt)
        if rng.random() < 0.25 and max_v >= size * size:
            vals = rng.sample(range(1, max_v + 1), size * size)
            alt_grid = [vals[r * size:(r + 1) * size] for r in range(size)]
        elif rng.random() < 0.25:
            alt_grid = [[rng.choice([1, 2, 500000, 999998, 999999]) for _ in range(size)] for _ in range(size)]
        else:
            alt_grid = [[rng.randint(1, max_v) for _ in range(size)] for _ in range(size)]
        return format_case(make_grid(size, start_pt, friends), alt_grid)

    suite.random_cases(make_random, seeds=32, per_seed=1)

    def make_exhaustive():
        for mask in range(16):
            a00 = 1 if (mask & 1) else 5
            a01 = 1 if (mask & 2) else 5
            a10 = 1 if (mask & 4) else 5
            a11 = 1 if (mask & 8) else 5
            text = format_case(["S.", ".F"], [[a00, a01], [a10, a11]])
            grid_size, grid_chars, alts = parse_case(text)
            assert oracle_dsu_min_diff(grid_size, grid_chars, alts) == brute_small(grid_size, grid_chars, alts)
            yield f"n2_bin_{mask:02d}", text

    suite.exhaustive_cases(make_exhaustive)

    rng_max = random.Random(20261222)
    max_in_alts = [[rng_max.randint(100000, 999999) for _ in range(50)] for _ in range(50)]
    max_in_friends = [(rng_max.randint(0, 49), rng_max.randint(0, 49)) for _ in range(60)]
    max_in_friends = [pt for pt in set(max_in_friends) if pt != (0, 0)]
    suite.add("08_max_input", "n50_6digit_random", format_case(make_grid(50, (0, 0), max_in_friends), max_in_alts))
    max_in_unique_vals = list(range(100000, 102500))
    rng_max.shuffle(max_in_unique_vals)
    max_in_unique = [max_in_unique_vals[r * 50:(r + 1) * 50] for r in range(50)]
    suite.add("08_max_input", "n50_6digit_distinct", format_case(make_grid(50, (25, 25), [(0, 0), (49, 49)]), max_in_unique))

    max_out_alts = [[500000 for _ in range(50)] for _ in range(50)]
    max_out_alts[0][0] = 1
    max_out_alts[49][49] = 999999
    suite.add("09_max_output", "n50_span_max", format_case(make_grid(50, (0, 0), [(49, 49)]), max_out_alts))
    forced_max_out = [[999999 for _ in range(50)] for _ in range(50)]
    for c in range(50):
        forced_max_out[0][c] = 1
    forced_max_out[0][0] = 500000
    forced_max_out[0][49] = 500000
    suite.add("09_max_output", "n50_forced_detour_max", format_case(make_grid(50, (0, 0), [(0, 49)]), forced_max_out))

    suite.add("10_format", "crlf_sample", "3\r\nS..\r\n.FF\r\n...\r\n3 2 4\r\n7 4 2\r\n2 3 1\r\n", raw=True, expected="2\n")
    suite.add("10_format", "blank_and_spaces", "\n  3  \n\n  S . .  \n  . F F \n  . . .  \n\n  3   2  4 \n  7 4  2\n  2  3   1  \n\n", raw=True, expected="2\n")

    suite.add("11_state", "reversed_corners", format_case(make_grid(50, (49, 49), [(0, 0)]), [[100000 + (r * 50 + c) * 3 for c in range(50)] for r in range(50)]))
    suite.add("11_state", "zero_adjacent_edge", format_case(["S.F", "...", "..."], [[1, 999999, 1], [1, 1, 1], [999999, 999999, 999999]]))

    suite.add("12_numeric", "max_diff_minus_one", format_case(["S.F", "...", "..."], [[2, 999999, 999999], [500000, 500000, 500000], [1, 1, 1]]))
    suite.add("12_numeric", "single_min_unused", format_case(["SF.", "...", "..."], [[999999, 999999, 999999], [999999, 1, 999999], [999999, 999999, 999999]]))
    suite.add("12_numeric", "single_min_required", format_case(["S..", ".F.", "..."], [[999999, 999999, 999999], [999999, 1, 999999], [999999, 999999, 999999]]))

    rng_lr = random.Random(20269999)
    lr_vals = list(range(997500, 1000000))
    rng_lr.shuffle(lr_vals)
    lr_alts = [lr_vals[r * 50:(r + 1) * 50] for r in range(50)]
    suite.add("13_long_run", "n50_all_distinct_high", format_case(make_grid(50, (0, 0), [(49, 49)]), lr_alts))
    bands_alts = [[0] * 50 for _ in range(50)]
    lv = 1
    hv = 2500
    for r in range(50):
        for c in range(50):
            if r % 2 == 1:
                bands_alts[r][c] = lv
                lv += 1
            else:
                bands_alts[r][c] = hv
                hv -= 1
    suite.add("13_long_run", "n50_alternating_bands", format_case(make_grid(50, (0, 0), [(49, 49)]), bands_alts))

    all_f_50 = [(r, c) for r in range(50) for c in range(50) if (r, c) != (0, 0)]
    ext_alts = [[100000 + ((r * 50 + c) * 359) % 899999 for c in range(50)] for r in range(50)]
    ext_alts[0][0] = 1
    ext_alts[49][49] = 999999
    suite.add("14_extreme", "n50_all_friends_span", format_case(make_grid(50, (0, 0), all_f_50), ext_alts))

    suite.add("15_envelope", "no_trailing_nl", "3\nS..\n.FF\n...\n3 2 4\n7 4 2\n2 3 1", raw=True, expected="2\n")
    suite.add("15_envelope", "leading_zeros_tabs_crlf", "0003\t\r\nS..\r\n.FF\r\n...\r\n0003\t0002\t0004 \r\n0007\t0004\t0002 \r\n0002\t0003\t0001 \r\n", raw=True, expected="2\n")

    snake_alts = [[999999 for _ in range(50)] for _ in range(50)]
    step_val = 100
    for r in range(0, 50, 2):
        cols = range(50) if (r // 2) % 2 == 0 else range(49, -1, -1)
        for c in cols:
            snake_alts[r][c] = step_val
            step_val += 1
        if r + 2 < 50:
            edge_c = 49 if (r // 2) % 2 == 0 else 0
            snake_alts[r + 1][edge_c] = step_val
            step_val += 1
    suite.add("16_recursion", "n50_deep_snake", format_case(make_grid(50, (0, 0), [(48, 0)]), snake_alts))

    mem_alts = [[900000 + (r * 50 + c) for c in range(50)] for r in range(50)]
    suite.add("17_memory", "n50_max_unique_all_friends", format_case(make_grid(50, (25, 25), [(r, c) for r in range(50) for c in range(50) if (r, c) != (25, 25)]), mem_alts))

    suite.skip(
        "18_precision",
        "All grid altitudes and tiredness differences are exact positive integers under 10^6 with no floating point arithmetic.",
    )

    collision_pool = [1, 2, 1024, 1025, 2048, 2049, 4096, 8192, 16384, 32768, 65536, 131072, 262144, 524288, 999999]
    rng_col = random.Random(20260404)
    col_alts = [[rng_col.choice(collision_pool) for _ in range(50)] for _ in range(50)]
    suite.add("19_collision", "n50_power_of_two_clusters", format_case(make_grid(50, (0, 0), [(49, 49), (25, 25)]), col_alts))

    suite.add("20_heuristic_trap", "fix_low_fails", format_case(["S.F", "...", "..."], [[5, 99, 5], [4, 4, 4], [99, 99, 99]]))
    suite.add("20_heuristic_trap", "fix_high_fails", format_case(["S.F", "...", "..."], [[5, 1, 5], [6, 6, 6], [1, 1, 1]]))
    suite.add(
        "20_heuristic_trap",
        "four_dir_fails",
        format_case(
            ["S...", "....", "....", "...F"],
            [[10, 999, 999, 999], [999, 10, 999, 999], [999, 999, 10, 999], [999, 999, 999, 10]],
        ),
    )
    suite.add(
        "20_heuristic_trap",
        "greedy_first_step",
        format_case(
            ["S...F", ".....", ".....", ".....", "....."],
            [
                [100, 101, 200, 100, 100],
                [100, 100, 200, 100, 100],
                [100, 100, 105, 100, 100],
                [100, 100, 100, 100, 100],
                [100, 100, 100, 100, 100],
            ],
        ),
    )

    suite.write()


if __name__ == "__main__":
    main()
