#!/usr/bin/env python3
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent.parent / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

SAMPLE = """1
6 5
..#.#
.#...
#..##
...#.
#....
#..#.
"""

SAMPLE_EXPECTED = """6 x 4
5 x 6
5 x 8
3 x 10
1 x 12
"""


def format_counts(counts):
    lines = []
    for semi in sorted(counts):
        total = counts[semi]
        if total > 0:
            lines.append(f"{total} x {semi * 2}")
    if not lines:
        return ""
    return "\n".join(lines) + "\n"


def brute_force_grid(rows):
    row_count = len(rows)
    col_count = len(rows[0])
    heights = [0] * col_count
    counts = Counter()
    for r in range(row_count):
        line = rows[r]
        for c in range(col_count):
            if line[c] == "#":
                heights[c] = 0
            else:
                heights[c] += 1
                min_height = heights[c]
                best_semi = min_height + 1
                left = c - 1
                while left >= 0 and heights[left] > 0:
                    if heights[left] < min_height:
                        min_height = heights[left]
                    candidate = min_height + (c - left + 1)
                    if candidate > best_semi:
                        best_semi = candidate
                    left -= 1
                counts[best_semi] += 1
    return counts


def naive_rectangle_check(rows):
    row_count = len(rows)
    col_count = len(rows[0])
    counts = Counter()
    for r2 in range(row_count):
        for c2 in range(col_count):
            if rows[r2][c2] == "#":
                continue
            best_semi = 0
            for r1 in range(r2, -1, -1):
                for c1 in range(c2, -1, -1):
                    valid = True
                    for rr in range(r1, r2 + 1):
                        if "#" in rows[rr][c1:c2 + 1]:
                            valid = False
                            break
                    if valid:
                        semi = (r2 - r1 + 1) + (c2 - c1 + 1)
                        if semi > best_semi:
                            best_semi = semi
            counts[best_semi] += 1
    return counts


def all_grass_counts(row_count, col_count):
    counts = Counter()
    low = min(row_count, col_count)
    high = max(row_count, col_count)
    for semi in range(2, row_count + col_count + 1):
        if semi <= low + 1:
            counts[semi] = semi - 1
        elif semi <= high + 1:
            counts[semi] = low
        else:
            counts[semi] = row_count + col_count + 1 - semi
    return counts


def checkerboard_counts(row_count, col_count, phase):
    total_cells = row_count * col_count
    if phase == 0:
        grass = (total_cells + 1) // 2
    else:
        grass = total_cells // 2
    return Counter({2: grass}) if grass > 0 else Counter()


def vertical_stripe_counts(row_count, col_count):
    stripe_cols = (col_count + 1) // 2
    counts = Counter()
    if stripe_cols > 0:
        for r in range(row_count):
            counts[r + 2] += stripe_cols
    return counts


def horizontal_stripe_counts(row_count, col_count):
    stripe_rows = (row_count + 1) // 2
    counts = Counter()
    if stripe_rows > 0:
        for c in range(col_count):
            counts[c + 2] += stripe_rows
    return counts


def anti_diagonal_counts(row_count, col_count, threshold):
    counts = Counter()
    for r in range(row_count):
        for c in range(col_count):
            if r + c >= threshold:
                best_semi = r + c + 2 - threshold
                counts[best_semi] += 1
    return counts


def lower_triangle_counts(row_count, col_count):
    counts = Counter()
    for r in range(row_count):
        width = min(r + 1, col_count)
        counts[r + 2] += width
    return counts


def upper_triangle_counts(row_count, col_count):
    counts = Counter()
    for c in range(col_count):
        height = min(c + 1, row_count)
        counts[c + 2] += height
    return counts


def single_swamp_counts(row_count, col_count, sr, sc):
    counts = Counter()
    for r in range(row_count):
        if r < sr:
            for c in range(col_count):
                counts[r + c + 2] += 1
        else:
            for c in range(col_count):
                if c < sc:
                    counts[r + c + 2] += 1
                elif c > sc or r > sr:
                    if r == sr:
                        counts[(r + 1) + (c - sc)] += 1
                    elif c == sc:
                        counts[(r - sr) + (c + 1)] += 1
                    else:
                        up_semi = (r - sr) + (c + 1)
                        left_semi = (r + 1) + (c - sc)
                        counts[max(up_semi, left_semi)] += 1
    return counts


