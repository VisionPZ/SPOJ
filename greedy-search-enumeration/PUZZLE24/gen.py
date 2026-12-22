#!/usr/bin/env python3
from collections import deque
from pathlib import Path
import random
import sys

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

BOARD_SHAPE = [
    " #  #",
    "######",
    " ####",
    " ####",
    "######",
    " #  #",
]

MAX_INPUT_BYTES = 3_000_000
MAX_OUTPUT_BYTES = 50_000
LARGE_CASE_COUNT = 25_000


def build_board_graph():
    grid_to_index = {}
    coords = []
    for row_idx, row_text in enumerate(BOARD_SHAPE):
        for col_idx, cell_char in enumerate(row_text):
            if cell_char == "#":
                grid_to_index[(row_idx, col_idx)] = len(coords)
                coords.append((row_idx, col_idx))
    neighbors = [[] for _ in range(len(coords))]
    for cell_idx, (row_idx, col_idx) in enumerate(coords):
        for delta_row, delta_col in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            target_coord = (row_idx + delta_row, col_idx + delta_col)
            if target_coord in grid_to_index:
                neighbors[cell_idx].append(grid_to_index[target_coord])
    leaves = [idx for idx, adj in enumerate(neighbors) if len(adj) == 1]
    core = [idx for idx, adj in enumerate(neighbors) if len(adj) > 1]
    return coords, neighbors, leaves, core


COORDS, NEIGHBORS, LEAVES, CORE = build_board_graph()
LEAF_SET = set(LEAVES)
BOARD_SIZE = len(COORDS)


def normalize_state(board):
    state = list(board)
    for leaf_idx in LEAVES:
        if state[leaf_idx] == 0:
            partner_idx = NEIGHBORS[leaf_idx][0]
            state[leaf_idx], state[partner_idx] = state[partner_idx], state[leaf_idx]
            break
    return state


def core_invariant_parity(board):
    core_tiles = []
    blank_row = 0
    for core_pos, cell_idx in enumerate(CORE):
        tile = board[cell_idx]
        if tile == 0:
            blank_row = core_pos // 4
        else:
            core_tiles.append(tile)
    return core_tiles, blank_row


def inversion_parity(seq):
    inv = 0
    length = len(seq)
    for left in range(length):
        left_val = seq[left]
        for right in range(left + 1, length):
            if left_val > seq[right]:
                inv += 1
    return inv & 1


def solve_pair(start_board, end_board):
    start_norm = normalize_state(start_board)
    end_norm = normalize_state(end_board)
    for leaf_idx in LEAVES:
        if start_norm[leaf_idx] != end_norm[leaf_idx]:
            return "Y"
    start_tiles, start_blank_row = core_invariant_parity(start_norm)
    end_tiles, end_blank_row = core_invariant_parity(end_norm)
    rank = {tile: idx for idx, tile in enumerate(end_tiles)}
    mapped = [rank[tile] for tile in start_tiles]
    return "N" if ((inversion_parity(mapped) + start_blank_row) & 1) == (end_blank_row & 1) else "Y"


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    case_count = int(tokens[0])
    pos = 1
    lines = []
    for _ in range(case_count):
        start_board = [int(tok) for tok in tokens[pos:pos + BOARD_SIZE]]
        pos += BOARD_SIZE
        end_board = [int(tok) for tok in tokens[pos:pos + BOARD_SIZE]]
        pos += BOARD_SIZE
        lines.append(solve_pair(start_board, end_board))
    return "\n".join(lines) + ("\n" if lines else "")


def format_case(pairs):
    parts = [str(len(pairs))]
    for start_board, end_board in pairs:
        parts.append(" ".join(str(val) for val in start_board))
        parts.append(" ".join(str(val) for val in end_board))
    return "\n".join(parts) + "\n"


def format_compact_case(pairs):
    return format_case(pairs)


def random_walk(rng, start_board, steps):
    state = list(start_board)
    blank = state.index(0)
    prev = -1
    for _ in range(steps):
        options = [nxt for nxt in NEIGHBORS[blank] if nxt != prev]
        if not options:
            options = NEIGHBORS[blank]
        chosen = rng.choice(options)
        state[blank], state[chosen] = state[chosen], state[blank]
        prev = blank
        blank = chosen
    return state


