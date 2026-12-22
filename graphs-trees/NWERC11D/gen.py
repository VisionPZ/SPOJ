#!/usr/bin/env python3
from collections import deque
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_T = 100
MAX_DIM = 500
MAX_INPUT_BYTES = len(f"{MAX_T}\n") + MAX_T * (len(f"{MAX_DIM} {MAX_DIM}\n") + MAX_DIM * (MAX_DIM + 1))
MAX_OUTPUT_BYTES = MAX_T * len("YES\n")

SAMPLE = """2
3 4
BWW.
WWBW
..WB
3 3
W..
BW.
WBW
"""

PIECE_DELTAS = (
    (-1, 0, 0, -1),
    (-1, 0, 0, 1),
    (1, 0, 0, -1),
    (1, 0, 0, 1),
)


def parse_cases(text):
    tokens = text.split()
    pos = 0
    case_count = int(tokens[pos])
    pos += 1
    cases = []
    for _ in range(case_count):
        height = int(tokens[pos])
        width = int(tokens[pos + 1])
        pos += 2
        grid_rows = []
        chars = []
        while len(chars) < height * width:
            tok = tokens[pos]
            pos += 1
            for ch in tok:
                if ch in "BW.":
                    chars.append(ch)
        for row in range(height):
            start = row * width
            grid_rows.append("".join(chars[start:start + width]))
        cases.append(grid_rows)
    return cases


def format_cases(cases, between="", indent="", eol="\n", trailing_nl=True, dim_sep=" "):
    parts = [f"{indent}{len(cases)}{eol}"]
    for idx, rows in enumerate(cases):
        if idx > 0 and between:
            parts.append(between)
        height = len(rows)
        width = len(rows[0])
        parts.append(f"{indent}{height}{dim_sep}{width}{eol}")
        for row in rows:
            parts.append(f"{indent}{row}{eol}")
    body = "".join(parts)
    if not trailing_nl and body.endswith(eol):
        body = body[:-len(eol)]
    return body


def solve_grid_bruteforce(rows):
    height = len(rows)
    width = len(rows[0])
    black_cells = []
    white_count = 0
    used = [[False] * width for _ in range(height)]
    for row in range(height):
        for col in range(width):
            ch = rows[row][col]
            if ch == "B":
                black_cells.append((row, col))
            elif ch == "W":
                white_count += 1
    if white_count != len(black_cells) * 2:
        return False

    def backtrack(idx):
        if idx == len(black_cells):
            return True
        row, col = black_cells[idx]
        for dr1, dc1, dr2, dc2 in PIECE_DELTAS:
            r1 = row + dr1
            c1 = col + dc1
            r2 = row + dr2
            c2 = col + dc2
            if 0 <= r1 < height and 0 <= c1 < width and 0 <= r2 < height and 0 <= c2 < width:
                if rows[r1][c1] == "W" and rows[r2][c2] == "W" and not used[r1][c1] and not used[r2][c2]:
                    used[r1][c1] = True
                    used[r2][c2] = True
                    if backtrack(idx + 1):
                        return True
                    used[r1][c1] = False
                    used[r2][c2] = False
        return False

    return backtrack(0)


