#!/usr/bin/env python3
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_COLS = 1000
MAX_INPUT_BYTES = 8_500_013
MAX_OUTPUT_BYTES = 3_150_007

SAMPLE = """\
3 7
E 1 2
E 2 5
S 3 3
E 2 3
L 2 5
S 1 3
S 2 2
"""


def brute_oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    limit_row = int(tokens[0])
    total_events = int(tokens[1])
    pos = 2
    occupied = set()
    outputs = []
    for _ in range(total_events):
        kind = tokens[pos]
        row = int(tokens[pos + 1])
        col = int(tokens[pos + 2])
        pos += 3
        if kind == "E":
            assert (row, col) not in occupied, f"double enter {(row, col)}"
            occupied.add((row, col))
        elif kind == "L":
            assert (row, col) in occupied, f"invalid leave {(row, col)}"
            occupied.remove((row, col))
        elif kind == "S":
            assert 1 <= row <= limit_row and 1 <= col < MAX_COLS
            if (row, col) in occupied or (row, col + 1) in occupied:
                outputs.append("No")
            else:
                total = 0
                for occ_r, occ_c in occupied:
                    if occ_r + abs(occ_c - col) <= row:
                        total += 1
                    if occ_r + abs(occ_c - (col + 1)) <= row:
                        total += 1
                outputs.append(str(total))
        else:
            raise ValueError(f"unknown event {kind}")

    occ_by_col = [set() for _ in range(MAX_COLS + 1)]
    for occ_r, occ_c in occupied:
        if occ_r > limit_row:
            occ_by_col[occ_c].add(occ_r)

    occ_list = list(occupied)
    best_first = len(occ_list) + 1
    best_second = len(occ_list) + 1
    for col in range(1, MAX_COLS + 1):
        col_occ = occ_by_col[col]
        first_row = limit_row + 1
        while first_row in col_occ:
            first_row += 1
        second_row = first_row + 1
        while second_row in col_occ:
            second_row += 1
        for cand_r in (first_row, second_row):
            inconv = 0
            for occ_r, occ_c in occ_list:
                if occ_r + abs(occ_c - col) <= cand_r:
                    inconv += 1
            if inconv < best_first:
                best_second = best_first
                best_first = inconv
            elif inconv < best_second:
                best_second = inconv

    outputs.append(str(best_first + best_second))
    return "\n".join(outputs) + "\n"


def band_inconv_min_two(limit_row, full_bands, far_full_hi=None):
    first_free = limit_row + 1 if far_full_hi is None else far_full_hi + 1
    second_free = first_free + 1
    best_first = 10**9
    best_second = 10**9
    for col in range(1, MAX_COLS + 1):
        for cand_r in (first_free, second_free):
            count = 0
            for r_lo, r_hi in full_bands:
                upper = min(r_hi, cand_r - 1)
                if r_lo > upper:
                    continue
                for occ_r in range(r_lo, upper + 1):
                    reach = cand_r - occ_r
                    left = col - reach
                    if left < 1:
                        left = 1
                    right = col + reach
                    if right > MAX_COLS:
                        right = MAX_COLS
                    if right >= left:
                        count += right - left + 1
            if count < best_first:
                best_second = best_first
                best_first = count
            elif count < best_second:
                best_second = count
    return best_first + best_second


def verify_oracle_invariants():
    assert brute_oracle(SAMPLE) == "3\n0\nNo\n0\n"
    assert brute_oracle("1 1\nE 1 1\n") == "0\n"
    assert brute_oracle("1 2\nE 1 1\nS 1 1\n") == "No\n0\n"
    small_band = "5 10\n" + "\n".join(
        f"E {r} {c}" for r in (1, 2) for c in (1, 2, 3, 4, 5)
    ) + "\n"
    assert brute_oracle(small_band) == "0\n"
    check_text = "3 1000\n" + "\n".join(
        f"E 1 {c}" for c in range(1, 1001)
    ) + "\n"
    assert brute_oracle(check_text) == f"{band_inconv_min_two(3, [(1, 1)])}\n"


def format_events(limit_row, events):
    lines = [f"{limit_row} {len(events)}"]
    for kind, row, col in events:
        lines.append(f"{kind} {row} {col}")
    return "\n".join(lines) + "\n"


