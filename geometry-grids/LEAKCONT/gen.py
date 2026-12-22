#!/usr/bin/env python3
import itertools
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1] / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

SAMPLE_INPUT = """2
4 6 4 4
1 2 0
2 4 0
3 2 1
3 5 1
50 50 5 10
1 35 1
17 44 0
17 46 1
42 35 1
42 46 0
"""

MAX_INPUT_BYTES = 1953
MAX_OUTPUT_BYTES = 50


def literal_brute_force(grid_rows, grid_cols, existing_cells, new_count):
    existing_set = set(existing_cells)
    empty_cells = [
        (r, c)
        for r in range(1, grid_rows + 1)
        for c in range(1, grid_cols + 1)
        if (r, c) not in existing_set
    ]
    best_area = grid_rows * grid_cols + 1
    for chosen_new in itertools.combinations(empty_cells, new_count):
        all_cells = list(existing_cells) + list(chosen_new)
        total_items = len(all_cells)
        for orient_mask in range(1 << total_items):
            used_row_mask = 0
            used_col_mask = 0
            for idx, (r, c) in enumerate(all_cells):
                if (orient_mask >> idx) & 1:
                    used_col_mask |= 1 << c
                else:
                    used_row_mask |= 1 << r
            row_count = used_row_mask.bit_count()
            col_count = used_col_mask.bit_count()
            area = row_count * grid_cols + col_count * grid_rows - row_count * col_count
            if area < best_area:
                best_area = area
    return best_area


def count_unforced_trees(comp_rows, comp_cols, comp_edges, chosen_rows, chosen_cols):
    adj = {}
    forced = {}
    for r in chosen_rows:
        key = (0, r)
        adj[key] = []
        forced[key] = False
    for c in chosen_cols:
        key = (1, c)
        adj[key] = []
        forced[key] = False
    for r, c in comp_edges:
        in_r = r in chosen_rows
        in_c = c in chosen_cols
        if in_r and in_c:
            adj[(0, r)].append((1, c))
            adj[(1, c)].append((0, r))
        elif in_r:
            forced[(0, r)] = True
        elif in_c:
            forced[(1, c)] = True
    seen = set()
    uncovered = 0
    for start in adj:
        if start in seen:
            continue
        queue = [start]
        seen.add(start)
        node_count = 0
        deg_sum = 0
        has_forced = False
        while queue:
            cur = queue.pop()
            node_count += 1
            if forced[cur]:
                has_forced = True
            neighbors = adj[cur]
            deg_sum += len(neighbors)
            for nxt in neighbors:
                if nxt not in seen:
                    seen.add(nxt)
                    queue.append(nxt)
        edge_count = deg_sum // 2
        if not has_forced and edge_count == node_count - 1:
            uncovered += 1
    return uncovered


