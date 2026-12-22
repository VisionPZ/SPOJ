import re
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_INPUT_BYTES = 3 + 10 * (10 + 1000 * 1001)
MAX_OUTPUT_BYTES = 10 * 4
WHITE_RUN_RE = re.compile(rb"W+")


def parse_cases(text):
    tokens = text.split()
    if not tokens:
        return []
    pos = 0
    test_count = int(tokens[pos])
    pos += 1
    cases = []
    for _ in range(test_count):
        rows = int(tokens[pos])
        cols = int(tokens[pos + 1])
        pos += 2
        grid = tokens[pos:pos + rows]
        pos += rows
        cases.append((rows, cols, grid))
    return cases


def brute_force_grid(rows, cols, grid):
    if rows <= 2 or cols <= 2:
        return True
    base = [list(line) for line in grid]
    for ray_row in range(rows):
        for ray_col in range(cols):
            board = [line[:] for line in base]
            for col in range(cols):
                board[ray_row][col] = "W"
            for row in range(rows):
                board[row][ray_col] = "W"
            seen = [[False] * cols for _ in range(rows)]
            queue = deque()
            for col in range(cols):
                if board[0][col] == "W" and not seen[0][col]:
                    seen[0][col] = True
                    queue.append((0, col))
                if board[rows - 1][col] == "W" and not seen[rows - 1][col]:
                    seen[rows - 1][col] = True
                    queue.append((rows - 1, col))
            for row in range(1, rows - 1):
                if board[row][0] == "W" and not seen[row][0]:
                    seen[row][0] = True
                    queue.append((row, 0))
                if board[row][cols - 1] == "W" and not seen[row][cols - 1]:
                    seen[row][cols - 1] = True
                    queue.append((row, cols - 1))
            while queue:
                cur_row, cur_col = queue.popleft()
                if cur_row > 0 and board[cur_row - 1][cur_col] == "W" and not seen[cur_row - 1][cur_col]:
                    seen[cur_row - 1][cur_col] = True
                    queue.append((cur_row - 1, cur_col))
                if cur_row + 1 < rows and board[cur_row + 1][cur_col] == "W" and not seen[cur_row + 1][cur_col]:
                    seen[cur_row + 1][cur_col] = True
                    queue.append((cur_row + 1, cur_col))
                if cur_col > 0 and board[cur_row][cur_col - 1] == "W" and not seen[cur_row][cur_col - 1]:
                    seen[cur_row][cur_col - 1] = True
                    queue.append((cur_row, cur_col - 1))
                if cur_col + 1 < cols and board[cur_row][cur_col + 1] == "W" and not seen[cur_row][cur_col + 1]:
                    seen[cur_row][cur_col + 1] = True
                    queue.append((cur_row, cur_col + 1))
            all_safe = True
            for row in range(rows):
                for col in range(cols):
                    if board[row][col] == "W" and not seen[row][col]:
                        all_safe = False
                        break
                if not all_safe:
                    break
            if all_safe:
                return True
    return False


