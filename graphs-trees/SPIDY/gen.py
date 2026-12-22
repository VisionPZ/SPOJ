#!/usr/bin/env python3
import heapq
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

SAMPLE_INPUT = """\
2
7 3
---X--X
-X--XX-
6 2
--X-X-
X--XX-
"""

SAMPLE_OUTPUT = """\
4
NO
"""

MAX_H = 100000
MAX_T = 10
MAX_INPUT_TARGET = 2000162
MAX_OUTPUT_TARGET = 70


def solve_astar(height, jump_step, left_wall, right_wall):
    walls = (left_wall, right_wall)
    best = [height + 1] * (height * 2)
    best[0] = 0
    initial_h = (height + jump_step - 1) // jump_step
    heap = [(initial_h, 0, 0, 0)]
    while heap:
        est_total, neg_floor, step, side = heapq.heappop(heap)
        floor = -neg_floor
        state = (floor << 1) | side
        if step > best[state]:
            continue
        next_step = step + 1
        rise_floor = floor + 1
        if rise_floor >= height:
            return next_step
        jump_floor = floor + jump_step
        if jump_floor >= height:
            return next_step
        if walls[side][rise_floor] == "-":
            rise_state = (rise_floor << 1) | side
            if next_step < best[rise_state]:
                best[rise_state] = next_step
                rem = (height - rise_floor + jump_step - 1) // jump_step
                heapq.heappush(heap, (next_step + rem, -rise_floor, next_step, side))
        slide_floor = floor - 1
        if slide_floor >= next_step and walls[side][slide_floor] == "-":
            slide_state = (slide_floor << 1) | side
            if next_step < best[slide_state]:
                best[slide_state] = next_step
                rem = (height - slide_floor + jump_step - 1) // jump_step
                heapq.heappush(heap, (next_step + rem, -slide_floor, next_step, side))
        other_side = side ^ 1
        if walls[other_side][jump_floor] == "-":
            jump_state = (jump_floor << 1) | other_side
            if next_step < best[jump_state]:
                best[jump_state] = next_step
                rem = (height - jump_floor + jump_step - 1) // jump_step
                heapq.heappush(heap, (next_step + rem, -jump_floor, next_step, other_side))
    return -1


def solve_bitmask(height, jump_step, left_wall, right_wall):
    safe_left = 0
    safe_right = 0
    for idx, ch in enumerate(left_wall):
        if ch == "-":
            safe_left |= 1 << idx
    for idx, ch in enumerate(right_wall):
        if ch == "-":
            safe_right |= 1 << idx
    full_mask = (1 << height) - 1
    escape_shift = height
    cur_left = 1
    cur_right = 0
    step = 0
    while cur_left or cur_right:
        step += 1
        raw_left = (cur_left << 1) | (cur_left >> 1) | (cur_right << jump_step)
        raw_right = (cur_right << 1) | (cur_right >> 1) | (cur_left << jump_step)
        if ((raw_left | raw_right) >> escape_shift) != 0:
            return step
        alive_mask = full_mask & ~((1 << step) - 1)
        cur_left = raw_left & safe_left & alive_mask
        cur_right = raw_right & safe_right & alive_mask
    return -1


def parse_and_solve(text):
    tokens = text.split()
    if not tokens:
        return ""
    pos = 0
    case_count = int(tokens[pos])
    pos += 1
    answers = []
    for _ in range(case_count):
        height = int(tokens[pos])
        jump_step = int(tokens[pos + 1])
        left_wall = tokens[pos + 2]
        right_wall = tokens[pos + 3]
        pos += 4
        steps = solve_astar(height, jump_step, left_wall, right_wall)
        answers.append("NO" if steps < 0 else str(steps))
    return "\n".join(answers) + "\n"


def format_cases(cases):
    lines = [str(len(cases))]
    for height, jump_step, left_wall, right_wall in cases:
        lines.append(f"{height} {jump_step}")
        lines.append(left_wall)
        lines.append(right_wall)
    return "\n".join(lines) + "\n"


def self_check():
    assert parse_and_solve(SAMPLE_INPUT) == SAMPLE_OUTPUT
    assert solve_astar(1, 1, "-", "X") == 1
    assert solve_astar(1, 100000, "-", "X") == 1
    assert solve_astar(5, 1, "-----", "XXXXX") == 5
    assert solve_astar(6, 2, "--X-X-", "X--XX-") == -1
    assert solve_bitmask(7, 3, "---X--X", "-X--XX-") == 4
    assert solve_bitmask(6, 2, "--X-X-", "X--XX-") == -1
    rng = random.Random(12345)
    for _ in range(250):
        height = rng.randint(1, 40)
        jump_step = rng.randint(1, 45)
        prob_open = rng.choice([0.1, 0.3, 0.5, 0.7])
        left_wall = "-" + "".join("X" if rng.random() < prob_open else "-" for _ in range(height - 1))
        right_wall = "".join("X" if rng.random() < prob_open else "-" for _ in range(height))
        ans_astar = solve_astar(height, jump_step, left_wall, right_wall)
        ans_bitmask = solve_bitmask(height, jump_step, left_wall, right_wall)
        assert ans_astar == ans_bitmask, (height, jump_step, left_wall, right_wall, ans_astar, ans_bitmask)