def run_self_checks():
    assert BOARD_SIZE == 24
    assert len(LEAVES) == 8
    assert len(CORE) == 16
    sample_text = (
        "2\n"
        "0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23\n"
        "3 1 2 0 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23\n"
        "0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23\n"
        "3 0 2 1 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23\n"
    )
    assert oracle(sample_text) == "N\nY\n"
    identity = list(range(BOARD_SIZE))
    queue = deque([(tuple(identity), 0)])
    seen = {tuple(identity)}
    while queue:
        cur, dist = queue.popleft()
        assert solve_pair(identity, cur) == "N"
        if dist == 4:
            continue
        blank = cur.index(0)
        for nxt in NEIGHBORS[blank]:
            arr = list(cur)
            arr[blank], arr[nxt] = arr[nxt], arr[blank]
            tup = tuple(arr)
            if tup not in seen:
                seen.add(tup)
                queue.append((tup, dist + 1))
    swapped_core = list(identity)
    swapped_core[0], swapped_core[3] = swapped_core[3], swapped_core[0]
    impossible_core = list(swapped_core)
    impossible_core[4], impossible_core[5] = impossible_core[5], impossible_core[4]
    assert solve_pair(swapped_core, impossible_core) == "Y"
    leaf_cycle = list(swapped_core)
    leaf_cycle[0], leaf_cycle[1], leaf_cycle[2] = leaf_cycle[1], leaf_cycle[2], leaf_cycle[0]
    assert solve_pair(swapped_core, leaf_cycle) == "Y"


def make_core_swapped_base():
    base = list(range(BOARD_SIZE))
    base[0], base[3] = base[3], base[0]
    return base


def make_frozen_leaf_permutation(rng, base):
    state = list(base)
    core_values = [state[idx] for idx in CORE]
    rng.shuffle(core_values)
    for pos, idx in enumerate(CORE):
        state[idx] = core_values[pos]
    return state


def make_random_pair(rng, mode):
    start = list(range(BOARD_SIZE))
    rng.shuffle(start)
    if mode == 0:
        end = random_walk(rng, start, rng.randint(1, 80))
    elif mode == 1:
        norm = normalize_state(start)
        end = make_frozen_leaf_permutation(rng, norm)
        if rng.random() < 0.35:
            leaf_idx = rng.choice(LEAVES)
            if end[leaf_idx] != 0:
                partner = NEIGHBORS[leaf_idx][0]
                if end[partner] == 0:
                    end[leaf_idx], end[partner] = end[partner], end[leaf_idx]
    elif mode == 2:
        end = list(start)
        rng.shuffle(end)
    else:
        norm = normalize_state(start)
        end = list(norm)
        first_leaf, second_leaf = rng.sample(LEAVES, 2)
        end[first_leaf], end[second_leaf] = end[second_leaf], end[first_leaf]
    return start, end


def build_random_block(rng, count):
    pairs = []
    for idx in range(count):
        pairs.append(make_random_pair(rng, idx % 4))
    return format_case(pairs)


def build_large_mix(seed_val, count, derange_only=False):
    rng = random.Random(seed_val)
    pairs = []
    base = make_core_swapped_base()
    if derange_only:
        shifts = [list(range(1, 16)) + [0]]
        for idx in range(count):
            offset = (idx % 15) + 1
            start = list(base)
            end = list(base)
            for pos, core_idx in enumerate(CORE):
                end[core_idx] = base[CORE[(pos + offset) % 16]]
            if idx % 2 == 1:
                leaf_a = LEAVES[idx % 8]
                leaf_b = LEAVES[(idx + 1) % 8]
                start = list(end)
                partner_a = NEIGHBORS[leaf_a][0]
                blank_pos = start.index(0)
                start[blank_pos], start[partner_a] = start[partner_a], start[blank_pos]
                start[leaf_a], start[partner_a] = start[partner_a], start[leaf_a]
            pairs.append((start, end))
    else:
        for idx in range(count):
            pairs.append(make_random_pair(rng, idx % 2))
    return pairs