def run_dsu_column_sweep(rows, cols, grid):
    if rows <= 2 or cols <= 2:
        return True
    parent = []
    min_r = []
    max_r = []
    min_c = []
    max_c = []
    border = []

    def find(node):
        root = node
        while parent[root] != root:
            root = parent[root]
        while parent[node] != root:
            nxt = parent[node]
            parent[node] = root
            node = nxt
        return root

    def union(first, second):
        ra = find(first)
        rb = find(second)
        if ra == rb:
            return
        if ra > rb:
            ra, rb = rb, ra
        parent[rb] = ra
        if min_r[rb] < min_r[ra]:
            min_r[ra] = min_r[rb]
        if max_r[rb] > max_r[ra]:
            max_r[ra] = max_r[rb]
        if min_c[rb] < min_c[ra]:
            min_c[ra] = min_c[rb]
        if max_c[rb] > max_c[ra]:
            max_c[ra] = max_c[rb]
        if border[rb]:
            border[ra] = True

    prev_runs = []
    finditer = WHITE_RUN_RE.finditer
    for row_idx in range(rows):
        row_bytes = grid[row_idx].encode("ascii")
        curr_runs = []
        is_row_edge = row_idx == 0 or row_idx == rows - 1
        p_idx = 0
        prev_len = len(prev_runs)
        for match in finditer(row_bytes):
            c_start = match.start()
            c_end = match.end() - 1
            node_id = len(parent)
            parent.append(node_id)
            min_r.append(row_idx)
            max_r.append(row_idx)
            min_c.append(c_start)
            max_c.append(c_end)
            border.append(is_row_edge or c_start == 0 or c_end == cols - 1)
            while p_idx < prev_len and prev_runs[p_idx][2] < c_start:
                p_idx += 1
            q_idx = p_idx
            while q_idx < prev_len and prev_runs[q_idx][1] <= c_end:
                union(node_id, prev_runs[q_idx][0])
                q_idx += 1
            curr_runs.append((node_id, c_start, c_end))
        prev_runs = curr_runs

    trapped = []
    for node_id in range(len(parent)):
        if parent[node_id] == node_id and not border[node_id]:
            trapped.append((
                min_c[node_id] - 1,
                max_c[node_id] + 1,
                min_r[node_id] - 1,
                max_r[node_id] + 1,
            ))
    if not trapped:
        return True

    by_end = sorted(trapped, key=lambda item: item[1])
    by_start = sorted(trapped, key=lambda item: item[0], reverse=True)
    comp_count = len(trapped)

    pref_lo = [0] * cols
    pref_hi = [rows - 1] * cols
    cur_lo = 0
    cur_hi = rows - 1
    idx = 0
    for col_idx in range(cols):
        while idx < comp_count and by_end[idx][1] < col_idx:
            _, _, r_lo, r_hi = by_end[idx]
            if r_lo > cur_lo:
                cur_lo = r_lo
            if r_hi < cur_hi:
                cur_hi = r_hi
            idx += 1
        pref_lo[col_idx] = cur_lo
        pref_hi[col_idx] = cur_hi

    cur_lo = 0
    cur_hi = rows - 1
    idx = 0
    for col_idx in range(cols - 1, -1, -1):
        while idx < comp_count and by_start[idx][0] > col_idx:
            _, _, r_lo, r_hi = by_start[idx]
            if r_lo > cur_lo:
                cur_lo = r_lo
            if r_hi < cur_hi:
                cur_hi = r_hi
            idx += 1
        need_lo = pref_lo[col_idx] if pref_lo[col_idx] > cur_lo else cur_lo
        need_hi = pref_hi[col_idx] if pref_hi[col_idx] < cur_hi else cur_hi
        if need_lo <= need_hi:
            return True
    return False


def oracle(text):
    out_lines = []
    for rows, cols, grid in parse_cases(text):
        if rows * cols <= 400:
            ok = brute_force_grid(rows, cols, grid)
        else:
            ok = run_dsu_column_sweep(rows, cols, grid)
        out_lines.append("YES" if ok else "NO")
    return "\n".join(out_lines) + "\n"


def format_cases(cases):
    parts = [str(len(cases))]
    for grid in cases:
        rows = len(grid)
        cols = len(grid[0])
        parts.append(f"{rows} {cols}")
        parts.extend(grid)
    return "\n".join(parts) + "\n"


def blank_grid(rows, cols, ch="B"):
    line = ch * cols
    return [line] * rows


def grid_from_points(rows, cols, points, base="B", mark="W"):
    board = [list(base * cols) for _ in range(rows)]
    for r, c in points:
        if 0 <= r < rows and 0 <= c < cols:
            board[r][c] = mark
    return ["".join(row) for row in board]