def make_random_case(rng, event_count):
    mode = rng.randrange(4)
    if mode == 0:
        limit_row = rng.randint(1, 8)
    elif mode == 1:
        limit_row = rng.randint(9, 60)
    elif mode == 2:
        limit_row = rng.randint(61, 300)
    else:
        limit_row = rng.randint(301, 1000)

    close_occ = set()
    far_occ = set()
    events = []
    for _ in range(event_count):
        roll = rng.random()
        if roll < 0.40:
            if rng.random() < 0.7:
                for _ in range(16):
                    row = rng.randint(1, limit_row)
                    col = rng.randint(1, MAX_COLS if rng.random() < 0.5 else min(MAX_COLS, 20))
                    if (row, col) not in close_occ:
                        close_occ.add((row, col))
                        events.append(("E", row, col))
                        break
            else:
                for _ in range(16):
                    if rng.random() < 0.8:
                        row = rng.randint(limit_row + 1, limit_row + 20)
                    else:
                        row = rng.randint(limit_row + 21, 10**9)
                    col = rng.randint(1, MAX_COLS if rng.random() < 0.5 else 20)
                    if (row, col) not in far_occ:
                        far_occ.add((row, col))
                        events.append(("E", row, col))
                        break
        elif roll < 0.62 and (close_occ or far_occ):
            if close_occ and (not far_occ or rng.random() < 0.7):
                seat = rng.choice(tuple(close_occ))
                close_occ.remove(seat)
                events.append(("L", seat[0], seat[1]))
            else:
                seat = rng.choice(tuple(far_occ))
                far_occ.remove(seat)
                events.append(("L", seat[0], seat[1]))
        else:
            row = rng.randint(1, limit_row)
            col = rng.randint(1, MAX_COLS - 1 if rng.random() < 0.5 else min(MAX_COLS - 1, 20))
            events.append(("S", row, col))
    return format_events(limit_row, events)


def make_exhaustive_cases():
    cases = []
    idx = 0
    for first_seat in ((1, 1), (1, 2), (2, 1), (2, 2), (3, 1)):
        for second_seat in ((1, 1), (1, 2), (1, 3), (2, 1), (2, 2), (2, 3), (3, 2)):
            if second_seat == first_seat:
                continue
            for query in ((1, 1), (1, 2), (2, 1), (2, 2)):
                events = [
                    ("E", first_seat[0], first_seat[1]),
                    ("E", second_seat[0], second_seat[1]),
                    ("S", query[0], query[1]),
                ]
                cases.append((f"p{idx:03d}", format_events(2, events)))
                idx += 1
                if idx >= 12:
                    return cases
    return cases


