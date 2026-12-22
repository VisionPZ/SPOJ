#!/usr/bin/env python3
import heapq
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def parse_maze(text):
    tokens = text.split()
    rows = int(tokens[0])
    cols = int(tokens[1])
    raw_cells = "".join(tokens[2:])
    assert len(raw_cells) == rows * cols, f"expected {rows * cols} cells, got {len(raw_cells)}"
    grid = [list(raw_cells[r * cols:(r + 1) * cols]) for r in range(rows)]
    tom = None
    jerry = None
    for r in range(rows):
        for c in range(cols):
            ch = grid[r][c]
            if ch == "T":
                tom = (r, c)
            elif ch == "J":
                jerry = (r, c)
    assert tom is not None and jerry is not None and tom != jerry
    return rows, cols, grid, tom, jerry


def compute_tom_times(rows, cols, grid, tom):
    inf = 10**9
    dist = [[inf] * cols for _ in range(rows)]
    tr, tc = tom
    dist[tr][tc] = 0
    pq = [(0, tr, tc)]
    while pq:
        d, r, c = heapq.heappop(pq)
        if d != dist[r][c]:
            continue
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#":
                nd = d + 1
                if nd < dist[nr][nc]:
                    dist[nr][nc] = nd
                    heapq.heappush(pq, (nd, nr, nc))
    return dist


def oracle(text):
    rows, cols, grid, tom, jerry = parse_maze(text)
    tom_dist = compute_tom_times(rows, cols, grid, tom)
    total = rows * cols
    open_mask = 0
    not_left = 0
    not_right = 0
    exit_mask = 0
    tom_at = {}
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == "#":
                continue
            bit = 1 << (r * cols + c)
            open_mask |= bit
            if c > 0:
                not_left |= bit
            if c < cols - 1:
                not_right |= bit
            if (r == 0 or r == rows - 1 or c == 0 or c == cols - 1) and (r, c) != jerry:
                exit_mask |= bit
            td = tom_dist[r][c]
            if td < 10**9:
                tom_at[td] = tom_at.get(td, 0) | bit
    not_caught = open_mask & ~tom_at.get(0, 0)
    alive = 1 << (jerry[0] * cols + jerry[1])
    assert alive & not_caught
    limit = 2 * total + 10
    for tick in range(1, limit):
        nxt = (
            alive
            | ((alive & not_left) >> 1)
            | ((alive & not_right) << 1)
            | (alive >> cols)
            | (alive << cols)
        ) & open_mask
        not_caught &= ~tom_at.get(tick, 0)
        alive = nxt & not_caught
        if alive & exit_mask:
            return f"J {tick}\n"
        if alive == 0:
            return f"T {tick}\n"
    raise ValueError("neither escape nor capture occurred")


def brute_no_return_oracle(text):
    rows, cols, grid, tom, jerry = parse_maze(text)
    tom_dist = compute_tom_times(rows, cols, grid, tom)
    memo_esc = 10**9
    memo_surv = 0

    def is_exit(pos):
        r, c = pos
        return (r == 0 or r == rows - 1 or c == 0 or c == cols - 1) and pos != jerry

    def dfs(pos, tick, used_edges):
        nonlocal memo_esc, memo_surv
        td = tom_dist[pos[0]][pos[1]]
        if tick >= td:
            if tick > memo_surv:
                memo_surv = tick
            return
        if td > memo_surv:
            memo_surv = td
        if is_exit(pos):
            if tick < memo_esc:
                memo_esc = tick
            return
        r, c = pos
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#":
                npos = (nr, nc)
                if (npos, pos) in used_edges:
                    continue
                used_edges.add((pos, npos))
                dfs(npos, tick + 1, used_edges)
                used_edges.remove((pos, npos))

    dfs(jerry, 0, set())
    if memo_esc < 10**9:
        return f"J {memo_esc}\n"
    return f"T {tom_dist[jerry[0]][jerry[1]]}\n" if memo_surv == 0 else f"T {memo_surv}\n"