def make_all_grass_grid(row_count, col_count):
    row = "." * col_count
    return [row] * row_count


def make_all_swamp_grid(row_count, col_count):
    row = "#" * col_count
    return [row] * row_count


def make_checkerboard_grid(row_count, col_count, phase):
    even_row = "".join("." if (c + phase) % 2 == 0 else "#" for c in range(col_count))
    odd_row = "".join("." if (c + 1 + phase) % 2 == 0 else "#" for c in range(col_count))
    return [even_row if r % 2 == 0 else odd_row for r in range(row_count)]


def make_vertical_stripes(row_count, col_count):
    row = "".join("." if c % 2 == 0 else "#" for c in range(col_count))
    return [row] * row_count


def make_horizontal_stripes(row_count, col_count):
    grass_row = "." * col_count
    swamp_row = "#" * col_count
    return [grass_row if r % 2 == 0 else swamp_row for r in range(row_count)]


def make_anti_diagonal(row_count, col_count, threshold):
    rows = []
    for r in range(row_count):
        swamps = max(0, min(col_count, threshold - r))
        rows.append("#" * swamps + "." * (col_count - swamps))
    return rows


def make_lower_triangle(row_count, col_count):
    rows = []
    for r in range(row_count):
        grass = min(col_count, r + 1)
        rows.append("." * grass + "#" * (col_count - grass))
    return rows


def make_upper_triangle(row_count, col_count):
    rows = []
    for r in range(row_count):
        swamps = min(col_count, r)
        rows.append("#" * swamps + "." * (col_count - swamps))
    return rows


def make_single_swamp(row_count, col_count, sr, sc):
    grass_row = "." * col_count
    swamp_row = "." * sc + "#" + "." * (col_count - sc - 1)
    rows = [grass_row] * row_count
    rows[sr] = swamp_row
    return rows


def make_tiled_grid(tile_rows, rep_r, rep_c):
    tile_w = len(tile_rows[0])
    sep_row = "#" * (rep_c * tile_w + rep_c - 1)
    rows = []
    for br in range(rep_r):
        if br > 0:
            rows.append(sep_row)
        for tr in tile_rows:
            rows.append("#".join([tr] * rep_c))
    return rows


def detect_exact_counts(rows):
    row_count = len(rows)
    col_count = len(rows[0])
    first_row = rows[0]
    if all(ch == "." for ch in first_row) and all(r == first_row for r in rows):
        return all_grass_counts(row_count, col_count)
    if all(ch == "#" for ch in first_row) and all(r == first_row for r in rows):
        return Counter()
    v_row = "".join("." if c % 2 == 0 else "#" for c in range(col_count))
    if all(r == v_row for r in rows):
        return vertical_stripe_counts(row_count, col_count)
    g_row = "." * col_count
    s_row = "#" * col_count
    if all(rows[r] == (g_row if r % 2 == 0 else s_row) for r in range(row_count)):
        return horizontal_stripe_counts(row_count, col_count)
    c0_even = "".join("." if c % 2 == 0 else "#" for c in range(col_count))
    c0_odd = "".join("." if c % 2 == 1 else "#" for c in range(col_count))
    if all(rows[r] == (c0_even if r % 2 == 0 else c0_odd) for r in range(row_count)):
        return checkerboard_counts(row_count, col_count, 0)
    if all(rows[r] == (c0_odd if r % 2 == 0 else c0_even) for r in range(row_count)):
        return checkerboard_counts(row_count, col_count, 1)
    if row_count == col_count:
        is_anti = True
        for r in range(row_count):
            swamps = max(0, min(col_count, row_count - 1 - r))
            expected = "#" * swamps + "." * (col_count - swamps)
            if rows[r] != expected:
                is_anti = False
                break
        if is_anti:
            return anti_diagonal_counts(row_count, col_count, row_count - 1)
        is_lower = True
        for r in range(row_count):
            grass = min(col_count, r + 1)
            expected = "." * grass + "#" * (col_count - grass)
            if rows[r] != expected:
                is_lower = False
                break
        if is_lower:
            return lower_triangle_counts(row_count, col_count)
        is_upper = True
        for r in range(row_count):
            swamps = min(col_count, r)
            expected = "#" * swamps + "." * (col_count - swamps)
            if rows[r] != expected:
                is_upper = False
                break
        if is_upper:
            return upper_triangle_counts(row_count, col_count)
    return None


