#!/usr/bin/env python3
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT
while TOOLS != TOOLS.parent and not (TOOLS / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    TOOLS = TOOLS.parent
sys.path.insert(0, str(TOOLS / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_INPUT_TARGET = 1000000
MAX_OUTPUT_TARGET = 20000

SAMPLE_INPUT = """\
1
5
..*..
.*..*
#...*
..*..
.....
"""


def parse_cases(text):
    pos = 0
    length = len(text)

    def read_int():
        nonlocal pos
        while pos < length and not ("0" <= text[pos] <= "9"):
            pos += 1
        if pos >= length:
            return None
        value = 0
        while pos < length and "0" <= text[pos] <= "9":
            value = value * 10 + (ord(text[pos]) - 48)
            pos += 1
        return value

    case_count = read_int()
    if case_count is None:
        return []
    cases = []
    for _ in range(case_count):
        grid_side = read_int()
        if grid_side is None:
            break
        needed = grid_side * grid_side
        cells = []
        while len(cells) < needed and pos < length:
            ch = text[pos]
            pos += 1
            code = ord(ch)
            if 33 <= code <= 126:
                cells.append(ch if ch == "*" or ch == "#" else ".")
        if len(cells) < needed:
            break
        grid = ["".join(cells[r * grid_side:(r + 1) * grid_side]) for r in range(grid_side)]
        cases.append((grid_side, grid))
    return cases


def joint_sim_oracle(grid_side, grid):
    last = grid_side - 1
    if grid[0][0] == "#" or grid[last][last] == "#":
        return -1
    start_score = (1 if grid[0][0] == "*" else 0) + (1 if grid[last][last] == "*" else 0)
    layer = {(0, 0, last, last): start_score}
    for _ in range(last):
        next_layer = {}
        for (gr, gc, kr, kc), score in layer.items():
            for ngr, ngc in ((gr + 1, gc), (gr, gc + 1)):
                if ngr > last or ngc > last or grid[ngr][ngc] == "#":
                    continue
                g_gain = 1 if grid[ngr][ngc] == "*" else 0
                for nkr, nkc in ((kr - 1, kc), (kr, kc - 1)):
                    if nkr < 0 or nkc < 0 or grid[nkr][nkc] == "#":
                        continue
                    if ngr == nkr and ngc == nkc:
                        total = score + g_gain
                    else:
                        total = score + g_gain + (1 if grid[nkr][nkc] == "*" else 0)
                    state = (ngr, ngc, nkr, nkc)
                    prev = next_layer.get(state)
                    if prev is None or total > prev:
                        next_layer[state] = total
        layer = next_layer
        if not layer:
            return -1
    best = -1
    for (gr, gc, kr, kc), score in layer.items():
        if gr == kr and gc == kc and score > best:
            best = score
    return best


def diag_graph_oracle(grid_side, grid):
    last = grid_side - 1
    if grid[0][0] == "#" or grid[last][last] == "#":
        return -1
    if grid_side <= 6:
        return joint_sim_oracle(grid_side, grid)
    gon = [[-1] * (last - r + 1) for r in range(grid_side)]
    gon[0][0] = 1 if grid[0][0] == "*" else 0
    for diag in range(1, grid_side):
        for r in range(diag + 1):
            c = diag - r
            ch = grid[r][c]
            if ch == "#":
                continue
            best_prev = -1
            if r > 0 and gon[r - 1][c] > best_prev:
                best_prev = gon[r - 1][c]
            if c > 0 and gon[r][c - 1] > best_prev:
                best_prev = gon[r][c - 1]
            if best_prev >= 0:
                gon[r][c] = best_prev + (1 if ch == "*" else 0)
    killua = [[-1] * (r + 1) for r in range(grid_side)]
    killua[last][last - (last - last)] = 1 if grid[last][last] == "*" else 0
    for diag in range(2 * last - 1, last - 1, -1):
        r_start = diag - last
        for r in range(r_start, last + 1):
            c = diag - r
            ch = grid[r][c]
            if ch == "#":
                continue
            offset = last - r
            best_prev = -1
            if r < last:
                val = killua[r + 1][c - (last - (r + 1))]
                if val > best_prev:
                    best_prev = val
            if c < last:
                val = killua[r][c + 1 - offset]
                if val > best_prev:
                    best_prev = val
            if best_prev >= 0:
                killua[r][c - offset] = best_prev + (1 if ch == "*" else 0)
    answer = -1
    for r in range(grid_side):
        c = last - r
        gv = gon[r][c]
        kv = killua[r][0]
        if gv >= 0 and kv >= 0:
            total = gv + kv - (1 if grid[r][c] == "*" else 0)
            if total > answer:
                answer = total
    return answer


def oracle(text):
    lines = []
    for grid_side, grid in parse_cases(text):
        lines.append(str(diag_graph_oracle(grid_side, grid)))
    return "\n".join(lines) + "\n" if lines else ""


def format_case(grids):
    parts = [str(len(grids))]
    for grid in grids:
        parts.append(str(len(grid)))
        parts.extend(grid)
    return "\n".join(parts) + "\n"


def random_grid(rng, side, p_wall, p_star):
    rows = []
    for _ in range(side):
        row = []
        for _ in range(side):
            pick = rng.random()
            if pick < p_wall:
                row.append("#")
            elif pick < p_wall + p_star:
                row.append("*")
            else:
                row.append(".")
        rows.append("".join(row))
    return rows


def make_all_char_grid(side, ch):
    return [ch * side for _ in range(side)]


def make_checkerboard(side, first, second):
    rows = []
    for r in range(side):
        row = [first if (r + c) % 2 == 0 else second for c in range(side)]
        rows.append("".join(row))
    return rows


def make_striped(side, by_row, chars):
    rows = []
    for r in range(side):
        if by_row:
            rows.append(chars[r % len(chars)] * side)
        else:
            rows.append("".join(chars[c % len(chars)] for c in range(side)))
    return rows


def make_anti_diag_wall(side, hole_row):
    rows = []
    for r in range(side):
        row = ["*"] * side
        c = side - 1 - r
        row[c] = "*" if r == hole_row else "#"
        rows.append("".join(row))
    return rows


def make_single_corridor(side, path_char="*"):
    rows = [["#"] * side for _ in range(side)]
    for c in range(side):
        rows[0][c] = path_char
    for r in range(side):
        rows[r][side - 1] = path_char
    return ["".join(row) for row in rows]


def make_l_corridor_bottom(side, path_char="*"):
    rows = [["#"] * side for _ in range(side)]
    for r in range(side):
        rows[r][0] = path_char
    for c in range(side):
        rows[side - 1][c] = path_char
    return ["".join(row) for row in rows]


def make_comb_maze(side):
    rows = [["." if (r + c) % 3 else "*" for c in range(side)] for r in range(side)]
    for r in range(side):
        if r % 4 == 1:
            for c in range(side - 1):
                if r + c != side - 1:
                    rows[r][c] = "#"
        elif r % 4 == 3:
            for c in range(1, side):
                if r + c != side - 1:
                    rows[r][c] = "#"
    rows[0][0] = "*"
    rows[side - 1][side - 1] = "*"
    return ["".join(row) for row in rows]


def make_pocket_trap(side):
    rows = [["*"] * side for _ in range(side)]
    mid = side // 2
    for r in range(side):
        c = side - 1 - r
        if r != mid:
            rows[r][c] = "#"
    for r in range(mid + 1, side):
        c = side - 1 - r
        if c + 1 < side:
            rows[r][c + 1] = "#"
    rows[0][0] = "."
    rows[side - 1][side - 1] = "."
    return ["".join(row) for row in rows]


def make_scattered_max_grid(side, seed, p_wall, p_star):
    rng = random.Random(seed)
    rows = random_grid(rng, side, p_wall, p_star)
    r0 = list(rows[0])
    r0[0] = "*"
    rows[0] = "".join(r0)
    rl = list(rows[side - 1])
    rl[side - 1] = "*"
    rows[side - 1] = "".join(rl)
    return rows


def verify_oracles():
    sample_cases = parse_cases(SAMPLE_INPUT)
    assert len(sample_cases) == 1
    assert joint_sim_oracle(*sample_cases[0]) == 3
    assert joint_sim_oracle(2, ["**", "**"]) == 3
    assert joint_sim_oracle(2, ["##", ".."]) == -1
    assert joint_sim_oracle(2, ["..", ".."]) == 0
    assert joint_sim_oracle(3, ["***", "***", "***"]) == 5
    rng = random.Random(12345)
    for side in (2, 3, 4, 5, 6):
        for _ in range(25):
            grid = random_grid(rng, side, 0.25, 0.45)
            fast = diag_graph_oracle(side, grid)
            sim = joint_sim_oracle(side, grid)
            assert fast == sim, (side, grid, fast, sim)


def main():
    verify_oracles()
    suite = Suite(
        "HXH",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "all_open_2", format_case([["..", ".."]]))
    suite.add("02_tiny", "all_star_2", format_case([["**", "**"]]))
    suite.add("02_tiny", "blocked_ends_2", format_case([
        ["##", "##"],
        ["#.", ".."],
        ["..", ".#"],
        [".#", "#."],
    ]))
    suite.add("02_tiny", "single_meet_2", format_case([
        [".*", "#."],
        ["#.", "*."],
        ["*#", ".*"],
        [".#", "*."],
    ]))

    suite.add("03_boundary", "endpoints_3_5", format_case([
        ["...", "...", "..."],
        ["***", "***", "***"],
        ["#*.", "***", "***"],
        ["***", "***", "**#"],
        ["***", "*#*", "***"],
        ["*#*", "#*#", "*#*"],
        ["..*..", "..*..", "*.*.*", "..*..", "..*.."],
        ["*****", "*****", "*****", "*****", "*****"],
    ]))
    suite.add("03_boundary", "max500_all_open", format_case([make_all_char_grid(500, ".")]))
    suite.add("03_boundary", "max500_all_star", format_case([make_all_char_grid(500, "*")]))
    suite.add("03_boundary", "max500_all_wall", format_case([make_all_char_grid(500, "#")]))

    suite.add("04_structured", "checkerboard", format_case([
        make_checkerboard(10, "*", "."),
        make_checkerboard(11, ".", "*"),
        make_checkerboard(50, "*", "."),
    ]))
    suite.add("04_structured", "stripes", format_case([
        make_striped(12, True, ["*", "."]),
        make_striped(12, False, ["*", "."]),
        make_striped(15, True, ["*", ".", "#"]),
        make_striped(15, False, [".", "*", "#"]),
    ]))
    suite.add("04_structured", "anti_diag_holes", format_case([
        make_anti_diag_wall(20, 0),
        make_anti_diag_wall(20, 10),
        make_anti_diag_wall(20, 19),
        make_anti_diag_wall(20, -1),
    ]))
    suite.add("04_structured", "corridors", format_case([
        make_single_corridor(25, "*"),
        make_l_corridor_bottom(25, "*"),
        make_single_corridor(25, "."),
        make_l_corridor_bottom(25, "."),
    ]))

    suite.add("05_adversarial", "comb_maze", format_case([
        make_comb_maze(40),
        make_comb_maze(80),
    ]))
    suite.add("05_adversarial", "pocket_traps", format_case([
        make_pocket_trap(30),
        make_pocket_trap(100),
        make_pocket_trap(200),
    ]))
    suite.add("05_adversarial", "near_diag_wall500", format_case([
        make_anti_diag_wall(500, 250),
    ]))

    def make_random_block(rng, count):
        grids = []
        for idx in range(count):
            side = rng.randint(2, 10)
            mode = idx % 5
            if mode == 0:
                grids.append(random_grid(rng, side, 0.15, 0.45))
            elif mode == 1:
                grids.append(random_grid(rng, side, 0.35, 0.40))
            elif mode == 2:
                grids.append(random_grid(rng, side, 0.05, 0.80))
            elif mode == 3:
                grids.append(random_grid(rng, side, 0.50, 0.25))
            else:
                grids.append(random_grid(rng, side, 0.0, rng.random()))
        return format_case(grids)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    exhaustive_grids = []
    alphabet = (".", "*", "#")
    for c0 in alphabet:
        for c1 in alphabet:
            for c2 in alphabet:
                for c3 in alphabet:
                    exhaustive_grids.append([c0 + c1, c2 + c3])
    suite.add("07_exhaustive", "all_2x2", format_case(exhaustive_grids))

    suite.add("08_max_input", "four_500_mixed", format_case([
        make_scattered_max_grid(500, 8001, 0.02, 0.60),
        make_scattered_max_grid(500, 8002, 0.05, 0.50),
        make_checkerboard(500, "*", "."),
        make_scattered_max_grid(500, 8004, 0.15, 0.45),
    ]))

    output_grids = []
    pattern_pool = [
        ["##", "##"],
        ["**", "**"],
        ["#.", ".."],
        [".#", "#."],
        ["..", ".#"],
    ]
    for idx in range(8000):
        output_grids.append(pattern_pool[idx % len(pattern_pool)])
    suite.add("09_max_output", "many_2x2", format_case(output_grids))

    suite.add("10_format", "blank_lines_and_spaces",
              "\n\n  3  \n\n  2  \n  * . \n  . * \n\n\n   3  \n  . * . \n  # . # \n  . * . \n\n  2 \n  # # \n  # # \n\n")
    suite.add("10_format", "spaced_rows",
              "2\n4\n. * . *\n# . * .\n. # . *\n* . . .\n3\n* * .\n# . #\n. * *\n")

    suite.add("11_state", "alternating_blocks", format_case([
        make_all_char_grid(10, "*"),
        make_all_char_grid(10, "#"),
        make_all_char_grid(2, "*"),
        make_all_char_grid(2, "."),
        make_all_char_grid(50, "#"),
        make_all_char_grid(50, "*"),
        make_single_corridor(30, "*"),
        make_anti_diag_wall(30, -1),
    ]))
    suite.add("11_state", "shrink_after_big", format_case([
        make_scattered_max_grid(200, 1101, 0.05, 0.50),
        make_all_char_grid(2, "."),
        make_all_char_grid(2, "*"),
        make_all_char_grid(2, "#"),
    ]))

    suite.add("12_numeric", "max_enemy_counts", format_case([
        make_all_char_grid(2, "*"),
        make_all_char_grid(3, "*"),
        make_all_char_grid(10, "*"),
        make_all_char_grid(100, "*"),
        make_all_char_grid(499, "*"),
    ]))
    suite.add("12_numeric", "zero_and_neg_one", format_case([
        make_all_char_grid(499, "."),
        make_all_char_grid(499, "#"),
        make_anti_diag_wall(499, -1),
    ]))

    suite.add("13_long_run", "four_500_open_dense", format_case([
        make_scattered_max_grid(500, 1301, 0.0, 0.90),
        make_scattered_max_grid(500, 1302, 0.01, 0.70),
        make_scattered_max_grid(500, 1303, 0.03, 0.50),
        make_scattered_max_grid(500, 1304, 0.08, 0.65),
    ]))
    suite.add("13_long_run", "two_500_mazes", format_case([
        make_comb_maze(500),
        make_pocket_trap(500),
    ]))

    suite.add("14_extreme", "max500_combined", format_case([
        make_single_corridor(500, "*"),
        make_l_corridor_bottom(500, "*"),
        make_striped(500, True, ["*", "."]),
        make_anti_diag_wall(500, 0),
    ]))

    env_crlf = "0003\r\n  00002\t\r\n*.\t\r\n.*\r\n\r\n003  \r\n.*.\r\n*#*\r\n.*.\r\n\t0002\r\n**\r\n**"
    suite.add("15_envelope", "crlf_tabs_leading_zeros_no_nl", env_crlf, raw=True, expected=oracle(env_crlf))
    env_blank = "\t 02  \r\n\t\r\n 002 \r\n. *\r\n# .\r\n\r\n 004 \r\n  * . * .\r\n  . # . *\r\n  . * # .\r\n  * . * ."
    suite.add("15_envelope", "tabs_blank_sep_no_nl", env_blank, raw=True, expected=oracle(env_blank))
    env_unexpected = "3\n3\nG.*\n.#*\n..K\n2\n@*\n*!\n4\nG.*.\n.*o.\n#..?\n...K\n"
    suite.add("15_envelope", "unexpected_grid_chars", env_unexpected, raw=True, expected=oracle(env_unexpected))

    suite.skip(
        "16_recursion",
        "The statement defines a fixed grid DP with no recursive tree or graph traversal; the solution and oracle are strictly iterative.",
    )

    suite.add("17_memory", "max500_table_alloc", format_case([
        make_checkerboard(500, ".", "*"),
        make_striped(500, False, ["*", "."]),
    ]))

    suite.skip(
        "18_precision",
        "The statement counts integer enemies on a discrete grid with no floating-point values, ratios, division, or rounding tolerances.",
    )

    suite.skip(
        "19_collision",
        "The statement specifies an indexed N by N grid with no hash maps, hash sets, or string keys that could suffer hash collisions.",
    )

    suite.add("20_heuristic_trap", "rich_dead_end_vs_escape", format_case([[
        ".***",
        ".*##",
        "..#.",
        "....",
    ]]))
    suite.add("20_heuristic_trap", "gon_best_blocked_for_killua", format_case([[
        ".***.",
        "....#",
        "....#",
        "....#",
        "....#",
    ], [
        ".**.",
        "...#",
        "...#",
        "..*.",
    ], [
        ".***",
        "....",
        "####",
        "...*",
    ]]))
    suite.add("20_heuristic_trap", "double_count_meet_star", format_case([[
        "..*",
        "...",
        "*..",
    ], [
        ".*.",
        ".*.",
        "...",
    ], [
        ".**.",
        "..*.",
        ".#..",
        "....",
    ]]))

    report = suite.write()
    print(
        f"generated {report['case_count']} cases, "
        f"max_in={report['max_input_bytes']}B, "
        f"max_out={report['max_output_bytes']}B, "
        f"seeds={report['random_seed_count']}"
    )


if __name__ == "__main__":
    main()
