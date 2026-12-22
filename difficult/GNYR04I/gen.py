import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

DIR_ROWS = (-1, -1, 0, 1, 1, 1, 0, -1)
DIR_COLS = (0, 1, 1, 1, 0, -1, -1, -1)
DIR_CODES = "ABCDEFGH"
DIR_LOOKUP = {(DIR_ROWS[idx], DIR_COLS[idx]): idx for idx in range(8)}
MAX_ROWS = 47
MAX_COLS = 63
MAX_INPUT_TARGET = 300000
MAX_OUTPUT_TARGET = 600000

SAMPLE_INPUT = """20 40 4
........................................
.XX.....................................
..X.................XXX......XXX........
.....................XXX....XXX.........
.......XXX............XXX..XXX..........
.....XXXXXXX...........XXXXXX...........
....XXXXXXXXX...........XXXX............
...XXXX...XXXX...........XX.............
..XXX.......XXX.........................
..XXX.......XXX........XXXXXXX..........
.XXX.........XXX.......XXXXXXX..........
.XXX.........XXX.......XXXXXXX..........
.XXX.........XXX.......XXXXXXX..........
..XXX.......XXX...........X.............
..XXX.......XXX...........X.............
...XXXX...XXXX.........XXXXXXX..........
....XXXXXXXXX..........XXXXXXX..........
.....XXXXXXX...........XXXXXXX..........
.......XXX.............XXXXXXX..........
........................................
12 40 4
.X.X.X.X.X.X......XX...XXXXXXXXXXXXXXXX.
.XXX.XXX.XXX......XX..XXXXXXXXXXXXXXXXXX
.X...X...X........XX..XX.............XXX
.X.X.X.X.X.X......XX..XX...XXXXXXXX...XX
.XXX.XXX.XXX......XX..XX..XXXXXXXXXX..XX
.X...X...X........XX..XX..XX......XX..XX
.X.X.X.X.X.X......XX..XXX........XXX..XX
.XXX.XXX.XXX......XX..XXXXXXXXXXXXXX..XX
.X...X...X........XX...XXXXXXXXXXXX...XX
.X.X.X.X.X.X......XXX................XXX
.XXXXXXXXXXX......XXXXXXXXXXXXXXXXXXXXXX
...................XXXXXXXXXXXXXXXXXXXX.
0 0 0
"""

SAMPLE_OUTPUT = """3
3 21 22
CCDDDCBBBCCFFFFFGHHHHH
5 8 36
CCDCDDDEDEEFEFFFGFGGHGHHHAHAABABBBCB
10 24 38
CCCCCCEEEGGFEDCCEEEGGGGGGAAACCBAHGGAAA
2
1 2 103
DBEGFEDBEGFEDBEGFEDBDBAAAAAAAAADBEGFEDBE
GFEDBEGFEDBDBAAAAAAAAADBEGFEDBEGFEDBEGFE
DBEGGGGGGGGGGAAAAAAAAAA
1 19 159
CEEEEEEEEDDCCCCCCCCCCCCCCCBBAAAAAHHGGGGG
GGGGGGGFEEEDDCCCCCCCBBHGGGGGFGABCCCCCCCD
EEEFGGGGGGGGGGGHAAAAAABCCCCCCCCCCCCCCCDE
EEEEEEEEFGGGGGGGGGGGGGGGGGGGHAAAAAAAAAA
"""


def find_root(parents, node):
    while parents[node] != node:
        parents[node] = parents[parents[node]]
        node = parents[node]
    return node


def union_nodes(parents, sizes, first, second):
    root_a = find_root(parents, first)
    root_b = find_root(parents, second)
    if root_a == root_b:
        return
    if sizes[root_a] < sizes[root_b]:
        root_a, root_b = root_b, root_a
    parents[root_b] = root_a
    sizes[root_a] += sizes[root_b]