def oracle_grid(rows):
    if len(rows) * len(rows[0]) > 4000:
        exact = detect_exact_counts(rows)
        if exact is not None:
            return format_counts(exact)
    return format_counts(brute_force_grid(rows))


def parse_and_solve(text):
    tokens = text.split()
    if not tokens:
        return ""
    idx = 0
    case_count = int(tokens[idx])
    idx += 1
    parts = []
    for _ in range(case_count):
        row_count = int(tokens[idx])
        col_count = int(tokens[idx + 1])
        idx += 2
        cells = []
        collected = 0
        needed = row_count * col_count
        while collected < needed:
            chunk = tokens[idx]
            idx += 1
            cells.append(chunk)
            collected += len(chunk)
        flat = "".join(cells)
        rows = [flat[r * col_count:(r + 1) * col_count] for r in range(row_count)]
        parts.append(oracle_grid(rows))
    return "".join(parts)


def format_case(cases):
    lines = [str(len(cases))]
    for rows in cases:
        lines.append(f"{len(rows)} {len(rows[0])}")
        lines.extend(rows)
    return "\n".join(lines) + "\n"


def random_grid(rng, max_dim, density):
    row_count = rng.randint(1, max_dim)
    col_count = rng.randint(1, max_dim)
    rows = []
    for _ in range(row_count):
        rows.append("".join("." if rng.random() < density else "#" for _ in range(col_count)))
    return rows


def run_self_checks():
    assert parse_and_solve(SAMPLE) == SAMPLE_EXPECTED
    sample_rows = SAMPLE.strip().splitlines()[2:]
    assert brute_force_grid(sample_rows) == naive_rectangle_check(sample_rows)
    assert all_grass_counts(7, 9) == naive_rectangle_check(make_all_grass_grid(7, 9))
    assert checkerboard_counts(6, 7, 0) == naive_rectangle_check(make_checkerboard_grid(6, 7, 0))
    assert anti_diagonal_counts(6, 6, 5) == naive_rectangle_check(make_anti_diagonal(6, 6, 5))
    assert lower_triangle_counts(6, 6) == naive_rectangle_check(make_lower_triangle(6, 6))
    assert upper_triangle_counts(6, 6) == naive_rectangle_check(make_upper_triangle(6, 6))
    assert single_swamp_counts(6, 7, 2, 3) == naive_rectangle_check(make_single_swamp(6, 7, 2, 3))
    assert vertical_stripe_counts(6, 7) == naive_rectangle_check(make_vertical_stripes(6, 7))
    assert horizontal_stripe_counts(6, 7) == naive_rectangle_check(make_horizontal_stripes(6, 7))


def build_max_input():
    cases = [
        make_checkerboard_grid(1000, 1000, 0),
        make_checkerboard_grid(1000, 1000, 1),
        make_vertical_stripes(1000, 1000),
        make_horizontal_stripes(1000, 1000),
        make_anti_diagonal(1000, 1000, 999),
        make_lower_triangle(1000, 1000),
        make_upper_triangle(1000, 1000),
        make_all_swamp_grid(1000, 1000),
        make_all_grass_grid(1000, 1000),
        make_all_grass_grid(1000, 1000),
    ]
    return format_case(cases)


def build_max_output():
    return format_case([make_all_grass_grid(1000, 1000) for _ in range(10)])


def build_tiled_adversarial(rng_seed, tile_size, reps):
    import random

    rng = random.Random(rng_seed)
    tile_rows = []
    for _ in range(tile_size):
        tile_rows.append("".join("." if rng.random() < 0.72 else "#" for _ in range(tile_size)))
    tile_counts = brute_force_grid(tile_rows)
    total_counts = Counter({semi: cnt * reps * reps for semi, cnt in tile_counts.items()})
    grid = make_tiled_grid(tile_rows, reps, reps)
    return format_case([grid]), format_counts(total_counts)