def solve_grid_hk(rows):
    height = len(rows)
    width = len(rows[0])
    total = height * width
    white_id = [-1] * total
    white_count = 0
    black_pos = []
    for row in range(height):
        line = rows[row]
        base = row * width
        if "B" not in line and "W" not in line:
            continue
        for col in range(width):
            ch = line[col]
            if ch == "W":
                white_id[base + col] = white_count
                white_count += 1
            elif ch == "B":
                black_pos.append(base + col)
    black_count = len(black_pos)
    if white_count != black_count * 2:
        return False
    if black_count == 0:
        return True
    left_count = black_count * 2
    adj0 = [-1] * left_count
    adj1 = [-1] * left_count
    white_deg = [0] * white_count
    for idx, pos in enumerate(black_pos):
        row = pos // width
        col = pos - row * width
        v_node = idx * 2
        v0 = white_id[pos - width] if row > 0 else -1
        v1 = white_id[pos + width] if row + 1 < height else -1
        if v0 == -1 and v1 == -1:
            return False
        if v0 == -1:
            adj0[v_node] = v1
            white_deg[v1] += 1
        else:
            adj0[v_node] = v0
            white_deg[v0] += 1
            if v1 != -1:
                adj1[v_node] = v1
                white_deg[v1] += 1
        h_node = v_node + 1
        h0 = white_id[pos - 1] if col > 0 else -1
        h1 = white_id[pos + 1] if col + 1 < width else -1
        if h0 == -1 and h1 == -1:
            return False
        if h0 == -1:
            adj0[h_node] = h1
            white_deg[h1] += 1
        else:
            adj0[h_node] = h0
            white_deg[h0] += 1
            if h1 != -1:
                adj1[h_node] = h1
                white_deg[h1] += 1
    for deg in white_deg:
        if deg == 0:
            return False
    pair_left = [-1] * left_count
    pair_right = [-1] * white_count
    matched = 0
    for left in range(left_count):
        right = adj0[left]
        if pair_right[right] == -1:
            pair_left[left] = right
            pair_right[right] = left
            matched += 1
        else:
            right = adj1[left]
            if right != -1 and pair_right[right] == -1:
                pair_left[left] = right
                pair_right[right] = left
                matched += 1
    if matched == white_count:
        return True
    inf = left_count + 1
    dist = [0] * left_count
    while True:
        bfs = deque()
        found = False
        for left in range(left_count):
            if pair_left[left] == -1:
                dist[left] = 0
                bfs.append(left)
            else:
                dist[left] = inf
        while bfs:
            left = bfs.popleft()
            next_dist = dist[left] + 1
            right = adj0[left]
            next_left = pair_right[right]
            if next_left == -1:
                found = True
            elif dist[next_left] == inf:
                dist[next_left] = next_dist
                bfs.append(next_left)
            right = adj1[left]
            if right != -1:
                next_left = pair_right[right]
                if next_left == -1:
                    found = True
                elif dist[next_left] == inf:
                    dist[next_left] = next_dist
                    bfs.append(next_left)
        if not found:
            break
        edge_pos = [0] * left_count
        for start in range(left_count):
            if pair_left[start] != -1:
                continue
            node_stack = [start]
            choice_stack = []
            augmented = False
            while node_stack:
                cur = node_stack[-1]
                slot = edge_pos[cur]
                if slot == 0:
                    edge_pos[cur] = 1
                    right = adj0[cur]
                    next_left = pair_right[right]
                    if next_left == -1:
                        choice_stack.append(right)
                        augmented = True
                        break
                    if dist[next_left] == dist[cur] + 1:
                        choice_stack.append(right)
                        node_stack.append(next_left)
                elif slot == 1:
                    edge_pos[cur] = 2
                    right = adj1[cur]
                    if right != -1:
                        next_left = pair_right[right]
                        if next_left == -1:
                            choice_stack.append(right)
                            augmented = True
                            break
                        if dist[next_left] == dist[cur] + 1:
                            choice_stack.append(right)
                            node_stack.append(next_left)
                else:
                    dist[cur] = inf
                    node_stack.pop()
                    if choice_stack:
                        choice_stack.pop()
            if augmented:
                for path_idx in range(len(node_stack)):
                    left_node = node_stack[path_idx]
                    right_node = choice_stack[path_idx]
                    pair_left[left_node] = right_node
                    pair_right[right_node] = left_node
                matched += 1
    return matched == white_count


def oracle(text):
    cases = parse_cases(text)
    out = []
    for rows in cases:
        out.append("YES" if solve_grid_hk(rows) else "NO")
    return "\n".join(out) + "\n"


def check_oracle_asserts():
    sample_cases = parse_cases(SAMPLE)
    assert solve_grid_hk(sample_cases[0]) is True
    assert solve_grid_hk(sample_cases[1]) is False
    assert solve_grid_bruteforce(sample_cases[0]) is True
    assert solve_grid_bruteforce(sample_cases[1]) is False
    known = [
        (["B"], False),
        (["W"], False),
        (["BW", "W."], True),
        (["BW", ".W"], False),
        (["BWW", "WWB"], True),
        (["WBW", "WWW", "WBW"], False),
    ]
    for grid, want in known:
        assert solve_grid_hk(grid) is want
        assert solve_grid_bruteforce(grid) is want
    rng = random.Random(123456)
    for _ in range(250):
        height = rng.randint(1, 4)
        width = rng.randint(1, 4)
        while True:
            rows = ["".join(rng.choice("BW.") for _ in range(width)) for _ in range(height)]
            if any(ch != "." for row in rows for ch in row):
                break
        assert solve_grid_hk(rows) == solve_grid_bruteforce(rows)