def oracle_single_case(grid_rows, grid_cols, existing_cells, new_count):
    existing_count = len(existing_cells)
    row_set = sorted({r for r, _ in existing_cells})
    col_set = sorted({c for _, c in existing_cells})
    used_rows = len(row_set)
    used_cols = len(col_set)
    adj = {}
    for r in row_set:
        adj[(0, r)] = []
    for c in col_set:
        adj[(1, c)] = []
    for r, c in existing_cells:
        adj[(0, r)].append((1, c))
        adj[(1, c)].append((0, r))
    seen = set()
    inf_cost = 1000000
    dp = {(0, 0): 0}
    for r in row_set:
        start = (0, r)
        if start in seen:
            continue
        stack = [start]
        seen.add(start)
        comp_rows = []
        comp_cols = []
        comp_edges = []
        while stack:
            side, node = stack.pop()
            if side == 0:
                comp_rows.append(node)
                for nxt in adj[(0, node)]:
                    comp_edges.append((node, nxt[1]))
                    if nxt not in seen:
                        seen.add(nxt)
                        stack.append(nxt)
            else:
                comp_cols.append(node)
                for nxt in adj[(1, node)]:
                    if nxt not in seen:
                        seen.add(nxt)
                        stack.append(nxt)
        comp_row_count = len(comp_rows)
        comp_col_count = len(comp_cols)
        swapped = comp_row_count > comp_col_count
        small_nodes = comp_cols if swapped else comp_rows
        large_nodes = comp_rows if swapped else comp_cols
        small_len = len(small_nodes)
        large_len = len(large_nodes)
        large_neighbors = {node: [] for node in large_nodes}
        for r_node, c_node in comp_edges:
            if swapped:
                large_neighbors[r_node].append(c_node)
            else:
                large_neighbors[c_node].append(r_node)
        best_for_size = {}
        full_small_set = set(small_nodes)
        full_large_set = set(large_nodes)
        full_uncovered = count_unforced_trees(
            comp_rows,
            comp_cols,
            comp_edges,
            full_large_set if swapped else full_small_set,
            full_small_set if swapped else full_large_set,
        )
        for mask in range(1 << small_len):
            chosen_small = {small_nodes[i] for i in range(small_len) if (mask >> i) & 1}
            forced_large = 0
            for lnode in large_nodes:
                if any(nb not in chosen_small for nb in large_neighbors[lnode]):
                    forced_large += 1
            small_cnt = len(chosen_small)
            prev = best_for_size.get(small_cnt, inf_cost)
            if forced_large < prev:
                best_for_size[small_cnt] = forced_large
        comp_opts = {}
        for small_cnt, low_large in best_for_size.items():
            for large_cnt in range(low_large, large_len + 1):
                if small_cnt == small_len and large_cnt == large_len:
                    u_val = full_uncovered
                else:
                    u_val = 0
                key = (large_cnt, small_cnt) if swapped else (small_cnt, large_cnt)
                prev_u = comp_opts.get(key, inf_cost)
                if u_val < prev_u:
                    comp_opts[key] = u_val
        next_dp = {}
        for (a, b), cur_u in dp.items():
            for (da, db), du in comp_opts.items():
                nk = (a + da, b + db)
                nv = cur_u + du
                if nv < next_dp.get(nk, inf_cost):
                    next_dp[nk] = nv
        dp = next_dp
    empty_rows = grid_rows - used_rows
    empty_cols = grid_cols - used_cols
    total_items = existing_count + new_count
    best_area = grid_rows * grid_cols + 1
    if empty_rows <= new_count or empty_cols <= new_count:
        best_area = grid_rows * grid_cols
    for (a, b), base_u in dp.items():
        if base_u > new_count:
            continue
        spare = new_count - base_u
        max_x = min(empty_rows, spare)
        for x in range(max_x + 1):
            total_r = a + x
            if total_r >= grid_rows:
                break
            max_y = min(empty_cols, spare - x)
            for y in range(max_y + 1):
                total_c = b + y
                if total_c >= grid_cols:
                    break
                area = total_r * grid_cols + total_c * grid_rows - total_r * total_c
                if area >= total_items and area < best_area:
                    best_area = area
    return best_area


def oracle(text):
    tokens = text.split()
    pos = 0
    test_count = int(tokens[pos])
    pos += 1
    lines = []
    for _ in range(test_count):
        grid_rows = int(tokens[pos])
        grid_cols = int(tokens[pos + 1])
        existing_count = int(tokens[pos + 2])
        new_count = int(tokens[pos + 3])
        pos += 4
        existing_cells = []
        for _ in range(existing_count):
            r = int(tokens[pos])
            c = int(tokens[pos + 1])
            pos += 3
            existing_cells.append((r, c))
        lines.append(str(oracle_single_case(grid_rows, grid_cols, existing_cells, new_count)))
    return "\n".join(lines) + "\n"


def format_block(cases):
    out = [str(len(cases))]
    for grid_rows, grid_cols, new_count, cells in cases:
        out.append(f"{grid_rows} {grid_cols} {len(cells)} {new_count}")
        for r, c, d in cells:
            out.append(f"{r} {c} {d}")
    return "\n".join(out) + "\n"