def checkerboard_grid(rows, cols, offset=0, clear_border=False):
    if cols % 2 == 0:
        row_a = ("BW" * (cols // 2))
        row_b = ("WB" * (cols // 2))
    else:
        row_a = ("BW" * ((cols + 1) // 2))[:cols]
        row_b = ("WB" * ((cols + 1) // 2))[:cols]
    if offset & 1:
        row_a, row_b = row_b, row_a
    if clear_border:
        border_row = "B" * cols
        mid_a = "B" + row_a[1:-1] + "B" if cols >= 2 else border_row
        mid_b = "B" + row_b[1:-1] + "B" if cols >= 2 else border_row
        lines = [border_row]
        for r in range(1, rows - 1):
            lines.append(mid_a if (r & 1) == 0 else mid_b)
        if rows >= 2:
            lines.append(border_row)
        return lines
    return [row_a if (r & 1) == 0 else row_b for r in range(rows)]


def concentric_rings_grid(rows, cols, start_white=False):
    lines = []
    for r in range(rows):
        row = []
        r_dist = r if r < rows - 1 - r else rows - 1 - r
        for c in range(cols):
            c_dist = c if c < cols - 1 - c else cols - 1 - c
            layer = r_dist if r_dist < c_dist else c_dist
            is_white = ((layer & 1) == 0) if start_white else ((layer & 1) == 1)
            row.append("W" if is_white else "B")
        lines.append("".join(row))
    return lines


def spiral_grid(rows, cols, touch_border=False):
    board = [bytearray(b"B" * cols) for _ in range(rows)]
    top = 0 if touch_border else 1
    bottom = rows - 1 if touch_border else rows - 2
    left = 0 if touch_border else 1
    right = cols - 1 if touch_border else cols - 2
    while top <= bottom and left <= right:
        for c in range(left, right + 1):
            board[top][c] = ord("W")
        for r in range(top, bottom + 1):
            board[r][right] = ord("W")
        if bottom - top >= 2:
            for c in range(right, left - 1, -1):
                board[bottom][c] = ord("W")
        if right - left >= 2 and bottom - top >= 2:
            for r in range(bottom, top + 1, -1):
                board[r][left] = ord("W")
        if bottom - top >= 4 and right - left >= 4:
            board[top + 2][left + 1] = ord("W")
        top += 2
        bottom -= 2
        left += 2
        right -= 2
    return [row.decode("ascii") for row in board]


def vertical_comb_grid(rows, cols, inner_only=True):
    board = [bytearray(b"B" * cols) for _ in range(rows)]
    r_start = 1 if inner_only else 0
    r_end = rows - 2 if inner_only else rows - 1
    c_start = 1 if inner_only else 0
    c_end = cols - 2 if inner_only else cols - 1
    if r_start <= r_end and c_start <= c_end:
        for c in range(c_start, c_end + 1):
            board[r_start][c] = ord("W")
        for c in range(c_start, c_end + 1, 2):
            for r in range(r_start, r_end + 1):
                board[r][c] = ord("W")
    return [row.decode("ascii") for row in board]


def horizontal_comb_grid(rows, cols, inner_only=True):
    board = [bytearray(b"B" * cols) for _ in range(rows)]
    r_start = 1 if inner_only else 0
    r_end = rows - 2 if inner_only else rows - 1
    c_start = 1 if inner_only else 0
    c_end = cols - 2 if inner_only else cols - 1
    if r_start <= r_end and c_start <= c_end:
        for r in range(r_start, r_end + 1):
            board[r][c_start] = ord("W")
        for r in range(r_start, r_end + 1, 2):
            for c in range(c_start, c_end + 1):
                board[r][c] = ord("W")
    return [row.decode("ascii") for row in board]


def stripe_grid(rows, cols, vertical=True, period=2, phase=0):
    if vertical:
        line = "".join("W" if ((c + phase) % period == 0) else "B" for c in range(cols))
        return [line] * rows
    row_w = "W" * cols
    row_b = "B" * cols
    return [row_w if ((r + phase) % period == 0) else row_b for r in range(rows)]


def diagonal_grid(rows, cols, period=3, phase=0):
    lines = []
    for r in range(rows):
        lines.append("".join("W" if ((r + c + phase) % period == 0) else "B" for c in range(cols)))
    return lines


def solid_interior_grid(rows, cols, pad=1):
    lines = []
    for r in range(rows):
        if r < pad or r >= rows - pad:
            lines.append("B" * cols)
        else:
            inner = max(0, cols - 2 * pad)
            side = (cols - inner) // 2
            lines.append("B" * side + "W" * inner + "B" * (cols - side - inner))
    return lines


def u_shape_with_island(rows, cols):
    board = [bytearray(b"B" * cols) for _ in range(rows)]
    for r in range(1, rows - 1):
        board[r][1] = ord("W")
        board[r][cols - 2] = ord("W")
    for c in range(1, cols - 1):
        board[rows - 2][c] = ord("W")
    board[rows // 2][cols // 2] = ord("W")
    return [row.decode("ascii") for row in board]


def four_corners_trap(rows, cols, r1=1, r2=None, c1=1, c2=None):
    if r2 is None:
        r2 = rows - 2
    if c2 is None:
        c2 = cols - 2
    return grid_from_points(rows, cols, [(r1, c1), (r1, c2), (r2, c1), (r2, c2)])


def cross_plus_checkerboard(rows, cols, ray_row, ray_col):
    lines = checkerboard_grid(rows, cols, offset=0, clear_border=True)
    board = [bytearray(line.encode("ascii")) for line in lines]
    r_lo = max(1, ray_row - 1)
    r_hi = min(rows - 2, ray_row + 1)
    c_lo = max(1, ray_col - 1)
    c_hi = min(cols - 2, ray_col + 1)
    for r in range(1, rows - 1):
        for c in range(1, cols - 1):
            if not (r_lo <= r <= r_hi or c_lo <= c <= c_hi):
                board[r][c] = ord("B")
    return [row.decode("ascii") for row in board]


def verify_oracle_consistency():
    checks = [
        (["BBB", "BWB", "BBB"], True),
        (four_corners_trap(5, 5), True),
        (four_corners_trap(6, 6), False),
        (grid_from_points(7, 7, [(1, 1), (1, 4), (3, 1), (3, 4)]), True),
        (grid_from_points(7, 7, [(1, 1), (1, 4), (4, 1), (4, 4)]), False),
        (u_shape_with_island(9, 9), True),
        (grid_from_points(8, 8, [(1, 1), (1, 5), (5, 1)]), True),
        (grid_from_points(8, 8, [(2, 2), (2, 5), (5, 2), (5, 5)]), False),
    ]
    for grid, expected in checks:
        rows = len(grid)
        cols = len(grid[0])
        bf = brute_force_grid(rows, cols, grid)
        dsu = run_dsu_column_sweep(rows, cols, grid)
        assert bf == expected, f"brute force mismatch for {rows}x{cols}: got {bf}, want {expected}"
        assert dsu == expected, f"dsu mismatch for {rows}x{cols}: got {dsu}, want {expected}"
    assert oracle("1\n3 3\nBBB\nBWB\nBBB\n") == "YES\n"


def make_random_block(rng, per_seed):
    test_count = 10
    cases = []
    for idx in range(test_count):
        mode = idx % 5
        if mode == 0:
            rows = rng.randint(6, 18)
            cols = rng.randint(6, 18)
            density = rng.uniform(0.05, 0.45)
        elif mode == 1:
            rows = rng.randint(1, 40)
            cols = rng.randint(1, 40)
            density = rng.uniform(0.25, 0.75)
        elif mode == 2:
            rows = rng.randint(6, 14)
            cols = rng.randint(6, 14)
            points = []
            for _ in range(rng.randint(3, 8)):
                points.append((rng.randint(1, rows - 2), rng.randint(1, cols - 2)))
            cases.append(grid_from_points(rows, cols, points))
            continue
        elif mode == 3:
            rows = rng.randint(6, 10)
            cols = rng.randint(6, 10)
            density = rng.uniform(0.05, 0.30)
            grid = [
                "".join("W" if (0 < r < rows - 1 and 0 < c < cols - 1 and rng.random() < density) else "B"
                        for c in range(cols))
                for r in range(rows)
            ]
            cases.append(grid)
            continue
        else:
            rows = rng.randint(1, 12)
            cols = rng.randint(18, 45)
            if rng.random() < 0.5:
                rows, cols = cols, rows
            density = rng.uniform(0.05, 0.90)
        grid = [
            "".join("W" if rng.random() < density else "B" for _ in range(cols))
            for _ in range(rows)
        ]
        cases.append(grid)
    _ = per_seed
    return format_cases(cases)


def mask_to_grid(rows, cols, mask):
    lines = []
    bit = 0
    for _ in range(rows):
        row = []
        for _ in range(cols):
            row.append("W" if ((mask >> bit) & 1) else "B")
            bit += 1
        lines.append("".join(row))
    return lines


def make_exhaustive_cases():
    out = []
    small_grids = []
    for rows, cols in ((1, 1), (1, 2), (2, 1), (2, 2)):
        for mask in range(1 << (rows * cols)):
            small_grids.append(mask_to_grid(rows, cols, mask))
    for i in range(0, len(small_grids), 10):
        out.append((f"small_{i // 10:02d}", format_cases(small_grids[i:i + 10])))

    grids_3x3 = [mask_to_grid(3, 3, mask) for mask in range(1 << 9)]
    for i in range(0, len(grids_3x3), 10):
        out.append((f"g3x3_{i // 10:02d}", format_cases(grids_3x3[i:i + 10])))

    corners = [(1, 1), (1, 4), (4, 1), (4, 4)]
    corner_grids = []
    for mask in range(16):
        pts = [corners[b] for b in range(4) if (mask >> b) & 1]
        corner_grids.append(grid_from_points(6, 6, pts))
    out.append(("corners_6x6_a", format_cases(corner_grids[:8])))
    out.append(("corners_6x6_b", format_cases(corner_grids[8:])))
    return out


def main():
    verify_oracle_consistency()
    suite = Suite(
        "MCIRCLE",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("1\n3 3\nBBB\nBWB\nBBB\n")

    suite.add("02_tiny", "min_1x1_B", format_cases([["B"]]))
    suite.add("02_tiny", "min_1x1_W", format_cases([["W"]]))
    suite.add("02_tiny", "dims_1x2_2x1_2x2", format_cases([
        ["BW"], ["B", "W"], ["BW", "WB"], ["BB", "BB"], ["WW", "WW"],
    ]))
    suite.add("02_tiny", "small_3x3_5x5_6x6", format_cases([
        blank_grid(3, 3, "B"),
        blank_grid(3, 3, "W"),
        four_corners_trap(5, 5),
        four_corners_trap(6, 6),
        grid_from_points(6, 6, [(1, 1), (1, 4), (4, 1)]),
    ]))

    suite.add("03_boundary", "thin_strips_1000", format_cases([
        blank_grid(1, 1000, "B"),
        blank_grid(1, 1000, "W"),
        blank_grid(1000, 1, "B"),
        blank_grid(1000, 1, "W"),
        blank_grid(2, 1000, "W"),
        blank_grid(1000, 2, "B"),
    ]))
    suite.add("03_boundary", "five_vs_six_1000", format_cases([
        four_corners_trap(5, 1000),
        four_corners_trap(6, 1000),
        four_corners_trap(1000, 5),
        four_corners_trap(1000, 6),
    ]))

    suite.add("04_structured", "uniform_and_checker", format_cases([
        blank_grid(25, 25, "B"),
        blank_grid(25, 25, "W"),
        checkerboard_grid(25, 25, offset=0, clear_border=False),
        checkerboard_grid(25, 25, offset=1, clear_border=False),
        checkerboard_grid(25, 25, offset=0, clear_border=True),
        checkerboard_grid(26, 26, offset=1, clear_border=True),
    ]))
    suite.add("04_structured", "rings_stripes_shapes", format_cases([
        concentric_rings_grid(21, 21, start_white=False),
        concentric_rings_grid(21, 21, start_white=True),
        stripe_grid(20, 20, vertical=True, period=2, phase=0),
        stripe_grid(20, 20, vertical=False, period=2, phase=1),
        diagonal_grid(20, 20, period=3, phase=0),
        solid_interior_grid(20, 20, pad=1),
        solid_interior_grid(20, 20, pad=3),
        u_shape_with_island(15, 15),
        vertical_comb_grid(19, 19, inner_only=True),
        horizontal_comb_grid(19, 19, inner_only=False),
    ]))

    suite.add("05_adversarial", "checker_1000_interior", format_cases([
        checkerboard_grid(1000, 1000, offset=0, clear_border=True),
    ]))
    suite.add("05_adversarial", "spiral_1000_interior", format_cases([
        spiral_grid(1000, 1000, touch_border=False),
    ]))
    suite.add("05_adversarial", "spiral_1000_border", format_cases([
        spiral_grid(1000, 1000, touch_border=True),
    ]))
    suite.add("05_adversarial", "tight_transitions", format_cases([
        grid_from_points(7, 7, [(1, 1), (1, 4), (3, 1), (3, 4)]),
        grid_from_points(7, 7, [(1, 1), (1, 4), (4, 1), (4, 4)]),
        grid_from_points(8, 8, [(1, 1), (1, 6), (4, 1), (4, 6)]),
        grid_from_points(9, 9, [(1, 1), (1, 7), (4, 1), (4, 7), (7, 4)]),
        four_corners_trap(6, 6),
        solid_interior_grid(1000, 1000, pad=1),
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(make_exhaustive_cases)

    max_input_cases = [
        checkerboard_grid(1000, 1000, offset=0, clear_border=True),
        spiral_grid(1000, 1000, touch_border=False),
        four_corners_trap(1000, 1000),
        solid_interior_grid(1000, 1000, pad=1),
        stripe_grid(1000, 1000, vertical=True, period=2, phase=1),
        stripe_grid(1000, 1000, vertical=False, period=2, phase=1),
        concentric_rings_grid(1000, 1000, start_white=False),
        u_shape_with_island(1000, 1000),
        vertical_comb_grid(1000, 1000, inner_only=True),
        blank_grid(1000, 1000, "B"),
    ]
    suite.add("08_max_input", "ten_1000x1000", format_cases(max_input_cases))

    max_output_cases = [
        blank_grid(1, 1, "B"),
        blank_grid(2, 2, "W"),
        grid_from_points(3, 3, [(1, 1)]),
        four_corners_trap(5, 5),
        grid_from_points(7, 7, [(1, 1), (1, 4), (3, 1), (3, 4)]),
        u_shape_with_island(11, 11),
        spiral_grid(15, 15, touch_border=False),
        solid_interior_grid(20, 20, pad=2),
        cross_plus_checkerboard(30, 30, 15, 15),
        concentric_rings_grid(25, 25, start_white=True),
    ]
    suite.add("09_max_output", "ten_yes", format_cases(max_output_cases))

    fmt_text = (
        "  3  \n\n"
        "  6   6  \n"
        " BBBBBB \n"
        " BWBBWB \n"
        " BBBBBB \n"
        " BBBBBB \n"
        " BWBBWB \n"
        " BBBBBB \n\n"
        "3 3\n"
        "BBB\n"
        "BWB\n"
        "BBB\n\n"
        "  1   1\n"
        "  W  \n"
    )
    suite.add("10_format", "blank_lines_and_spaces", fmt_text)

    state_cases = [
        four_corners_trap(6, 6),
        four_corners_trap(6, 6),
        grid_from_points(3, 3, [(1, 1)]),
        four_corners_trap(7, 7),
        blank_grid(1, 1, "W"),
        blank_grid(10, 10, "B"),
        four_corners_trap(6, 6),
        blank_grid(10, 10, "W"),
        solid_interior_grid(20, 20, pad=1),
        four_corners_trap(6, 6),
    ]
    suite.add("11_state", "mixed_and_repeated", format_cases(state_cases))

    numeric_cases = [
        blank_grid(1, 1, "B"),
        blank_grid(1, 1, "W"),
        four_corners_trap(5, 5),
        four_corners_trap(6, 6),
        grid_from_points(1000, 1000, [(1, 1), (1, 998), (998, 1), (998, 998)]),
        grid_from_points(1000, 1000, [(1, 1), (1, 4), (4, 1), (4, 4)]),
        grid_from_points(1000, 1000, [(498, 498), (498, 501), (501, 498), (501, 501)]),
        grid_from_points(1000, 1000, [(498, 498), (498, 500), (500, 498), (500, 500)]),
        grid_from_points(1000, 1000, [(1, 1), (998, 998)]),
        grid_from_points(1000, 1000, [(1, 998), (998, 1)]),
    ]
    suite.add("12_numeric", "index_edges_1000", format_cases(numeric_cases))

    long_run_cases = [
        checkerboard_grid(1000, 1000, offset=(i & 1), clear_border=True)
        for i in range(10)
    ]
    suite.add("13_long_run", "ten_checker_1000", format_cases(long_run_cases))

    extreme_cases = [
        cross_plus_checkerboard(1000, 1000, 500, 500),
        cross_plus_checkerboard(1000, 1000, 1, 1),
        cross_plus_checkerboard(1000, 1000, 998, 998),
        spiral_grid(1000, 1000, touch_border=False),
        spiral_grid(1000, 1000, touch_border=True),
        solid_interior_grid(1000, 1000, pad=1),
        vertical_comb_grid(1000, 1000, inner_only=True),
        horizontal_comb_grid(1000, 1000, inner_only=True),
        u_shape_with_island(1000, 1000),
        concentric_rings_grid(1000, 1000, start_white=False),
    ]
    suite.add("14_extreme", "max_all_yes_1000", format_cases(extreme_cases))

    no_nl = "2\n3 3\nBBB\nBWB\nBBB\n6 6\nBBBBBB\nBWBBWB\nBBBBBB\nBBBBBB\nBWBBWB\nBBBBBB"
    suite.add("15_envelope", "no_trailing_newline", no_nl, expected="YES\nNO\n", raw=True)

    crlf_body = (
        "3\r\n"
        "6 6\r\n"
        "BBBBBB\r\n"
        "BWBBWB\r\n"
        "BBBBBB\r\n"
        "BBBBBB\r\n"
        "BWBBWB\r\n"
        "BBBBBB\r\n"
        "3 3\r\n"
        "BBB\r\n"
        "BWB\r\n"
        "BBB\r\n"
        "5 5\r\n"
        "BBBBB\r\n"
        "BWBBW\r\n"
        "BBBBB\r\n"
        "WBBWB\r\n"
        "BBBBB\r\n"
    )
    suite.add("15_envelope", "crlf_lines", crlf_body, expected="NO\nYES\nYES\n", raw=True)

    envelope_mixed = (
        "  0003\t \r\n"
        "   \r\n"
        "0006\t0006   \r\n"
        "BBBBBB \t\r\n"
        "BWBBWB\r\n"
        "BBBBBB\r\n"
        "BBBBBB\r\n"
        "BWBBWB\r\n"
        "BBBBBB\r\n"
        "\t\r\n"
        "0001 0001\r\n"
        "B\r\n"
        "0003\t0003\n"
        "BBB\n"
        "BWB\n"
        "BBB"
    )
    suite.add("15_envelope", "leading_zeros_tabs_eof", envelope_mixed, expected="NO\nYES\nYES\n", raw=True)

    suite.add("16_recursion", "spiral_interior_1000", format_cases([
        spiral_grid(999, 1000, touch_border=False),
    ]))
    suite.add("16_recursion", "spiral_border_1000", format_cases([
        spiral_grid(1000, 999, touch_border=True),
    ]))

    memory_cases = [
        vertical_comb_grid(1000, 1000, inner_only=False) if (i & 1) == 0
        else horizontal_comb_grid(1000, 1000, inner_only=False)
        for i in range(10)
    ]
    suite.add("17_memory", "ten_dense_combs_1000", format_cases(memory_cases))

    suite.skip(
        "18_precision",
        "Grid characters B and W and cell coordinates are exact integers with no floating point, division, or rounding in the statement.",
    )
    suite.skip(
        "19_collision",
        "The solution indexes a fixed 2D byte array and integer row arrays directly without any hash table, map, or key hashing.",
    )

    trap_empty_row = grid_from_points(7, 7, [(1, 1), (3, 1), (1, 5), (3, 5)])
    trap_heavy_row = grid_from_points(12, 12,
        [(1, c) for c in range(1, 11)] + [(6, 1), (6, 9), (9, 1), (9, 9)]
    )
    trap_heavy_row_yes = grid_from_points(12, 12,
        [(1, c) for c in range(1, 11)] + [(6, 2), (6, 9), (8, 2), (8, 9)]
    )
    trap_count_bias = grid_from_points(12, 12,
        [(1, 1), (1, 3), (1, 5), (1, 7), (1, 9)] +
        [(3, 1), (5, 1), (7, 1), (9, 1)] +
        [(6, 6), (9, 9)]
    )
    trap_five_points = grid_from_points(11, 11,
        [(1, 1), (1, 9), (5, 1), (5, 9), (9, 5)]
    )
    trap_u_plus_dot = u_shape_with_island(13, 13)
    trap_adj_cross = grid_from_points(11, 11,
        [(2, 2), (2, 4), (4, 2), (4, 4), (8, 2), (8, 4)]
    )
    suite.add("20_heuristic_trap", "greedy_counterexamples", format_cases([
        trap_empty_row,
        trap_heavy_row,
        trap_heavy_row_yes,
        trap_count_bias,
        trap_five_points,
        trap_u_plus_dot,
        trap_adj_cross,
    ]))

    report = suite.write()
    print(f"wrote {report['case_count']} cases, total_in={report['total_input_bytes']}B, total_out={report['total_output_bytes']}B")


if __name__ == "__main__":
    main()
