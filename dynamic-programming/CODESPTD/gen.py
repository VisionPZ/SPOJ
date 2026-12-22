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

MOD = 1000000007
MAX_T = 100
MAX_N = 50
MAX_M = 5
MAX_INPUT_BYTES = 4 + MAX_T * (len("50 5\n") + MAX_N * (MAX_M + 1))
MAX_OUTPUT_BYTES = MAX_T * 10


def brute_board(grid):
    rows = len(grid)
    cols = len(grid[0])
    open_cells = [(r, c) for r in range(rows) for c in range(cols) if grid[r][c] == "."]
    placed_grid = [[0] * cols for _ in range(rows)]
    directions = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
    total = 0

    def dfs(index, placed_count):
        nonlocal total
        if index == len(open_cells):
            if placed_count > 0:
                total += 1
            return
        dfs(index + 1, placed_count)
        row, col = open_cells[index]
        safe = True
        for dr, dc in directions:
            nr = row + dr
            nc = col + dc
            while 0 <= nr < rows and 0 <= nc < cols:
                if grid[nr][nc] == "#":
                    break
                if placed_grid[nr][nc]:
                    safe = False
                    break
                nr += dr
                nc += dc
            if not safe:
                break
        if safe:
            placed_grid[row][col] = 1
            dfs(index + 1, placed_count + 1)
            placed_grid[row][col] = 0

    dfs(0, 0)
    return total % MOD


def solve_board_cell_dp(grid):
    rows = len(grid)
    cols = len(grid[0])
    full_mask = (1 << cols) - 1
    current = {0: 1}
    for row in grid:
        for col in range(cols):
            bit = 1 << col
            vert_bit = bit << 11
            down_left_bit = bit << 6
            down_right_bit = bit << 1
            nxt = {}
            if row[col] == "#":
                clear_mask = ~(vert_bit | down_left_bit | down_right_bit | 1)
                for state, ways in current.items():
                    next_state = state & clear_mask
                    updated = nxt.get(next_state, 0) + ways
                    if updated >= MOD:
                        updated -= MOD
                    nxt[next_state] = updated
            else:
                attack_mask = vert_bit | down_left_bit | down_right_bit | 1
                for state, ways in current.items():
                    updated = nxt.get(state, 0) + ways
                    if updated >= MOD:
                        updated -= MOD
                    nxt[state] = updated
                    if (state & attack_mask) == 0:
                        next_state = state | attack_mask
                        updated2 = nxt.get(next_state, 0) + ways
                        if updated2 >= MOD:
                            updated2 -= MOD
                        nxt[next_state] = updated2
            current = nxt
        nxt = {}
        for state, ways in current.items():
            vert_part = state & (31 << 11)
            down_left_part = (((state >> 6) & 31) >> 1) << 6
            down_right_part = ((((state >> 1) & 31) << 1) & full_mask) << 1
            next_state = vert_part | down_left_part | down_right_part
            updated = nxt.get(next_state, 0) + ways
            if updated >= MOD:
                updated -= MOD
            nxt[next_state] = updated
        current = nxt
    total = 0
    for ways in current.values():
        total += ways
        if total >= MOD:
            total -= MOD
    return (total - 1) % MOD


def oracle(text):
    tokens = []
    pos = 0
    length = len(text)
    while pos < length:
        while pos < length and not text[pos].isdigit():
            pos += 1
        if pos >= length:
            break
        start = pos
        while pos < length and text[pos].isdigit():
            pos += 1
        tokens.append(int(text[start:pos]))
    case_count = tokens[0]
    token_idx = 1
    cells = [ch for ch in text if ch in ".#"]
    cell_idx = 0
    answers = []
    cache = {}
    for _ in range(case_count):
        rows = tokens[token_idx]
        cols = tokens[token_idx + 1]
        token_idx += 2
        grid = []
        for _ in range(rows):
            row = "".join(cells[cell_idx:cell_idx + cols])
            cell_idx += cols
            grid.append(row)
        key = tuple(grid)
        if key not in cache:
            cache[key] = solve_board_cell_dp(grid)
        answers.append(str(cache[key]))
    return "\n".join(answers) + "\n"