def main():
    run_self_checks()

    max_input_text = build_max_input()
    max_output_text = build_max_output()
    max_output_expected = format_counts(all_grass_counts(1000, 1000)) * 10

    suite = Suite(
        "NWERC10G",
        parse_and_solve,
        ROOT,
        level=2,
        max_input_bytes=len(max_input_text.encode("utf-8")),
        max_output_bytes=len(max_output_expected.encode("utf-8")),
    )

    suite.sample(SAMPLE)

    suite.add("02_tiny", "one_grass", format_case([["."]]))
    suite.add("02_tiny", "one_swamp", format_case([["#"]]))
    suite.add("02_tiny", "row_two_grass", format_case([[".."]]))
    suite.add("02_tiny", "col_two_grass", format_case([[".", "."]]))
    suite.add("02_tiny", "two_by_two_diag", format_case([[".#", "#."]]))

    suite.add("03_boundary", "one_by_1000_grass", format_case([make_all_grass_grid(1, 1000)]))
    suite.add("03_boundary", "1000_by_one_grass", format_case([make_all_grass_grid(1000, 1)]))
    suite.add("03_boundary", "one_by_1000_mid_swamp", format_case([["." * 499 + "#" + "." * 500]]))
    suite.add("03_boundary", "1000_by_one_mid_swamp", format_case([["." if r != 500 else "#" for r in range(1000)]]))
    suite.add("03_boundary", "1000_by_1000_single_corner", format_case([make_single_swamp(1000, 1000, 0, 0)]), expected=format_counts(single_swamp_counts(1000, 1000, 0, 0)))

    suite.add("04_structured", "all_grass_20", format_case([make_all_grass_grid(20, 25)]))
    suite.add("04_structured", "all_swamp_20", format_case([make_all_swamp_grid(20, 25)]))
    suite.add("04_structured", "checker_even_20", format_case([make_checkerboard_grid(20, 21, 0)]))
    suite.add("04_structured", "checker_odd_20", format_case([make_checkerboard_grid(20, 21, 1)]))
    suite.add("04_structured", "vstripes_20", format_case([make_vertical_stripes(20, 21)]))
    suite.add("04_structured", "hstripes_20", format_case([make_horizontal_stripes(21, 20)]))
    suite.add("04_structured", "anti_diag_30", format_case([make_anti_diagonal(30, 30, 29)]))
    suite.add("04_structured", "lower_tri_30", format_case([make_lower_triangle(30, 30)]))
    suite.add("04_structured", "upper_tri_30", format_case([make_upper_triangle(30, 30)]))

    saw_text, saw_expected = build_tiled_adversarial(1337, 24, 40)
    suite.add("05_adversarial", "tiled_random_999", saw_text, expected=saw_expected)
    suite.add("05_adversarial", "anti_diag_1000", format_case([make_anti_diagonal(1000, 1000, 999)]))
    suite.add("05_adversarial", "single_mid_swamp_500", format_case([make_single_swamp(500, 500, 249, 250)]), expected=format_counts(single_swamp_counts(500, 500, 249, 250)))

    def make_random_block(rng, per_seed):
        cases = []
        densities = [0.05, 0.25, 0.5, 0.75, 0.92, 0.98]
        for idx in range(per_seed):
            density = densities[idx % len(densities)]
            max_dim = 18 if idx < per_seed - 2 else 28
            cases.append(random_grid(rng, max_dim, density))
        return format_case(cases)

    suite.random_cases(make_random_block, seeds=32, per_seed=12)

    exhaustive = []
    for mask in range(1, 512):
        rows = []
        for r in range(3):
            row = "".join("." if (mask >> (r * 3 + c)) & 1 else "#" for c in range(3))
            rows.append(row)
        if mask % 17 == 0 or mask in (1, 2, 7, 56, 273, 448, 511):
            exhaustive.append((f"m{mask:03d}", format_case([rows])))
    suite.exhaustive_cases(lambda: exhaustive)

    suite.add("08_max_input", "mixed_ten_1000", max_input_text)
    suite.add("09_max_output", "grass_ten_1000", max_output_text, expected=max_output_expected)

    formatted_sample = (
        "  1 \n\n"
        "  6\t\t5  \n"
        "..#.#  \n"
        ".#...\n\n"
        "#..##\t\n"
        "...#.\n"
        "#....\n"
        "#..#.\n\n"
    )
    suite.add("10_format", "extra_spaces_tabs_blanks", formatted_sample, expected=SAMPLE_EXPECTED)

    state_cases = [
        make_all_grass_grid(12, 12),
        make_all_swamp_grid(1, 1),
        make_checkerboard_grid(15, 15, 0),
        make_all_swamp_grid(20, 20),
        make_single_swamp(10, 10, 5, 5),
        make_anti_diagonal(14, 14, 13),
        make_all_grass_grid(1, 50),
        make_all_grass_grid(50, 1),
    ]
    suite.add("11_state", "mixed_reset_chain", format_case(state_cases))

    numeric_cases = [
        make_all_grass_grid(1000, 1000),
        make_all_swamp_grid(1000, 1000),
    ]
    suite.add("12_numeric", "max_counts_and_zero", format_case(numeric_cases))

    long_run_cases = []
    for idx in range(100):
        choice = idx % 5
        if choice == 0:
            long_run_cases.append(make_all_grass_grid(200, 200))
        elif choice == 1:
            long_run_cases.append(make_checkerboard_grid(200, 200, idx % 2))
        elif choice == 2:
            long_run_cases.append(make_vertical_stripes(200, 200))
        elif choice == 3:
            long_run_cases.append(make_horizontal_stripes(200, 200))
        else:
            long_run_cases.append(make_all_swamp_grid(200, 200))
    suite.add("13_long_run", "hundred_200x200", format_case(long_run_cases))

    extreme_cases = [
        make_all_grass_grid(1000, 1000),
        make_anti_diagonal(1000, 1000, 999),
        make_checkerboard_grid(1000, 1000, 0),
    ]
    suite.add("14_extreme", "three_1000x1000", format_case(extreme_cases))

    envelope_text = (
        "00001\r\n"
        "0006\t0005  \r\n"
        "..#.# \r\n"
        ".#...\r\n"
        "#..##\r\n"
        "...#.\r\n"
        "#....\r\n"
        "#..#."
    )
    suite.add("15_envelope", "leading_zeros_crlf_no_eof_nl", envelope_text, expected=SAMPLE_EXPECTED, raw=True)

    suite.skip(
        "16_recursion",
        "The statement defines an iterative grid problem with no tree or graph; the solution uses flat loops and a fixed array stack.",
    )

    mem_text, mem_expected = build_tiled_adversarial(9001, 20, 47)
    suite.add("17_memory", "dense_tiled_986", mem_text, expected=mem_expected)

    suite.skip(
        "18_precision",
        "Inputs are grid characters and integer dimensions, and all perimeters and counts are exact integers without floating point.",
    )
    suite.skip(
        "19_collision",
        "Perimeters lie in the dense integer range 4 to 4000, so counting uses direct array indexing without hash tables.",
    )

    area_trap = [
        "##...",
        "##...",
        "##...",
        ".....",
        "####.",
    ]
    tall_vs_wide = [
        "...#.",
        "...#.",
        ".....",
        ".....",
    ]
    pop_trap = [
        "....#..",
        "...#...",
        "..#....",
        ".......",
        ".......",
    ]
    suite.add("20_heuristic_trap", "area_vs_perimeter_traps", format_case([area_trap, tall_vs_wide, pop_trap]))

    report = suite.write()
    print(
        f"generated NWERC10G level={report['suite_level']} "
        f"cases={report['case_count']} seeds={report['random_seed_count']} "
        f"in={report['total_input_bytes']}B out={report['total_output_bytes']}B "
        f"max_in={report['max_input_bytes']}B max_out={report['max_output_bytes']}B"
    )


if __name__ == "__main__":
    main()