def make_path_cells(row_offset, col_offset, edge_count, rng):
    cells = []
    r = row_offset
    c = col_offset
    for step in range(edge_count):
        cells.append((r, c, rng.randint(0, 1)))
        if step % 2 == 0:
            r += 1
        else:
            c += 1
    return cells


def make_cycle_cells(edge_count, rng):
    half = edge_count // 2
    cells = []
    for i in range(half):
        cells.append((i + 1, i + 1, rng.randint(0, 1)))
        cells.append((i + 1, ((i + 1) % half) + 1, rng.randint(0, 1)))
    return cells


def make_random_case(rng, mode="mixed"):
    if mode == "small":
        grid_rows = rng.randint(2, 6)
        grid_cols = rng.randint(2, 6)
        existing_count = rng.randint(1, min(8, grid_rows * grid_cols - 1))
        new_count = rng.randint(1, min(8, grid_rows * grid_cols - existing_count))
    elif mode == "medium":
        grid_rows = rng.randint(5, 20)
        grid_cols = rng.randint(5, 20)
        existing_count = rng.randint(1, min(20, grid_rows * grid_cols - 1))
        new_count = rng.randint(1, min(20, grid_rows * grid_cols - existing_count))
    else:
        grid_rows = rng.randint(10, 100)
        grid_cols = rng.randint(10, 100)
        existing_count = rng.randint(1, min(20, grid_rows * grid_cols - 1))
        new_count = rng.randint(1, min(20, grid_rows * grid_cols - existing_count))
    if mode == "clustered":
        row_pool = sorted(rng.sample(range(1, grid_rows + 1), min(grid_rows, rng.randint(2, 8))))
        col_pool = sorted(rng.sample(range(1, grid_cols + 1), min(grid_cols, rng.randint(2, 8))))
        candidates = [(r, c) for r in row_pool for c in col_pool]
        existing_count = min(existing_count, len(candidates))
        if existing_count + new_count > grid_rows * grid_cols:
            new_count = grid_rows * grid_cols - existing_count
        chosen = rng.sample(candidates, existing_count)
    else:
        chosen = []
        used = set()
        while len(chosen) < existing_count:
            r = rng.randint(1, grid_rows)
            c = rng.randint(1, grid_cols)
            if (r, c) not in used:
                used.add((r, c))
                chosen.append((r, c))
    cells = [(r, c, rng.randint(0, 1)) for r, c in chosen]
    return (grid_rows, grid_cols, new_count, cells)


def run_self_asserts():
    assert oracle_single_case(4, 6, [(1, 2), (2, 4), (3, 2), (3, 5)], 4) == 12
    assert oracle_single_case(50, 50, [(1, 35), (17, 44), (17, 46), (42, 35), (42, 46)], 10) == 148
    assert oracle_single_case(100, 100, [(i, i) for i in range(1, 21)], 20) == 1900
    assert oracle_single_case(2, 2, [(1, 1), (1, 2)], 1) == literal_brute_force(2, 2, [(1, 1), (1, 2)], 1)
    check_rng = random.Random(9991)
    for _ in range(40):
        grid_rows = check_rng.randint(2, 4)
        grid_cols = check_rng.randint(2, 4)
        if grid_rows * grid_cols > 12:
            continue
        existing_count = check_rng.randint(1, min(4, grid_rows * grid_cols - 1))
        new_count = check_rng.randint(1, min(2, grid_rows * grid_cols - existing_count))
        pool = [(r, c) for r in range(1, grid_rows + 1) for c in range(1, grid_cols + 1)]
        cells = check_rng.sample(pool, existing_count)
        assert oracle_single_case(grid_rows, grid_cols, cells, new_count) == literal_brute_force(
            grid_rows, grid_cols, cells, new_count
        )


