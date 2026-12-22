#!/usr/bin/env python3
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1] / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MODULUS = 10007
MAX_SIZE = 1000
MAX_INPUT_BYTES = len(f"{MAX_SIZE}\n") + MAX_SIZE * (MAX_SIZE + 1)
MAX_OUTPUT_BYTES = len(f"{MODULUS - 1}\n")

SAMPLE_1 = "2 \nCC \nCC\n"
SAMPLE_2 = "3 \nCCB \nCCB \nCBB\n"
SAMPLE_3 = "5\nBCCBB\nBBCBB\nBCCBB\nBBBBB\nCCBBB\n"


def parse_grid(text):
    tokens = text.split()
    size = int(tokens[0])
    cells = "".join(tokens[1:])
    assert len(cells) == size * size
    return size, [cells[row * size:(row + 1) * size] for row in range(size)]


def format_grid(rows, line_ending="\n", prefix="", row_pad="", trailing_newline=True):
    size = len(rows)
    lines = [f"{prefix}{size}{row_pad}"]
    for row in rows:
        lines.append(f"{prefix}{row}{row_pad}")
    body = line_ending.join(lines)
    if trailing_newline:
        body += line_ending
    return body


def brute_force_grid(rows):
    size = len(rows)
    rects = []
    for top in range(size):
        for bottom in range(top, size):
            for left in range(size):
                for right in range(left, size):
                    if (bottom - top + 1) * (right - left + 1) < 2:
                        continue
                    valid = True
                    for row in range(top, bottom + 1):
                        if "B" in rows[row][left:right + 1]:
                            valid = False
                            break
                    if valid:
                        rects.append((top, left, bottom, right))
    total = 0
    count = len(rects)
    for idx_first in range(count):
        top_a, left_a, bot_a, right_a = rects[idx_first]
        for idx_second in range(idx_first + 1, count):
            top_b, left_b, bot_b, right_b = rects[idx_second]
            if bot_a < top_b or bot_b < top_a or right_a < left_b or right_b < left_a:
                total += 1
    return total % MODULUS


def closed_form_all_black(size):
    pick_two_intervals = math.comb(size + 2, 4)
    pick_one_interval = math.comb(size + 1, 2)
    pick_three = math.comb(size + 1, 3)
    pick_two = math.comb(size, 2)
    vert = (
        pick_two_intervals * pick_one_interval * pick_one_interval
        - 2 * size * pick_one_interval * pick_three
        + size * size * pick_two
    )
    diag = (
        pick_two_intervals * pick_two_intervals
        - 2 * pick_three * pick_three
        + pick_two * pick_two
    )
    return (2 * vert - 2 * diag) % MODULUS


def corner_counts_for_orientation(rows):
    size = len(rows)
    heights = [0] * size
    grid_counts = []
    for row_str in rows:
        for col in range(size):
            if row_str[col] == "C":
                heights[col] += 1
            else:
                heights[col] = 0
        row_counts = [0] * size
        stack = []
        running = 0
        for col in range(size):
            cur_height = heights[col]
            if cur_height == 0:
                stack.clear()
                running = 0
                continue
            width = 1
            while stack and stack[-1][0] >= cur_height:
                prev_height, prev_width = stack.pop()
                running -= prev_height * prev_width
                width += prev_width
            stack.append((cur_height, width))
            running += cur_height * width
            row_counts[col] = (running - 1) % MODULUS
        grid_counts.append(row_counts)
    return grid_counts


