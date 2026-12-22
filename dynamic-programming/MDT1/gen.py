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

MOD = 1_000_000_007
MAX_INPUT_TARGET = 110080
MAX_OUTPUT_TARGET = 4096

SAMPLE_INPUT = """\
2 4
????
????
4 6
??????
?1010?
?0101?
??????
"""


def parse_cases(text):
    pos = 0
    length = len(text)
    cases = []
    while pos < length:
        while pos < length and not text[pos].isdigit():
            pos += 1
        if pos >= length:
            break
        start = pos
        while pos < length and text[pos].isdigit():
            pos += 1
        rows = int(text[start:pos])
        while pos < length and not text[pos].isdigit():
            pos += 1
        if pos >= length:
            break
        start = pos
        while pos < length and text[pos].isdigit():
            pos += 1
        cols = int(text[start:pos])
        cell_count = rows * cols
        chars = []
        while len(chars) < cell_count and pos < length:
            ch = text[pos]
            pos += 1
            if ch in "01?":
                chars.append(ch)
        grid = ["".join(chars[r * cols:(r + 1) * cols]) for r in range(rows)]
        cases.append((rows, cols, grid))
    return cases


def count_fixed_grid(rows, cols, grid):
    total = 0
    for r in range(rows - 1):
        top = grid[r]
        bot = grid[r + 1]
        for c in range(cols - 2):
            if (top[c] == "1" and top[c + 1] == "0" and top[c + 2] == "1"
                    and bot[c] == "0" and bot[c + 1] == "1" and bot[c + 2] == "0"):
                total += 1
    return total


def brute_force_grid(rows, cols, grid):
    if rows < 2 or cols < 3:
        wild = sum(line.count("?") for line in grid)
        return 0, pow(2, wild, MOD)
    wild_pos = [(r, c) for r in range(rows) for c in range(cols) if grid[r][c] == "?"]
    base = [list(line) for line in grid]
    best = -1
    ways = 0
    for mask in range(1 << len(wild_pos)):
        for idx, (r, c) in enumerate(wild_pos):
            base[r][c] = "1" if (mask >> idx) & 1 else "0"
        score = count_fixed_grid(rows, cols, base)
        if score > best:
            best = score
            ways = 1
        elif score == best:
            ways += 1
    return best, ways % MOD


def row_dp_grid(rows, cols, grid):
    if rows < 2 or cols < 3:
        wild = sum(line.count("?") for line in grid)
        return 0, pow(2, wild, MOD)

    def row_masks(line):
        masks = [0]
        for col, ch in enumerate(line):
            bit = 1 << col
            if ch == "1":
                masks = [mask | bit for mask in masks]
            elif ch == "?":
                masks = masks + [mask | bit for mask in masks]
        return masks

    full_mask = (1 << (cols - 2)) - 1

    current = {mask: (0, 1) for mask in row_masks(grid[0])}
    for r in range(1, rows):
        candidates = row_masks(grid[r])
        prev_items = list(current.items())
        next_dp = {}
        if len(prev_items) == 1:
            pm, (pb, pw) = prev_items[0]
            top_101 = pm & (~pm >> 1) & (pm >> 2) & full_mask
            for cm in candidates:
                bot_010 = (~cm) & (cm >> 1) & (~cm >> 2)
                next_dp[cm] = (pb + (top_101 & bot_010).bit_count(), pw)
        else:
            prev_info = [
                (pm & (~pm >> 1) & (pm >> 2) & full_mask, pb, pw)
                for pm, (pb, pw) in prev_items
            ]
            for cm in candidates:
                bot_010 = (~cm) & (cm >> 1) & (~cm >> 2) & full_mask
                best_score = -1
                best_ways = 0
                for top_101, pb, pw in prev_info:
                    score = pb + (top_101 & bot_010).bit_count()
                    if score > best_score:
                        best_score = score
                        best_ways = pw
                    elif score == best_score:
                        best_ways += pw
                        if best_ways >= MOD:
                            best_ways -= MOD
                next_dp[cm] = (best_score, best_ways)
        current = next_dp
    best_score = max(val[0] for val in current.values())
    total_ways = sum(val[1] for val in current.values() if val[0] == best_score) % MOD
    return best_score, total_ways