def build_suite():
    run_self_asserts()
    suite = Suite(
        "LEAKCONT",
        oracle,
        ROOT,
        level=2,
        min_random_seeds=32,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )
    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "minimal_1x2", format_block([(1, 2, 1, [(1, 1, 0)])]))
    suite.add("02_tiny", "minimal_2x1", format_block([(2, 1, 1, [(1, 1, 1)])]))
    suite.add("02_tiny", "square_2x2_all", format_block([
        (2, 2, 1, [(1, 1, 0)]),
        (2, 2, 3, [(1, 1, 1)]),
        (2, 2, 2, [(1, 1, 0), (2, 2, 1)]),
        (2, 2, 1, [(1, 1, 0), (1, 2, 1), (2, 1, 0)]),
        (2, 2, 1, [(1, 1, 1), (1, 2, 1)]),
    ]))
    suite.add("02_tiny", "strip_1x40_and_40x1", format_block([
        (1, 40, 20, [(1, i, i & 1) for i in range(1, 21)]),
        (40, 1, 20, [(i, 1, i & 1) for i in range(1, 21)]),
    ]))

    suite.add("03_boundary", "max_grid_min_counts", format_block([
        (100, 100, 1, [(1, 1, 0)]),
        (100, 100, 1, [(100, 100, 1)]),
        (100, 100, 20, [(1, 1, 0)]),
        (100, 100, 1, [(1, i, 0) for i in range(1, 21)]),
    ]))
    suite.add("03_boundary", "corners_and_full", format_block([
        (100, 100, 20, [(1, 1, 0), (1, 100, 1), (100, 1, 1), (100, 100, 0)]),
        (1, 100, 20, [(1, i, 0) for i in range(81, 101)]),
        (100, 1, 20, [(i, 1, 1) for i in range(81, 101)]),
        (5, 8, 20, [(r, c, (r + c) & 1) for r in range(1, 6) for c in range(1, 5)]),
        (4, 10, 20, [(r, c, (r + c) & 1) for r in range(1, 5) for c in range(1, 6)]),
    ]))

    rng_s = random.Random(202601)
    suite.add("04_structured", "single_row_and_col", format_block([
        (100, 100, 20, [(50, i, 0) for i in range(1, 21)]),
        (100, 100, 20, [(50, i, 1) for i in range(1, 21)]),
        (100, 100, 20, [(i, 50, 0) for i in range(1, 21)]),
        (100, 100, 20, [(i, 50, 1) for i in range(1, 21)]),
    ]))
    suite.add("04_structured", "complete_bipartite", format_block([
        (100, 100, 20, [(r, c, (r + c) & 1) for r in range(1, 5) for c in range(1, 6)]),
        (100, 100, 20, [(r, c, 0) for r in range(1, 3) for c in range(1, 11)]),
        (100, 100, 20, [(r, c, 1) for r in range(1, 11) for c in range(1, 3)]),
    ]))
    suite.add("04_structured", "stars_and_cycles", format_block([
        (100, 100, 20, [(1, c, 1) for c in range(1, 21)]),
        (100, 100, 20, [(r, 1, 0) for r in range(1, 21)]),
        (100, 100, 20, make_cycle_cells(10, rng_s) + [(r + 10, c + 10, d) for r, c, d in make_cycle_cells(10, rng_s)]),
        (100, 100, 20, [(i, i, 0) for i in range(1, 11)] + [(i, i + 1, 1) for i in range(1, 11)]),
    ]))

    rng_a = random.Random(202602)
    suite.add("05_adversarial", "tree_path_20_and_cycle_20", format_block([
        (100, 100, 20, make_path_cells(1, 1, 20, rng_a)),
        (100, 100, 20, make_cycle_cells(20, rng_a)),
        (100, 3, 20, [(r, (r % 3) + 1, r & 1) for r in range(1, 21)]),
        (3, 100, 20, [((c % 3) + 1, c, c & 1) for c in range(1, 21)]),
    ]))
    suite.add("05_adversarial", "matching_and_two_trees", format_block([
        (100, 100, 20, [(i, i, i & 1) for i in range(1, 21)]),
        (100, 100, 1, [(i, i, i & 1) for i in range(1, 21)]),
        (100, 100, 20, make_path_cells(1, 1, 10, rng_a) + make_path_cells(30, 30, 10, rng_a)),
        (25, 25, 20, [(i, i, 0) for i in range(1, 21)]),
    ]))

    modes = ["small", "medium", "mixed", "clustered"]
    for seed in range(32):
        rng = random.Random(20260000 + seed * 7919)
        cases = [make_random_case(rng, modes[(seed + i) % 4]) for i in range(10)]
        suite.add("06_random", f"s{seed:02d}", format_block(cases), seed=seed)

    exhaustive_items = []
    pool_2x2 = [(1, 1), (1, 2), (2, 1), (2, 2)]
    idx = 0
    for count in (1, 2, 3):
        for subset in itertools.combinations(pool_2x2, count):
            for new_count in range(1, 4 - count + 1):
                if idx < 12:
                    exhaustive_items.append((2, 2, new_count, [(r, c, 0) for r, c in subset]))
                idx += 1
    suite.add("07_exhaustive", "all_2x2_shapes", format_block(exhaustive_items[:10]))
    suite.add("07_exhaustive", "all_2x2_rest", format_block(exhaustive_items[10:]))
    pool_2x3 = [(1, 1), (1, 2), (1, 3), (2, 1), (2, 2), (2, 3)]
    ext_2x3 = []
    for subset in itertools.combinations(pool_2x3, 2):
        ext_2x3.append((2, 3, 1, [(r, c, 1) for r, c in subset]))
    suite.add("07_exhaustive", "all_2x3_pairs_part1", format_block(ext_2x3[:8]))
    suite.add("07_exhaustive", "all_2x3_pairs_part2", format_block(ext_2x3[8:]))

    max_in_cells = [(100, c, 1) for c in range(81, 101)]
    suite.add("08_max_input", "distinct_max_coords", format_block([(100, 100, 20, max_in_cells) for _ in range(10)]))

    matching_20 = [(i, i, 1) for i in range(1, 21)]
    suite.add("09_max_output", "ten_matchings_1900", format_block([(100, 100, 20, matching_20) for _ in range(10)]))

    format_text = (
        "  2\n\n"
        " 4   6   4   4 \n"
        "  1 2 0\n"
        "2  4  0\n\n"
        "3 2 1\n"
        "3 5 1   \n\n\n"
        "50 50 5 10\n"
        "1 35 1\n"
        "17 44 0\n"
        "17 46 1\n"
        "42 35 1\n"
        "42 46 0\n"
    )
    suite.add("10_format", "blank_lines_and_spaces", format_text)

    suite.add("11_state", "alternating_sizes", format_block([
        (1, 2, 1, [(1, 1, 0)]),
        (100, 100, 20, matching_20),
        (2, 2, 2, [(1, 1, 0), (2, 2, 1)]),
        (100, 100, 20, max_in_cells),
        (1, 2, 1, [(1, 1, 1)]),
        (100, 100, 20, [(r, c, 0) for r in range(1, 5) for c in range(1, 6)]),
        (50, 50, 10, [(1, 35, 1), (17, 44, 0), (17, 46, 1), (42, 35, 1), (42, 46, 0)]),
        (100, 100, 20, matching_20),
        (1, 2, 1, [(1, 2, 0)]),
        (100, 100, 20, [(i, 101 - i, 1) for i in range(1, 21)]),
    ]))

    suite.add("12_numeric", "area_extremes", format_block([
        (100, 100, 20, matching_20),
        (100, 100, 20, [(1, 1, 0)]),
        (100, 1, 20, [(i, 1, 1) for i in range(1, 21)]),
        (1, 100, 20, [(1, i, 0) for i in range(1, 21)]),
        (6, 7, 20, [(r, c, 0) for r in range(1, 5) for c in range(1, 6)]),
        (10, 10, 20, [(i, i, 0) for i in range(1, 11)] + [(i, 11 - i, 1) for i in range(1, 11)]),
    ]))

    rng_lr = random.Random(202603)
    suite.add("13_long_run", "ten_worst_paths", format_block([
        (100, 100, 20, make_path_cells(1, 1, 20, rng_lr)) for _ in range(10)
    ]))
    suite.add("13_long_run", "ten_worst_cycles", format_block([
        (100, 100, 20, make_cycle_cells(20, rng_lr)) for _ in range(10)
    ]))

    suite.add("14_extreme", "combined_maxima", format_block([
        (100, 100, 20, [(80 + i, 80 + i, 1) for i in range(1, 21)]) if k % 2 == 0 else (100, 100, 20, make_path_cells(80, 80, 20, rng_lr))
        for k in range(10)
    ]))

    envelope_text = (
        "002\r\n"
        "\t\r\n"
        "004\t006  004\t004  \r\n"
        "01 02 0\r\n"
        "02\t04\t00\r\n"
        "03 02 01\r\n"
        "03 05 01\r\n"
        "   \t  \r\n"
        "050 050 005 010\r\n"
        "001 035 1\r\n"
        "017 044 0\r\n"
        "017 046 1\r\n"
        "042 035 1\r\n"
        "042 046 0"
    )
    suite.add("15_envelope", "crlf_tabs_zeros_no_eol", envelope_text, raw=True, expected=oracle(envelope_text))

    suite.skip(
        "16_recursion",
        "Iterative stack traversal handles components of at most 21 vertices and 20 edges without recursion.",
    )
    suite.skip(
        "17_memory",
        "Constraints R,C <= 100 and N,M <= 20 keep every table in fixed arrays under 10 KB total.",
    )
    suite.skip(
        "18_precision",
        "All inputs and corroded holder counts are exact small integers with zero floating-point math.",
    )
    suite.skip(
        "19_collision",
        "Coordinates in 1..100 map through direct fixed arrays with zero hash containers or keys.",
    )

    suite.add("20_heuristic_trap", "asymmetric_and_capacity", format_block([
        (10, 100, 1, [(1, 1, 0), (2, 2, 0), (3, 3, 0)]),
        (100, 10, 1, [(1, 1, 1), (2, 2, 1), (3, 3, 1)]),
        (4, 6, 20, [(1, 2, 0), (2, 4, 0), (3, 2, 1), (3, 5, 1)]),
        (50, 50, 1, [(1, 1, 0), (2, 2, 0), (3, 3, 0), (4, 4, 0)]),
        (10, 10, 1, [(1, 1, 1), (1, 2, 1), (2, 1, 0), (3, 1, 0), (2, 2, 0), (4, 2, 0), (3, 3, 1), (4, 4, 1)]),
    ]))
    suite.add("20_heuristic_trap", "rotation_and_balanced_cover", format_block([
        (80, 80, 15, [(1, 1, 0), (2, 2, 0), (3, 3, 0), (4, 4, 0), (5, 5, 0), (6, 6, 0)]),
        (100, 100, 1, [(i, 1, 1) for i in range(1, 21)]),
        (100, 100, 1, [(1, i, 0) for i in range(1, 21)]),
        (12, 12, 20, [(i, i, 0) for i in range(1, 13)]),
    ]))
    suite.add("05_adversarial", "bipartite_crown_and_ladder", format_block([
        (100, 100, 20, [(r, c, 0) for r in range(1, 6) for c in range(1, 6) if r != c]),
        (100, 100, 20, [(i, i, 0) for i in range(1, 11)] + [(i, i + 1, 1) for i in range(1, 10)] + [(10, 1, 1)]),
        (100, 100, 20, [(1, c, 0) for c in range(1, 11)] + [(r, 1, 1) for r in range(2, 12)]),
    ]))
    suite.add("04_structured", "shifted_diagonals", format_block([
        (100, 100, 20, [(100 - i, i + 1, i & 1) for i in range(20)]),
        (100, 100, 1, [(100 - i, i + 1, (i + 1) & 1) for i in range(20)]),
        (20, 20, 20, [(i, ((i + 5) % 20) + 1, 0) for i in range(1, 21)]),
    ]))

    report = suite.write()
    print(
        f"generated LEAKCONT: cases={report['case_count']} "
        f"seeds={report['random_seed_count']} "
        f"max_in={report['max_input_bytes']}/{MAX_INPUT_BYTES} "
        f"max_out={report['max_output_bytes']}/{MAX_OUTPUT_BYTES}"
    )


if __name__ == "__main__":
    build_suite()