def format_maze(grid):
    rows = len(grid)
    cols = len(grid[0])
    return f"{rows} {cols}\n" + "\n".join("".join(row) for row in grid) + "\n"


def is_valid_instance(rows, cols, grid, tom, jerry):
    tom_dist = compute_tom_times(rows, cols, grid, tom)
    if tom_dist[jerry[0]][jerry[1]] < 10**9:
        return True
    seen = {jerry}
    stack = [jerry]
    while stack:
        r, c = stack.pop()
        if (r == 0 or r == rows - 1 or c == 0 or c == cols - 1) and (r, c) != jerry:
            return True
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#" and (nr, nc) not in seen:
                seen.add((nr, nc))
                stack.append((nr, nc))
    return False


def make_snake(rows, cols, open_exit=False, jerry_at_front=True, jerry_on_boundary=False):
    assert rows == 100 and cols == 100
    grid = [["#"] * cols for _ in range(rows)]
    for r in range(1, 98, 2):
        for c in range(1, 99):
            grid[r][c] = "."
        if r < 97:
            if ((r - 1) // 2) % 2 == 0:
                grid[r + 1][98] = "."
            else:
                grid[r + 1][1] = "."
    if open_exit:
        grid[98][98] = "."
        grid[99][98] = "."
    grid[1][1] = "T"
    if jerry_on_boundary:
        grid[0][3] = "J"
        grid[1][3] = "."
    elif jerry_at_front:
        grid[1][2] = "J"
    else:
        grid[97][98] = "J"
    return format_maze(grid)


def make_open(rows, cols, tom, jerry):
    grid = [["."] * cols for _ in range(rows)]
    grid[tom[0]][tom[1]] = "T"
    grid[jerry[0]][jerry[1]] = "J"
    return format_maze(grid)


def make_spiral(rows, cols):
    grid = [["."] * cols for _ in range(rows)]
    for c in range(cols):
        grid[0][c] = "#"
        grid[rows - 1][c] = "#"
    for r in range(rows):
        grid[r][0] = "#"
        grid[r][cols - 1] = "#"
    top, bot, left, right = 2, rows - 3, 2, cols - 3
    while top <= bot and left <= right:
        for c in range(left, right + 1):
            if c != left:
                grid[top][c] = "#"
        for r in range(top, bot + 1):
            grid[r][right] = "#"
        for c in range(left, right + 1):
            grid[bot][c] = "#"
        for r in range(top + 2, bot + 1):
            grid[r][left] = "#"
        top += 2
        bot -= 2
        left += 2
        right -= 2
    grid[1][1] = "T"
    grid[1][2] = "J"
    return format_maze(grid)


def make_random_maze(rng, per_seed):
    rows = rng.randint(16, 40)
    cols = rng.randint(16, 40)
    while rows * cols < max(200, per_seed):
        rows += 1
    enclosed_mode = rng.random() < 0.45
    wall_prob = rng.uniform(0.15, 0.42)
    for _ in range(200):
        grid = [
            ["#" if rng.random() < wall_prob else "." for _ in range(cols)]
            for _ in range(rows)
        ]
        if enclosed_mode:
            for c in range(cols):
                grid[0][c] = "#"
                grid[rows - 1][c] = "#"
            for r in range(rows):
                grid[r][0] = "#"
                grid[r][cols - 1] = "#"
            tr = rng.randint(1, rows - 2)
            tc = rng.randint(1, cols - 2)
            jr = rng.randint(1, rows - 2)
            jc = rng.randint(1, cols - 2)
        else:
            tr = rng.randrange(rows)
            tc = rng.randrange(cols)
            jr = rng.randrange(rows)
            jc = rng.randrange(cols)
        if (tr, tc) == (jr, jc):
            continue
        grid[tr][tc] = "T"
        grid[jr][jc] = "J"
        if is_valid_instance(rows, cols, grid, (tr, tc), (jr, jc)):
            return format_maze(grid)
    return make_open(rows, cols, (0, 0), (rows - 1, cols - 1))


def make_dense_100x100(seed_val):
    import random
    rng = random.Random(seed_val)
    rows, cols = 100, 100
    grid = [["#" if rng.random() < 0.30 else "." for _ in range(cols)] for _ in range(rows)]
    for c in range(1, 99):
        grid[1][c] = "."
    for r in range(1, 100):
        grid[r][98] = "."
    grid[1][1] = "T"
    grid[1][2] = "J"
    return format_maze(grid)


def run_asserts():
    ex1 = "4 4\n#..J\n#...\n#.T.\n####\n"
    ex2 = "6 3\n###\n#J#\n#.T\n###\n###\n#.#\n"
    ex3 = "7 7\n......#\n.......\n.......\n...J...\n...T...\n.......\n#......\n"
    ex4 = "7 7\n#.....#\n#......\n#......\nJ......\n#..T...\n#......\n#......\n"
    assert oracle(ex1) == "J 1\n"
    assert oracle(ex2) == "T 2\n"
    assert oracle(ex3) == "J 3\n"
    assert oracle(ex4) == "J 4\n"
    for case in (ex1, ex2):
        assert oracle(case) == brute_no_return_oracle(case)


def main():
    run_asserts()
    suite = Suite(
        "MAY99_1",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=10108,
        max_output_bytes=7,
    )

    ex1 = "4 4\n#..J\n#...\n#.T.\n####\n"
    ex2 = "6 3\n###\n#J#\n#.T\n###\n###\n#.#\n"
    ex3 = "7 7\n......#\n.......\n.......\n...J...\n...T...\n.......\n#......\n"
    ex4 = "7 7\n#.....#\n#......\n#......\nJ......\n#..T...\n#......\n#......\n"
    suite.sample(ex1)
    suite.add("01_sample", "ex2", ex2)
    suite.add("01_sample", "ex3", ex3)
    suite.add("01_sample", "ex4", ex4)

    suite.add("02_tiny", "1x2_caught", "1 2\nJT\n")
    suite.add("02_tiny", "1x3_tie", "1 3\nJ.T\n")
    suite.add("02_tiny", "1x4_escape", "1 4\nJ..T\n")
    suite.add("02_tiny", "2x1_caught", "2 1\nJ\nT\n")
    suite.add("02_tiny", "2x2_escape", "2 2\nJT\n..\n")
    suite.add("02_tiny", "2x2_wall", "2 2\nJ#\n.T\n")
    suite.add("02_tiny", "3x1_caught", "3 1\nT\n.\nJ\n")
    suite.add("02_tiny", "3x3_enclosed", "3 3\n###\n#J#\n#T#\n")

    suite.add("03_boundary", "corner_tl_esc", "3 3\nJ..\n##T\n###\n")
    suite.add("03_boundary", "corner_br_esc", "3 3\n###\nT##\n..J\n")
    suite.add("03_boundary", "corner_tr_trap", "3 3\n##J\n##.\n##T\n")
    suite.add("03_boundary", "corner_bl_trap", "3 3\n###\n#T#\nJ.#\n")
    suite.add("03_boundary", "adj_tom_esc", "3 3\n#J.\n#T#\n###\n")
    suite.add("03_boundary", "adj_tom_trap", "3 3\n#J#\n#T#\n###\n")
    suite.add("03_boundary", "tie_all_exits", "3 3\n#.#\nJ.T\n#.#\n")
    suite.add("03_boundary", "edge_inward_esc", "5 6\n##.###\n#....#\nJ....#\n#...T#\n######\n")
    suite.add("03_boundary", "1x100_esc", "1 100\n" + "." * 40 + "J" + "." * 5 + "T" + "." * 53 + "\n")
    suite.add("03_boundary", "1x100_trap", "1 100\n" + "#" * 40 + "J.T" + "#" * 57 + "\n")
    suite.add("03_boundary", "100x1_esc", "100 1\n" + ".\n" * 30 + "J\n" + ".\n" * 4 + "T\n" + ".\n" * 64)
    suite.add("03_boundary", "100x1_tie_trap", "100 1\n" + "J\n" + ".\n" + "T\n" + "#\n" * 97)
    suite.add("03_boundary", "tom_unreachable_escape", "4 4\nJ..#\n####\n#T.#\n####\n")

    checker = [["." if (r + c) % 2 == 0 else "#" for c in range(25)] for r in range(25)]
    for r in range(25):
        checker[r][12] = "."
    for c in range(25):
        checker[12][c] = "."
    checker[12][12] = "J"
    checker[14][12] = "T"
    suite.add("04_structured", "cross_maze", format_maze(checker))

    comb = [["#" if (c % 2 == 1 and r % 24 != (0 if (c // 2) % 2 == 0 else 23)) else "." for c in range(25)] for r in range(25)]
    comb[0][0] = "T"
    comb[0][2] = "J"
    suite.add("04_structured", "vertical_comb", format_maze(comb))

    stair = [["." for _ in range(30)] for _ in range(30)]
    for i in range(28):
        stair[i][i] = "#"
    stair[15][14] = "J"
    stair[16][15] = "T"
    suite.add("04_structured", "diagonal_wall", format_maze(stair))

    ring = [["#" for _ in range(21)] for _ in range(21)]
    for d in (1, 3, 5, 7, 9):
        for i in range(d, 21 - d):
            ring[d][i] = "."
            ring[20 - d][i] = "."
            ring[i][d] = "."
            ring[i][20 - d] = "."
    ring[2][10] = "."
    ring[16][10] = "."
    ring[6][10] = "."
    ring[12][10] = "."
    ring[10][10] = "J"
    ring[11][9] = "T"
    suite.add("04_structured", "concentric_rings", format_maze(ring))

    suite.add("04_structured", "open_50x50", make_open(50, 50, (25, 25), (24, 24)))
    suite.add("04_structured", "spiral_35x35", make_spiral(35, 35))

    suite.add("05_adversarial", "no_return_cycle_trap", "4 4\n####\n#..#\nJ..#\n#T##\n")
    suite.add("05_adversarial", "wait_away_longer", "5 5\n#####\n#J..#\n#...#\n#.#T#\n#####\n")
    suite.add("05_adversarial", "tie_is_capture", "5 5\n##.##\n##.##\n#J.T#\n##.##\n##.##\n")
    suite.add("05_adversarial", "false_closer_exit", "5 7\n####.##\n#J...T.\n#.#.#.#\n#.#...#\n#.....#\n")
    suite.add("05_adversarial", "step_toward_tom_save", "5 6\n######\n#...#.\n#.#.#.\n#J#T..\n######\n")
    suite.add("05_adversarial", "narrow_t_junction", "5 6\n######\n####.#\nT...J.\n####.#\n######\n")

    suite.random_cases(make_random_maze, seeds=32, per_seed=200)

    exh_count = 0
    for mask in range(16):
        g = [["." for _ in range(3)] for _ in range(2)]
        g[0][0] = "J"
        g[1][2] = "T"
        coords = [(0, 1), (0, 2), (1, 0), (1, 1)]
        for bit, (rr, cc) in enumerate(coords):
            if (mask >> bit) & 1:
                g[rr][cc] = "#"
        if is_valid_instance(2, 3, g, (1, 2), (0, 0)):
            text = format_maze(g)
            assert oracle(text) == brute_no_return_oracle(text), f"mismatch on exh {mask}"
            suite.add("07_exhaustive", f"m{mask:02d}", text)
            exh_count += 1
    assert exh_count >= 10

    suite.add("08_max_input", "open_100x100", make_open(100, 100, (50, 50), (49, 49)))
    suite.add("08_max_input", "dense_100x100", make_dense_100x100(991122))

    suite.add("09_max_output", "snake_caught_100x100", make_snake(100, 100, open_exit=False, jerry_at_front=False))
    suite.add("09_max_output", "snake_escape_100x100", make_snake(100, 100, open_exit=True, jerry_at_front=True))

    suite.add("10_format", "blank_lines", "\n\n4 4\n\n#..J\n\n#...\n#.T.\n####\n\n", raw=True)
    suite.add("10_format", "leading_trailing_spaces", "   4   4   \n  #..J  \n  #...  \n  #.T.  \n  ####  \n", raw=True)
    suite.add("10_format", "spaced_cells", "4 4\n# . . J\n# . . .\n# . T .\n# # # #\n", raw=True)

    suite.add("11_state", "tom_top_left_jerry_bot_right", make_open(12, 12, (0, 0), (11, 11)))
    suite.add("11_state", "jerry_first_then_tom", "5 5\n#####\n#.J.#\n#.#.#\n#.#T#\n#####\n")

    u_corr = [["#"] * 100 for _ in range(5)]
    for c in range(1, 52):
        u_corr[1][c] = "."
        u_corr[3][c] = "."
    u_corr[2][51] = "."
    u_corr[1][1] = "T"
    u_corr[3][1] = "J"
    suite.add("12_numeric", "dist_102_digit_edge", format_maze(u_corr))
    suite.add("12_numeric", "snake_front_max_catch", make_snake(100, 100, open_exit=False, jerry_at_front=True))

    suite.add("13_long_run", "spiral_100x100", make_spiral(100, 100))
    suite.add("13_long_run", "open_corners_100x100", make_open(100, 100, (99, 99), (0, 0)))

    suite.add("14_extreme", "snake_boundary_start_100x100", make_snake(100, 100, open_exit=True, jerry_on_boundary=True))
    suite.add("14_extreme", "snake_enclosed_front_100x100", make_snake(100, 100, open_exit=False, jerry_at_front=True).replace("100 100", "0100 0100", 1))

    suite.add("15_envelope", "no_trailing_nl", "4 4\n#..J\n#...\n#.T.\n####", expected=oracle("4 4\n#..J\n#...\n#.T.\n####\n"), raw=True)
    suite.add("15_envelope", "leading_zeros", "004 004\n#..J\n#...\n#.T.\n####\n", expected=oracle("4 4\n#..J\n#...\n#.T.\n####\n"), raw=True)
    suite.add("15_envelope", "crlf_tabs", "4\t4  \r\n#..J \r\n#...\r\n#.T.\r\n####\r\n", expected=oracle("4 4\n#..J\n#...\n#.T.\n####\n"), raw=True)
    suite.add("15_envelope", "blanks_tabs_eof", "\r\n\t4\t4\r\n\r\n# . . J\r\n# . . .\r\n# . T .\r\n# # # #", expected=oracle("4 4\n#..J\n#...\n#.T.\n####\n"), raw=True)

    suite.skip(
        "16_recursion",
        "Statement defines a single 100x100 grid shortest-path chase solved iteratively by two flat-array BFS passes with zero recursion.",
    )
    suite.add("17_memory", "full_grid_100x100", make_open(100, 100, (0, 99), (99, 0)))
    suite.skip(
        "18_precision",
        "Statement uses integer grid coordinates and discrete unit-step movement times only; no floating-point arithmetic or rounding appears.",
    )
    suite.skip(
        "19_collision",
        "Statement maps at most 10000 grid cells by dense row-major array index; no hash map, hash set, or key collision exists.",
    )

    suite.add(
        "20_heuristic_trap",
        "greedy_nearest_exit_caught",
        "6 5\n#.T##\n#...#\n#J###\n#.#.#\n#.#.#\n#.#.#\n",
    )
    suite.add(
        "20_heuristic_trap",
        "greedy_away_from_tom_suboptimal",
        "5 6\n######\n#T...#\n#.##.#\n#J...#\n######\n",
    )

    report = suite.write()
    print(f"generated {report['case_count']} cases ({report['max_input_bytes']}B max in, {report['max_output_bytes']}B max out)")


if __name__ == "__main__":
    main()