def fast_oracle_grid(rows):
    size = len(rows)
    if all("B" not in row_str for row_str in rows):
        return closed_form_all_black(size)
    if all("C" not in row_str for row_str in rows):
        return 0

    br_counts = corner_counts_for_orientation(rows)
    ends_bottom = [sum(row_vals) % MODULUS for row_vals in br_counts]
    ends_right = [0] * size
    prefix_tl = []
    prev_row = [0] * size
    for row in range(size):
        src = br_counts[row]
        acc = 0
        cur_row = [0] * size
        for col in range(size):
            val = src[col]
            acc += val
            if acc >= MODULUS:
                acc -= MODULUS
            nxt_right = ends_right[col] + val
            if nxt_right >= MODULUS:
                nxt_right -= MODULUS
            ends_right[col] = nxt_right
            cell_val = prev_row[col] + acc
            if cell_val >= MODULUS:
                cell_val -= MODULUS
            cur_row[col] = cell_val
        prefix_tl.append(cur_row)
        prev_row = cur_row

    mirrored_rows = [row_str[::-1] for row_str in rows]
    bl_rev = corner_counts_for_orientation(mirrored_rows)
    prefix_tr = []
    prev_row = [0] * size
    for row in range(size):
        src = bl_rev[row]
        acc = 0
        cur_row = [0] * size
        for col in range(size - 1, -1, -1):
            val = src[size - 1 - col]
            acc += val
            if acc >= MODULUS:
                acc -= MODULUS
            cell_val = prev_row[col] + acc
            if cell_val >= MODULUS:
                cell_val -= MODULUS
            cur_row[col] = cell_val
        prefix_tr.append(cur_row)
        prev_row = cur_row

    rotated_rows = [row_str[::-1] for row_str in rows[::-1]]
    tl_rot = corner_counts_for_orientation(rotated_rows)
    starts_top = [0] * size
    starts_left = [0] * size
    diag_tl_br = 0
    for row in range(size):
        src = tl_rot[size - 1 - row]
        row_total = 0
        tl_prev_row = prefix_tl[row - 1] if row > 0 else None
        for col in range(size):
            val = src[size - 1 - col]
            row_total += val
            if row_total >= MODULUS:
                row_total -= MODULUS
            nxt_left = starts_left[col] + val
            if nxt_left >= MODULUS:
                nxt_left -= MODULUS
            starts_left[col] = nxt_left
            if row > 0 and col > 0:
                diag_tl_br += val * tl_prev_row[col - 1]
        starts_top[row] = row_total
        diag_tl_br %= MODULUS

    flipped_rows = rows[::-1]
    tr_flip = corner_counts_for_orientation(flipped_rows)
    diag_tr_bl = 0
    for row in range(1, size):
        src = tr_flip[size - 1 - row]
        tr_prev_row = prefix_tr[row - 1]
        for col in range(size - 1):
            diag_tr_bl += src[col] * tr_prev_row[col + 1]
        diag_tr_bl %= MODULUS

    vert_pairs = 0
    below = 0
    for row in range(size - 2, -1, -1):
        below = (below + starts_top[row + 1]) % MODULUS
        vert_pairs = (vert_pairs + ends_bottom[row] * below) % MODULUS

    horiz_pairs = 0
    right = 0
    for col in range(size - 2, -1, -1):
        right = (right + starts_left[col + 1]) % MODULUS
        horiz_pairs = (horiz_pairs + ends_right[col] * right) % MODULUS

    return (vert_pairs + horiz_pairs - diag_tl_br - diag_tr_bl) % MODULUS


def oracle(text):
    size, rows = parse_grid(text)
    if size <= 7:
        answer = brute_force_grid(rows)
    else:
        answer = fast_oracle_grid(rows)
    return f"{answer}\n"


def verify_oracle():
    assert oracle(SAMPLE_1) == "2\n"
    assert oracle(SAMPLE_2) == "5\n"
    assert oracle(SAMPLE_3) == "8\n"
    assert fast_oracle_grid(parse_grid(SAMPLE_1)[1]) == 2
    assert fast_oracle_grid(parse_grid(SAMPLE_2)[1]) == 5
    assert fast_oracle_grid(parse_grid(SAMPLE_3)[1]) == 8
    for size in range(2, 6):
        assert closed_form_all_black(size) == brute_force_grid(["C" * size] * size)
    check_rng = random.Random(123456)
    for trial in range(25):
        size = check_rng.randint(2, 6)
        density = check_rng.uniform(0.2, 0.9)
        rows = [
            "".join("C" if check_rng.random() < density else "B" for _ in range(size))
            for _ in range(size)
        ]
        assert fast_oracle_grid(rows) == brute_force_grid(rows), f"mismatch trial {trial}"


def make_random_grid(rng, size, density):
    return [
        "".join("C" if rng.random() < density else "B" for _ in range(size))
        for _ in range(size)
    ]


def find_max_output_grid():
    rng = random.Random(909090)
    for attempt in range(500):
        size = 14 + (attempt % 8)
        density = 0.65 + 0.05 * (attempt % 6)
        rows = make_random_grid(rng, size, density)
        if fast_oracle_grid(rows) >= 10000:
            return rows
    raise RuntimeError("failed to find 5-digit output grid")