def format_cases(boards):
    lines = [str(len(boards))]
    for grid in boards:
        lines.append(f"{len(grid)} {len(grid[0])}")
        lines.extend(grid)
    return "\n".join(lines) + "\n"


def make_grid_from_bits(rows, cols, bits):
    grid = []
    idx = 0
    for _ in range(rows):
        line = []
        for _ in range(cols):
            line.append("#" if ((bits >> idx) & 1) else ".")
            idx += 1
        grid.append("".join(line))
    return grid


def random_grid(rng, rows, cols, block_prob):
    return [
        "".join("#" if rng.random() < block_prob else "." for _ in range(cols))
        for _ in range(rows)
    ]


def make_unique_50x5_boards(count, rng, mode):
    boards = []
    seen = set()
    idx = 0
    while len(boards) < count:
        if mode == "sparse":
            grid = ["....." for _ in range(MAX_N)]
            if idx == 0:
                pass
            elif idx <= MAX_N:
                r = (idx - 1) % MAX_N
                c = rng.randrange(MAX_M)
                grid[r] = "." * c + "#" + "." * (MAX_M - 1 - c)
            else:
                k = 1 + (idx % 3)
                for _ in range(k):
                    r = rng.randrange(MAX_N)
                    c = rng.randrange(MAX_M)
                    grid[r] = grid[r][:c] + "#" + grid[r][c + 1:]
        elif mode == "mixed":
            prob = rng.choice([0.02, 0.05, 0.08, 0.12, 0.18, 0.25, 0.35])
            grid = random_grid(rng, MAX_N, MAX_M, prob)
        elif mode == "reach":
            patterns = [".....", "..#..", ".#...", "...#.", "#....", "....#"]
            grid = []
            for r in range(MAX_N):
                if r % 3 == 0:
                    grid.append(rng.choice(patterns[1:]))
                else:
                    grid.append(".....")
        elif mode == "random_sparse":
            grid = random_grid(rng, MAX_N, MAX_M, 0.04)
        else:
            grid = random_grid(rng, MAX_N, MAX_M, 0.08)
        key = tuple(grid)
        idx += 1
        if key not in seen:
            seen.add(key)
            boards.append(grid)
    return boards


def build_high_digit_boards(count, seed):
    rng = random.Random(seed)
    boards = []
    seen = set()
    while len(boards) < count:
        prob = rng.choice([0.0, 0.02, 0.05, 0.08, 0.12, 0.16, 0.22])
        if prob == 0.0 and len(seen) > 0:
            grid = ["....." for _ in range(MAX_N)]
            r = rng.randrange(MAX_N)
            c = rng.randrange(MAX_M)
            grid[r] = "." * c + "#" + "." * (MAX_M - 1 - c)
        else:
            grid = random_grid(rng, MAX_N, MAX_M, prob)
        key = tuple(grid)
        if key in seen:
            continue
        ans = solve_board_cell_dp(grid)
        if ans >= 100000000:
            seen.add(key)
            boards.append(grid)
    return boards


def self_check():
    assert brute_board(["...", "...", "..."]) == 17
    assert solve_board_cell_dp(["...", "...", "..."]) == 17
    assert solve_board_cell_dp([".#.", ".#.", "..."]) == 18
    assert solve_board_cell_dp([".#..", "...."]) == 14
    assert solve_board_cell_dp(["#"]) == 0
    assert brute_board([".#.", ".#.", "..."]) == 18
    assert brute_board([".#..", "...."]) == 14
    assert brute_board(["#"]) == 0
    rng = random.Random(777)
    for _ in range(60):
        rows = rng.randint(1, 3)
        cols = rng.randint(1, 4 if rows == 3 else 5)
        grid = random_grid(rng, rows, cols, rng.choice([0.0, 0.2, 0.4, 0.7, 1.0]))
        assert solve_board_cell_dp(grid) == brute_board(grid)


