#!/usr/bin/env python3
import itertools
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT
while TOOLS != TOOLS.parent and not (TOOLS / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    TOOLS = TOOLS.parent
sys.path.insert(0, str(TOOLS / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

ORACLE_CACHE = {}


def parse_grids(text):
    tokens = text.split()
    pos = 0
    total = len(tokens)
    grids = []
    while pos < total:
        rows = int(tokens[pos])
        cols = int(tokens[pos + 1])
        pos += 2
        cells = tuple(int(tokens[pos + idx]) for idx in range(rows * cols))
        pos += rows * cols
        grids.append((rows, cols, cells))
    return grids


def format_grid(rows, cols, cells):
    lines = [f"{rows} {cols}"]
    for row_idx in range(rows):
        row = cells[row_idx * cols:(row_idx + 1) * cols]
        lines.append(" ".join(str(val) for val in row))
    return "\n".join(lines)


def format_grids(grids):
    return "\n".join(format_grid(rows, cols, cells) for rows, cols, cells in grids) + "\n"


def canonical_key(rows, cols, cells):
    best = None
    for transform in range(8):
        use_transpose = (transform & 4) != 0
        flip_row = (transform & 2) != 0
        flip_col = (transform & 1) != 0
        out_rows = cols if use_transpose else rows
        out_cols = rows if use_transpose else cols
        mapped = []
        for r_idx in range(out_rows):
            mr = (out_rows - 1 - r_idx) if flip_row else r_idx
            for c_idx in range(out_cols):
                mc = (out_cols - 1 - c_idx) if flip_col else c_idx
                sr = mc if use_transpose else mr
                sc = mr if use_transpose else mc
                mapped.append(cells[sr * cols + sc])
        candidate = (out_rows, out_cols, tuple(mapped))
        if best is None or candidate < best:
            best = candidate
    return best


def cross_product_edges(rows, cols, cells):
    ord_coords = []
    ord_index = {}
    for r_idx in range(rows):
        for c_idx in range(cols):
            if cells[r_idx * cols + c_idx] == 0:
                ord_index[(r_idx, c_idx)] = len(ord_coords)
                ord_coords.append((r_idx, c_idx))
    ord_count = len(ord_coords)
    direct = [0] * ord_count
    cond = [[] for _ in range(ord_count)]
    for i_idx in range(ord_count):
        r1, c1 = ord_coords[i_idx]
        for j_idx in range(ord_count):
            if i_idx == j_idx:
                continue
            r2, c2 = ord_coords[j_idx]
            r_lo, r_hi = (r1, r2) if r1 < r2 else (r2, r1)
            c_lo, c_hi = (c1, c2) if c1 < c2 else (c2, c1)
            dr = r2 - r1
            dc = c2 - c1
            blocked = False
            req_mask = 0
            for rr in range(r_lo, r_hi + 1):
                for cc in range(c_lo, c_hi + 1):
                    if (rr == r1 and cc == c1) or (rr == r2 and cc == c2):
                        continue
                    if (rr - r1) * dc == (cc - c1) * dr:
                        val = cells[rr * cols + cc]
                        if val == 1:
                            blocked = True
                            break
                        if val == 0:
                            req_mask |= 1 << ord_index[(rr, cc)]
                if blocked:
                    break
            if not blocked:
                if req_mask == 0:
                    direct[i_idx] |= 1 << j_idx
                else:
                    cond[i_idx].append((1 << j_idx, req_mask))
    return ord_count, direct, cond


def count_with_dfs(rows, cols, cells):
    ord_count, direct, cond = cross_product_edges(rows, cols, cells)
    if ord_count <= 1:
        return ord_count
    full_mask = (1 << ord_count) - 1
    total = 0

    def walk(cur, visited):
        nonlocal total
        if visited == full_mask:
            total += 1
            return
        unvisited = full_mask ^ visited
        candidates = unvisited & direct[cur]
        for target_bit, req_mask in cond[cur]:
            if (unvisited & target_bit) and (visited & req_mask) == req_mask:
                candidates |= target_bit
        while candidates:
            low_bit = candidates & -candidates
            candidates ^= low_bit
            walk(low_bit.bit_length() - 1, visited | low_bit)

    for start in range(ord_count):
        walk(start, 1 << start)
    return total


def count_with_pull_dp(rows, cols, cells):
    key = canonical_key(rows, cols, cells)
    cached = ORACLE_CACHE.get(key)
    if cached is not None:
        return cached
    ord_count, direct, cond = cross_product_edges(rows, cols, cells)
    if ord_count <= 1:
        ORACLE_CACHE[key] = ord_count
        return ord_count
    all_adj = [direct[i] for i in range(ord_count)]
    for i in range(ord_count):
        for target_bit, _ in cond[i]:
            all_adj[i] |= target_bit
    full_mask = (1 << ord_count) - 1
    reached = 1
    frontier = 1
    while frontier:
        low_bit = frontier & -frontier
        frontier ^= low_bit
        idx = low_bit.bit_length() - 1
        nxt = all_adj[idx] & (full_mask ^ reached)
        reached |= nxt
        frontier |= nxt
    if reached != full_mask:
        ORACLE_CACHE[key] = 0
        return 0
    dp = [[0] * ord_count for _ in range(1 << ord_count)]
    for idx in range(ord_count):
        dp[1 << idx][idx] = 1
    for mask in range(1, full_mask + 1):
        if (mask & (mask - 1)) == 0:
            continue
        row = dp[mask]
        rem_mask = mask
        while rem_mask:
            v_bit = rem_mask & -rem_mask
            rem_mask ^= v_bit
            v_idx = v_bit.bit_length() - 1
            prev_mask = mask ^ v_bit
            prev_row = dp[prev_mask]
            valid_u = prev_mask & direct[v_idx]
            for u_bit, req_mask in cond[v_idx]:
                if (prev_mask & u_bit) and (prev_mask & req_mask) == req_mask:
                    valid_u |= u_bit
            ways = 0
            while valid_u:
                u_bit = valid_u & -valid_u
                valid_u ^= u_bit
                ways += prev_row[u_bit.bit_length() - 1]
            row[v_idx] = ways
    answer = sum(dp[full_mask])
    ORACLE_CACHE[key] = answer
    return answer


def oracle(text):
    grids = parse_grids(text)
    return "\n".join(str(count_with_pull_dp(rows, cols, cells)) for rows, cols, cells in grids) + "\n"


def verify_oracle_constants():
    assert count_with_pull_dp(1, 1, (0,)) == 1
    assert count_with_pull_dp(2, 2, (0, 0, 0, 0)) == 24
    assert count_with_pull_dp(3, 3, (0, 0, 0, 0, 2, 1, 0, 0, 0)) == 2140
    assert count_with_pull_dp(1, 3, (0, 1, 0)) == 0
    assert count_with_pull_dp(1, 3, (0, 2, 0)) == 2
    assert count_with_pull_dp(1, 3, (0, 0, 0)) == 4
    checks = [
        (1, 1, (0,)),
        (2, 2, (0, 0, 0, 0)),
        (3, 3, (0, 0, 0, 0, 2, 1, 0, 0, 0)),
        (1, 5, (0, 0, 0, 0, 0)),
        (1, 5, (0, 2, 0, 2, 0)),
        (2, 3, (0, 1, 0, 0, 2, 0)),
    ]
    for rows, cols, cells in checks:
        assert count_with_pull_dp(rows, cols, cells) == count_with_dfs(rows, cols, cells)


def make_grid_from_positions(rows, cols, ord_positions, fill_value=2, forbidden_positions=()):
    cells = [fill_value] * (rows * cols)
    for r_idx, c_idx in forbidden_positions:
        cells[r_idx * cols + c_idx] = 1
    for r_idx, c_idx in ord_positions:
        cells[r_idx * cols + c_idx] = 0
    return (rows, cols, tuple(cells))


def make_random_grid(rng, max_ord=8):
    rows = rng.randint(1, 5)
    cols = rng.randint(1, 5)
    total = rows * cols
    ord_count = rng.randint(1, min(max_ord, total))
    indices = list(range(total))
    rng.shuffle(indices)
    cells = [rng.choice((1, 2)) for _ in range(total)]
    for idx in indices[:ord_count]:
        cells[idx] = 0
    return (rows, cols, tuple(cells))


def make_fixed_k_grid(rows, cols, ord_count, rng, fill_pool=(1, 2)):
    total = rows * cols
    indices = list(range(total))
    rng.shuffle(indices)
    cells = [rng.choice(fill_pool) for _ in range(total)]
    for idx in indices[:ord_count]:
        cells[idx] = 0
    return (rows, cols, tuple(cells))


def make_distinct_k_grids(count, ord_count, seed_base, fill_pool=(2,)):
    import random
    rng = random.Random(seed_base)
    seen = set()
    grids = []
    while len(grids) < count:
        if fill_pool == (1, 2):
            cells = [rng.choice((1, 2)) for _ in range(25)]
            idxs = list(range(25))
            rng.shuffle(idxs)
            for idx in idxs[:ord_count]:
                cells[idx] = 0
            grid = (5, 5, tuple(cells))
        else:
            grid = make_fixed_k_grid(5, 5, ord_count, rng, fill_pool)
        key = canonical_key(*grid)
        if key not in seen:
            seen.add(key)
            grids.append(grid)
    return grids


def build_suite():
    verify_oracle_constants()
    suite = Suite(
        "UNLOCK",
        oracle,
        ROOT,
        level=2,
        min_random_seeds=32,
        max_input_bytes=10800,
        max_output_bytes=1080,
    )

    sample_text = (
        "2 2\n"
        "0 0\n"
        "0 0\n"
        "3 3\n"
        "0 0 0\n"
        "0 2 1\n"
        "0 0 0\n"
    )
    suite.sample(sample_text)

    suite.add("02_tiny", "one_cell", format_grid(1, 1, (0,)))
    suite.add("02_tiny", "row_two", format_grid(1, 2, (0, 0)))
    suite.add("02_tiny", "col_two", format_grid(2, 1, (0, 0)))
    suite.add("02_tiny", "line_forbidden", format_grid(1, 3, (0, 1, 0)))
    suite.add("02_tiny", "line_inactive", format_grid(1, 3, (0, 2, 0)))
    suite.add("02_tiny", "single_in_forbidden", format_grid(5, 5, tuple(0 if i == 12 else 1 for i in range(25))))
    suite.add("02_tiny", "single_in_inactive", format_grid(5, 5, tuple(0 if i == 24 else 2 for i in range(25))))

    suite.add("03_boundary", "row_five_all_ord", format_grid(1, 5, (0, 0, 0, 0, 0)))
    suite.add("03_boundary", "col_five_all_ord", format_grid(5, 1, (0, 0, 0, 0, 0)))
    suite.add("03_boundary", "row_five_inactive_mid", format_grid(1, 5, (0, 2, 2, 2, 0)))
    suite.add("03_boundary", "row_five_forbid_mid", format_grid(1, 5, (0, 2, 1, 2, 0)))
    suite.add("03_boundary", "four_by_four_full", format_grid(4, 4, (0,) * 16))
    suite.add(
        "03_boundary",
        "five_by_five_corners_blocked",
        format_grid(
            5,
            5,
            tuple(0 if i in (0, 24) else (1 if i == 12 else 2) for i in range(25)),
        ),
    )
    suite.add(
        "03_boundary",
        "five_by_five_corners_open",
        format_grid(
            5,
            5,
            tuple(0 if i in (0, 24) else (2 if i == 12 else 1) for i in range(25)),
        ),
    )

    checker_ord = [(r, c) for r in range(5) for c in range(5) if (r + c) % 2 == 0]
    suite.add("04_structured", "checker_inactive", format_grid(*make_grid_from_positions(5, 5, checker_ord, 2)))
    suite.add("04_structured", "checker_forbidden", format_grid(*make_grid_from_positions(5, 5, checker_ord, 1)))
    perimeter_ord = [
        (r, c) for r in range(5) for c in range(5) if r in (0, 4) or c in (0, 4)
    ]
    suite.add("04_structured", "perimeter_inactive", format_grid(*make_grid_from_positions(5, 5, perimeter_ord, 2)))
    suite.add("04_structured", "perimeter_forbidden", format_grid(*make_grid_from_positions(5, 5, perimeter_ord, 1)))
    stripes_rows = [(r, c) for r in (0, 2, 4) for c in range(5)]
    suite.add("04_structured", "stripes_rows", format_grid(*make_grid_from_positions(5, 5, stripes_rows, 2)))
    stripes_cols = [(r, c) for r in range(5) for c in (0, 2, 4)]
    suite.add("04_structured", "stripes_cols", format_grid(*make_grid_from_positions(5, 5, stripes_cols, 1)))

    no_three_collinear = [
        (0, 0), (0, 1),
        (1, 2), (1, 3),
        (2, 0), (2, 4),
        (3, 1), (3, 3),
        (4, 2), (4, 4),
    ]
    suite.add("05_adversarial", "no_collinear_ten", format_grid(*make_grid_from_positions(5, 5, no_three_collinear, 2)))
    suite.add(
        "05_adversarial",
        "isolated_dot",
        format_grid(
            5,
            5,
            tuple(0 if i in (0, 24) else 1 for i in range(25)),
        ),
    )
    wall_forbid = [(2, c) for c in range(5)]
    two_halves_ord = [(0, c) for c in range(5)] + [(4, c) for c in range(5)]
    suite.add(
        "05_adversarial",
        "wall_forbidden",
        format_grid(*make_grid_from_positions(5, 5, two_halves_ord, 2, wall_forbid)),
    )
    suite.add(
        "05_adversarial",
        "wall_inactive",
        format_grid(*make_grid_from_positions(5, 5, two_halves_ord, 2)),
    )
    diag_mixed = tuple(
        0 if r == c else (2 if abs(r - c) == 1 else 1)
        for r in range(5) for c in range(5)
    )
    suite.add("05_adversarial", "diag_mixed", format_grid(5, 5, diag_mixed))
    corridor = (
        0, 0, 0, 0, 0,
        1, 1, 1, 1, 0,
        0, 0, 0, 0, 0,
        0, 1, 1, 1, 1,
        0, 0, 0, 0, 1,
    )
    suite.add("05_adversarial", "corridor_sixteen", format_grid(5, 5, corridor))

    def make_random_block(rng, per_seed):
        grids = [make_random_grid(rng, max_ord=7) for _ in range(per_seed)]
        return format_grids(grids)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        all_1x3 = [
            (1, 3, cells)
            for cells in itertools.product((0, 1, 2), repeat=3)
            if 0 in cells
        ]
        all_1x4 = [
            (1, 4, cells)
            for cells in itertools.product((0, 1, 2), repeat=4)
            if 0 in cells
        ]
        all_2x2 = [
            (2, 2, cells)
            for cells in itertools.product((0, 1, 2), repeat=4)
            if 0 in cells
        ]
        yield ("all_1x3", format_grids(all_1x3))
        yield ("all_1x4", format_grids(all_1x4))
        yield ("all_2x2", format_grids(all_2x2))

    suite.exhaustive_cases(make_exhaustive)

    import random
    rng_max_in = random.Random(20261201)
    max_in_grids = [make_fixed_k_grid(5, 5, rng_max_in.randint(1, 8), rng_max_in, (1, 2)) for _ in range(205)]
    suite.add("08_max_input", "bulk_205_grids", format_grids(max_in_grids))

    rng_max_out = random.Random(20261202)
    max_out_grids = [make_fixed_k_grid(5, 5, 12, rng_max_out, (2,)) for _ in range(135)]
    suite.add("09_max_output", "dense_135_k12", format_grids(max_out_grids))

    fmt_text_a = (
        "\n  2   2  \n"
        "  0   0\n"
        "0   0  \n\n\n"
        "3 3\n"
        "0  0  0\n"
        " 0  2  1 \n"
        "0 0 0\n\n"
    )
    suite.add("10_format", "blank_lines_spaces", fmt_text_a, expected=oracle(fmt_text_a), raw=True)
    fmt_text_b = "2 2\r\n0 0\r\n0 0\r\n3 3\r\n0 0 0\r\n0 2 1\r\n0 0 0\r\n"
    suite.add("10_format", "crlf_sample", fmt_text_b, expected=oracle(fmt_text_b), raw=True)

    state_grids_a = [
        (1, 1, (0,)),
        (4, 4, (0,) * 16),
        (1, 3, (0, 1, 0)),
        (4, 4, (0,) * 16),
        (1, 1, (0,)),
        (3, 3, (0, 0, 0, 0, 2, 1, 0, 0, 0)),
        (1, 3, (0, 1, 0)),
    ]
    suite.add("11_state", "mixed_zero_and_large", format_grids(state_grids_a))
    state_grids_b = [(3, 3, (0, 0, 0, 0, 2, 1, 0, 0, 0))] * 10 + [(2, 2, (0, 0, 0, 0))] * 10
    suite.add("11_state", "repeated_blocks", format_grids(state_grids_b))

    max_dense_16 = (
        0, 0, 2, 0, 0,
        0, 2, 0, 0, 2,
        0, 2, 0, 0, 2,
        0, 2, 2, 0, 2,
        0, 0, 2, 0, 0,
    )
    top_16 = tuple(0 if i < 16 else 2 for i in range(25))
    suite.add("12_numeric", "large_64bit_dense", format_grids([(4, 4, (0,) * 16), (5, 5, max_dense_16), (5, 5, top_16)]))
    suite.add(
        "12_numeric",
        "ten_factorial_check",
        format_grids([
            make_grid_from_positions(5, 5, no_three_collinear, 2),
            (2, 5, (0,) * 10),
        ]),
    )

    long_k16 = make_distinct_k_grids(15, 16, 20261301, (2,))
    long_k15 = make_distinct_k_grids(15, 15, 20261302, (2,))
    suite.add("13_long_run", "distinct_k16_x15", format_grids(long_k16))
    suite.add("13_long_run", "distinct_k15_x15", format_grids(long_k15))

    extreme_grids = [
        (4, 4, (0,) * 16),
        (5, 5, max_dense_16),
        (5, 5, top_16),
        make_grid_from_positions(5, 5, perimeter_ord, 2),
        make_grid_from_positions(5, 5, [(r, c) for r in range(5) for c in range(5) if (r * 5 + c) in (0, 1, 2, 3, 4, 5, 7, 9, 10, 12, 14, 15, 17, 19, 20, 24)], 2),
        (5, 5, tuple(0 if i in (0, 1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 13, 14, 15, 16, 24) else 1 for i in range(25))),
    ]
    suite.add("14_extreme", "combined_k16_mix", format_grids(extreme_grids))

    env_no_nl = "2 2\n0 0\n0 0\n3 3\n0 0 0\n0 2 1\n0 0 0"
    suite.add("15_envelope", "no_trailing_newline", env_no_nl, expected=oracle(env_no_nl), raw=True)
    env_leading_zeros = "02\t02\r\n00 00\r\n00\t00\r\n   \r\n03  03 \r\n00 00 00\r\n00 02 01\r\n00 00 00"
    suite.add("15_envelope", "leading_zeros_tabs_crlf", env_leading_zeros, expected=oracle(env_leading_zeros), raw=True)
    env_trailing_ws = "1 5  \n0 2 0 2 0  \n  \t \n5 1\t\n0\n0\n2\n0\n0  \n"
    suite.add("15_envelope", "trailing_spaces_blank_sep", env_trailing_ws, expected=oracle(env_trailing_ws), raw=True)

    suite.skip(
        "16_recursion",
        "Grid dimensions are at most 5 by 5 with at most 16 ordinary keys, so path length cannot exceed 16 and deep recursion is impossible.",
    )

    mem_grids = [
        (5, 5, max_dense_16),
        (5, 5, tuple(0 if (r < 4 and c < 4) else 1 for r in range(5) for c in range(5))),
        (5, 5, tuple(0 if (r < 4 and c < 4) else 2 for r in range(5) for c in range(5))),
    ]
    suite.add("17_memory", "full_dp_table_k16", format_grids(mem_grids))

    suite.skip(
        "18_precision",
        "All inputs are small integers and all outputs are exact integer pattern counts under 16 factorial with no floating-point operations.",
    )

    base_asym = (
        0, 0, 1, 2, 0,
        2, 0, 2, 1, 0,
        0, 1, 0, 0, 2,
        1, 2, 0, 2, 0,
        0, 0, 2, 1, 2,
    )
    transforms = []
    for t_idx in range(8):
        use_t = (t_idx & 4) != 0
        flip_r = (t_idx & 2) != 0
        flip_c = (t_idx & 1) != 0
        mapped = []
        for r_idx in range(5):
            mr = (4 - r_idx) if flip_r else r_idx
            for c_idx in range(5):
                mc = (4 - c_idx) if flip_c else c_idx
                sr = mc if use_t else mr
                sc = mr if use_t else mc
                mapped.append(base_asym[sr * 5 + sc])
        transforms.append((5, 5, tuple(mapped)))
    collision_distinct = make_distinct_k_grids(48, 8, 20261901, (1, 2))
    suite.add("19_collision", "d4_symmetries_and_distinct", format_grids(transforms + collision_distinct))

    trap_grids = [
        (3, 3, (0, 0, 0, 1, 0, 1, 0, 1, 0)),
        (3, 3, (0, 0, 0, 1, 2, 1, 0, 0, 0)),
        (3, 3, (0, 2, 0, 0, 1, 0, 0, 0, 0)),
        (5, 5, tuple(0 if i in (0, 4, 12, 20, 24) else (2 if i in (2, 10, 14, 22) else 1) for i in range(25))),
    ]
    suite.add("20_heuristic_trap", "non_reversible_and_jump_traps", format_grids(trap_grids))

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, "
        f"seeds={report['random_seed_count']}, "
        f"max_in={report['max_input_bytes']}B, "
        f"max_out={report['max_output_bytes']}B"
    )


if __name__ == "__main__":
    build_suite()
