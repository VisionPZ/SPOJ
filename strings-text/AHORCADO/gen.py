#!/usr/bin/env python3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

SAMPLE_INPUT = """\
5 4
....
....
.*..
....
....
N
....
....
..*.
....
....
6 6
......
.*..*.
......
......
......
......
N
......
....*.
......
....*.
......
..*...
0 0
"""

MAX_INPUT_TARGET = 850000
MAX_OUTPUT_TARGET = 100000


def parse_tokens(text):
    tokens = text.split()
    pos = 0
    total = len(tokens)
    while pos + 1 < total:
        rows = int(tokens[pos])
        cols = int(tokens[pos + 1])
        pos += 2
        if rows == 0 and cols == 0:
            break
        prev_chars = []
        while len(prev_chars) < rows * cols:
            prev_chars.extend(tokens[pos])
            pos += 1
        assert tokens[pos] == "N"
        pos += 1
        curr_chars = []
        while len(curr_chars) < rows * cols:
            curr_chars.extend(tokens[pos])
            pos += 1
        yield rows, cols, prev_chars, curr_chars


def hall_valid(rows, cols, prev_chars, curr_chars):
    prev_coords = []
    for index, ch in enumerate(prev_chars):
        if ch == "*":
            prev_coords.append((index // cols, index % cols))
    curr_count = sum(1 for ch in curr_chars if ch == "*")
    prev_count = len(prev_coords)
    assert prev_count <= 9
    if curr_count < prev_count:
        return False
    if prev_count == 0:
        return True
    neighbor_masks = []
    for base_row, base_col in prev_coords:
        mask = 0
        row_low = max(0, base_row - 1)
        row_high = min(rows - 1, base_row + 1)
        col_low = max(0, base_col - 1)
        col_high = min(cols - 1, base_col + 1)
        for near_row in range(row_low, row_high + 1):
            offset = near_row * cols
            for near_col in range(col_low, col_high + 1):
                if curr_chars[offset + near_col] == "*":
                    mask |= 1 << (offset + near_col)
        if mask == 0:
            return False
        neighbor_masks.append(mask)
    total_subsets = 1 << prev_count
    union_masks = [0] * total_subsets
    for subset in range(1, total_subsets):
        lowest_bit = subset & -subset
        bit_index = lowest_bit.bit_length() - 1
        combined = union_masks[subset ^ lowest_bit] | neighbor_masks[bit_index]
        union_masks[subset] = combined
        if combined.bit_count() < subset.bit_count():
            return False
    return True


def oracle(text):
    lines = []
    for rows, cols, prev_chars, curr_chars in parse_tokens(text):
        lines.append("VALID" if hall_valid(rows, cols, prev_chars, curr_chars) else "NOT VALID")
    return "\n".join(lines) + "\n" if lines else ""


def format_case(rows, cols, prev_cells, curr_cells, sep="\n", end="\n", dim_fmt=None):
    prev_grid = [["." for _ in range(cols)] for _ in range(rows)]
    curr_grid = [["." for _ in range(cols)] for _ in range(rows)]
    for row_index, col_index in prev_cells:
        prev_grid[row_index][col_index] = "*"
    for row_index, col_index in curr_cells:
        curr_grid[row_index][col_index] = "*"
    header = dim_fmt(rows, cols) if dim_fmt else f"{rows} {cols}"
    parts = [header]
    for row in prev_grid:
        parts.append("".join(row))
    parts.append("N")
    for row in curr_grid:
        parts.append("".join(row))
    return sep.join(parts) + end


def join_cases(cases, terminator="0 0\n"):
    return "".join(cases) + terminator


def grid_from_coords(rows, cols, coords):
    chars = ["."] * (rows * cols)
    for row_index, col_index in coords:
        chars[row_index * cols + col_index] = "*"
    return chars


def verify_oracle_constants():
    assert oracle(SAMPLE_INPUT) == "VALID\nNOT VALID\n"
    trap_prev = [(0, 2), (1, 0)]
    trap_curr = [(0, 1), (0, 2)]
    assert hall_valid(2, 3, grid_from_coords(2, 3, trap_prev), grid_from_coords(2, 3, trap_curr))
    hall_prev = [(0, 0), (0, 2), (2, 0)]
    hall_curr = [(0, 1), (1, 1), (5, 5)]
    assert not hall_valid(6, 6, grid_from_coords(6, 6, hall_prev), grid_from_coords(6, 6, hall_curr))
    diag_prev = [(0, 0)]
    diag_curr = [(1, 1)]
    assert hall_valid(2, 2, grid_from_coords(2, 2, diag_prev), grid_from_coords(2, 2, diag_curr))


def valid_neighbors(rows, cols, row_index, col_index):
    out = []
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            nr = row_index + dr
            nc = col_index + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                out.append((nr, nc))
    return out


def make_random_case(rng):
    rows = rng.randint(2, 20)
    cols = rng.randint(2, 20)
    all_cells = [(r, c) for r in range(rows) for c in range(cols)]
    prev_count = rng.randint(0, min(9, rows * cols))
    mode = rng.randrange(5)
    if mode in (0, 1):
        prev_cells = rng.sample(all_cells, prev_count)
        used = set()
        curr_cells = []
        for r, c in prev_cells:
            cands = [cell for cell in valid_neighbors(rows, cols, r, c) if cell not in used]
            if not cands:
                break
            pick = rng.choice(cands)
            used.add(pick)
            curr_cells.append(pick)
        extra = rng.randint(0, min(15, rows * cols - len(curr_cells)))
        remaining = [cell for cell in all_cells if cell not in used]
        curr_cells.extend(rng.sample(remaining, extra))
    elif mode == 2:
        prev_cells = rng.sample(all_cells, prev_count)
        curr_count = rng.randint(0, min(30, rows * cols))
        curr_cells = rng.sample(all_cells, curr_count)
    elif mode == 3:
        center_r = rng.randint(0, rows - 1)
        center_c = rng.randint(0, cols - 1)
        cluster = [
            (r, c)
            for r in range(max(0, center_r - 2), min(rows, center_r + 3))
            for c in range(max(0, center_c - 2), min(cols, center_c + 3))
        ]
        prev_cells = rng.sample(cluster, min(prev_count, len(cluster)))
        curr_count = rng.randint(max(0, len(prev_cells) - 1), min(len(cluster), len(prev_cells) + 3))
        curr_cells = rng.sample(cluster, curr_count)
    else:
        prev_cells = rng.sample(all_cells, prev_count)
        if prev_count > 0:
            curr_count = rng.randint(prev_count, min(rows * cols, prev_count + 5))
        else:
            curr_count = rng.randint(0, min(5, rows * cols))
        curr_cells = rng.sample(all_cells, curr_count)
    return format_case(rows, cols, prev_cells, curr_cells)


def make_random_block(rng, per_seed):
    return join_cases([make_random_case(rng) for _ in range(per_seed)])


def build_tiny():
    return [
        ("empty_2x2", join_cases([format_case(2, 2, [], [])])),
        ("false_pos_only", join_cases([
            format_case(2, 2, [], [(0, 0)]),
            format_case(2, 2, [], [(0, 0), (0, 1), (1, 0), (1, 1)]),
        ])),
        ("missing_zombie", join_cases([format_case(2, 2, [(0, 0)], [])])),
        ("stay_in_place", join_cases([
            format_case(2, 2, [(0, 0)], [(0, 0)]),
            format_case(2, 2, [(1, 1)], [(1, 1), (0, 0)]),
        ])),
        ("diagonal_2x2", join_cases([
            format_case(2, 2, [(0, 0)], [(1, 1)]),
            format_case(2, 2, [(0, 1)], [(1, 0)]),
            format_case(2, 2, [(0, 0), (1, 1)], [(0, 1), (1, 0)]),
        ])),
    ]


def build_boundary():
    full_20x20 = [(r, c) for r in range(20) for c in range(20)]
    corners_9 = [
        (0, 0), (0, 1), (0, 19), (1, 19), (19, 0),
        (19, 1), (19, 19), (18, 18), (10, 10),
    ]
    corners_9_moved = [
        (1, 0), (0, 2), (0, 18), (2, 18), (18, 0),
        (18, 1), (18, 19), (17, 17), (11, 11),
    ]
    block_3x3 = [(r, c) for r in range(3) for c in range(3)]
    block_shifted = [(r + 1, c + 1) for r, c in block_3x3]
    return [
        ("dim_2x20", join_cases([
            format_case(2, 20, [(0, 0), (1, 19)], [(1, 1), (0, 18)]),
            format_case(2, 20, [(0, 0), (1, 19)], [(0, 2), (1, 19)]),
        ])),
        ("dim_20x2", join_cases([
            format_case(20, 2, [(0, 0), (19, 1)], [(1, 1), (18, 0)]),
            format_case(20, 2, [(0, 0), (19, 1)], [(2, 0), (19, 1)]),
        ])),
        ("max_20x20_9_to_400", join_cases([
            format_case(20, 20, corners_9, full_20x20),
            format_case(20, 20, corners_9, corners_9_moved),
        ])),
        ("max_20x20_9_to_8", join_cases([
            format_case(20, 20, block_3x3, block_3x3[:-1]),
        ])),
        ("max_20x20_shifted_3x3", join_cases([
            format_case(20, 20, block_3x3, block_shifted),
            format_case(20, 20, [(17 + r, 17 + c) for r in range(3) for c in range(3)],
                        [(16 + r, 16 + c) for r in range(3) for c in range(3)]),
        ])),
        ("dist_two_fail", join_cases([
            format_case(20, 20, [(0, 0)], [(0, 2)]),
            format_case(20, 20, [(0, 0)], [(2, 0)]),
            format_case(20, 20, [(0, 0)], [(2, 2)]),
            format_case(20, 20, [(10, 10)], [(10, 12)]),
        ])),
    ]


def build_structured():
    block_3x3 = [(5 + r, 5 + c) for r in range(3) for c in range(3)]
    shifts = []
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            shifts.append(format_case(12, 12, block_3x3, [(r + dr, c + dc) for r, c in block_3x3]))
    diag_9 = [(i, i) for i in range(9)]
    diag_9_plus = [(i + 1, i + 1) for i in range(9)]
    diag_9_anti = [(i, 10 - i) for i in range(9)]
    checker = [(r, c) for r in range(20) for c in range(20) if (r + c) % 2 == 0]
    row_line = [(10, 2 * i) for i in range(9)]
    row_line_moved = [(10, 2 * i + 1) for i in range(9)]
    two_clusters_prev = [(1, 1), (1, 2), (2, 1), (2, 2), (10, 10), (10, 11), (11, 10), (11, 11), (11, 12)]
    two_clusters_curr = [(0, 0), (0, 2), (2, 0), (2, 2), (9, 9), (9, 11), (12, 10), (12, 11), (12, 13)]
    return [
        ("all_dots_20x20", join_cases([format_case(20, 20, [], [])])),
        ("block_all_8_dirs", join_cases(shifts)),
        ("diagonal_chain_9", join_cases([
            format_case(12, 12, diag_9, diag_9_plus),
            format_case(12, 12, diag_9_anti, [(r + 1, c - 1) for r, c in diag_9_anti]),
        ])),
        ("checkerboard_curr", join_cases([
            format_case(20, 20, [(2 * i, 2 * i) for i in range(9)], checker),
            format_case(20, 20, [(2 * i, 2 * i + 1) for i in range(9)], checker),
        ])),
        ("line_shift_9", join_cases([
            format_case(20, 20, row_line, row_line_moved),
            format_case(20, 20, row_line, [(10, 2 * i + 2) for i in range(9)]),
        ])),
        ("two_clusters", join_cases([
            format_case(15, 15, two_clusters_prev, two_clusters_curr),
        ])),
    ]


def make_chain_9_valid():
    prev_cells = [(2, 2 * i + 1) for i in range(9)]
    curr_cells = [(2, 2 * i) for i in range(9)]
    return format_case(20, 20, prev_cells, curr_cells)


def make_chain_9_dense_valid():
    prev_cells = [(2, 1 + 2 * i) for i in range(9)]
    curr_cells = [(1, 2 * i) for i in range(9)]
    curr_cells.extend([(3, 2 * i) for i in range(1, 9)])
    return format_case(20, 20, prev_cells, curr_cells)


def make_hall_violation_9():
    prev_cells = [(1, 1), (1, 3), (1, 5), (3, 1), (3, 3), (10, 10), (10, 12), (12, 10), (12, 12)]
    curr_cells = [(2, 2), (2, 4), (0, 2), (0, 4), (11, 11), (11, 13), (9, 11), (9, 13), (19, 19)]
    return format_case(20, 20, prev_cells, curr_cells)


def make_hall_violation_dense_9():
    prev_cells = [(0, 0), (0, 2), (2, 0), (2, 2), (1, 1), (10, 10), (10, 12), (12, 10), (12, 12)]
    curr_cells = [(0, 1), (1, 0), (1, 2), (2, 1), (11, 11), (11, 13), (13, 11), (13, 13), (18, 18)]
    return format_case(20, 20, prev_cells, curr_cells)


def build_adversarial():
    chain_fail_prev = [(1, 2 * i) for i in range(9)]
    chain_fail_curr = [(1, 2 * i + 1) for i in range(8)] + [(19, 19)]
    decoy_prev = [(5, 5), (5, 7), (7, 5), (7, 7)]
    decoy_curr = [(6, 6), (6, 8), (8, 6), (4, 6)]
    return [
        ("augment_chain_9_valid", join_cases([make_chain_9_valid(), make_chain_9_dense_valid()])),
        ("hall_violation_9", join_cases([make_hall_violation_9(), make_hall_violation_dense_9()])),
        ("chain_with_decoy_fail", join_cases([format_case(20, 20, chain_fail_prev, chain_fail_curr)])),
        ("decoy_cluster_4", join_cases([format_case(10, 10, decoy_prev, decoy_curr)])),
    ]


def build_exhaustive():
    cases_2x2 = []
    for prev_mask in range(16):
        prev_cells = [(i // 2, i % 2) for i in range(4) if (prev_mask >> i) & 1]
        for curr_mask in range(16):
            curr_cells = [(i // 2, i % 2) for i in range(4) if (curr_mask >> i) & 1]
            cases_2x2.append(format_case(2, 2, prev_cells, curr_cells))
    cases_3x3_single = []
    for prev_idx in range(9):
        for curr_idx in range(9):
            cases_3x3_single.append(format_case(
                3, 3, [(prev_idx // 3, prev_idx % 3)], [(curr_idx // 3, curr_idx % 3)]
            ))
    return [
        ("all_2x2_pairs", join_cases(cases_2x2)),
        ("all_3x3_single_move", join_cases(cases_3x3_single)),
    ]


def build_max_input():
    cases = []
    rng = __import__("random").Random(20260808)
    all_cells = [(r, c) for r in range(20) for c in range(20)]
    total = 0
    while total < MAX_INPUT_TARGET:
        prev_count = rng.randint(0, 9)
        prev_cells = rng.sample(all_cells, prev_count)
        if rng.randrange(2) == 0:
            used = set()
            curr_cells = []
            for r, c in prev_cells:
                cands = [cell for cell in valid_neighbors(20, 20, r, c) if cell not in used]
                if cands:
                    pick = rng.choice(cands)
                    used.add(pick)
                    curr_cells.append(pick)
            extra = rng.randint(0, 40)
            rem = [cell for cell in all_cells if cell not in used]
            curr_cells.extend(rng.sample(rem, extra))
        else:
            curr_cells = rng.sample(all_cells, rng.randint(0, 60))
        block = format_case(20, 20, prev_cells, curr_cells)
        cases.append(block)
        total += len(block)
    return [("max_20x20_stream", join_cases(cases))]


def build_max_output():
    block = format_case(2, 2, [(0, 0)], [])
    count = MAX_OUTPUT_TARGET // 10
    return [("max_not_valid_stream", join_cases([block] * count))]


def build_format():
    c1 = format_case(3, 3, [(1, 1)], [(0, 2)])
    c2 = format_case(2, 4, [(0, 0), (1, 3)], [(1, 1), (0, 2)])
    blank_heavy = "\n\n" + c1.replace("\nN\n", "\n\nN\n\n") + "\n\n" + c2 + "\n\n0 0\n\n"
    padded = (
        "  3   3  \n"
        " ... \n"
        " .*. \n"
        " ... \n"
        "  N  \n"
        " ..* \n"
        " ... \n"
        " ... \n"
        "  0   0  \n"
    )
    crlf = (c1 + c2 + "0 0\n").replace("\n", "\r\n")
    mixed = c1.replace("\n", "\r\n") + "\n" + c2 + "0 0\r\n"
    return [
        ("blank_lines", blank_heavy),
        ("leading_trailing_spaces", padded),
        ("crlf_all", crlf),
        ("crlf_mixed", mixed),
    ]


def build_state():
    full_20x20 = [(r, c) for r in range(20) for c in range(20)]
    seq1 = [
        format_case(20, 20, [(i, i) for i in range(9)], full_20x20),
        format_case(2, 2, [], []),
        make_hall_violation_9(),
        make_chain_9_valid(),
        format_case(2, 2, [(0, 0)], []),
        format_case(2, 2, [(0, 0)], [(1, 1)]),
        format_case(20, 20, [(19, 19)], [(19, 19)]),
        format_case(2, 2, [(0, 0), (0, 1)], [(1, 0), (1, 1)]),
    ]
    seq2 = [format_case(4, 4, [(0, 0)], [(3, 3)]), format_case(4, 4, [(0, 0)], [(1, 1)])] * 25
    return [
        ("mixed_sizes_and_counts", join_cases(seq1)),
        ("alternating_verdicts", join_cases(seq2)),
    ]


def build_numeric():
    dims = [(2, 2), (2, 20), (20, 2), (19, 20), (20, 19), (20, 20), (10, 10)]
    cases = []
    for rows, cols in dims:
        cases.append(format_case(rows, cols, [(0, 0), (rows - 1, cols - 1)],
                                 [(0, 1), (rows - 1, cols - 2)]))
        cases.append(format_case(rows, cols, [(0, 0), (rows - 1, cols - 1)],
                                 [(0, 0), (rows - 1, cols - 1)]))
    full_20x20 = [(r, c) for r in range(20) for c in range(20)]
    almost_full = full_20x20[:-1]
    nine = [(0, 0), (0, 19), (19, 0), (19, 19), (10, 10), (10, 11), (11, 10), (11, 11), (5, 5)]
    count_edges = [
        format_case(20, 20, [], []),
        format_case(20, 20, nine[:8], nine[:8]),
        format_case(20, 20, nine, nine[:8]),
        format_case(20, 20, nine, nine),
        format_case(20, 20, nine, nine + [(15, 15)]),
        format_case(20, 20, nine, almost_full),
        format_case(20, 20, nine, full_20x20),
    ]
    row_col_swap = [
        format_case(2, 20, [(0, 19)], [(1, 18)]),
        format_case(2, 20, [(1, 0)], [(0, 1)]),
        format_case(20, 2, [(19, 0)], [(18, 1)]),
        format_case(20, 2, [(0, 1)], [(1, 0)]),
    ]
    return [
        ("dimension_edges", join_cases(cases)),
        ("count_edges_0_to_400", join_cases(count_edges)),
        ("row_col_index_edges", join_cases(row_col_swap)),
    ]


def build_long_run():
    pattern = [make_chain_9_dense_valid(), make_hall_violation_dense_9()]
    return [("worst_augment_1000", join_cases(pattern * 500))]


def build_extreme():
    full_20x20 = [(r, c) for r in range(20) for c in range(20)]
    prev_9 = [(2 * i, 2 * i) for i in range(9)]
    almost_full = [cell for cell in full_20x20 if cell != (19, 19)]
    hall_case = make_hall_violation_dense_9()
    dense_case = format_case(20, 20, prev_9, full_20x20)
    almost_case = format_case(20, 20, prev_9, almost_full)
    cases = [dense_case, almost_case, hall_case] * 340
    return [("max_dim_9_vs_400_stream", join_cases(cases))]


def build_envelope():
    c1 = format_case(5, 4, [(2, 1)], [(2, 2)])
    no_newline = c1 + "0 0"
    leading_zeros = format_case(5, 4, [(2, 1)], [(2, 2)], dim_fmt=lambda r, c: f"0{r} 0{c}") + "00 00\n"
    tabs_and_crlf = (
        "05\t04\r\n"
        "....\t\r\n"
        "....\r\n"
        ".*..\r\n"
        "....\r\n"
        "....\r\n"
        "\tN\t\r\n"
        "....\r\n"
        "....\r\n"
        "..*.\r\n"
        "....\r\n"
        "....\r\n"
        "0\t0\r\n"
    )
    blank_only_sep = "\n   \n\t\n" + c1 + "\n   \n0 0\n"
    return [
        ("no_trailing_newline", no_newline),
        ("leading_zeros", leading_zeros),
        ("tabs_and_crlf", tabs_and_crlf),
        ("blank_only_lines", blank_only_sep),
    ]


def build_memory():
    full_20x20 = [(r, c) for r in range(20) for c in range(20)]
    prev_9 = [(0, 0), (0, 19), (19, 0), (19, 19), (9, 9), (9, 10), (10, 9), (10, 10), (5, 14)]
    return [("all_stars_20x20_x200", join_cases([format_case(20, 20, prev_9, full_20x20)] * 200))]


def build_heuristic_trap():
    greedy_row_prev = [(0, 2), (1, 0)]
    greedy_row_curr = [(0, 1), (0, 2)]
    greedy_rev_prev = [(0, 0), (0, 2), (1, 0)]
    greedy_rev_curr = [(0, 1), (1, 1), (1, 3)]
    shared_cell_trap_prev = [(0, 0), (1, 1)]
    shared_cell_trap_curr = [(0, 0), (19, 19)]
    manhattan_trap_prev = [(1, 1)]
    manhattan_trap_curr = [(0, 0)]
    chain_trap_prev = [(1, 0), (1, 2), (1, 4), (1, 6)]
    chain_trap_curr = [(1, 1), (1, 3), (1, 5), (1, 7)]
    return [
        ("greedy_row_order", join_cases([format_case(2, 3, greedy_row_prev, greedy_row_curr)])),
        ("greedy_reverse_order", join_cases([format_case(2, 4, greedy_rev_prev, greedy_rev_curr)])),
        ("non_injective_trap", join_cases([format_case(20, 20, shared_cell_trap_prev, shared_cell_trap_curr)])),
        ("manhattan_vs_chebyshev", join_cases([
            format_case(3, 3, manhattan_trap_prev, manhattan_trap_curr),
            format_case(4, 8, chain_trap_prev, chain_trap_curr),
        ])),
    ]


def print_trace():
    prev_cells = [(0, 2), (1, 0)]
    curr_cells = [(0, 1), (0, 2)]
    print("Prev (2x3):")
    for r in range(2):
        print("".join("*" if (r, c) in prev_cells else "." for c in range(3)))
    print("Curr (2x3):")
    for r in range(2):
        print("".join("*" if (r, c) in curr_cells else "." for c in range(3)))
    print("Neighbors:")
    for idx, (r, c) in enumerate(prev_cells):
        adj = [cell for cell in curr_cells if max(abs(r - cell[0]), abs(c - cell[1])) <= 1]
        print(f"  prev[{idx}] ({r},{c}) -> {adj}")
    res = hall_valid(2, 3, grid_from_coords(2, 3, prev_cells), grid_from_coords(2, 3, curr_cells))
    print("Result:", "VALID" if res else "NOT VALID")


def main():
    verify_oracle_constants()
    if "--trace" in sys.argv:
        print_trace()
        return
    suite = Suite(
        "AHORCADO",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )
    suite.sample(SAMPLE_INPUT)
    for label, text in build_tiny():
        suite.add("02_tiny", label, text)
    for label, text in build_boundary():
        suite.add("03_boundary", label, text)
    for label, text in build_structured():
        suite.add("04_structured", label, text)
    for label, text in build_adversarial():
        suite.add("05_adversarial", label, text)
    suite.random_cases(make_random_block, seeds=32, per_seed=200)
    for label, text in build_exhaustive():
        suite.add("07_exhaustive", label, text)
    for label, text in build_max_input():
        suite.add("08_max_input", label, text)
    for label, text in build_max_output():
        suite.add("09_max_output", label, text)
    for label, text in build_format():
        suite.add("10_format", label, text)
    for label, text in build_state():
        suite.add("11_state", label, text)
    for label, text in build_numeric():
        suite.add("12_numeric", label, text)
    for label, text in build_long_run():
        suite.add("13_long_run", label, text)
    for label, text in build_extreme():
        suite.add("14_extreme", label, text)
    for label, text in build_envelope():
        suite.add("15_envelope", label, text, raw=True, expected=oracle(text))
    suite.skip(
        "16_recursion",
        "Dimensions are at most 20x20 with at most 9 previous zombies, so any augmenting path has depth at most 9.",
    )
    for label, text in build_memory():
        suite.add("17_memory", label, text)
    suite.skip(
        "18_precision",
        "All coordinates, zombie counts, and Chebyshev distances are exact small integers from 0 to 20 with no floating point.",
    )
    suite.skip(
        "19_collision",
        "The solution uses fixed arrays indexed by grid coordinates with no hash table or hash-based container.",
    )
    for label, text in build_heuristic_trap():
        suite.add("20_heuristic_trap", label, text)
    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    main()