def main():
    self_check()
    suite = Suite(
        "CODESPTD",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    sample_text = (
        "4\n"
        "3 3\n...\n...\n...\n"
        "3 3\n.#.\n.#.\n...\n"
        "2 4\n.#..\n....\n"
        "1 1\n#\n"
    )
    suite.sample(sample_text)

    suite.add("02_tiny", "minimal", format_cases([
        ["."],
        ["#"],
        [".."],
        [".#"],
        ["#."],
        ["##"],
        [".", "."],
        [".", "#"],
        ["#", "."],
        ["#", "#"],
        ["..", ".."],
        [".#", "#."],
        ["##", "##"],
    ]))
    suite.add("02_tiny", "width_three_and_four", format_cases([
        ["..."],
        [".#."],
        ["#.#"],
        ["###"],
        ["...."],
        [".#.#"],
        ["#..#"],
        ["..", "#."],
        [".#", ".."],
    ]))

    suite.add("03_boundary", "edges", format_cases([
        ["....."],
        ["#####"],
        [".#.#."],
        ["#.#.#"],
        ["."] * MAX_N,
        ["#"] * MAX_N,
        ["." if r != 0 else "#" for r in range(MAX_N)],
        ["." if r != MAX_N - 1 else "#" for r in range(MAX_N)],
        ["." if r != MAX_N // 2 else "#" for r in range(MAX_N)],
        ["....."] * MAX_N,
        ["#####"] * MAX_N,
        ["#...." if r == 0 else "#####" for r in range(MAX_N)],
        ["....#" if r == MAX_N - 1 else "#####" for r in range(MAX_N)],
        ["..#.." if r == MAX_N // 2 else "#####" for r in range(MAX_N)],
        ["..#.." if r == 0 else "....." for r in range(MAX_N)],
        ["..#.." if r == MAX_N - 1 else "....." for r in range(MAX_N)],
    ]))
    suite.add("03_boundary", "max_t_min_grid", format_cases(
        [["."] if i % 2 == 0 else ["#"] for i in range(MAX_T)]
    ))
    suite.add("03_boundary", "all_widths_max_height", format_cases([
        ["."] * MAX_N,
        [".."] * MAX_N,
        ["..."] * MAX_N,
        ["...."] * MAX_N,
        ["....."] * MAX_N,
        ["#"] * MAX_N,
        ["##"] * MAX_N,
        ["###"] * MAX_N,
        ["####"] * MAX_N,
        ["#####"] * MAX_N,
    ]))

    suite.add("04_structured", "row_blocks_and_diags", format_cases([
        ["....." if (r // 3) % 2 == 0 else "#####" for r in range(MAX_N)],
        ["".join("#" if (r - c) % 4 == 0 else "." for c in range(MAX_M)) for r in range(MAX_N)],
        ["".join("#" if (r + c) % 4 == 0 else "." for c in range(MAX_M)) for r in range(MAX_N)],
        ["#...#" if r % 2 == 0 else ".#.#." for r in range(MAX_N)],
        ["..#.." if r % 3 == 0 else "....." for r in range(MAX_N)],
    ]))
    suite.add("04_structured", "patterns", format_cases([
        ["".join("#" if (r + c) % 2 else "." for c in range(MAX_M)) for r in range(MAX_N)],
        ["".join("." if (r + c) % 2 else "#" for c in range(MAX_M)) for r in range(MAX_N)],
        [".#.#."] * MAX_N,
        ["#.#.#"] * MAX_N,
        ["....." if r % 2 == 0 else "#####" for r in range(MAX_N)],
        ["#####" if r % 2 == 0 else "....." for r in range(MAX_N)],
        ["".join("#" if c == r % MAX_M else "." for c in range(MAX_M)) for r in range(MAX_N)],
        ["".join("#" if c == (MAX_M - 1 - r % MAX_M) else "." for c in range(MAX_M)) for r in range(MAX_N)],
        ["#####" if r in (0, MAX_N - 1) else "#...#" for r in range(MAX_N)],
        ["..#.."] * MAX_N,
        [".###."] * MAX_N,
        ["#...#"] * MAX_N,
        ["".join("#" if (r // 2 + c) % 2 else "." for c in range(MAX_M)) for r in range(MAX_N)],
        ["....." if r < 25 else "#####" for r in range(MAX_N)],
        ["#####" if r < 25 else "....." for r in range(MAX_N)],
        ["....." if r != 25 else "#####" for r in range(MAX_N)],
        ["#...." if r % 3 == 0 else "....#" if r % 3 == 1 else "....." for r in range(MAX_N)],
    ]))

    adv_rng = random.Random(20261201)
    suite.add("05_adversarial", "sparse_distinct_100", format_cases(
        make_unique_50x5_boards(MAX_T, adv_rng, "sparse")
    ))
    suite.add("05_adversarial", "high_reach_100", format_cases(
        make_unique_50x5_boards(MAX_T, random.Random(20261202), "reach")
    ))

    def make_random_block(rng, per_seed):
        count = min(MAX_T, per_seed)
        boards = []
        for _ in range(count):
            rows = rng.randint(1, MAX_N)
            cols = rng.randint(1, MAX_M)
            prob = rng.choice([0.0, 0.05, 0.1, 0.2, 0.35, 0.5, 0.7, 0.9, 1.0])
            boards.append(random_grid(rng, rows, cols, prob))
        return format_cases(boards)

    suite.random_cases(make_random_block, seeds=32, per_seed=100)

    suite.add("07_exhaustive", "2x2_all", format_cases(
        [make_grid_from_bits(2, 2, mask) for mask in range(1 << 4)]
    ))
    suite.add("07_exhaustive", "2x3_all", format_cases(
        [make_grid_from_bits(2, 3, mask) for mask in range(1 << 6)]
    ))
    suite.add("07_exhaustive", "3x2_all", format_cases(
        [make_grid_from_bits(3, 2, mask) for mask in range(1 << 6)]
    ))
    suite.add("07_exhaustive", "1x5_all", format_cases(
        [make_grid_from_bits(1, 5, mask) for mask in range(1 << 5)]
    ))
    suite.add("07_exhaustive", "5x1_all", format_cases(
        [make_grid_from_bits(5, 1, mask) for mask in range(1 << 5)]
    ))
    suite.add("07_exhaustive", "1x4_all", format_cases(
        [make_grid_from_bits(1, 4, mask) for mask in range(1 << 4)]
    ))
    suite.add("07_exhaustive", "4x1_all", format_cases(
        [make_grid_from_bits(4, 1, mask) for mask in range(1 << 4)]
    ))

    suite.add("08_max_input", "distinct_50x5_100", format_cases(
        make_unique_50x5_boards(MAX_T, random.Random(20261208), "mixed")
    ))

    high_out_boards = build_high_digit_boards(MAX_T, 20261209)
    suite.add("09_max_output", "nine_digit_100", format_cases(high_out_boards))

    suite.add("10_format", "blank_lines_and_spaces", (
        "  4  \n\n"
        " 3   3 \n ... \n ... \n ... \n\n"
        "3\t3\n.#.\n.#.\n...\n\n"
        "2  4\n.#..\n....\n\n"
        "1 1\n#\n"
    ))
    suite.add("10_format", "crlf_cases", (
        "4\r\n"
        "3 3\r\n...\r\n...\r\n...\r\n"
        "3 3\r\n.#.\r\n.#.\r\n...\r\n"
        "2 4\r\n.#..\r\n....\r\n"
        "1 1\r\n#\r\n"
    ), expected=oracle(sample_text), raw=True)

    suite.add("11_state", "mixed_dims_and_repeats", format_cases([
        ["....."] * MAX_N,
        ["#"],
        ["....."] * MAX_N,
        ["."] * MAX_N,
        ["#####"] * MAX_N,
        ["....."],
        ["..#..", ".#.#.", ".....", "#...#"],
        ["."],
        ["##", "##"],
        ["..."] * 3,
        ["..."] * 3,
        ["####", "....", "####"],
        ["#.#", ".#.", "#.#"],
    ]))

    suite.add("12_numeric", "mod_and_zero_edges", format_cases([
        ["#####"] * MAX_N,
        ["....."] * MAX_N,
        ["#." + "..." if r % 2 == 0 else "....." for r in range(MAX_N)],
        ["..#.." if r % 4 == 0 else "....." for r in range(MAX_N)],
        [".#..." if r % 5 == 0 else "....." for r in range(MAX_N)],
        ["...#." if r % 3 == 0 else "....." for r in range(MAX_N)],
        ["#####" if r % 2 == 1 else "....." for r in range(MAX_N)],
        ["#.#.#" if r % 2 == 0 else ".#.#." for r in range(MAX_N)],
        ["." if r % 2 == 0 else "#" for r in range(MAX_N)],
    ]))

    suite.add("12_numeric", "progressive_heights_m4_m5", format_cases(
        [["...."] * h for h in range(1, MAX_N + 1)] +
        [["....."] * h for h in range(1, MAX_N + 1)]
    ))
    suite.add("13_long_run", "all_dot_50x5_100", format_cases(
        [["....."] * MAX_N for _ in range(MAX_T)]
    ))
    suite.add("13_long_run", "near_dot_50x5_100", format_cases(
        make_unique_50x5_boards(MAX_T, random.Random(20261213), "random_sparse")
    ))

    extreme_boards = build_high_digit_boards(MAX_T, 20261214)
    suite.add("14_extreme", "max_all_dimensions_and_output", format_cases(extreme_boards))

    suite.add("15_envelope", "no_trailing_newline_and_leading_zeros", (
        "004\n"
        "03\t03   \n"
        "...\n...\n...\n"
        "  \n"
        "03 03\n"
        ".#.\t\n.#. \n...\n"
        "02 04\n"
        ".#..\n....\n"
        "01 01\n#"
    ), expected=oracle(sample_text), raw=True)
    suite.add("15_envelope", "crlf_tabs_and_blank_only_separators", (
        "\r\n04\t\r\n"
        "\t  \r\n"
        "003\t003\r\n"
        "...\r\n...\r\n...\r\n"
        "\r\n"
        "3 3\r\n.#.\r\n.#.\r\n...\r\n"
        "2 4\r\n.#..\r\n....\r\n"
        "1 1\r\n#"
    ), expected=oracle(sample_text), raw=True)

    suite.skip(
        "16_recursion",
        "Iterative row-by-row profile DP uses fixed stack arrays with zero recursion for N<=50 and M<=5.",
    )

    suite.add("17_memory", "max_active_states_100", format_cases(
        make_unique_50x5_boards(MAX_T, random.Random(20261217), "reach")
    ))

    suite.skip(
        "18_precision",
        "Exact integer counting modulo 1000000007 uses no floating-point arithmetic or rounding operations.",
    )
    suite.skip(
        "19_collision",
        "Direct 13-bit mask array indexing (size 8192) uses no hash table or hash-key container.",
    )

    suite.add("20_heuristic_trap", "blocking_rays_and_counts", format_cases([
        ["...", ".#.", "..."],
        [".#.", "...", ".#."],
        ["...#.", ".....", ".#..."],
        ["..#..", "..#..", "..#.."],
        [".#.#.", ".....", ".#.#."],
        ["#.#", "###", "#.#"],
        ["..#", ".#.", "#.."],
        ["#..", ".#.", "..#"],
        [".....", ".###.", "..#.."],
        [".#...", "..#..", "...#."],
        ["...", "#.#", "..."],
        ["....", ".##.", "...."],
    ]))

    suite.write()


if __name__ == "__main__":
    main()
