#!/usr/bin/env python3
from itertools import combinations, permutations
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

TARGET_SUM = 26
CELL_COUNT = 12
LINE_TUPLES = (
    (1, 2, 3, 4),
    (7, 8, 9, 10),
    (0, 2, 5, 7),
    (0, 3, 6, 10),
    (1, 5, 8, 11),
    (4, 6, 9, 11),
)
SAMPLE_INPUT = (
    "....x....\n"
    ".A.I.D.x.\n"
    "..x...x..\n"
    ".x.x.x.x.\n"
    "....x....\n"
)
SAMPLE_OUTPUT = (
    "....F....\n"
    ".A.I.D.L.\n"
    "..H...E..\n"
    ".C.J.B.K.\n"
    "....G....\n"
)


def build_all_stars():
    valid_quads = []
    for combo in combinations(range(1, 13), 4):
        if sum(combo) == TARGET_SUM:
            valid_quads.append(combo)
    quad_perms = []
    for combo in valid_quads:
        for perm in permutations(combo):
            quad_perms.append(perm)
    by_endpoints = {}
    for perm in quad_perms:
        by_endpoints.setdefault((perm[1], perm[3]), []).append((perm[0], perm[2]))
    by_outer_and_inner = {}
    for perm in quad_perms:
        by_outer_and_inner.setdefault((perm[0], perm[3]), []).append((perm[1], perm[2]))
    stars = []
    for top_row in quad_perms:
        top_mask = 0
        for value in top_row:
            top_mask |= 1 << value
        c1, c2, c3, c4 = top_row
        for bottom_row in quad_perms:
            bot_mask = 0
            for value in bottom_row:
                bot_mask |= 1 << value
            if bot_mask & top_mask:
                continue
            used_after_rows = top_mask | bot_mask
            c7, c8, c9, c10 = bottom_row
            left_candidates = by_endpoints.get((c2, c7))
            if not left_candidates:
                continue
            for c0, c5 in left_candidates:
                bit0 = 1 << c0
                bit5 = 1 << c5
                if (used_after_rows & (bit0 | bit5)) != 0:
                    continue
                if c1 + c5 + c8 >= TARGET_SUM:
                    continue
                c11 = TARGET_SUM - (c1 + c5 + c8)
                if c11 < 1 or c11 > 12:
                    continue
                bit11 = 1 << c11
                if ((used_after_rows | bit0 | bit5) & bit11) != 0:
                    continue
                used_three = used_after_rows | bit0 | bit5 | bit11
                c6 = TARGET_SUM - (c4 + c9 + c11)
                if c6 < 1 or c6 > 12:
                    continue
                bit6 = 1 << c6
                if (used_three & bit6) != 0:
                    continue
                if c0 + c3 + c6 + c10 != TARGET_SUM:
                    continue
                star = (c0, c1, c2, c3, c4, c5, c6, c7, c8, c9, c10, c11)
                stars.append(star)
    stars.sort()
    return stars


ALL_STARS = build_all_stars()


def format_star(values):
    chars = ["x" if value == 0 else chr(64 + value) for value in values]
    return (
        f"....{chars[0]}....\n"
        f".{chars[1]}.{chars[2]}.{chars[3]}.{chars[4]}.\n"
        f"..{chars[5]}...{chars[6]}..\n"
        f".{chars[7]}.{chars[8]}.{chars[9]}.{chars[10]}.\n"
        f"....{chars[11]}....\n"
    )


def parse_star(text):
    values = []
    for ch in text:
        if ch == "x":
            values.append(0)
        elif "A" <= ch <= "L":
            values.append(ord(ch) - 64)
    if len(values) != CELL_COUNT:
        raise ValueError(f"expected {CELL_COUNT} cells, got {len(values)}")
    return values


def oracle(text):
    given = parse_star(text)
    for star in ALL_STARS:
        matched = True
        for index in range(CELL_COUNT):
            if given[index] != 0 and given[index] != star[index]:
                matched = False
                break
        if matched:
            return format_star(star)
    raise ValueError("no valid magic star extends input")


def verify_oracle_constants():
    assert len(ALL_STARS) == 960
    for star in ALL_STARS:
        assert sorted(star) == list(range(1, 13))
        for line in LINE_TUPLES:
            assert sum(star[index] for index in line) == TARGET_SUM
    assert oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT
    assert oracle(format_star([0] * CELL_COUNT)) == format_star(ALL_STARS[0])
    assert ALL_STARS[0] == (1, 2, 4, 12, 8, 10, 6, 11, 5, 3, 7, 9)