def make_deranged_extreme(seed_val, count):
    rng = random.Random(seed_val)
    base_perm = list(range(BOARD_SIZE))
    core_vals = [base_perm[idx] for idx in CORE]
    lines = [str(count)]
    for idx in range(count):
        start = list(base_perm)
        end = list(base_perm)
        shift = (idx % 15) + 1
        rotated = core_vals[shift:] + core_vals[:shift]
        for pos, core_idx in enumerate(CORE):
            end[core_idx] = rotated[pos]
        s_leaf = LEAVES[idx % 8]
        t_leaf = LEAVES[(idx + 3) % 8]
        s_partner = NEIGHBORS[s_leaf][0]
        t_partner = NEIGHBORS[t_leaf][0]
        s_blank = start.index(0)
        start[s_blank], start[s_partner] = start[s_partner], start[s_blank]
        start[s_leaf], start[s_partner] = start[s_partner], start[s_leaf]
        t_blank = end.index(0)
        end[t_blank], end[t_partner] = end[t_partner], end[t_blank]
        end[t_leaf], end[t_partner] = end[t_partner], end[t_leaf]
        lines.append("  " + "  ".join(str(val) for val in start) + " ")
        lines.append(" " + "  ".join(str(val) for val in end) + "  ")
    return "\n".join(lines) + "\n"


def make_fast_max_case(seed_val, count, wide_spacing=False):
    rng = random.Random(seed_val)
    base = list(range(BOARD_SIZE))
    lines = [str(count)]
    sep = "   " if wide_spacing else " "
    core_perm_a = [base[idx] for idx in CORE]
    core_perm_b = core_perm_a[1:] + core_perm_a[:1]
    for idx in range(count):
        shift = idx % 16
        start = list(base)
        end = list(base)
        for pos, core_idx in enumerate(CORE):
            start[core_idx] = core_perm_a[(pos + shift) % 16]
            end[core_idx] = core_perm_b[(pos + shift + (idx & 1)) % 16]
        if idx % 3 == 0:
            leaf_idx = LEAVES[idx % 8]
            partner = NEIGHBORS[leaf_idx][0]
            blank_start = start.index(0)
            start[blank_start], start[partner] = start[partner], start[blank_start]
            start[leaf_idx], start[partner] = start[partner], start[leaf_idx]
        if idx % 5 == 0:
            leaf_a = LEAVES[idx % 8]
            leaf_b = LEAVES[(idx + 2) % 8]
            end[leaf_a], end[leaf_b] = end[leaf_b], end[leaf_a]
        lines.append(sep.join(str(val) for val in start))
        lines.append(sep.join(str(val) for val in end))
    return "\n".join(lines) + "\n"