def build_suite():
    verify_oracle_invariants()
    suite = Suite(
        "RMOVIE",
        brute_oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample(SAMPLE)

    suite.add("02_tiny", "single_enter_l1", "1 1\nE 1 1\n")
    suite.add("02_tiny", "single_suggest_l1", "1 1\nS 1 1\n")
    suite.add("02_tiny", "enter_leave_suggest_l1", "1 3\nE 1 1\nL 1 1\nS 1 1\n")
    suite.add("02_tiny", "single_far_enter", "1 1\nE 2 500\n")
    suite.add("02_tiny", "single_far_max_row", "1 1\nE 1000000000 1000\n")
    suite.add("02_tiny", "empty_no_suggest", "1000 1\nE 1000 1\n")

    suite.add(
        "03_boundary",
        "corners_and_edges",
        format_events(
            1000,
            [
                ("E", 1, 1),
                ("E", 1, 1000),
                ("S", 1, 1),
                ("S", 1, 999),
                ("S", 1000, 1),
                ("S", 1000, 999),
                ("E", 1000, 1),
                ("E", 1000, 1000),
                ("S", 1000, 1),
                ("S", 1000, 999),
                ("L", 1000, 1),
                ("L", 1000, 1000),
                ("S", 1000, 1),
                ("S", 1000, 999),
                ("E", 1001, 1),
                ("E", 1001, 1000),
                ("E", 1000000000, 1),
                ("E", 1000000000, 1000),
            ],
        ),
    )
    suite.add(
        "03_boundary",
        "l1_blocked_right_left",
        format_events(
            1,
            [
                ("E", 1, 1),
                ("S", 1, 1),
                ("E", 1, 1000),
                ("S", 1, 999),
                ("S", 1, 500),
                ("L", 1, 1),
                ("S", 1, 1),
                ("E", 2, 1),
                ("E", 2, 1000),
            ],
        ),
    )
    suite.add(
        "03_boundary",
        "exact_boundary_row_l",
        format_events(
            5,
            [
                ("E", 5, 10),
                ("S", 5, 9),
                ("S", 5, 10),
                ("S", 5, 11),
                ("S", 4, 10),
                ("E", 4, 10),
                ("S", 5, 8),
                ("S", 5, 11),
                ("E", 6, 10),
                ("S", 5, 1),
            ],
        ),
    )

    checker_events = []
    for row in range(1, 11):
        for col in range(1, 21):
            if (row + col) % 2 == 0:
                checker_events.append(("E", row, col))
    for row in range(1, 11):
        for col in range(1, 19, 2):
            checker_events.append(("S", row, col))
    suite.add("04_structured", "checkerboard_close", format_events(10, checker_events))

    diag_events = []
    for step in range(1, 21):
        diag_events.append(("E", step, step))
        diag_events.append(("E", step, 21 - step))
    for row in range(1, 21):
        diag_events.append(("S", row, 10))
        diag_events.append(("S", row, 1))
        diag_events.append(("S", row, 19))
    suite.add("04_structured", "crossed_diagonals", format_events(20, diag_events))

    wall_events = [("E", row, col) for row in range(6, 11) for col in range(1, 1001)]
    suite.add(
        "04_structured",
        "full_far_band",
        format_events(5, wall_events),
        expected=f"{band_inconv_min_two(5, [(6, 10)], far_full_hi=10)}\n",
    )

    adv_events = []
    for row in range(1, 10):
        adv_events.append(("E", row, 500 - (10 - row)))
        adv_events.append(("E", row, 500 + (10 - row)))
        adv_events.append(("E", row, 500 - (10 - row) + 1))
        adv_events.append(("E", row, 500 + (10 - row) - 1))
    adv_events = list(dict.fromkeys(adv_events))
    for row in range(9, 12):
        for col in range(495, 506):
            adv_events.append(("S", row, col))
    suite.add("05_adversarial", "cone_border_exact", format_events(12, adv_events))

    popcount_events = []
    for col in range(1, 1001):
        popcount_events.append(("E", 1, col))
        popcount_events.append(("E", 10, col))
    for _ in range(300):
        popcount_events.append(("S", 523, 500))
        popcount_events.append(("S", 511, 500))
    suite.add("05_adversarial", "high_popcount_queries", format_events(1000, popcount_events))

    same_col_events = []
    for col in range(1, 1001):
        if col != 500:
            same_col_events.append(("E", 2, col))
    for row in range(1, 10):
        for col in range(490, 511):
            if col != 500 and (row, col) != (2, col):
                same_col_events.append(("E", row, col))
    same_col_events.append(("E", 3, 500))
    suite.add("05_adversarial", "same_column_best_pair", format_events(2, same_col_events))

    suite.random_cases(make_random_case, seeds=32, per_seed=200)
    suite.exhaustive_cases(make_exhaustive_cases)

    max_in_lines = ["1000 500000"]
    for i in range(500000):
        max_in_lines.append(f"E {1000000000 - i} 1000")
    suite.add(
        "08_max_input",
        "huge_far_rows",
        "\n".join(max_in_lines) + "\n",
        expected="0\n",
    )

    max_out_lines = ["1000 500000"]
    for row in range(1, 51):
        for col in range(1, 1001):
            max_out_lines.append(f"E {row} {col}")
    max_out_lines.extend(["S 1000 500"] * 450000)
    max_out_final = band_inconv_min_two(1000, [(1, 50)])
    suite.add(
        "09_max_output",
        "max_digits_suggest",
        "\n".join(max_out_lines) + "\n",
        expected="100000\n" * 450000 + f"{max_out_final}\n",
    )

    fmt_text = (
        "  3   7  \r\n"
        "\r\n"
        "E   1   2\r\n"
        "  E  2  5  \r\n"
        "S 3 3\r\n"
        "\r\n"
        "E 2 3\r\n"
        "L 2 5\r\n"
        "S 1 3   \r\n"
        "S 2 2\r\n"
    )
    suite.add("10_format", "blank_lines_and_crlf", fmt_text, expected="3\n0\nNo\n0\n", raw=True)

    state_events = [
        ("E", 2, 3),
        ("S", 3, 2),
        ("L", 2, 3),
        ("S", 3, 2),
        ("E", 2, 3),
        ("S", 3, 2),
        ("E", 5, 10),
        ("L", 5, 10),
        ("E", 5, 10),
        ("L", 5, 10),
        ("E", 6, 10),
        ("L", 6, 10),
        ("E", 6, 10),
        ("L", 2, 3),
        ("S", 3, 2),
    ]
    suite.add("11_state", "reenter_close_and_far", format_events(4, state_events))

    numeric_events = [
        ("E", 1000000000, 1),
        ("E", 999999999, 1000),
        ("E", 501003, 500),
        ("E", 501002, 500),
        ("E", 501001, 500),
        ("E", 1001, 1),
        ("E", 1002, 1),
        ("E", 1, 1),
        ("E", 1, 1000),
        ("S", 1000, 1),
        ("S", 1000, 999),
    ]
    suite.add("12_numeric", "row_extremes", format_events(1000, numeric_events))

    lr_pop_lines = ["1000 500000"]
    for row in range(1, 21):
        for col in range(1, 1001):
            lr_pop_lines.append(f"E {row} {col}")
    lr_pop_lines.extend(["S 523 500"] * 480000)
    lr_pop_final = band_inconv_min_two(1000, [(1, 20)])
    suite.add(
        "13_long_run",
        "adversarial_popcount_500k",
        "\n".join(lr_pop_lines) + "\n",
        expected="40000\n" * 480000 + f"{lr_pop_final}\n",
    )

    lr_col_lines = ["1000 500000"]
    for offset in range(1, 500001):
        lr_col_lines.append(f"E {1000 + offset} 1")
    suite.add(
        "13_long_run",
        "single_col_500k_far",
        "\n".join(lr_col_lines) + "\n",
        expected="0\n",
    )

    lr_band_lines = ["1000 500000"]
    for row in range(1001, 1501):
        for col in range(1, 1001):
            lr_band_lines.append(f"E {row} {col}")
    lr_band_final = band_inconv_min_two(1000, [(1001, 1500)], far_full_hi=1500)
    suite.add(
        "13_long_run",
        "all_cols_500k_far",
        "\n".join(lr_band_lines) + "\n",
        expected=f"{lr_band_final}\n",
    )

    extreme_lines = ["1000 500000"]
    for row in range(1, 51):
        for col in range(1, 1001):
            extreme_lines.append(f"E {row} {col}")
    for row in range(1001, 1101):
        for col in range(1, 1001):
            extreme_lines.append(f"E {row} {col}")
    for i in range(100000):
        extreme_lines.append(f"E {1000000000 - i} {(i % 1000) + 1}")
    extreme_lines.extend(["S 1000 500"] * 250000)
    extreme_final = band_inconv_min_two(1000, [(1, 50), (1001, 1100)], far_full_hi=1100)
    suite.add(
        "14_extreme",
        "combined_maxima",
        "\n".join(extreme_lines) + "\n",
        expected="100000\n" * 250000 + f"{extreme_final}\n",
    )

    env_text = (
        "\t0003\t0007  \r\n"
        "E\t001\t0002\r\n"
        "E 0002 0005\r\n"
        "  \r\n"
        "S\t0003 0003\r\n"
        "E 2 03\r\n"
        "L 02 5\r\n"
        "S 1 3\r\n"
        "S 2 2"
    )
    suite.add("15_envelope", "no_eof_nl_leading_zeros_tabs", env_text, expected="3\n0\nNo\n0\n", raw=True)

    suite.skip(
        "16_recursion",
        "RMOVIE processes independent seat events with no tree, graph, or recursive depth structure in the statement.",
    )

    mem_lines = ["1000 500000"]
    for row in range(1, 501):
        for col in range(1, 1001):
            mem_lines.append(f"E {row} {col}")
    mem_final = band_inconv_min_two(1000, [(1, 500)])
    suite.add(
        "17_memory",
        "full_half_close_grid",
        "\n".join(mem_lines) + "\n",
        expected=f"{mem_final}\n",
    )

    suite.skip(
        "18_precision",
        "RMOVIE uses only exact integer Manhattan distances and counts; the statement has no floating-point or rounding operations.",
    )
    suite.skip(
        "19_collision",
        "RMOVIE seats have fixed integer coordinates in 1..1000 columns and the solution uses flat arrays and Fenwick trees with no hash tables.",
    )

    trap_events = []
    for col in range(1, 1001):
        if col != 500:
            trap_events.append(("E", 1, col))
            trap_events.append(("E", 2, col))
            trap_events.append(("E", 3, col))
            trap_events.append(("E", 4, col))
    suite.add("20_heuristic_trap", "same_col_no_self_count", format_events(2, trap_events))

    suite.write()


if __name__ == "__main__":
    build_suite()