def trace_moore_oracle(labels, row_count, col_count, target_label, start_row, start_col):
    cur_row = start_row
    cur_col = start_col
    back_row = start_row
    back_col = start_col - 1
    moves = []
    first_next = None
    step_limit = 4 * row_count * col_count + 8
    for step_idx in range(step_limit):
        start_dir = DIR_LOOKUP[(back_row - cur_row, back_col - cur_col)]
        prev_row = back_row
        prev_col = back_col
        for delta in range(1, 9):
            cand_dir = (start_dir + delta) & 7
            nxt_row = cur_row + DIR_ROWS[cand_dir]
            nxt_col = cur_col + DIR_COLS[cand_dir]
            if (0 <= nxt_row < row_count and 0 <= nxt_col < col_count
                    and labels[nxt_row * col_count + nxt_col] == target_label):
                if step_idx == 0:
                    first_next = (nxt_row, nxt_col)
                elif cur_row == start_row and cur_col == start_col and (nxt_row, nxt_col) == first_next:
                    return "".join(moves)
                moves.append(DIR_CODES[cand_dir])
                back_row = prev_row
                back_col = prev_col
                cur_row = nxt_row
                cur_col = nxt_col
                break
            prev_row = nxt_row
            prev_col = nxt_col
    raise AssertionError(f"contour did not close at ({start_row}, {start_col})")


def solve_oracle(text):
    tokens = re.findall(r"[0-9]+|[.Xx]+", text)
    pos = 0
    out_lines = []
    while pos < len(tokens):
        row_count = int(tokens[pos])
        pos += 1
        if row_count == 0:
            break
        col_count = int(tokens[pos])
        min_pixels = int(tokens[pos + 1])
        pos += 2
        cells = []
        collected = 0
        need = row_count * col_count
        while collected < need:
            token = tokens[pos]
            pos += 1
            for ch in token:
                cells.append(ch in ("X", "x"))
                collected += 1
        parents = list(range(need))
        sizes = [1 if flag else 0 for flag in cells]
        for row in range(row_count):
            base = row * col_count
            for col in range(col_count):
                idx = base + col
                if not cells[idx]:
                    continue
                if row > 0 and cells[idx - col_count]:
                    union_nodes(parents, sizes, idx, idx - col_count)
                if col > 0 and cells[idx - 1]:
                    union_nodes(parents, sizes, idx, idx - 1)
        labels = [-1] * need
        seen_roots = set()
        kept = []
        for row in range(row_count):
            base = row * col_count
            for col in range(col_count):
                idx = base + col
                if not cells[idx]:
                    continue
                root = find_root(parents, idx)
                labels[idx] = root
                if root not in seen_roots:
                    seen_roots.add(root)
                    if sizes[root] >= min_pixels:
                        kept.append((root, row, col))
        out_lines.append(str(len(kept)))
        for root, start_row, start_col in kept:
            seq = trace_moore_oracle(labels, row_count, col_count, root, start_row, start_col)
            out_lines.append(f"{start_row + 1} {start_col + 1} {len(seq)}")
            for offset in range(0, len(seq), 40):
                out_lines.append(seq[offset:offset + 40])
    return "\n".join(out_lines) + ("\n" if out_lines else "")


def format_instance(rows, min_pixels):
    row_count = len(rows)
    col_count = len(rows[0])
    return f"{row_count} {col_count} {min_pixels}\n" + "\n".join(rows) + "\n"


def pack_instances(instances):
    return "".join(instances) + "0 0 0\n"


def blank_grid(row_count, col_count, fill="."):
    return [fill * col_count for _ in range(row_count)]


def make_domino_grid(row_count=MAX_ROWS, col_count=MAX_COLS, shift_step=2):
    rows = []
    for row in range(row_count):
        shift = (row * shift_step) % 4
        line = []
        for col in range(col_count):
            phase = (col - shift) % 4
            if phase in (0, 1):
                line.append("X")
            else:
                line.append(".")
        if shift == 0 and col_count % 4 == 1:
            line[-1] = "."
        rows.append("".join(line))
    return rows