def mask_from_star(star, keep_indices):
    keep_set = set(keep_indices)
    return [star[index] if index in keep_set else 0 for index in range(CELL_COUNT)]


def greedy_fails(values):
    used = [False] * 13
    cells = list(values)
    for value in cells:
        if value:
            used[value] = True
    for index in range(CELL_COUNT):
        if cells[index]:
            continue
        placed = False
        for candidate in range(1, 13):
            if used[candidate]:
                continue
            cells[index] = candidate
            valid = True
            for line in LINE_TUPLES:
                present = [cells[pos] for pos in line if cells[pos] != 0]
                if sum(present) > TARGET_SUM:
                    valid = False
                    break
                if len(present) == 4 and sum(present) != TARGET_SUM:
                    valid = False
                    break
            if valid:
                used[candidate] = True
                placed = True
                break
            cells[index] = 0
        if not placed:
            return True
    return False


def main():
    verify_oracle_constants()
    suite = Suite(
        "GCPC11D",
        oracle,
        HERE,
        level=2,
        max_input_bytes=50,
        max_output_bytes=50,
    )

    suite.sample(SAMPLE_INPUT)

    first_star = ALL_STARS[0]
    last_star = ALL_STARS[-1]
    sample_star = parse_star(SAMPLE_OUTPUT)

    suite.add("02_tiny", "already_solved_sample", format_star(sample_star))
    suite.add("02_tiny", "already_solved_min", format_star(first_star))
    suite.add("02_tiny", "already_solved_max", format_star(last_star))

    suite.add("03_boundary", "all_blank_star", format_star([0] * CELL_COUNT))
    suite.add("03_boundary", "only_a_at_top", format_star(mask_from_star(first_star, [0])))
    suite.add("03_boundary", "only_l_at_top", format_star(mask_from_star(last_star, [0])))
    suite.add("03_boundary", "only_a_at_bottom", format_star(mask_from_star(last_star, [11])))
    l_at_bottom_star = next(star for star in ALL_STARS if star[11] == 12)
    suite.add("03_boundary", "only_l_at_bottom", format_star(mask_from_star(l_at_bottom_star, [11])))

    outer_tips = [0, 1, 4, 7, 10, 11]
    inner_hex = [2, 3, 5, 6, 8, 9]
    suite.add("04_structured", "outer_tips_fixed", format_star(mask_from_star(sample_star, outer_tips)))
    suite.add("04_structured", "inner_hex_fixed", format_star(mask_from_star(sample_star, inner_hex)))
    suite.add("04_structured", "top_row_fixed", format_star(mask_from_star(sample_star, [1, 2, 3, 4])))
    suite.add("04_structured", "bottom_row_fixed", format_star(mask_from_star(sample_star, [7, 8, 9, 10])))
    suite.add("04_structured", "left_diag_fixed", format_star(mask_from_star(sample_star, [0, 2, 5, 7])))
    suite.add("04_structured", "small_half_fixed", format_star([value if value <= 6 else 0 for value in sample_star]))
    suite.add("04_structured", "large_half_fixed", format_star([value if value >= 7 else 0 for value in sample_star]))

    adv_single = [0] * CELL_COUNT
    adv_single[9] = 12
    adv_cell8 = [0] * CELL_COUNT
    adv_cell8[8] = 12
    adv_cell11_e = [0] * CELL_COUNT
    adv_cell11_e[11] = 5
    suite.add("05_adversarial", "cell9_fixed_l", format_star(adv_single))
    suite.add("05_adversarial", "cell8_fixed_l", format_star(adv_cell8))
    suite.add("05_adversarial", "cell11_fixed_e", format_star(adv_cell11_e))

    seen_masks = {case["text"] for case in suite.cases}

    def make_random_star(rng, _per_seed):
        for _attempt in range(500):
            chosen_star = ALL_STARS[rng.randrange(len(ALL_STARS))]
            keep_count = rng.randint(1, 10)
            keep_indices = rng.sample(range(CELL_COUNT), keep_count)
            text = format_star(mask_from_star(chosen_star, keep_indices))
            if text not in seen_masks:
                seen_masks.add(text)
                return text
        raise RuntimeError("failed to draw unique random star")

    suite.random_cases(make_random_star, seeds=32, per_seed=200)

    def make_exhaustive_single_blank():
        for blank_index in range(CELL_COUNT):
            masked = list(sample_star)
            masked[blank_index] = 0
            yield f"missing_cell_{blank_index:02d}", format_star(masked)

    suite.exhaustive_cases(make_exhaustive_single_blank)

    max_input_star = mask_from_star(ALL_STARS[123], [0, 6])
    suite.add("08_max_input", "exact_50_bytes", format_star(max_input_star))
    max_output_star = mask_from_star(ALL_STARS[345], [2, 9])
    suite.add("09_max_output", "exact_50_bytes", format_star(max_output_star))

    padded_sample = "\n  " + SAMPLE_INPUT.replace("\n", "  \n  ").rstrip(" ") + "\n"
    suite.add("10_format", "leading_trailing_spaces_blanks", padded_sample, raw=True, expected=SAMPLE_OUTPUT)
    double_blank = "\n\n" + SAMPLE_INPUT.replace("\n", "\n\n")
    suite.add("10_format", "blank_lines_between_rows", double_blank, raw=True, expected=SAMPLE_OUTPUT)

    suite.add("11_state", "disjoint_star_a", format_star(mask_from_star(ALL_STARS[410], [1, 3, 8, 10])))
    suite.add("11_state", "disjoint_star_b", format_star(mask_from_star(ALL_STARS[777], [0, 4, 7, 11])))

    extreme_line_star = next(star for star in ALL_STARS if sorted([star[1], star[2], star[3], star[4]]) == [1, 2, 11, 12])
    suite.add("12_numeric", "min_max_pair_on_top_row", format_star(mask_from_star(extreme_line_star, [1, 2, 3])))
    forced_twelve_star = next(star for star in ALL_STARS if star[4] == 12 and star != sample_star)
    suite.add("12_numeric", "forced_value_twelve", format_star(mask_from_star(forced_twelve_star, [1, 2, 3])))
    forced_one_star = next(star for star in ALL_STARS if star[1] == 1 and star != sample_star)
    suite.add("12_numeric", "forced_value_one", format_star(mask_from_star(forced_one_star, [2, 3, 4])))

    adv_cell11_g = [0] * CELL_COUNT
    adv_cell11_g[11] = 7
    adv_cell6_a = [0] * CELL_COUNT
    adv_cell6_a[6] = 1
    suite.add("13_long_run", "cell11_fixed_g", format_star(adv_cell11_g))
    suite.add("13_long_run", "cell6_fixed_a", format_star(adv_cell6_a))

    crlf_empty = format_star([0] * CELL_COUNT).replace("\n", "\r\n")
    suite.add("14_extreme", "empty_star_crlf", crlf_empty, raw=True, expected=format_star(ALL_STARS[0]))

    no_newline = SAMPLE_INPUT.rstrip("\n")
    suite.add("15_envelope", "no_trailing_newline", no_newline, raw=True, expected=SAMPLE_OUTPUT)
    crlf_sample = SAMPLE_INPUT.replace("\n", "\r\n")
    suite.add("15_envelope", "crlf_line_endings", crlf_sample, raw=True, expected=SAMPLE_OUTPUT)
    tab_padded = "\t" + SAMPLE_INPUT.replace("\n", "\t\n\t").rstrip("\t")
    suite.add("15_envelope", "tab_padded_rows", tab_padded, raw=True, expected=SAMPLE_OUTPUT)

    suite.skip("16_recursion", "The magic star has a fixed 12-cell hexagram so backtracking depth never exceeds 12 frames.")
    suite.skip("17_memory", "The input is fixed at 5 rows of 9 characters with 12 cells so memory stays constant.")
    suite.skip("18_precision", "All cell values are exact integers from 1 to 12 summing to 26 without floating point.")
    suite.skip("19_collision", "Only 12 values from A to L exist so flat boolean arrays replace hash containers.")

    trap_values = mask_from_star(ALL_STARS[50], [0, 3])
    assert greedy_fails(trap_values)
    suite.add("20_heuristic_trap", "greedy_smallest_dead_end", format_star(trap_values))
    trap_values_two = mask_from_star(sample_star, [1, 2])
    assert greedy_fails(trap_values_two)
    suite.add("20_heuristic_trap", "greedy_sample_prefix_dead_end", format_star(trap_values_two))

    report = suite.write()
    print(f"GCPC11D suite written: {report['case_count']} cases, {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