def find_zero_mod_nonzero_grid():
    rng = random.Random(424242)
    for attempt in range(50000):
        size = 12 + (attempt % 10)
        density = 0.6 + 0.05 * (attempt % 7)
        rows = make_random_grid(rng, size, density)
        if fast_oracle_grid(rows) == 0:
            return rows
    return None


def make_staircase_grid(size):
    rows = []
    for row in range(size):
        black_count = row + 1
        rows.append("C" * black_count + "B" * (size - black_count))
    return rows


def make_sawtooth_grid(size, period):
    rows = []
    for row in range(size):
        line = []
        for col in range(size):
            height_cap = (col % period) + 1
            if row >= size - height_cap:
                line.append("C")
            else:
                line.append("B")
        rows.append("".join(line))
    return rows


def make_block_tiles_grid(size, tile_black, tile_gap):
    stride = tile_black + tile_gap
    rows = []
    for row in range(size):
        row_ok = (row % stride) < tile_black
        if not row_ok:
            rows.append("B" * size)
            continue
        line = ["C" if (col % stride) < tile_black else "B" for col in range(size)]
        rows.append("".join(line))
    return rows


def build_suite():
    verify_oracle()
    suite = Suite(
        "C2CRNI",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.add("01_sample", "s1", SAMPLE_1, raw=True)
    suite.add("01_sample", "s2", SAMPLE_2, raw=True)
    suite.add("01_sample", "s3", SAMPLE_3, raw=True)

    tiny_cases = [
        ("all_b_3", ["BBB", "BBB", "BBB"]),
        ("single_c_3", ["BBB", "BCB", "BBB"]),
        ("pair_h_3", ["BBB", "BCC", "BBB"]),
        ("pair_v_3", ["BCB", "BCB", "BBB"]),
        ("l_shape_3", ["CBB", "CCB", "BBB"]),
        ("cross_3", ["BCB", "CCC", "BCB"]),
    ]
    for label, rows in tiny_cases:
        suite.add("02_tiny", label, format_grid(rows))

    boundary_cases = [
        ("all_c_3", ["CCC"] * 3),
        ("all_b_2", ["BB", "BB"]),
        ("all_c_4", ["CCCC"] * 4),
        ("single_domino_10", ["CC" + "B" * 8] + ["B" * 10] * 9),
        (
            "frame_10",
            ["C" * 10]
            + ["C" + "B" * 8 + "C" for _ in range(8)]
            + ["C" * 10],
        ),
    ]
    for label, rows in boundary_cases:
        suite.add("03_boundary", label, format_grid(rows))

    checker_12 = ["".join("C" if (row + col) % 2 == 0 else "B" for col in range(12)) for row in range(12)]
    hstripes_20 = ["C" * 20 if row % 2 == 0 else "B" * 20 for row in range(20)]
    vstripes_20 = ["CB" * 10 for _ in range(20)]
    diag_band_25 = [
        "".join("C" if abs(row - col) <= 2 else "B" for col in range(25))
        for row in range(25)
    ]
    rings_18 = [
        "".join("C" if min(row, col, 17 - row, 17 - col) % 2 == 0 else "B" for col in range(18))
        for row in range(18)
    ]
    blocks_24 = make_block_tiles_grid(24, 3, 1)
    structured_cases = [
        ("checker_12", checker_12),
        ("hstripes_20", hstripes_20),
        ("vstripes_20", vstripes_20),
        ("diag_band_25", diag_band_25),
        ("rings_18", rings_18),
        ("blocks_24", blocks_24),
    ]
    for label, rows in structured_cases:
        suite.add("04_structured", label, format_grid(rows))

    center_hole_40 = [
        "".join("B" if (row == 20 and col == 20) else "C" for col in range(40))
        for row in range(40)
    ]
    white_cross_41 = [
        "".join("B" if (row == 20 or col == 20) else "C" for col in range(41))
        for row in range(41)
    ]
    adversarial_cases = [
        ("staircase_50", make_staircase_grid(50)),
        ("sawtooth_60", make_sawtooth_grid(60, 12)),
        ("center_hole_40", center_hole_40),
        ("white_cross_41", white_cross_41),
        ("blocks_60", make_block_tiles_grid(60, 2, 1)),
    ]
    for label, rows in adversarial_cases:
        suite.add("05_adversarial", label, format_grid(rows))

    def make_random_block(rng, per_seed):
        del per_seed
        size = rng.choice([5, 6, 7, 8, 10, 12, 16, 20, 25, 30, 40, 50, 60])
        density = rng.choice([0.15, 0.35, 0.5, 0.65, 0.8, 0.92, 0.98])
        return format_grid(make_random_grid(rng, size, density))

    suite.random_cases(make_random_block, seeds=32, per_seed=1)

    for mask in range(16):
        if mask == 0 or mask == 15:
            continue
        cells = ["C" if (mask >> bit) & 1 else "B" for bit in range(4)]
        rows = [cells[0] + cells[1], cells[2] + cells[3]]
        suite.add("07_exhaustive", f"m{mask:02d}", format_grid(rows))

    suite.add("08_max_input", "all_c_1000", format_grid(["C" * MAX_SIZE] * MAX_SIZE))
    suite.add("08_max_input", "all_b_1000", format_grid(["B" * MAX_SIZE] * MAX_SIZE))

    max_out_rows = find_max_output_grid()
    suite.add("09_max_output", "five_digits", format_grid(max_out_rows))

    suite.add("10_format", "blank_lines", "  4  \n\nCCCC\n\nCBBC\nCCCC\n\nCBBB\n")
    suite.add("10_format", "spaced_cells", "3\n C C B \n C C B \n B B C \n")
    suite.add("10_format", "indented", "  5\n  BCCBB\n  BBCBB\n  BCCBB\n  BBBBB\n  CCBBB\n")

    suite.add("11_state", "multi_clusters", format_grid(make_block_tiles_grid(45, 4, 2)))

    suite.add("12_numeric", "all_c_500", format_grid(["C" * 500] * 500))
    suite.add("12_numeric", "all_c_700", format_grid(["C" * 700] * 700))
    zero_mod_rows = find_zero_mod_nonzero_grid()
    if zero_mod_rows is not None:
        suite.add("12_numeric", "zero_mod", format_grid(zero_mod_rows))
    else:
        suite.add("12_numeric", "dense_300", format_grid(make_random_grid(random.Random(777), 300, 0.99)))

    dense_rng = random.Random(20269999)
    suite.add("13_long_run", "dense_1000", format_grid(make_random_grid(dense_rng, MAX_SIZE, 0.92)))

    suite.add("14_extreme", "sawtooth_1000", format_grid(make_sawtooth_grid(MAX_SIZE, 50)))

    env_rows = make_staircase_grid(999)
    suite.add(
        "15_envelope",
        "crlf_tabs_no_eol",
        format_grid(env_rows, line_ending="\r\n", prefix="\t", row_pad="  ", trailing_newline=False),
        raw=True,
    )
    suite.add(
        "15_envelope",
        "leading_zeros",
        "0004\r\nCCCC\r\nCBBC\r\nCCCC\r\nCCBC",
        raw=True,
    )

    suite.skip(
        "16_recursion",
        "statement defines a flat N by N grid up to 1000 with no tree or recursive nesting",
    )

    suite.add("17_memory", "staircase_1000", format_grid(make_staircase_grid(MAX_SIZE)))

    suite.add("18_precision", "blocks_1000", format_grid(make_block_tiles_grid(MAX_SIZE, 3, 1)))

    suite.skip(
        "19_collision",
        "statement uses only C and B cell symbols on a dense N by N grid with no keys or hashes",
    )

    trap_tl_br = [
        "CCBBBB",
        "CCBBBB",
        "BBBBBB",
        "BBBBCC",
        "BBBBCC",
        "BBBBBB",
    ]
    trap_tr_bl = [
        "BBBBCC",
        "BBBBCC",
        "BBBBBB",
        "CCBBBB",
        "CCBBBB",
        "BBBBBB",
    ]
    trap_zero_gap = [
        "CCCCBCCC",
        "CCCCBCCC",
        "BBBBBBBB",
        "CCBCCCCC",
        "CCBCCCCC",
    ]
    trap_zero_gap_sq = trap_zero_gap + ["B" * 8] * 3
    suite.add("20_heuristic_trap", "tl_br_diag", format_grid(trap_tl_br))
    suite.add("20_heuristic_trap", "tr_bl_diag", format_grid(trap_tr_bl))
    suite.add("20_heuristic_trap", "zero_gap_reset", format_grid(trap_zero_gap_sq))

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, unique={report['unique_inputs']}, "
        f"seeds={report['random_seed_count']}, max_in={report['max_input_bytes']}, "
        f"max_out={report['max_output_bytes']}"
    )


if __name__ == "__main__":
    build_suite()