def build_tilable_random(rng, height, width, attempts=None):
    grid = [["."] * width for _ in range(height)]
    if attempts is None:
        attempts = height * width
    placed = 0
    for _ in range(attempts):
        row = rng.randrange(height)
        col = rng.randrange(width)
        if grid[row][col] != ".":
            continue
        dr1, dc1, dr2, dc2 = rng.choice(PIECE_DELTAS)
        r1 = row + dr1
        c1 = col + dc1
        r2 = row + dr2
        c2 = col + dc2
        if 0 <= r1 < height and 0 <= c1 < width and 0 <= r2 < height and 0 <= c2 < width:
            if grid[r1][c1] == "." and grid[r2][c2] == ".":
                grid[row][col] = "B"
                grid[r1][c1] = "W"
                grid[r2][c2] = "W"
                placed += 1
    if placed == 0:
        if height >= 2 and width >= 2:
            grid[0][0] = "B"
            grid[0][1] = "W"
            grid[1][0] = "W"
        else:
            grid[0][0] = "W"
    return ["".join(row) for row in grid]


def build_dense_tiled_2x3(variant=0):
    grid = [["."] * MAX_DIM for _ in range(MAX_DIM)]
    row_pair_a = "BWW" if (variant & 1) == 0 else "WWB"
    row_pair_b = "WWB" if (variant & 1) == 0 else "BWW"
    offset = (variant // 2) % 2
    for row in range(offset, offset + 498, 2):
        pat_a = row_pair_a * 166
        pat_b = row_pair_b * 166
        for col in range(498):
            grid[row][col] = pat_a[col]
            grid[row + 1][col] = pat_b[col]
    for row in range(offset, offset + 498, 3):
        if variant % 3 == 0:
            grid[row][498] = "B"
            grid[row][499] = "W"
            grid[row + 1][498] = "W"
            grid[row + 1][499] = "W"
            grid[row + 2][498] = "W"
            grid[row + 2][499] = "B"
        else:
            grid[row][498] = "W"
            grid[row][499] = "B"
            grid[row + 1][498] = "W"
            grid[row + 1][499] = "W"
            grid[row + 2][498] = "B"
            grid[row + 2][499] = "W"
    if variant >= 2:
        r_mark = (variant * 7) % 496 + 1
        c_mark = ((variant * 13) % 165) * 3
        block_r = offset + ((r_mark - offset) // 2) * 2
        if 0 <= block_r and block_r + 1 < MAX_DIM and c_mark + 2 < 498:
            if (variant & 4) == 0:
                grid[block_r][c_mark] = "."
                grid[block_r][c_mark + 1] = "."
                grid[block_r + 1][c_mark] = "."
                grid[block_r][c_mark + 2] = "."
                grid[block_r + 1][c_mark + 1] = "."
                grid[block_r + 1][c_mark + 2] = "."
            else:
                grid[block_r][c_mark] = "W"
                grid[block_r][c_mark + 1] = "W"
                grid[block_r][c_mark + 2] = "B"
                grid[block_r + 1][c_mark] = "B"
                grid[block_r + 1][c_mark + 1] = "W"
                grid[block_r + 1][c_mark + 2] = "W"
    return ["".join(row) for row in grid]


def build_chain_grid(length):
    height = 3
    width = length * 3 + 1
    if width > MAX_DIM:
        width = MAX_DIM
    rows = [["."] * width for _ in range(height)]
    col = 0
    while col + 3 <= width:
        rows[0][col] = "B"
        rows[0][col + 1] = "W"
        rows[1][col] = "W"
        if col + 3 < width:
            rows[1][col + 1] = "W"
            rows[1][col + 2] = "B"
            rows[0][col + 2] = "W"
        col += 3
    return ["".join(row) for row in rows]


def build_snake_500(break_end=False):
    grid = [["."] * MAX_DIM for _ in range(MAX_DIM)]
    for br in range(0, MAX_DIM, 4):
        for bc in range(0, MAX_DIM - 1, 2):
            if ((br // 4) & 1) == 0:
                grid[br][bc] = "B"
                grid[br][bc + 1] = "W"
                grid[br + 1][bc] = "W"
            else:
                grid[br][bc] = "W"
                grid[br][bc + 1] = "B"
                grid[br + 1][bc + 1] = "W"
    if break_end:
        grid[MAX_DIM - 4][MAX_DIM - 2] = "W"
        grid[MAX_DIM - 3][MAX_DIM - 2] = "B"
    return ["".join(row) for row in grid]


def build_big_ring(size=200):
    grid = [["."] * size for _ in range(size)]
    for idx in range(0, size - 2, 2):
        grid[0][idx] = "B"
        grid[0][idx + 1] = "W"
        grid[size - 1][idx] = "W"
        grid[size - 1][idx + 1] = "B"
    for idx in range(1, size - 1, 2):
        grid[idx][0] = "W"
        grid[idx + 1][0] = "B"
        grid[idx][size - 1] = "B"
        grid[idx + 1][size - 1] = "W"
    return ["".join(row) for row in grid]


def build_sparse_max(tag):
    row_empty = "." * MAX_DIM
    rows = [row_empty] * MAX_DIM
    r_pos = (tag * 37) % (MAX_DIM - 2)
    c_pos = (tag * 53) % (MAX_DIM - 2)
    r_line = list(row_empty)
    r_line2 = list(row_empty)
    if (tag & 1) == 0:
        r_line[c_pos] = "B"
        r_line[c_pos + 1] = "W"
        r_line2[c_pos] = "W"
    else:
        r_line[c_pos] = "B"
        r_line[c_pos + 1] = "W"
        r_line2[c_pos + 1] = "W"
    rows[r_pos] = "".join(r_line)
    rows[r_pos + 1] = "".join(r_line2)
    return rows


def build_2x2_block_grid(variant):
    grid = [["."] * MAX_DIM for _ in range(MAX_DIM)]
    mode = variant % 4
    for br in range(0, MAX_DIM, 2):
        for bc in range(0, MAX_DIM, 2):
            if mode == 0:
                grid[br][bc] = "B"
                grid[br][bc + 1] = "W"
                grid[br + 1][bc] = "W"
            elif mode == 1:
                grid[br][bc + 1] = "B"
                grid[br][bc] = "W"
                grid[br + 1][bc + 1] = "W"
            elif mode == 2:
                grid[br + 1][bc] = "B"
                grid[br][bc] = "W"
                grid[br + 1][bc + 1] = "W"
            else:
                grid[br + 1][bc + 1] = "B"
                grid[br][bc + 1] = "W"
                grid[br + 1][bc] = "W"
    shift_r = (variant // 4) % 120
    shift_c = ((variant // 4) * 3) % 120
    grid[shift_r * 2][shift_c * 2] = "."
    grid[shift_r * 2][shift_c * 2 + 1] = "."
    grid[shift_r * 2 + 1][shift_c * 2] = "."
    grid[shift_r * 2 + 1][shift_c * 2 + 1] = "."
    return ["".join(row) for row in grid]


def build_mod3_grid(size, drop_pos=None):
    grid = [["B" if (r + c) % 3 == 0 else "W" for c in range(size)] for r in range(size)]
    if drop_pos is not None:
        grid[drop_pos[0]][drop_pos[1]] = "."
    return ["".join(row) for row in grid]


def make_random_block(rng, per_seed):
    count = min(per_seed, MAX_T)
    cases = []
    for idx in range(count):
        height = rng.randint(1, 10)
        width = rng.randint(1, 10)
        mode = idx % 5
        if mode == 0:
            rows = build_tilable_random(rng, height, width, attempts=height * width * 2)
        elif mode == 1:
            rows = build_tilable_random(rng, height, width, attempts=height * width * 2)
            grid = [list(row) for row in rows]
            mr = rng.randrange(height)
            mc = rng.randrange(width)
            grid[mr][mc] = rng.choice([ch for ch in "BW." if ch != grid[mr][mc]])
            if any(ch != "." for row in grid for ch in row):
                rows = ["".join(row) for row in grid]
        elif mode == 2:
            rows = build_tilable_random(rng, max(2, height), max(2, width), attempts=height * width * 4)
        else:
            while True:
                p_b = rng.uniform(0.15, 0.45)
                p_w = rng.uniform(0.30, 0.70)
                rows = []
                non_empty = False
                for _ in range(height):
                    line = []
                    for _ in range(width):
                        pick = rng.random()
                        if pick < p_b:
                            line.append("B")
                            non_empty = True
                        elif pick < p_b + p_w:
                            line.append("W")
                            non_empty = True
                        else:
                            line.append(".")
                    rows.append("".join(line))
                if non_empty:
                    break
        cases.append(rows)
    return format_cases(cases)


def make_exhaustive():
    all_2x2 = []
    alphabet = ".BW"
    for mask in range(1, 81):
        val = mask
        cells = []
        for _ in range(4):
            cells.append(alphabet[val % 3])
            val //= 3
        all_2x2.append([cells[0] + cells[1], cells[2] + cells[3]])
    one_b_two_w = []
    for b_pos in range(9):
        for w1 in range(9):
            if w1 == b_pos:
                continue
            for w2 in range(w1 + 1, 9):
                if w2 == b_pos:
                    continue
                if len(one_b_two_w) >= MAX_T:
                    break
                cells = ["."] * 9
                cells[b_pos] = "B"
                cells[w1] = "W"
                cells[w2] = "W"
                one_b_two_w.append(["".join(cells[0:3]), "".join(cells[3:6]), "".join(cells[6:9])])
    return [
        ("all_2x2", format_cases(all_2x2)),
        ("sample_3x3_triples", format_cases(one_b_two_w)),
    ]


def main():
    check_oracle_asserts()
    suite = Suite(
        "NWERC11D",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )
    suite.sample(SAMPLE)

    suite.add("02_tiny", "single_b", format_cases([["B"]]))
    suite.add("02_tiny", "single_w", format_cases([["W"]]))
    suite.add("02_tiny", "two_by_two_yes", format_cases([["BW", "W."], ["WB", ".W"], ["W.", "BW"], [".W", "WB"]]))
    suite.add("02_tiny", "two_by_two_no", format_cases([["BW", ".W"], ["BB", "WW"], ["WW", "WW"], ["BB", "BB"]]))
    suite.add("02_tiny", "one_d_shapes", format_cases([["BW"], ["WB"], ["B"], ["B", "W"], ["W", "B"], ["BWW"], ["WBW"]]))

    corner_yes = []
    for cr, cc, dr, dc in (
        (0, 0, 1, 1),
        (0, MAX_DIM - 1, 1, -1),
        (MAX_DIM - 1, 0, -1, 1),
        (MAX_DIM - 1, MAX_DIM - 1, -1, -1),
    ):
        grid = [["."] * MAX_DIM for _ in range(MAX_DIM)]
        grid[cr][cc] = "B"
        grid[cr + dr][cc] = "W"
        grid[cr][cc + dc] = "W"
        corner_yes.append(["".join(row) for row in grid])
    suite.add("03_boundary", "extremes", format_cases([
        ["B" + "W" * (MAX_DIM - 1)],
        ["B"] + ["W"] * (MAX_DIM - 1),
        ["BW" * 250, "W." * 250],
        ["BW", "W."] * 250,
    ] + corner_yes))

    suite.add("04_structured", "patterns", format_cases([
        build_mod3_grid(6),
        build_mod3_grid(6, drop_pos=(0, 1)),
        build_mod3_grid(9, drop_pos=(0, 1)),
        ["BWW" * 4 if r % 2 == 0 else "WWB" * 4 for r in range(8)],
        ["BW" * 5],
        ["".join("B" if (r + c) % 2 == 0 else "W" for c in range(10)) for r in range(10)],
        build_big_ring(12),
        build_chain_grid(40),
        build_chain_grid(40)[:-1] + ["." * 121],
    ]))

    trap_cycle = [
        ".WW.",
        "WBBW",
        "WBBW",
        ".WW.",
    ]
    disconnected_bad = [
        "BWW.WWW",
        "W.B.B.W",
        "WW..BWW",
    ]
    suite.add("05_adversarial", "hard_shapes", format_cases([
        trap_cycle,
        build_big_ring(100),
        build_big_ring(102),
        build_big_ring(50)[:-1] + ["W" + "." * 49],
        build_chain_grid(120),
        disconnected_bad,
        [
            ".W.W.",
            "WBWBW",
            ".W.W.",
            "WBWBW",
            ".W.W.",
        ],
        [
            "BWWB",
            "WW.W",
            "W.WW",
            "BWWB",
        ],
        [
            ".W..",
            "WBW.",
            ".WWB",
            "..W.",
        ],
        build_snake_500(break_end=False),
        build_snake_500(break_end=True),
    ]))

    suite.random_cases(make_random_block, seeds=40, per_seed=60)

    for label, text in make_exhaustive():
        suite.add("07_exhaustive", label, text)

    max_in_cases = []
    for idx in range(92):
        if idx < 12:
            max_in_cases.append(build_dense_tiled_2x3(idx))
        elif idx < 20:
            max_in_cases.append(build_2x2_block_grid(idx))
        else:
            max_in_cases.append(build_sparse_max(idx))
    suite.add("08_max_input", "ninety_two_500x500", format_cases(max_in_cases))

    max_out_cases = []
    for idx in range(MAX_T):
        k = idx % 4
        if k == 0:
            max_out_cases.append(["BW", "W."])
        elif k == 1:
            max_out_cases.append(["WB", ".W"])
        elif k == 2:
            max_out_cases.append(["W.", "BW"])
        else:
            max_out_cases.append([".W", "WB"])
    suite.add("09_max_output", "hundred_yes", format_cases(max_out_cases))

    fmt_cases = parse_cases(SAMPLE)
    suite.add("10_format", "blank_lines_and_spaces", format_cases(fmt_cases, between="\n\n", indent="  "), raw=True)
    suite.add("10_format", "crlf", format_cases(fmt_cases, eol="\r\n", between="\r\n"), raw=True)

    suite.add("11_state", "alternating_sizes", format_cases([
        build_dense_tiled_2x3(0),
        ["B"],
        build_dense_tiled_2x3(1),
        ["W"],
        build_big_ring(120),
        ["BW", ".W"],
        ["BW", "W."],
        build_mod3_grid(50, drop_pos=(0, 1)),
        ["BWW", "WWB"],
    ]))

    suite.add("12_numeric", "count_extremes", format_cases([
        ["B" * MAX_DIM for _ in range(MAX_DIM)],
        ["W" * MAX_DIM for _ in range(MAX_DIM)],
        build_dense_tiled_2x3(2),
        build_mod3_grid(MAX_DIM, drop_pos=(0, 1)),
    ]))

    long_run_cases = [build_dense_tiled_2x3(i) for i in range(15)] + [build_2x2_block_grid(i) for i in range(15)]
    suite.add("13_long_run", "thirty_dense_500x500", format_cases(long_run_cases))

    extreme_cases = []
    for idx in range(MAX_T):
        if idx < 20:
            extreme_cases.append(build_dense_tiled_2x3(idx))
        else:
            extreme_cases.append(build_2x2_block_grid(idx))
    suite.add("14_extreme", "hundred_dense_500x500_yes", format_cases(extreme_cases))

    env_cases = parse_cases(SAMPLE)
    suite.add("15_envelope", "no_trailing_nl", format_cases(env_cases, trailing_nl=False), raw=True)
    env_zeros = "002\n003\t004\nBWW.\nWWBW\n..WB\n\n003   003\nW..\nBW.\nWBW\n"
    suite.add("15_envelope", "leading_zeros_and_tabs", env_zeros, raw=True)
    env_crlf = "2\r\n3 4   \r\nBWW.  \r\nWWBW\t\r\n..WB\r\n  \r\n3 3\r\nW..\r\nBW.\r\nWBW\r\n"
    suite.add("15_envelope", "crlf_trailing_spaces", env_crlf, raw=True)

    suite.add("16_recursion", "deep_snake_chain", format_cases([
        build_snake_500(break_end=False),
        build_snake_500(break_end=True),
    ]))

    suite.add("17_memory", "max_density_grids", format_cases([
        build_dense_tiled_2x3(0),
        build_dense_tiled_2x3(3),
    ]))

    suite.skip(
        "18_precision",
        "The statement uses only discrete B, W, and dot grid cells with exact YES or NO output and no floating-point numbers.",
    )
    suite.skip(
        "19_collision",
        "Grid coordinates are bounded by 500 by 500 and index directly into flat arrays without hash tables or string keys.",
    )

    greedy_trap = [
        "WWWW",
        "WBBW",
        "WWWW",
        "BWW.",
        "WWBW",
        "..WB",
    ]
    greedy_trap_two = [
        ".WW.",
        "WBBW",
        "WWWW",
        "B..B",
        "W..W",
    ]
    suite.add("20_heuristic_trap", "greedy_order_traps", format_cases([
        greedy_trap,
        greedy_trap_two,
        [
            "BWWB",
            "WBBW",
            "WWWW",
        ],
    ]))

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, "
        f"level={report['suite_level']}, "
        f"seeds={report['random_seed_count']}, "
        f"max_in={report['max_input_bytes']}B, "
        f"max_out={report['max_output_bytes']}B, "
        f"total={report['total_input_bytes'] + report['total_output_bytes']}B"
    )


if __name__ == "__main__":
    main()