def make_vertical_domino_grid(row_count=MAX_ROWS, col_count=MAX_COLS):
    rows = []
    for row in range(row_count):
        line = []
        for col in range(col_count):
            shift = (col * 2) % 4
            phase = (row - shift) % 4
            line.append("X" if phase in (0, 1) else ".")
        rows.append("".join(line))
    return rows


def make_spiral_grid(row_count=MAX_ROWS, col_count=MAX_COLS):
    grid = [["." for _ in range(col_count)] for _ in range(row_count)]
    top, bottom, left, right = 0, row_count - 1, 0, col_count - 1
    first_lap = True
    while top <= bottom and left <= right:
        start_col = left if first_lap else left - 1
        for col in range(max(0, start_col), right + 1):
            grid[top][col] = "X"
        for row in range(top, bottom + 1):
            grid[row][right] = "X"
        if bottom - top < 2 or right - left < 2:
            break
        for col in range(right, left - 1, -1):
            grid[bottom][col] = "X"
        top += 2
        if top > bottom:
            break
        for row in range(bottom, top - 1, -1):
            grid[row][left] = "X"
        left += 2
        bottom -= 2
        right -= 2
        first_lap = False
    return ["".join(row) for row in grid]


def make_serpentine_grid(row_count=MAX_ROWS, col_count=MAX_COLS):
    grid = [["." for _ in range(col_count)] for _ in range(row_count)]
    for row in range(0, row_count, 2):
        for col in range(col_count):
            grid[row][col] = "X"
        if row + 1 < row_count:
            if (row // 2) % 2 == 0:
                grid[row + 1][col_count - 1] = "X"
            else:
                grid[row + 1][0] = "X"
    return ["".join(row) for row in grid]


def make_checkerboard_grid(row_count, col_count, parity=0):
    return [
        "".join("X" if (row + col) % 2 == parity else "." for col in range(col_count))
        for row in range(row_count)
    ]


def make_concentric_frames(row_count=MAX_ROWS, col_count=MAX_COLS):
    grid = [["." for _ in range(col_count)] for _ in range(row_count)]
    inset = 0
    while inset < min(row_count, col_count) // 2:
        top, bottom = inset, row_count - 1 - inset
        left, right = inset, col_count - 1 - inset
        for col in range(left, right + 1):
            grid[top][col] = "X"
            grid[bottom][col] = "X"
        for row in range(top, bottom + 1):
            grid[row][left] = "X"
            grid[row][right] = "X"
        inset += 2
    return ["".join(row) for row in grid]


def make_comb_grid(row_count=MAX_ROWS, col_count=MAX_COLS):
    grid = [["." for _ in range(col_count)] for _ in range(row_count)]
    for col in range(col_count):
        grid[row_count - 1][col] = "X"
        if col % 2 == 0:
            for row in range(row_count):
                grid[row][col] = "X"
    return ["".join(row) for row in grid]


def make_diagonal_pinch_grid(row_count=MAX_ROWS, col_count=MAX_COLS):
    grid = [["." for _ in range(col_count)] for _ in range(row_count)]
    for row in range(row_count):
        for col in range(col_count):
            if (row // 2 + col // 2) % 2 == 0 and (row % 2 == 0 or col % 2 == 0):
                grid[row][col] = "X"
    return ["".join(row) for row in grid]


def make_random_grid(rng, row_count, col_count, density):
    return [
        "".join("X" if rng.random() < density else "." for _ in range(col_count))
        for _ in range(row_count)
    ]


def verify_oracle():
    assert solve_oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT
    assert solve_oracle("0 0 0\n") == ""
    assert solve_oracle(pack_instances([format_instance(["XX"], 2)])) == "1\n1 1 2\nCG\n"
    assert solve_oracle(pack_instances([format_instance(["X", "X"], 2)])) == "1\n1 1 2\nEA\n"
    assert solve_oracle(pack_instances([format_instance(["X.", ".X"], 2)])) == "0\n"
    assert solve_oracle(pack_instances([format_instance(["XX", "XX"], 4)])) == "1\n1 1 4\nCEGA\n"


def build_random_block(rng, per_seed):
    instances = []
    for idx in range(per_seed):
        if idx < 10:
            row_count = rng.randint(15, MAX_ROWS)
            col_count = rng.randint(15, MAX_COLS)
            density = rng.choice((0.25, 0.41, 0.50, 0.59, 0.72))
            min_pixels = rng.randint(2, 25)
        elif idx < 20:
            row_count = rng.randint(1, 12)
            col_count = rng.randint(1, 16)
            density = rng.uniform(0.05, 0.95)
            min_pixels = rng.randint(2, 8)
        else:
            row_count = rng.randint(2, 7)
            col_count = rng.randint(2, 9)
            density = rng.uniform(0.15, 0.85)
            min_pixels = rng.randint(2, 6)
        instances.append(format_instance(make_random_grid(rng, row_count, col_count, density), min_pixels))
    return pack_instances(instances)


def make_exhaustive_cases():
    cases = []
    batch_2x3 = []
    for mask in range(1 << 6):
        rows = [
            "".join("X" if (mask >> (row * 3 + col)) & 1 else "." for col in range(3))
            for row in range(2)
        ]
        batch_2x3.append(format_instance(rows, 2))
        batch_2x3.append(format_instance(rows, 3))
    cases.append(("all_2x3_min2_3", pack_instances(batch_2x3)))

    batch_3x2 = []
    for mask in range(1 << 6):
        rows = [
            "".join("X" if (mask >> (row * 2 + col)) & 1 else "." for col in range(2))
            for row in range(3)
        ]
        batch_3x2.append(format_instance(rows, 2))
        batch_3x2.append(format_instance(rows, 4))
    cases.append(("all_3x2_min2_4", pack_instances(batch_3x2)))

    batch_3x3_a = []
    batch_3x3_b = []
    for mask in range(1 << 9):
        rows = [
            "".join("X" if (mask >> (row * 3 + col)) & 1 else "." for col in range(3))
            for row in range(3)
        ]
        inst = format_instance(rows, 2)
        if mask < 256:
            batch_3x3_a.append(inst)
        else:
            batch_3x3_b.append(inst)
    cases.append(("all_3x3_low", pack_instances(batch_3x3_a)))
    cases.append(("all_3x3_high", pack_instances(batch_3x3_b)))
    return cases


def make_domino_pack(count, shift_step=2):
    instances = []
    for idx in range(count):
        base = make_domino_grid(MAX_ROWS, MAX_COLS, shift_step=shift_step)
        if idx % 2 == 1:
            base = list(reversed(base))
        instances.append(format_instance(base, 2))
    return pack_instances(instances)


def make_exact_wrap_grid(target_len):
    width = (target_len // 2) + 1
    assert 2 * (width - 1) == target_len
    return ["X" * width]


def main():
    verify_oracle()
    suite = Suite(
        "GNYR04I",
        solve_oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "empty_terminator", "0 0 0\n")
    suite.add("02_tiny", "single_dot", pack_instances([format_instance(["."], 2)]))
    suite.add("02_tiny", "single_x_below_min", pack_instances([format_instance(["X"], 2)]))
    suite.add("02_tiny", "pair_horizontal", pack_instances([format_instance(["XX"], 2)]))
    suite.add("02_tiny", "pair_vertical", pack_instances([format_instance(["X", "X"], 2)]))
    suite.add("02_tiny", "pair_below_min", pack_instances([format_instance(["XX"], 3)]))
    suite.add("02_tiny", "diagonal_only", pack_instances([format_instance(["X.", ".X"], 2)]))
    suite.add("02_tiny", "square_2x2", pack_instances([format_instance(["XX", "XX"], 4)]))
    suite.add("02_tiny", "l_shape_3", pack_instances([format_instance(["X.", "XX"], 2)]))

    suite.add("03_boundary", "max_all_dot", pack_instances([format_instance(blank_grid(MAX_ROWS, MAX_COLS, "."), 2)]))
    suite.add("03_boundary", "max_all_x_exact", pack_instances([format_instance(blank_grid(MAX_ROWS, MAX_COLS, "X"), MAX_ROWS * MAX_COLS)]))
    suite.add("03_boundary", "max_all_x_over_min", pack_instances([format_instance(blank_grid(MAX_ROWS, MAX_COLS, "X"), MAX_ROWS * MAX_COLS + 1)]))
    suite.add("03_boundary", "single_row_max_col", pack_instances([format_instance(["X" * MAX_COLS], 2)]))
    suite.add("03_boundary", "single_col_max_row", pack_instances([format_instance(["X"] * MAX_ROWS, 2)]))
    suite.add("03_boundary", "wrap_lengths", pack_instances([
        format_instance(make_exact_wrap_grid(38), 2),
        format_instance(make_exact_wrap_grid(40), 2),
        format_instance(make_exact_wrap_grid(42), 2),
        format_instance(make_exact_wrap_grid(78), 2),
        format_instance(make_exact_wrap_grid(80), 2),
        format_instance(make_exact_wrap_grid(82), 2),
        format_instance(make_exact_wrap_grid(120), 2),
    ]))
    suite.add("03_boundary", "border_frame_with_hole", pack_instances([
        format_instance([
            "X" * MAX_COLS if row in (0, MAX_ROWS - 1) else "X" + "." * (MAX_COLS - 2) + "X"
            for row in range(MAX_ROWS)
        ], 2)
    ]))

    suite.add("04_structured", "checkerboard_even", pack_instances([format_instance(make_checkerboard_grid(MAX_ROWS, MAX_COLS, 0), 2)]))
    cb_one = [list(row) for row in make_checkerboard_grid(MAX_ROWS, MAX_COLS, 1)]
    cb_one[-1][-1] = "X"
    suite.add("04_structured", "checkerboard_plus_one", pack_instances([format_instance(["".join(r) for r in cb_one], 2)]))
    suite.add("04_structured", "concentric_frames", pack_instances([format_instance(make_concentric_frames(), 2)]))
    suite.add("04_structured", "vertical_stripes", pack_instances([
        format_instance(["".join("X" if col % 2 == 0 else "." for col in range(MAX_COLS)) for _ in range(MAX_ROWS)], 2)
    ]))
    suite.add("04_structured", "horizontal_stripes", pack_instances([
        format_instance(["X" * MAX_COLS if row % 2 == 0 else "." * MAX_COLS for row in range(MAX_ROWS)], 2)
    ]))
    suite.add("04_structured", "vertical_dominoes", pack_instances([format_instance(make_vertical_domino_grid(), 2)]))
    suite.add("04_structured", "comb_pattern", pack_instances([format_instance(make_comb_grid(), 2)]))

    suite.add("05_adversarial", "spiral_max", pack_instances([format_instance(make_spiral_grid(), 2)]))
    suite.add("05_adversarial", "serpentine_max", pack_instances([format_instance(make_serpentine_grid(), 2)]))
    suite.add("05_adversarial", "diagonal_pinch", pack_instances([format_instance(make_diagonal_pinch_grid(), 2)]))
    noise_plus_big = make_checkerboard_grid(MAX_ROWS, MAX_COLS, 0)
    noise_list = [list(row) for row in noise_plus_big]
    for col in range(10, 50):
        noise_list[20][col] = "X"
    for row in range(10, 35):
        noise_list[row][30] = "X"
    for row in range(40, 47):
        noise_list[row][60] = "X"
        noise_list[row][61] = "X"
    suite.add("05_adversarial", "noise_around_big", pack_instances([format_instance(["".join(r) for r in noise_list], 2)]))
    suite.add("05_adversarial", "sample_style_pinch_grid", pack_instances([
        format_instance([
            ".X.X.X.X.X.X.X.X.X.X.X.X.X.X.X.X.X.X.X.X.X.X.X.X.X.X.X.X.X.X.X.",
            ".XXX.XXX.XXX.XXX.XXX.XXX.XXX.XXX.XXX.XXX.XXX.XXX.XXX.XXX.XXX.XX",
            ".X...X...X...X...X...X...X...X...X...X...X...X...X...X...X...X.",
            ".X.X.X.X.X.X.X.X.X.X.X.X.X.X.X.X.X.X.X.X.X.X.X.X.X.X.X.X.X.X.X.",
            ".XXX.XXX.XXX.XXX.XXX.XXX.XXX.XXX.XXX.XXX.XXX.XXX.XXX.XXX.XXX.XX",
            ".XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX",
        ], 4)
    ]))

    suite.random_cases(build_random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(make_exhaustive_cases)

    max_in_instances = []
    patterns = [
        make_domino_grid(MAX_ROWS, MAX_COLS, 2),
        make_spiral_grid(MAX_ROWS, MAX_COLS),
        make_serpentine_grid(MAX_ROWS, MAX_COLS),
        make_comb_grid(MAX_ROWS, MAX_COLS),
        make_concentric_frames(MAX_ROWS, MAX_COLS),
        make_diagonal_pinch_grid(MAX_ROWS, MAX_COLS),
    ]
    for idx in range(100):
        grid = patterns[idx % len(patterns)]
        max_in_instances.append(format_instance(grid, 2))
    suite.add("08_max_input", "hundred_max_grids", pack_instances(max_in_instances))

    suite.add("09_max_output", "eighty_domino_grids", make_domino_pack(80, shift_step=2))

    suite.add("10_format", "blank_and_spaces", (
        "\n\n  3   4   2 \t \n\n"
        "  .XX.  \n"
        "\t..X.\t\n"
        "  ..XX  \n\n"
        "  2 2 2\r\n"
        "XX\r\n"
        "XX\r\n\r\n"
        "  0  0  0  \n\n"
    ))
    suite.add("10_format", "crlf_sample", SAMPLE_INPUT.replace("\n", "\r\n"))
    suite.add("10_format", "bom_comma_nbsp_lower", (
        "\ufeff2,3\u00a02\n"
        ".x.\n"
        "xxx\n"
        "1 2 2\r\n"
        "xx\r\n"
        "0,0,0\n"
    ))

    suite.add("11_state", "mixed_sizes_and_mins", pack_instances([
        format_instance(make_domino_grid(MAX_ROWS, MAX_COLS), 2),
        format_instance(blank_grid(1, 2, "X"), 2),
        format_instance(blank_grid(MAX_ROWS, MAX_COLS, "."), 2),
        format_instance(blank_grid(MAX_ROWS, MAX_COLS, "X"), MAX_ROWS * MAX_COLS),
        format_instance(blank_grid(MAX_ROWS, MAX_COLS, "X"), MAX_ROWS * MAX_COLS + 1),
        format_instance(make_spiral_grid(MAX_ROWS, MAX_COLS), 2),
        format_instance(["X", "X"], 2),
        format_instance(make_concentric_frames(MAX_ROWS, MAX_COLS), 100),
        format_instance(make_concentric_frames(MAX_ROWS, MAX_COLS), 2),
    ]))

    bottom_right = [["." for _ in range(MAX_COLS)] for _ in range(MAX_ROWS)]
    bottom_right[-1][-1] = "X"
    bottom_right[-1][-2] = "X"
    suite.add("12_numeric", "boundaries_and_zeros", (
        "0047 0063 00002\n"
        + "\n".join("".join(row) for row in bottom_right) + "\n"
        + format_instance(make_spiral_grid(MAX_ROWS, MAX_COLS), 2)
        + format_instance(blank_grid(MAX_ROWS, MAX_COLS, "X"), 1000000)
        + "0000 00 00\n"
    ))

    long_instances = []
    for idx in range(70):
        choice = idx % 4
        if choice == 0:
            long_instances.append(format_instance(make_domino_grid(MAX_ROWS, MAX_COLS), 2))
        elif choice == 1:
            long_instances.append(format_instance(make_spiral_grid(MAX_ROWS, MAX_COLS), 2))
        elif choice == 2:
            long_instances.append(format_instance(make_comb_grid(MAX_ROWS, MAX_COLS), 2))
        else:
            long_instances.append(format_instance(make_serpentine_grid(MAX_ROWS, MAX_COLS), 2))
    suite.add("13_long_run", "seventy_worst_grids", pack_instances(long_instances))

    extreme_instances = []
    for idx in range(95):
        if idx % 3 == 0:
            extreme_instances.append(format_instance(make_domino_grid(MAX_ROWS, MAX_COLS, 2), 2))
        elif idx % 3 == 1:
            extreme_instances.append(format_instance(make_vertical_domino_grid(MAX_ROWS, MAX_COLS), 2))
        else:
            extreme_instances.append(format_instance(make_comb_grid(MAX_ROWS, MAX_COLS), 2))
    suite.add("14_extreme", "combined_max_io", pack_instances(extreme_instances))

    envelope_body = (
        "\r\n0005\t0006\t00002   \r\n"
        "  .XX.X.\t\r\n"
        "  .X..X.  \r\n"
        "\r\n"
        "  .XXXX.  \r\n"
        "  ....X.  \r\n"
        "  XX..XX  \r\n"
        "\t0001\t0002\t00002\r\n"
        "XX\r\n"
        "0000 0 0"
    )
    suite.add("15_envelope", "no_eof_nl_crlf_tabs", envelope_body, raw=True, expected=solve_oracle(envelope_body))

    suite.add("16_recursion", "max_serpentine_chain", pack_instances([
        format_instance(make_serpentine_grid(MAX_ROWS, MAX_COLS), 2),
        format_instance(make_spiral_grid(MAX_ROWS, MAX_COLS), 2),
    ]))

    suite.add("17_memory", "peak_queue_and_moves", pack_instances([
        format_instance(blank_grid(MAX_ROWS, MAX_COLS, "X"), 2),
        format_instance(make_domino_grid(MAX_ROWS, MAX_COLS), 2),
        format_instance(make_comb_grid(MAX_ROWS, MAX_COLS), 2),
        format_instance(make_spiral_grid(MAX_ROWS, MAX_COLS), 2),
    ]))

    suite.skip(
        "18_precision",
        "Statement uses only exact integer grid dimensions, pixel counts, and discrete A-H direction codes with no floating-point values or rounding.",
    )
    suite.skip(
        "19_collision",
        "Statement defines a bounded 47x63 integer grid indexed directly by row and column with no hash keys or associative lookup required.",
    )

    trap_off7 = [
        "XX.",
        "X.X",
        "XXX",
        ".XX",
        "X.X",
        "XX.",
        "X..",
        "XXX",
        "XXX",
        "XXX",
    ]
    trap_hole_island = [
        "XXXXXXXXX",
        "X.......X",
        "X..XXX..X",
        "X..X.X..X",
        "X..XXX..X",
        "X.......X",
        "XXXXXXXXX",
    ]
    trap_diag_merge = [
        "XX..XX",
        "X....X",
        "..XX..",
        "..XX..",
        "X....X",
        "XX..XX",
    ]
    trap_neck_length = [
        ".X.X.",
        "XXXXX",
        ".X.X.",
    ]
    suite.add("20_heuristic_trap", "off7_hole_diag_neck", pack_instances([
        format_instance(trap_off7, 2),
        format_instance(trap_hole_island, 2),
        format_instance(trap_diag_merge, 4),
        format_instance(trap_neck_length, 2),
    ]))

    report = suite.write()
    print(f"wrote {report['case_count']} cases, {report['total_input_bytes']}B in, {report['total_output_bytes']}B out")


if __name__ == "__main__":
    main()