def main():
    run_self_checks()
    root = Path(__file__).resolve().parent
    suite = Suite(
        "PUZZLE24",
        oracle,
        root,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    sample_text = (
        "2\n"
        "0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23\n"
        "3 1 2 0 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23\n"
        "0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23\n"
        "3 0 2 1 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23\n"
    )
    suite.sample(sample_text)

    base_core = make_core_swapped_base()
    identity = list(range(BOARD_SIZE))

    suite.add("02_tiny", "zero_cases", "0\n")
    suite.add("02_tiny", "identity_core", format_case([(base_core, base_core)]))
    suite.add("02_tiny", "identity_leaf", format_case([(identity, identity)]))
    one_swap_core = list(base_core)
    one_swap_core[3], one_swap_core[4] = one_swap_core[4], one_swap_core[3]
    suite.add("02_tiny", "one_core_move", format_case([(base_core, one_swap_core)]))
    two_tile_bad = list(base_core)
    two_tile_bad[4], two_tile_bad[5] = two_tile_bad[5], two_tile_bad[4]
    suite.add("02_tiny", "single_transposition", format_case([(base_core, two_tile_bad)]))

    boundary_leaf_pairs = []
    for leaf_idx in LEAVES:
        partner_idx = NEIGHBORS[leaf_idx][0]
        start = list(base_core)
        blank_now = start.index(0)
        start[blank_now], start[partner_idx] = start[partner_idx], start[blank_now]
        pulled = list(start)
        pulled[leaf_idx], pulled[partner_idx] = pulled[partner_idx], pulled[leaf_idx]
        boundary_leaf_pairs.append((start, pulled))
        boundary_leaf_pairs.append((pulled, start))
        wrong = list(pulled)
        wrong[partner_idx], wrong[CORE[5]] = wrong[CORE[5]], wrong[partner_idx]
        boundary_leaf_pairs.append((start, wrong))
    suite.add("03_boundary", "all_leaf_exits", format_case(boundary_leaf_pairs))

    shared_corner_pairs = []
    for leaf_a, leaf_b in ((0, 2), (1, 7), (16, 22), (21, 23)):
        corner = NEIGHBORS[leaf_a][0]
        core_state = list(base_core)
        blank_now = core_state.index(0)
        core_state[blank_now], core_state[corner] = core_state[corner], core_state[blank_now]
        in_a = list(core_state)
        in_a[leaf_a], in_a[corner] = in_a[corner], in_a[leaf_a]
        in_b = list(core_state)
        in_b[leaf_b], in_b[corner] = in_b[corner], in_b[leaf_b]
        swapped = list(core_state)
        swapped[leaf_a], swapped[leaf_b] = swapped[leaf_b], swapped[leaf_a]
        shared_corner_pairs.append((in_a, in_b))
        shared_corner_pairs.append((in_a, swapped))
        shared_corner_pairs.append((core_state, swapped))
    suite.add("03_boundary", "shared_corners", format_case(shared_corner_pairs))

    extreme_tile_pairs = []
    for target_pos in CORE:
        start = list(base_core)
        zero_pos = start.index(0)
        max_pos = start.index(23)
        end = list(start)
        end[zero_pos], end[target_pos] = end[target_pos], end[zero_pos]
        extreme_tile_pairs.append((start, end))
        if target_pos != max_pos:
            swapped = list(start)
            swapped[max_pos], swapped[target_pos] = swapped[target_pos], swapped[max_pos]
            extreme_tile_pairs.append((start, swapped))
    suite.add("03_boundary", "core_positions", format_case(extreme_tile_pairs))

    struct_pairs = []
    core_vals = [base_core[idx] for idx in CORE]
    rev_state = list(base_core)
    for pos, core_idx in enumerate(CORE):
        rev_state[core_idx] = core_vals[15 - pos]
    struct_pairs.append((base_core, rev_state))
    for cycle_len in range(2, 16):
        shifted = list(base_core)
        vals = [base_core[CORE[pos]] for pos in range(cycle_len)]
        for pos in range(cycle_len):
            shifted[CORE[pos]] = vals[(pos + 1) % cycle_len]
        struct_pairs.append((base_core, shifted))
    suite.add("04_structured", "core_cycles_and_reverse", format_case(struct_pairs))

    row_shift_pairs = []
    for row_idx in range(4):
        state = list(base_core)
        idxs = CORE[row_idx * 4:row_idx * 4 + 4]
        vals = [state[idx] for idx in idxs]
        for pos in range(4):
            state[idxs[pos]] = vals[(pos + 1) % 4]
        row_shift_pairs.append((base_core, state))
    for col_idx in range(4):
        state = list(base_core)
        idxs = [CORE[row_idx * 4 + col_idx] for row_idx in range(4)]
        vals = [state[idx] for idx in idxs]
        for pos in range(4):
            state[idxs[pos]] = vals[(pos + 1) % 4]
        row_shift_pairs.append((base_core, state))
    suite.add("04_structured", "row_col_rotations", format_case(row_shift_pairs))

    even_leaf_traps = []
    for offset in range(8):
        a = LEAVES[offset]
        b = LEAVES[(offset + 1) % 8]
        c = LEAVES[(offset + 2) % 8]
        d = LEAVES[(offset + 3) % 8]
        three_cycle = list(base_core)
        three_cycle[a], three_cycle[b], three_cycle[c] = (
            three_cycle[b],
            three_cycle[c],
            three_cycle[a],
        )
        even_leaf_traps.append((base_core, three_cycle))
        double_swap = list(base_core)
        double_swap[a], double_swap[b] = double_swap[b], double_swap[a]
        double_swap[c], double_swap[d] = double_swap[d], double_swap[c]
        even_leaf_traps.append((base_core, double_swap))
    suite.add("05_adversarial", "even_leaf_cycles", format_case(even_leaf_traps))

    single_leaf_mismatch = []
    for leaf_idx in LEAVES:
        broken = list(base_core)
        broken[leaf_idx], broken[CORE[5]] = broken[CORE[5]], broken[leaf_idx]
        single_leaf_mismatch.append((base_core, broken))
        also_swap = list(broken)
        also_swap[CORE[1]], also_swap[CORE[2]] = also_swap[CORE[2]], also_swap[CORE[1]]
        single_leaf_mismatch.append((base_core, also_swap))
    suite.add("05_adversarial", "single_leaf_mismatch", format_case(single_leaf_mismatch))

    leaf_blank_disguise = []
    for idx_a, leaf_a in enumerate(LEAVES):
        for leaf_b in LEAVES[idx_a:]:
            partner_a = NEIGHBORS[leaf_a][0]
            partner_b = NEIGHBORS[leaf_b][0]
            start = list(base_core)
            b_now = start.index(0)
            start[b_now], start[partner_a] = start[partner_a], start[b_now]
            start[leaf_a], start[partner_a] = start[partner_a], start[leaf_a]
            end = list(base_core)
            b_now = end.index(0)
            end[b_now], end[partner_b] = end[partner_b], end[b_now]
            end[leaf_b], end[partner_b] = end[partner_b], end[leaf_b]
            leaf_blank_disguise.append((start, end))
    suite.add("05_adversarial", "leaf_blank_pairs", format_case(leaf_blank_disguise))

    suite.random_cases(build_random_block, seeds=32, per_seed=200)

    exhaustive_blank_core = []
    for start_core_pos, start_idx in enumerate(CORE):
        for end_core_pos, end_idx in enumerate(CORE):
            start = list(base_core)
            b0 = start.index(0)
            start[b0], start[start_idx] = start[start_idx], start[b0]
            end = list(base_core)
            b1 = end.index(0)
            end[b1], end[end_idx] = end[end_idx], end[b1]
            exhaustive_blank_core.append((start, end))
    suite.add("07_exhaustive", "all_core_blank_pairs", format_case(exhaustive_blank_core))

    exhaustive_block = []
    block_cells = [CORE[0], CORE[1], CORE[4], CORE[5]]
    block_vals = [base_core[idx] for idx in block_cells]
    import itertools
    for perm in itertools.permutations(block_vals):
        state = list(base_core)
        for idx, val in zip(block_cells, perm):
            state[idx] = val
        exhaustive_block.append((base_core, state))
    suite.add("07_exhaustive", "all_2x2_subblock_perms", format_case(exhaustive_block))

    exhaustive_leaf_swap = []
    for leaf_a, leaf_b in itertools.combinations(LEAVES, 2):
        state = list(base_core)
        state[leaf_a], state[leaf_b] = state[leaf_b], state[leaf_a]
        exhaustive_leaf_swap.append((base_core, state))
    suite.add("07_exhaustive", "all_leaf_pair_swaps", format_case(exhaustive_leaf_swap))

    suite.add("08_max_input", "max_25k_wide", make_fast_max_case(101, LARGE_CASE_COUNT, wide_spacing=True))
    suite.add("09_max_output", "max_25k_compact", make_fast_max_case(202, LARGE_CASE_COUNT, wide_spacing=False))

    spaced_text = (
        "\n\n  3 \n\n"
        "  0  1  2  3  4  5  6  7  8  9 10 11 12 13 14 15 16 17 18 19 20 21 22 23  \n"
        "  3  1  2  0  4  5  6  7  8  9 10 11 12 13 14 15 16 17 18 19 20 21 22 23  \n\n\n"
        "0 1 2 3 4 5\n6 7 8 9 10 11\n12 13 14 15 16 17\n18 19 20 21 22 23\n"
        "3 0 2 1 4 5\n6 7 8 9 10 11\n12 13 14 15 16 17\n18 19 20 21 22 23\n\n"
        "   3 1 2 0 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23\n"
        "   3 1 2 4 0 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23\n\n"
    )
    suite.add("10_format", "blank_lines_and_wraps", spaced_text)

    state_pairs = []
    for rep in range(10):
        state_pairs.append((identity, [3, 1, 2, 0] + list(range(4, 24))))
        state_pairs.append((identity, [3, 0, 2, 1] + list(range(4, 24))))
        leaf_state = list(base_core)
        leaf_state[23], leaf_state[20] = leaf_state[20], leaf_state[23]
        state_pairs.append((base_core, leaf_state))
        state_pairs.append((leaf_state, base_core))
    suite.add("11_state", "alternating_leaf_and_core", format_case(state_pairs))

    leading_zero_text = (
        "002\n"
        "00 01 02 03 04 05 06 07 08 09 010 011 012 013 014 015 016 017 018 019 020 021 022 023\n"
        "03 01 02 00 04 05 06 07 08 09 010 011 012 013 014 015 016 017 018 019 020 021 022 023\n"
        "023 01 02 03 04 05 06 07 08 09 010 011 012 013 014 015 016 017 018 019 020 021 022 00\n"
        "023 01 02 00 04 05 06 07 08 09 010 011 012 013 014 015 016 017 018 019 020 021 022 03\n"
    )
    suite.add("12_numeric", "leading_zeros_and_23", leading_zero_text)

    long_run_pairs = build_large_mix(303, LARGE_CASE_COUNT, derange_only=True)
    suite.add("13_long_run", "all_core_derangements_25k", format_case(long_run_pairs))

    suite.add("14_extreme", "leaf_norm_derange_spaced_25k", make_deranged_extreme(404, LARGE_CASE_COUNT))

    no_nl = (
        "2\n"
        "0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23\n"
        "3 1 2 0 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23\n"
        "0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23\n"
        "3 0 2 1 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23"
    )
    suite.add("15_envelope", "no_trailing_newline", no_nl, raw=True)
    crlf_text = sample_text.replace("\n", "\r\n")
    suite.add("15_envelope", "crlf_lines", crlf_text, raw=True)
    tabs_text = (
        "1\t\n"
        + "\t".join(str(val) for val in base_core)
        + "\t\n"
        + "\t".join(str(val) for val in one_swap_core)
        + "   \n   \n"
    )
    suite.add("15_envelope", "tabs_and_blank_tail", tabs_text, raw=True)
    huge_zero_token = (
        "0" * 40 + "1\n"
        + " ".join(("0" * 20 + str(val)) if val == 23 else str(val) for val in base_core)
        + "\n"
        + " ".join(str(val) for val in base_core)
        + "\n"
    )
    suite.add("15_envelope", "long_leading_zero_token", huge_zero_token, raw=True)

    suite.skip(
        "16_recursion",
        "The 24-cell sliding puzzle is solved iteratively with fixed-size arrays and no recursion exists.",
    )
    suite.skip(
        "17_memory",
        "Each board has a fixed size of 24 tiles from 0 to 23 with no variable-size graph or DP table allocation.",
    )
    suite.skip(
        "18_precision",
        "All inputs are exact integers from 0 to 23 with boolean parity checks and no floating-point arithmetic.",
    )
    suite.skip(
        "19_collision",
        "Tile values are distinct integers from 0 to 23 indexed directly into fixed arrays without hash tables.",
    )

    heuristic_traps = []
    for i_idx in range(8):
        leaf_a = LEAVES[i_idx]
        leaf_b = LEAVES[(i_idx + 1) % 8]
        leaf_c = LEAVES[(i_idx + 2) % 8]
        trap1 = list(base_core)
        trap1[leaf_a], trap1[leaf_b], trap1[leaf_c] = (
            trap1[leaf_b],
            trap1[leaf_c],
            trap1[leaf_a],
        )
        heuristic_traps.append((base_core, trap1))
        trap2 = list(base_core)
        trap2[leaf_a], trap2[leaf_b] = trap2[leaf_b], trap2[leaf_a]
        trap2[CORE[1]], trap2[CORE[2]] = trap2[CORE[2]], trap2[CORE[1]]
        heuristic_traps.append((base_core, trap2))
    suite.add("20_heuristic_trap", "whole_board_parity_traps", format_case(heuristic_traps))

    suite.write()


if __name__ == "__main__":
    main()