def make_zigzag_case(height, jump_step):
    left = ["X"] * height
    right = ["X"] * height
    left[0] = "-"
    side = 0
    floor = 0
    while floor < height:
        if side == 0:
            left[floor] = "-"
        else:
            right[floor] = "-"
        if floor + jump_step >= height:
            break
        target = floor + jump_step
        other = side ^ 1
        if other == 0:
            left[target] = "-"
        else:
            right[target] = "-"
        if target - 1 >= 0:
            if other == 0:
                left[target - 1] = "-"
            else:
                right[target - 1] = "-"
            floor = target - 1
            side = other
        else:
            floor = target
            side = other
    return (height, jump_step, "".join(left), "".join(right))


def make_random_block(rng, per_seed):
    case_count = MAX_T
    cases = []
    for idx in range(case_count):
        if idx < 4:
            height = rng.randint(1, min(per_seed, 30))
        elif idx < 8:
            height = rng.randint(31, per_seed * 2)
        else:
            height = rng.randint(per_seed, 2500)
        jump_mode = rng.randint(0, 3)
        if jump_mode == 0:
            jump_step = rng.randint(1, max(1, height // 4))
        elif jump_mode == 1:
            jump_step = rng.randint(1, height + 5)
        elif jump_mode == 2:
            jump_step = rng.choice([1, 2, 3, max(1, height - 1), height, height + 1])
        else:
            jump_step = rng.randint(1, MAX_H)
        prob_open = rng.choice([0.0, 0.15, 0.3, 0.45, 0.6, 0.8])
        left_wall = "-" + "".join("X" if rng.random() < prob_open else "-" for _ in range(height - 1))
        right_wall = "".join("X" if rng.random() < prob_open else "-" for _ in range(height))
        cases.append((height, jump_step, left_wall, right_wall))
    return format_cases(cases)


def make_exhaustive_blocks():
    blocks = []
    for height, jump_list in ((2, (1, 2)), (3, (1, 2, 3))):
        all_cases = []
        total_bits = 2 * height - 1
        for mask in range(1 << total_bits):
            left_chars = ["-"]
            for i in range(1, height):
                bit = i - 1
                left_chars.append("X" if (mask >> bit) & 1 else "-")
            right_chars = []
            for i in range(height):
                bit = height - 1 + i
                right_chars.append("X" if (mask >> bit) & 1 else "-")
            left_wall = "".join(left_chars)
            right_wall = "".join(right_chars)
            for jump_step in jump_list:
                all_cases.append((height, jump_step, left_wall, right_wall))
        for start in range(0, len(all_cases), MAX_T):
            chunk = all_cases[start : start + MAX_T]
            blocks.append((f"h{height}_g{start // MAX_T:02d}", format_cases(chunk)))
    return blocks


def main():
    self_check()
    suite = Suite(
        "SPIDY",
        parse_and_solve,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )
    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "h1_k1", format_cases([
        (1, 1, "-", "-"),
        (1, 1, "-", "X"),
        (1, 2, "-", "X"),
        (1, MAX_H, "-", "X"),
    ]))
    suite.add("02_tiny", "h2_variants", format_cases([
        (2, 1, "--", "--"),
        (2, 1, "-X", "XX"),
        (2, 1, "-X", "X-"),
        (2, 2, "-X", "XX"),
        (2, 3, "-X", "XX"),
        (2, 1, "--", "XX"),
    ]))

    suite.add("03_boundary", "jump_bounds", format_cases([
        (5, 4, "-XXXX", "XXXX-"),
        (5, 5, "-XXXX", "XXXXX"),
        (5, 6, "-XXXX", "XXXXX"),
        (5, 4, "-XXXX", "XXXXX"),
        (5, 1, "-----", "XXXXX"),
        (5, 1, "----X", "XXXXX"),
        (5, 1, "----X", "XXXX-"),
        (5, 3, "---XX", "XXX-X"),
        (8, 3, "-X-X-X-X", "X-X-X-X-"),
        (8, 4, "----XXXX", "XXXX----"),
    ]))
    suite.add("03_boundary", "sandman_exact_tie", format_cases([
        (7, 3, "---X--X", "-X--XX-"),
        (8, 3, "-XX--XXX", "X---XXXX"),
        (9, 4, "-XXX-XXXX", "XX---XXXX"),
        (6, 3, "-XXXX-", "XX--XX"),
        (10, 5, "-X-X-X-X-X", "X-X-X-X-X-"),
        (4, 2, "-XX-", "X--X"),
        (4, 2, "--XX", "XX--"),
        (4, 3, "-XXX", "XXX-"),
        (3, 1, "--X", "X--"),
        (3, 1, "-XX", "X--"),
    ]))
    suite.add("03_boundary", "large_k_and_h", format_cases([
        (MAX_H, 1, "-" + "X" * (MAX_H - 1), "X" * MAX_H),
        (MAX_H, MAX_H - 1, "-" + "X" * (MAX_H - 1), "X" * MAX_H),
        (MAX_H, MAX_H, "-" + "X" * (MAX_H - 1), "X" * MAX_H),
        (MAX_H - 1, MAX_H, "-" + "X" * (MAX_H - 2), "X" * (MAX_H - 1)),
    ]))

    suite.add("04_structured", "patterns", format_cases([
        (100, 1, "-" * 100, "-" * 100),
        (100, 2, "-X" * 50, "X-" * 50),
        (100, 3, "-X" * 50, "X-" * 50),
        (100, 5, "-" * 50 + "X" * 50, "X" * 50 + "-" * 50),
        (100, 7, ("--" + "X" * 5) * 14 + "--", ("X" * 4 + "---") * 14 + "XX"),
        (100, 10, "-" * 100, "X" * 100),
        (100, 99, "-" + "X" * 99, "X" * 99 + "-"),
        (100, 50, "-" + "X" * 99, "X" * 50 + "-" * 50),
        (100, 1, "-" + "X" * 99, "-" * 100),
        (100, 1, "-" * 99 + "X", "-" * 99 + "X"),
    ]))
    suite.add("04_structured", "mirrored_and_blocks", format_cases([
        (200, 4, ("-" * 4 + "X" * 4) * 25, ("X" * 4 + "-" * 4) * 25),
        (200, 5, ("-" * 3 + "X" * 2) * 40, ("X" * 2 + "-" * 3) * 40),
        (200, 2, ("-X") * 100, ("-X") * 100),
        (200, 3, ("--X") * 66 + "--", ("X--") * 66 + "X-"),
        (200, 1, "-" * 200, "X" * 200),
    ]))

    suite.add("05_adversarial", "zigzag_slide", format_cases([
        make_zigzag_case(500, 3),
        make_zigzag_case(500, 4),
        make_zigzag_case(500, 5),
        make_zigzag_case(500, 10),
        make_zigzag_case(500, 17),
        make_zigzag_case(1000, 2),
        make_zigzag_case(1000, 3),
        make_zigzag_case(1000, 7),
    ]))
    suite.add("05_adversarial", "unreachable_near_top", format_cases([
        (2000, 1, "-" * 1999 + "X", "-" * 1999 + "X"),
        (2000, 2, "-" * 1998 + "XX", "-" * 1998 + "XX"),
        (2000, 3, "-" * 1997 + "XXX", "-" * 1997 + "XXX"),
        (2000, 5, "-" * 1995 + "XXXXX", "-" * 1995 + "XXXXX"),
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(make_exhaustive_blocks)

    suite.add("08_max_input", "ten_max_h_max_k", format_cases([
        (MAX_H, MAX_H, "-" + "X" * (MAX_H - 1), "X" * MAX_H)
        for _ in range(MAX_T)
    ]))

    suite.add("09_max_output", "ten_max_steps", format_cases([
        (MAX_H, 1, "-" * MAX_H, "X" * MAX_H)
        for _ in range(MAX_T)
    ]))

    suite.add("10_format", "spaces_and_blanks", (
        "  2   \n\n"
        "  7    3  \n"
        "  ---X--X  \n"
        "  -X--XX-  \n\n"
        "   6  2\n"
        "--X-X-  \n"
        "  X--XX-\n\n"
    ), raw=True, expected=SAMPLE_OUTPUT)
    suite.add("10_format", "crlf_sample", (
        "2\r\n7 3\r\n---X--X\r\n-X--XX-\r\n6 2\r\n--X-X-\r\nX--XX-\r\n"
    ), raw=True, expected=SAMPLE_OUTPUT)

    suite.add("11_state", "mixed_reset", format_cases([
        (10, 3, "---X--X---", "-X--XX--X-"),
        (1, 1, "-", "X"),
        (5000, 1, "-" * 5000, "X" * 5000),
        (5000, 1, "-" * 4999 + "X", "-" * 4999 + "X"),
        (5000, 1, "-" * 5000, "X" * 5000),
        (6, 2, "--X-X-", "X--XX-"),
        (7, 3, "---X--X", "-X--XX-"),
        (2000, 3, make_zigzag_case(2000, 3)[2], make_zigzag_case(2000, 3)[3]),
        (1, 100000, "-", "X"),
        (3, 1, "-XX", "X--"),
    ]))
    suite.add("11_state", "repeated_identical", format_cases([
        (500, 3, make_zigzag_case(500, 3)[2], make_zigzag_case(500, 3)[3])
        for _ in range(MAX_T)
    ]))

    suite.add("12_numeric", "int_edges", format_cases([
        (1, 1, "-", "-"),
        (32767, 1, "-" * 32767, "X" * 32767),
        (32768, 1, "-" * 32768, "X" * 32768),
        (65535, 1, "-" * 65535, "X" * 65535),
        (65536, 1, "-" * 65536, "X" * 65536),
        (99999, 99998, "-" + "X" * 99998, "X" * 99998 + "-"),
        (99999, 100000, "-" + "X" * 99998, "X" * 99999),
        (MAX_H, 1, "-" * MAX_H, "X" * MAX_H),
        (MAX_H, MAX_H, "-" * MAX_H, "-" * MAX_H),
        (MAX_H, 2, "-" * MAX_H, "X" * MAX_H),
    ]))

    suite.add("13_long_run", "all_open_full_visit", format_cases([
        (MAX_H, 1, "-" * MAX_H, "-" * MAX_H)
        for _ in range(MAX_T)
    ]))
    suite.add("13_long_run", "zigzag_max_h", format_cases([
        make_zigzag_case(MAX_H, k)
        for k in (2, 3, 4, 5, 7, 11, 13, 17, 19, 23)
    ]))

    suite.add("14_extreme", "combined_maxima", format_cases([
        (MAX_H, 1, "-" * MAX_H, "X" * MAX_H) if i < 5 else (MAX_H, 1, "-" * (MAX_H - 1) + "X", "-" * (MAX_H - 1) + "X")
        for i in range(MAX_T)
    ]))

    suite.add("15_envelope", "no_trailing_newline", (
        "1\n7 3\n---X--X\n-X--XX-"
    ), raw=True, expected="4\n")
    suite.add("15_envelope", "leading_zeros_and_tabs", (
        "  01\t\n\n\t00007\t  003  \n\n  ---X--X  \n\t-X--XX-\t\n\n"
    ), raw=True, expected="4\n")
    suite.add("15_envelope", "crlf_no_final_eol", (
        "2\r\n7 3\r\n---X--X\r\n-X--XX-\r\n6 2\r\n--X-X-\r\nX--XX-"
    ), raw=True, expected=SAMPLE_OUTPUT)
    suite.add("15_envelope", "huge_token_no_eol", (
        f"1\n{MAX_H} 1\n{'-' * MAX_H}\n{'X' * MAX_H}"
    ), raw=True, expected=f"{MAX_H}\n")

    suite.add("16_recursion", "deep_single_corridor", format_cases([
        (MAX_H, 1, "-" * MAX_H, "X" * MAX_H),
        make_zigzag_case(MAX_H, 2),
        (MAX_H, 1, "-" * (MAX_H - 1) + "X", "-" * (MAX_H - 1) + "X"),
    ]))

    suite.add("17_memory", "max_allocation", format_cases([
        (MAX_H, 2, "-" * MAX_H, "-" * MAX_H)
        for _ in range(MAX_T)
    ]))

    suite.skip(
        "18_precision",
        "All heights, steps, and window states are exact integers and characters with no floating-point or rounding operations.",
    )
    suite.skip(
        "19_collision",
        "States are dense integer pairs (side, floor) indexed directly in a flat array with no hashing or hash container.",
    )

    suite.add("20_heuristic_trap", "greedy_failures", format_cases([
        (10, 4, "-XX--X-XXX", "X---X-X-XX"),
        (12, 5, "-X-XX---XXXX", "XX---X-XXXX-"),
        (9, 4, "---XXXXXX", "X---X--XX"),
        (15, 6, "-XXXXX---XXXXXX", "XX--XX---XX-XXX"),
        (20, 7, "--XXXX---XXXXX---XXX", "XXXXX---XXXXX---XXXX"),
        (11, 3, "---X-X-X-XX", "X-X-X-X-X--"),
    ]))

    suite.write()
    print("generated SPIDY level-2 suite")


if __name__ == "__main__":
    main()