def closed_form_all_wild(rows, cols):
    if rows < 2 or cols < 3:
        return 0, pow(2, rows * cols, MOD)
    if cols == 3:
        if rows % 2 == 0:
            return rows // 2, 1
        return rows // 2, ((rows // 2 + 1) * 8) % MOD
    if cols % 2 == 0:
        ans = (rows - 1) * ((cols - 2) // 2)
        if rows == 2:
            return ans, 8 + (cols - 4) // 2
        return ans, 8
    if rows % 2 == 0:
        ans = (rows // 2) * ((cols - 1) // 2) + (rows // 2 - 1) * ((cols - 3) // 2)
        return ans, 1
    ans = ((rows - 1) // 2) * (cols - 2)
    return ans, 8


def solve_single(rows, cols, grid):
    if rows < 2 or cols < 3:
        wild = sum(line.count("?") for line in grid)
        return 0, pow(2, wild, MOD)
    wild_total = sum(line.count("?") for line in grid)
    if wild_total == 0:
        return count_fixed_grid(rows, cols, grid), 1
    if wild_total == rows * cols:
        return closed_form_all_wild(rows, cols)
    if wild_total <= 12 and rows * cols <= 18:
        return brute_force_grid(rows, cols, grid)
    return row_dp_grid(rows, cols, grid)


def oracle(text):
    lines = []
    for rows, cols, grid in parse_cases(text):
        ans, ways = solve_single(rows, cols, grid)
        lines.append(f"{ans} {ways}")
    return "\n".join(lines) + ("\n" if lines else "")


def fmt_case(grid):
    rows = len(grid)
    cols = len(grid[0]) if rows else 0
    return f"{rows} {cols}\n" + "\n".join(grid) + "\n"


def fmt_cases(grids):
    return "".join(fmt_case(g) for g in grids)


def checkerboard(rows, cols, start_bit):
    result = []
    for r in range(rows):
        row = "".join(str((start_bit + r + c) & 1) for c in range(cols))
        result.append(row)
    return result


def sparse_wild_grid(rng, rows, cols, max_wild_per_row=4):
    grid = []
    for r in range(rows):
        chars = [rng.choice("01") for _ in range(cols)]
        k = rng.randint(0, min(cols, max_wild_per_row))
        for pos in rng.sample(range(cols), k):
            chars[pos] = "?"
        grid.append("".join(chars))
    return grid


def run_self_checks():
    assert oracle(SAMPLE_INPUT) == "1 8\n6 4\n"
    assert brute_force_grid(3, 3, ["101", "010", "101"]) == (1, 1)
    assert brute_force_grid(2, 5, ["?????", "?????"]) == (2, 1)
    assert row_dp_grid(3, 4, ["????", "????", "????"]) == (2, 8)
    assert row_dp_grid(2, 6, ["??????", "??????"]) == (2, 9)
    for cols in range(3, 8):
        for rows in range(2, 7):
            g = ["?" * cols for _ in range(rows)]
            assert row_dp_grid(rows, cols, g) == closed_form_all_wild(rows, cols)
    for cols in range(8, 11):
        g = ["?" * cols for _ in range(2)]
        assert row_dp_grid(2, cols, g) == closed_form_all_wild(2, cols)
    rng = random.Random(12345)
    for _ in range(80):
        rows = rng.randint(2, 4)
        cols = rng.randint(3, 5)
        if rows * cols > 14:
            rows = 2
            cols = 5
        g = ["".join(rng.choice("01?") for _ in range(cols)) for _ in range(rows)]
        assert brute_force_grid(rows, cols, g) == row_dp_grid(rows, cols, g)


def find_greedy_trap():
    trap1 = ["11?0?", "?????", "?1??0", "1??1?"]
    trap2 = ["?1?0?", "?0???", "0101?", "???11", "00000"]
    trap3 = ["1?1???", "01???0", "????0?", "?0????", "010101", "0?0001"]
    trap4 = ["?01?1", "????1", "?1???", "?10?1", "??1?1", "00010", "??0??", "??01?"]
    return [trap1, trap2, trap3, trap4]


def main():
    run_self_checks()
    suite = Suite(
        "MDT1",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "min_1x1_chars", fmt_cases([["0"], ["1"], ["?"]]))
    suite.add("02_tiny", "thin_rows", fmt_cases([
        ["0101010101"],
        ["??????????"],
        ["?0?1?0?1?0"],
        ["01?"],
    ]))
    suite.add("02_tiny", "thin_cols", fmt_cases([
        ["0", "1", "?", "?"],
        ["01", "10", "??", "0?"],
        ["??", "??", "??"],
        ["1", "0", "1"],
    ]))
    suite.add("02_tiny", "min_pattern_2x3", fmt_cases([
        ["101", "010"],
        ["010", "101"],
        ["???", "???"],
        ["0??", "???"],
        ["1?1", "0?0"],
        ["?0?", "?1?"],
    ]))

    suite.add("03_boundary", "edge_1x10_1000x1", fmt_cases([
        ["?" * 10],
        ["?" for _ in range(1000)],
        ["0" for _ in range(1000)],
        ["1" for _ in range(1000)],
    ]))
    suite.add("03_boundary", "edge_1000x2", fmt_cases([
        ["??" for _ in range(1000)],
        ["01" for _ in range(1000)],
    ]))
    suite.add("03_boundary", "edge_1000x3_all_wild", fmt_case(["???" for _ in range(1000)]))
    suite.add("03_boundary", "edge_999x3_all_wild", fmt_case(["???" for _ in range(999)]))
    suite.add("03_boundary", "edge_2x_all_widths", fmt_cases([
        ["?" * cols, "?" * cols] for cols in range(1, 11)
    ]))
    suite.add("03_boundary", "edge_3x_all_widths", fmt_cases([
        ["?" * cols, "?" * cols, "?" * cols] for cols in range(1, 11)
    ]))

    suite.add("04_structured", "all_zeros_and_ones", fmt_cases([
        ["0" * 10 for _ in range(100)],
        ["1" * 10 for _ in range(100)],
        ["0" * 3, "0" * 3],
        ["1" * 3, "1" * 3],
    ]))
    suite.add("04_structured", "checkerboards", fmt_cases([
        checkerboard(100, 10, 1),
        checkerboard(100, 10, 0),
        checkerboard(101, 9, 1),
        checkerboard(101, 9, 0),
        checkerboard(3, 3, 1),
        checkerboard(4, 5, 0),
    ]))
    suite.add("04_structured", "stripes_and_alternating", fmt_cases([
        ["1" * 10 if r % 2 == 0 else "0" * 10 for r in range(50)],
        ["1010101010" if r % 2 == 0 else "??????????" for r in range(20)],
        ["??????????" if r % 2 == 0 else "0101010101" for r in range(20)],
        ["0" * 10 if r % 2 == 1 else "?" * 10 for r in range(20)],
    ]))
    suite.add("04_structured", "overlapping_rows", fmt_cases([
        ["10101", "01010"],
        ["1010101010", "0101010101"],
        ["?01010101?", "?10101010?"],
        ["101?101?10", "010?010?01"],
    ]))

    suite.add("05_adversarial", "odd_widths_all_wild", fmt_cases([
        ["?" * 5 for _ in range(200)],
        ["?" * 5 for _ in range(201)],
        ["?" * 7 for _ in range(200)],
        ["?" * 7 for _ in range(201)],
        ["?" * 9 for _ in range(200)],
        ["?" * 9 for _ in range(201)],
    ]))
    suite.add("05_adversarial", "even_widths_phase_jump", fmt_cases([
        ["?" * cols for _ in range(n)]
        for cols in (4, 6, 8, 10)
        for n in (2, 3, 4, 5)
    ]))
    rng_adv = random.Random(202605)
    blocker = checkerboard(100, 10, 1)
    blocker[50] = "0000000000"
    blocker[25] = "????1?????"
    blocker[75] = "????0?????"
    suite.add("05_adversarial", "parity_flippers", fmt_cases([
        blocker,
        ["1010101010" if r == 0 else ("0101010101" if r == 99 else "??0??1??0?") for r in range(100)],
        sparse_wild_grid(rng_adv, 100, 10, 5),
        ["0101010101" if r % 3 == 0 else "1?1?1?1?1?" for r in range(120)],
    ]))

    def make_random_block(rng, per_seed):
        grids = []
        for idx in range(per_seed):
            if idx < 150:
                rows = rng.randint(1, 6)
                cols = rng.randint(1, 6)
                if rows >= 2 and cols >= 3 and rng.random() < 0.25:
                    g = ["".join(rng.choice("01?") for _ in range(cols)) for _ in range(rows)]
                else:
                    g = ["".join(rng.choices("01?", weights=[3, 3, 4], k=cols)) for _ in range(rows)]
            elif idx < 190:
                rows = rng.randint(2, 12)
                cols = rng.randint(1, 10)
                g = sparse_wild_grid(rng, rows, cols, 4)
            else:
                rows = rng.randint(2, 6)
                cols = rng.randint(7, 10)
                g = sparse_wild_grid(rng, rows, cols, 3)
            grids.append(g)
        return fmt_cases(grids)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        all_2x3_fixed = []
        for mask in range(64):
            r0 = "".join("1" if (mask >> c) & 1 else "0" for c in range(3))
            r1 = "".join("1" if (mask >> (c + 3)) & 1 else "0" for c in range(3))
            all_2x3_fixed.append([r0, r1])
        yield "all_64_fixed_2x3", fmt_cases(all_2x3_fixed)

        all_2x3_ternary = []
        alphabet = "01?"
        for code in range(729):
            val = code
            chars = []
            for _ in range(6):
                chars.append(alphabet[val % 3])
                val //= 3
            all_2x3_ternary.append(["".join(chars[:3]), "".join(chars[3:])])
        yield "all_729_ternary_2x3", fmt_cases(all_2x3_ternary)

        all_2x2_ternary = []
        for code in range(81):
            val = code
            chars = []
            for _ in range(4):
                chars.append(alphabet[val % 3])
                val //= 3
            all_2x2_ternary.append(["".join(chars[:2]), "".join(chars[2:])])
        yield "all_81_ternary_2x2", fmt_cases(all_2x2_ternary)

        all_1x3_ternary = []
        for code in range(27):
            val = code
            chars = []
            for _ in range(3):
                chars.append(alphabet[val % 3])
                val //= 3
            all_1x3_ternary.append(["".join(chars)])
        yield "all_27_ternary_1x3", fmt_cases(all_1x3_ternary)

    suite.exhaustive_cases(make_exhaustive)

    rng_max = random.Random(202608)
    max_input_grids = [
        ["?" * 10 for _ in range(1000)],
        ["0" * 10 for _ in range(1000)],
        ["1" * 10 for _ in range(1000)],
        checkerboard(1000, 10, 1),
        checkerboard(1000, 10, 0),
        sparse_wild_grid(rng_max, 1000, 10, 4),
        sparse_wild_grid(rng_max, 1000, 10, 4),
        sparse_wild_grid(rng_max, 1000, 10, 4),
        ["0" * 10 if r % 2 == 1 else "?" * 10 for r in range(1000)],
        ["1010101010" if r % 2 == 0 else "0101010101" for r in range(1000)],
    ]
    suite.add("08_max_input", "ten_1000x10_grids", fmt_cases(max_input_grids))

    max_output_grids = []
    for rows in range(20, 420):
        max_output_grids.append(["??" for _ in range(rows)])
    for rows in range(2, 52):
        max_output_grids.append(["?" * 4 for _ in range(rows)])
    suite.add("09_max_output", "many_large_mod_counts", fmt_cases(max_output_grids))

    formatted_text = (
        "\n\n  2   4  \r\n"
        "  ????\r\n"
        "\r\n"
        "  ????  \r\n"
        "\n\n"
        "4\t6\n"
        "??????\n"
        "?1010?\r\n"
        "?0101?\n"
        "??????\n\n"
        "  3   3  \n"
        "101\n010\n101\n"
    )
    suite.add("10_format", "blanks_tabs_crlf_spaces", formatted_text, expected="1 8\n6 4\n1 1\n", raw=True)

    suite.add("11_state", "repeated_mixed_reset", fmt_cases([
        ["?" * 10 for _ in range(10)],
        ["0"],
        ["?" * 10 for _ in range(10)],
        ["101", "010"],
        ["?" * 10 for _ in range(10)],
        ["??" for _ in range(5)],
        ["101", "010"],
        ["??????", "?1010?", "?0101?", "??????"],
        ["0" * 5 for _ in range(5)],
        ["?" * 5 for _ in range(5)],
    ]))

    mod_wrap_rows = ["?" * 10 if r % 2 == 0 else "0" * 10 for r in range(1000)]
    decoupled_blocks = []
    for r in range(1000):
        if r % 3 == 0:
            decoupled_blocks.append("101010101?")
        elif r % 3 == 1:
            decoupled_blocks.append("010101010?")
        else:
            decoupled_blocks.append("0000000000")
    suite.add("12_numeric", "mod_wrapping_powers", fmt_cases([
        mod_wrap_rows,
        decoupled_blocks,
        ["?" * 10 for _ in range(1000)],
        ["?" * 10 for _ in range(999)],
        ["?" * 9 for _ in range(1000)],
        ["?" * 9 for _ in range(999)],
        ["??" for _ in range(1000)],
        ["?" for _ in range(1000)],
    ]))

    suite.add("13_long_run", "thirty_1000x10_all_wild", fmt_cases([
        ["?" * 10 for _ in range(1000)] for _ in range(30)
    ]))
    rng_lr = random.Random(202613)
    suite.add("13_long_run", "twenty_1000x10_mixed", fmt_cases([
        ["?" * 10 for _ in range(1000)] if i % 2 == 0 else sparse_wild_grid(rng_lr, 1000, 10, 4)
        for i in range(20)
    ]))

    rng_ext = random.Random(202614)
    extreme_grids = [
        ["?" * 10 for _ in range(1000)],
        ["?" * 10 for _ in range(999)],
        ["?" * 9 for _ in range(1000)],
        ["?" * 9 for _ in range(999)],
        mod_wrap_rows,
        decoupled_blocks,
        ["??" for _ in range(1000)],
        sparse_wild_grid(rng_ext, 1000, 10, 4),
    ] + [["??" for _ in range(30)] for _ in range(50)]
    suite.add("14_extreme", "combined_maxima", fmt_cases(extreme_grids))

    envelope_no_nl = "0002\t0004   \r\n????\r\n????\r\n0004 0006\n??????\n?1010?\n?0101?\n??????"
    suite.add("15_envelope", "leading_zeros_no_eof_nl", envelope_no_nl, expected="1 8\n6 4\n", raw=True)
    envelope_tail = "\r\n   \t  \n001 003\n01?\r\n   \t\r\n"
    suite.add("15_envelope", "trailing_whitespace_only", envelope_tail, expected="0 2\n", raw=True)
    envelope_empty = "   \t\r\n\n  "
    suite.add("15_envelope", "whitespace_only_input", envelope_empty, expected="", raw=True)

    suite.skip(
        "16_recursion",
        "The grid DP iterates rows and columns with flat loops over at most 1024 masks, using zero recursion."
    )

    suite.add("17_memory", "max_1000x10_allocation", fmt_cases([
        ["?" * 10 for _ in range(1000)],
        ["?" * 10 for _ in range(1000)],
        checkerboard(1000, 10, 1),
    ]))

    suite.skip(
        "18_precision",
        "All counts and maximum pattern totals are exact integers modulo 1000000007 with zero floating-point arithmetic."
    )

    suite.skip(
        "19_collision",
        "States are indexed directly in flat arrays of size 2^m up to 1024 with zero hash tables or collision-prone maps."
    )

    suite.add("20_heuristic_trap", "greedy_row_local_traps", fmt_cases(find_greedy_trap()))

    suite.write()


if __name__ == "__main__":
    main()
