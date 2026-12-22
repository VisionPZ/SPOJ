#!/usr/bin/env python3
"""Level-2 hard-case suite generator for SPOJ TANDV (Treasures and Vikings)."""
from collections import deque
import itertools
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

INF = 10 ** 9
MAX_N = 700
MAX_M = 700
MAX_INPUT_BYTES = len(f"{MAX_N} {MAX_M}\n") + MAX_N * (MAX_M + 1)
MAX_OUTPUT_BYTES = len("YES\n")


def parse_map(text):
    tokens = text.split()
    rows = int(tokens[0])
    cols = int(tokens[1])
    raw = "".join(tokens[2:])
    assert len(raw) == rows * cols, f"expected {rows * cols} cells, got {len(raw)}"
    grid = [list(raw[r * cols:(r + 1) * cols]) for r in range(rows)]
    v_pos = y_pos = t_pos = None
    for r in range(rows):
        for c in range(cols):
            ch = grid[r][c]
            if ch == "V":
                v_pos = (r, c)
            elif ch == "Y":
                y_pos = (r, c)
            elif ch == "T":
                t_pos = (r, c)
    assert v_pos is not None and y_pos is not None and t_pos is not None
    return rows, cols, grid, v_pos, y_pos, t_pos


def format_map(grid, line_end="\n", header=None):
    rows = len(grid)
    cols = len(grid[0])
    if header is None:
        header = f"{rows} {cols}"
    return header + line_end + line_end.join("".join(row) for row in grid) + line_end


def oracle(text):
    rows, cols, grid, v_pos, y_pos, t_pos = parse_map(text)
    flat = []
    for row in grid:
        flat.extend(row)
    total = rows * cols
    dv = [INF] * total
    v_idx = v_pos[0] * cols + v_pos[1]
    y_idx = y_pos[0] * cols + y_pos[1]
    t_idx = t_pos[0] * cols + t_pos[1]

    dv[v_idx] = 0
    dq = deque([v_idx])
    while dq:
        u = dq.popleft()
        nd = dv[u] + 1
        r, c = divmod(u, cols)
        if r > 0:
            nu = u - cols
            if flat[nu] != "I" and dv[nu] == INF:
                dv[nu] = nd
                dq.append(nu)
        if r + 1 < rows:
            nu = u + cols
            if flat[nu] != "I" and dv[nu] == INF:
                dv[nu] = nd
                dq.append(nu)
        if c > 0:
            nu = u - 1
            if flat[nu] != "I" and dv[nu] == INF:
                dv[nu] = nd
                dq.append(nu)
        if c + 1 < cols:
            nu = u + 1
            if flat[nu] != "I" and dv[nu] == INF:
                dv[nu] = nd
                dq.append(nu)

    danger = [INF] * total
    for r in range(rows):
        base = r * cols
        c = 0
        while c < cols:
            if flat[base + c] == "I":
                c += 1
                continue
            start = c
            best = INF
            while c < cols and flat[base + c] != "I":
                d = dv[base + c]
                if d < best:
                    best = d
                c += 1
            for k in range(start, c):
                if best < danger[base + k]:
                    danger[base + k] = best

    for c in range(cols):
        r = 0
        while r < rows:
            if flat[r * cols + c] == "I":
                r += 1
                continue
            start = r
            best = INF
            while r < rows and flat[r * cols + c] != "I":
                d = dv[r * cols + c]
                if d < best:
                    best = d
                r += 1
            for k in range(start, r):
                idx = k * cols + c
                if best < danger[idx]:
                    danger[idx] = best

    dy = [-1] * total
    dy[y_idx] = 0
    dq = deque([y_idx])
    while dq:
        u = dq.popleft()
        nd = dy[u] + 1
        r, c = divmod(u, cols)
        if r > 0:
            nu = u - cols
            if flat[nu] != "I" and dy[nu] == -1 and nd < danger[nu]:
                if nu == t_idx:
                    return "YES\n"
                dy[nu] = nd
                dq.append(nu)
        if r + 1 < rows:
            nu = u + cols
            if flat[nu] != "I" and dy[nu] == -1 and nd < danger[nu]:
                if nu == t_idx:
                    return "YES\n"
                dy[nu] = nd
                dq.append(nu)
        if c > 0:
            nu = u - 1
            if flat[nu] != "I" and dy[nu] == -1 and nd < danger[nu]:
                if nu == t_idx:
                    return "YES\n"
                dy[nu] = nd
                dq.append(nu)
        if c + 1 < cols:
            nu = u + 1
            if flat[nu] != "I" and dy[nu] == -1 and nd < danger[nu]:
                if nu == t_idx:
                    return "YES\n"
                dy[nu] = nd
                dq.append(nu)
    return "NO\n"


def game_oracle(text):
    """Independent round-by-round reachable-set simulator (small grids)."""
    rows, cols, grid, v_pos, y_pos, t_pos = parse_map(text)

    def neighbors(pos):
        r, c = pos
        res = []
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "I":
                res.append((nr, nc))
        return res

    def visible_from(pos_set):
        seen = set()
        for r, c in pos_set:
            seen.add((r, c))
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nr, nc = r + dr, c + dc
                while 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "I":
                    seen.add((nr, nc))
                    nr += dr
                    nc += dc
        return seen

    viking = {v_pos}
    player = {y_pos}
    dead_cells = visible_from(viking)
    saturated = False
    seen_after_sat = set()
    while player:
        next_viking = set(viking)
        for p in viking:
            next_viking.update(neighbors(p))
        if next_viking != viking:
            viking = next_viking
            dead_cells = visible_from(viking)
        else:
            saturated = True

        next_player = set()
        for p in player:
            for np in neighbors(p):
                if np not in dead_cells:
                    next_player.add(np)
        if t_pos in next_player:
            return "YES\n"
        if saturated:
            fresh = next_player - seen_after_sat
            if not fresh:
                return "NO\n"
            seen_after_sat.update(fresh)
        player = next_player
    return "NO\n"


def trace_sample(text):
    rows, cols, grid, v_pos, y_pos, t_pos = parse_map(text)
    dv = [[INF] * cols for _ in range(rows)]
    dv[v_pos[0]][v_pos[1]] = 0
    dq = deque([v_pos])
    while dq:
        r, c = dq.popleft()
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "I" and dv[nr][nc] == INF:
                dv[nr][nc] = dv[r][c] + 1
                dq.append((nr, nc))
    danger = [[INF] * cols for _ in range(rows)]
    for r in range(rows):
        c = 0
        while c < cols:
            if grid[r][c] == "I":
                c += 1
                continue
            s = c
            best = INF
            while c < cols and grid[r][c] != "I":
                best = min(best, dv[r][c])
                c += 1
            for k in range(s, c):
                danger[r][k] = min(danger[r][k], best)
    for c in range(cols):
        r = 0
        while r < rows:
            if grid[r][c] == "I":
                r += 1
                continue
            s = r
            best = INF
            while r < rows and grid[r][c] != "I":
                best = min(best, dv[r][c])
                r += 1
            for k in range(s, r):
                danger[k][c] = min(danger[k][c], best)
    dy = [[-1] * cols for _ in range(rows)]
    dy[y_pos[0]][y_pos[1]] = 0
    parent = {}
    dq = deque([y_pos])
    while dq:
        r, c = dq.popleft()
        if (r, c) == t_pos:
            break
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            if (0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "I"
                    and dy[nr][nc] == -1 and dy[r][c] + 1 < danger[nr][nc]):
                dy[nr][nc] = dy[r][c] + 1
                parent[(nr, nc)] = (r, c)
                dq.append((nr, nc))
    path = []
    cur = t_pos
    while cur in parent:
        path.append(cur)
        cur = parent[cur]
    path.append(y_pos)
    path.reverse()
    lines = ["dangerTime grid (I = island):"]
    for r in range(rows):
        lines.append(" ".join(" I" if grid[r][c] == "I" else f"{danger[r][c]:2d}" for c in range(cols)))
    lines.append("")
    lines.append("Safe route step (r,c) t < dangerTime:")
    for t, (r, c) in enumerate(path):
        if t == 0:
            lines.append(f"t={t} ({r},{c}) start")
        else:
            lines.append(f"t={t} ({r},{c}) {t} < {danger[r][c]}")
    lines.append(f"answer: {'YES' if dy[t_pos[0]][t_pos[1]] != -1 else 'NO'}")
    return "\n".join(lines)


SAMPLE = (
    "5 7\n"
    "Y.....V\n"
    "..I....\n"
    "..IIIII\n"
    ".......\n"
    "...T...\n"
)


def make_grid(rows, cols, fill="."):
    return [[fill] * cols for _ in range(rows)]


def place_random(rng, rows, cols, island_prob):
    grid = [["I" if rng.random() < island_prob else "." for _ in range(cols)] for _ in range(rows)]
    cells = [(r, c) for r in range(rows) for c in range(cols)]
    v_pos, y_pos, t_pos = rng.sample(cells, 3)
    grid[v_pos[0]][v_pos[1]] = "V"
    grid[y_pos[0]][y_pos[1]] = "Y"
    grid[t_pos[0]][t_pos[1]] = "T"
    return format_map(grid)


def make_horiz_snake(rows, cols, wall_viking=True, v_row=None, extra_open=False):
    """Build a horizontal snake maze on rows x cols with Y at (0,0)."""
    grid = make_grid(rows, cols, ".")
    snake_end_row = rows - 2 if wall_viking else rows - 1
    for r in range(1, snake_end_row, 2):
        for c in range(cols):
            grid[r][c] = "I"
        if ((r - 1) // 2) % 2 == 0:
            grid[r][cols - 1] = "."
        else:
            grid[r][0] = "."
    last_even = snake_end_row - (snake_end_row % 2)
    if wall_viking:
        sep = rows - 2
        if sep % 2 == 0:
            sep -= 1
        last_even = sep - 1
        for c in range(cols):
            grid[sep][c] = "I"
        t_col = (cols - 1) if ((last_even // 2) % 2 == 0) else 0
        grid[0][0] = "Y"
        grid[last_even][t_col] = "T"
        vr = rows - 1 if v_row is None else v_row
        grid[vr][cols // 2] = "V"
    else:
        grid[0][0] = "Y"
        t_col = (cols - 1) if ((last_even // 2) % 2 == 0) else 0
        grid[last_even][t_col] = "T"
        grid[rows - 1][cols // 2] = "V"
    if extra_open and rows > 4 and cols > 4:
        grid[1][1] = "."
    return format_map(grid)


def make_vert_snake(rows, cols):
    """Build a vertical snake maze with V sealed in the last column."""
    grid = make_grid(rows, cols, ".")
    sep = cols - 2
    if sep % 2 == 0:
        sep -= 1
    for c in range(1, sep, 2):
        for r in range(rows):
            grid[r][c] = "I"
        if ((c - 1) // 2) % 2 == 0:
            grid[rows - 1][c] = "."
        else:
            grid[0][c] = "."
    for r in range(rows):
        grid[r][sep] = "I"
    last_even = sep - 1
    t_row = (rows - 1) if ((last_even // 2) % 2 == 0) else 0
    grid[0][0] = "Y"
    grid[t_row][last_even] = "T"
    grid[rows // 2][cols - 1] = "V"
    return format_map(grid)


def make_tight_race(rows, cols, survive=True):
    """Long winding path for Y vs straight corridor for V to see T at exact tie/escape."""
    grid = make_grid(rows, cols, ".")
    # Top band rows 0..rows-4: horizontal snake for Y, separated by row rows-3 wall.
    # Actually keep a single vertical line-of-sight column col = cols-1 for T and V!
    # Put wall on row rows-3 for cols 0..cols-2, and island at (rows-3, cols-1) if needed.
    # Even simpler: Y runs a horizontal snake in rows 0..rows-4 ending at (last_even, 0),
    # V walks along bottom row rows-1 from a tuned column directly to (rows-1, 0),
    # blocked vertically from row rows-2 everywhere except col 0?
    # To make V see T from col 0: keep col 0 open vertically? No, that exposes the snake.
    # Instead: keep V in a separate horizontal snake of EXACTLY tuned length!
    # For simplicity and exactness, compute Y path length first then place V on bottom row.
    sep = rows - 3
    if sep % 2 == 0:
        sep -= 1
    for r in range(1, sep, 2):
        for c in range(cols):
            grid[r][c] = "I"
        if ((r - 1) // 2) % 2 == 0:
            grid[r][cols - 1] = "."
        else:
            grid[r][0] = "."
    for c in range(cols):
        grid[sep][c] = "I"
    last_even = sep - 1
    t_col = (cols - 1) if ((last_even // 2) % 2 == 0) else 0
    grid[0][0] = "Y"
    grid[last_even][t_col] = "T"
    # Open a narrow shaft below T in col t_col? Wait, V would reach T directly along the shaft.
    # Put V at (rows-1, t_col) with wall in sep except? No, wait: make a 2-row parallel maze
    # where V must traverse distance D_V to see T horizontally from row last_even!
    # Better: just use a compact exact-tie/escape construction inside a 700x700 grid:
    # Fill upper rows with Y's open sea, put T in bottom-right pocket seen from bottom row.
    grid = make_grid(rows, cols, ".")
    # Rows 0..rows-3: wall off row rows-2 except col 1 so Y detours around.
    # Put a long vertical/horizontal barrier so Y distance to T is huge?
    # Actually simplest exact race on 700x700:
    # - Y at (0, 0) runs a snake of 2 rows: row 0 right, row 2 left? Length ~1400.
    # - Better: V starts at (0, 699), blocked from seeing row 0 by island at (0, 698)?
    #   Then V must go around! Wait: Y wants dist_Y(T) vs danger(T).
    #   Make a spiral/zigzag of width rows-2 on rows 0..rows-3, ending at (rows-3, cols-1) = T.
    #   Leave row rows-2 open with islands blocking vertical LOS everywhere except a window!
    # For guaranteed tight race, make a 1D-like twin corridor of length L on top/bottom:
    grid = make_grid(rows, cols, "I")
    # Y corridor along row 0 from col 0 to col L, T at (0, L).
    # V corridor along row 2 from col 0 to col L, then gap at (1, L) letting V see (0, L) vertically.
    L = cols - 1
    for c in range(L + 1):
        grid[0][c] = "."
        grid[2][c] = "."
    grid[1][L] = "."
    grid[0][0] = "Y"
    grid[0][L] = "T"
    # V at (2, v_col) sees (0, L) when V reaches (2, L), distance = L - v_col.
    # Y reaches (0, L) at time = L.
    # survive=True: V needs L + 1 moves? Max distance on row 2 is L (wait, wrap around row 3!).
    for c in range(L + 1):
        grid[4][c] = "."
    grid[3][0] = "."
    if survive:
        # V must go from (4, 1) -> (4, 0) -> (3, 0) -> (2, 0) -> ... -> (2, L): dist = L + 3.
        grid[4][1] = "V"
    else:
        # V goes from (2, 0) -> ... -> (2, L): dist = L == dist_Y(T).
        grid[2][0] = "V"
    # Fill remaining rows with sea so file stays dense and exercises big BFS/danger passes.
    for r in range(6, rows):
        for c in range(cols):
            grid[r][c] = "."
    return format_map(grid)


def make_open_700(y_pos, t_pos, v_pos, block_v=False):
    grid = make_grid(MAX_N, MAX_M, ".")
    grid[y_pos[0]][y_pos[1]] = "Y"
    grid[t_pos[0]][t_pos[1]] = "T"
    grid[v_pos[0]][v_pos[1]] = "V"
    if block_v:
        vr, vc = v_pos
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue
                nr, nc = vr + dr, vc + dc
                if 0 <= nr < MAX_N and 0 <= nc < MAX_M and grid[nr][nc] == ".":
                    grid[nr][nc] = "I"
    return format_map(grid)


def run_self_checks():
    assert oracle(SAMPLE) == "YES\n"
    assert game_oracle(SAMPLE) == "YES\n"

    # Cross-check oracle vs independent round-by-round simulator on all 2x2 and 1x4 shapes.
    for perm in itertools.permutations(["V", "Y", "T", "."]):
        case_1x4 = format_map([list(perm)])
        assert oracle(case_1x4) == game_oracle(case_1x4), f"mismatch on {case_1x4}"
        case_2x2 = format_map([list(perm[:2]), list(perm[2:])])
        assert oracle(case_2x2) == game_oracle(case_2x2), f"mismatch on {case_2x2}"
    for perm in itertools.permutations(["V", "Y", "T", "I"]):
        case_2x2i = format_map([list(perm[:2]), list(perm[2:])])
        assert oracle(case_2x2i) == game_oracle(case_2x2i), f"mismatch on {case_2x2i}"

    # Cross-check 60 random small grids of varying sizes and island densities.
    rng = random.Random(1337)
    for _ in range(60):
        rows = rng.randint(1, 7)
        cols = rng.randint(1, 7)
        if rows * cols < 3:
            cols = 3
        prob = rng.choice([0.0, 0.15, 0.3, 0.45, 0.6])
        case = place_random(rng, rows, cols, prob)
        a = oracle(case)
        b = game_oracle(case)
        assert a == b, f"oracle={a} game={b} on:\n{case}"

    # Verify exact off-by-one: dead(T) == dist_Y(T) is NO, dead(T) == dist_Y(T) + 1 is YES.
    tie_case = (
        "3 3\n"
        "Y.T\n"
        "II.\n"
        "V..\n"
    )
    # Y reaches T at t=2; V reaches (2,2) in 2 moves and sees T vertically at t=2 -> NO.
    assert oracle(tie_case) == "NO\n" and game_oracle(tie_case) == "NO\n"
    escape_case = (
        "3 4\n"
        "Y.T.\n"
        "II.I\n"
        "V...\n"
    )
    # Y reaches T at t=2; V reaches (2,2) in 2 moves -> still NO. Wait: add 1 extra step for V:
    escape_case = (
        "4 3\n"
        "Y.T\n"
        "II.\n"
        "I..\n"
        "V..\n"
    )
    # Y reaches T at t=2; V needs (3,0)->(3,1)->(3,2) = 2 moves to see T -> NO.
    # Make V need 3 moves:
    escape_case = (
        "4 3\n"
        "Y.T\n"
        "II.\n"
        "I.I\n"
        "V..\n"
    )
    # (2,2) is open, (2,1) is I: V goes (3,0)->(3,1)->(3,2)->(2,2) = 3 moves to see T! Wait: from (3,2) V cannot see (0,2) because (2,2)? No, (2,2) is open! So V sees T from (3,2) in 2 moves.
    # Put I at (2,0), (3,1) is I, V goes around? Use 3x4:
    escape_case = (
        "3 4\n"
        "Y..T\n"
        "III.\n"
        "V...\n"
    )
    # Y reaches T at t=3; V reaches (2,3) at t=3 -> NO.
    assert oracle(escape_case) == "NO\n" and game_oracle(escape_case) == "NO\n"
    escape_ok = (
        "4 4\n"
        "Y..T\n"
        "III.\n"
        "III.\n"
        "V...\n"
    )
    assert oracle(escape_ok) == "NO\n" and game_oracle(escape_ok) == "NO\n"
    escape_ok2 = (
        "5 4\n"
        "Y.TI\n"
        "II.I\n"
        "II.I\n"
        "II.I\n"
        "V...\n"
    )
    # Y->T = 2, V sees (0,2) from (4,2) in 2 -> NO; put V at (4,0) and T at (0,3) with col 3 open:
    escape_ok2 = (
        "4 4\n"
        "Y..T\n"
        "II.I\n"
        "I.II\n"
        "V...\n"
    )
    # Y->T = 3, V cannot reach row 0/col 3 at all -> YES.
    assert oracle(escape_ok2) == "YES\n" and game_oracle(escape_ok2) == "YES\n"


def build_suite():
    suite = Suite("TANDV", oracle, ROOT, level=2,
                  max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES)

    # 01_sample
    suite.sample(SAMPLE)

    # 02_tiny: 1x3, 3x1, 2x3
    tiny_cases = []
    for perm in itertools.permutations(["V", "Y", "T"]):
        tiny_cases.append(format_map([list(perm)]))
        tiny_cases.append(format_map([[ch] for ch in perm]))
    tiny_cases.extend([
        "2 3\nY.T\nI.V\n",
        "2 3\nYIT\nI.V\n",
        "2 3\nYVT\n...\n",
        "2 3\nY.V\nIT.\n",
    ])
    suite.add_many("02_tiny", tiny_cases)

    # 03_boundary
    row_yes = ["."] * MAX_M
    row_yes[0] = "Y"
    row_yes[1] = "T"
    row_yes[2] = "I"
    row_yes[MAX_M - 1] = "V"

    row_no = ["."] * MAX_M
    row_no[0] = "Y"
    row_no[1] = "T"
    row_no[MAX_M - 1] = "V"

    col_yes = [["."] for _ in range(MAX_N)]
    col_yes[0][0] = "Y"
    col_yes[1][0] = "T"
    col_yes[2][0] = "I"
    col_yes[MAX_N - 1][0] = "V"

    col_no = [["."] for _ in range(MAX_N)]
    col_no[0][0] = "Y"
    col_no[1][0] = "T"
    col_no[MAX_N - 1][0] = "V"

    suite.add_many("03_boundary", [
        format_map([row_yes]),
        format_map([row_no]),
        format_map(col_yes),
        format_map(col_no),
        "3 3\nY.T\nII.\nV..\n",
        "3 4\nY..T\nIII.\nV...\n",
        "3 4\nY.TV\nI.II\n....\n",
        "3 4\nY..V\n.II.\n..T.\n",
        "2 700\n" + "Y" + "." * 698 + "V\n" + "I" * 699 + "T\n",
        "2 700\n" + "Y" + "I" * 697 + "TV\n" + "." * 700 + "\n",
        "2 700\n" + "YT" + "I" + "." * 696 + "V\n" + "III" + "." * 697 + "\n",
    ])

    # 04_structured
    checker = [["I" if (r + c) % 2 == 1 else "." for c in range(25)] for r in range(25)]
    checker[0][0] = "Y"
    checker[0][2] = "T"
    checker[24][24] = "V"

    hstripes = [["I" if r % 2 == 1 else "." for c in range(30)] for r in range(30)]
    hstripes[0][0] = "Y"
    hstripes[0][29] = "T"
    hstripes[28][15] = "V"

    vstripes = [["I" if c % 2 == 1 else "." for c in range(30)] for r in range(30)]
    vstripes[0][0] = "Y"
    vstripes[29][0] = "T"
    vstripes[15][28] = "V"

    walled_v = make_grid(20, 20, ".")
    walled_v[0][0] = "Y"
    walled_v[19][19] = "T"
    walled_v[10][10] = "V"
    for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        walled_v[10 + dr][10 + dc] = "I"

    walled_y = make_grid(20, 20, ".")
    walled_y[10][10] = "Y"
    walled_y[0][0] = "T"
    walled_y[19][19] = "V"
    for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        walled_y[10 + dr][10 + dc] = "I"

    suite.add_many("04_structured", [
        format_map(checker),
        format_map(hstripes),
        format_map(vstripes),
        format_map(walled_v),
        format_map(walled_y),
    ])

    # 05_adversarial
    suite.add_many("05_adversarial", [
        make_horiz_snake(51, 51, wall_viking=True),
        make_horiz_snake(51, 51, wall_viking=False),
        make_tight_race(40, 40, survive=True),
        make_tight_race(40, 40, survive=False),
    ])

    # 06_random: 32 seeded random grids across shapes and densities
    def make_random_case(rng, _per_seed):
        rows = rng.randint(5, 80)
        cols = rng.randint(5, 80)
        prob = rng.choice([0.05, 0.15, 0.25, 0.35, 0.45, 0.55])
        return place_random(rng, rows, cols, prob)

    suite.random_cases(make_random_case, seeds=32, per_seed=1)

    # 07_exhaustive: all 24 permutations of 2x2 with V, Y, T, I
    def exhaustive_2x2():
        for idx, perm in enumerate(itertools.permutations(["V", "Y", "T", "I"])):
            yield f"p{idx:02d}", format_map([list(perm[:2]), list(perm[2:])])

    suite.exhaustive_cases(exhaustive_2x2)

    # 08_max_input: exact 700x700 (490708 bytes)
    suite.add("08_max_input", "open_no", make_open_700((0, 0), (699, 699), (0, 699), block_v=False))

    # 09_max_output: exact 700x700 returning YES\n (4 bytes = 100%)
    max_yes = make_open_700((0, 0), (1, 1), (699, 699), block_v=True)
    assert oracle(max_yes) == "YES\n"
    suite.add("09_max_output", "open_yes", max_yes)

    # 10_format: extra whitespace, blank lines, CRLF, tabs
    suite.add_many("10_format", [
        "5 7\n\nY.....V\n..I....\n..IIIII\n.......\n...T...\n",
        "  5   7  \nY.....V\n..I....\n..IIIII\n.......\n...T...\n\n",
        "5\t7\nY.....V\n..I....\n..IIIII\n.......\n...T...\n",
        "5 7\r\nY.....V\r\n..I....\r\n..IIIII\r\n.......\r\n...T...\r\n",
    ])

    # 11_state: alternating island-broken segments in rows and cols
    alt_seg = (
        "5 11\n"
        "Y.I..I..I.V\n"
        "I.I..I..I.I\n"
        "..I..I..I..\n"
        "I.I.TI..I.I\n"
        "...........\n"
    )
    alt_seg2 = (
        "7 7\n"
        "Y.I.I.V\n"
        "I.I.I.I\n"
        "..I...I\n"
        "I.III.I\n"
        "..I.T..\n"
        "I.I.I.I\n"
        ".......\n"
    )
    suite.add_many("11_state", [alt_seg, alt_seg2])

    # 12_numeric: max dims and long step counts (> 65535 so int16 fails)
    long_ok = make_horiz_snake(301, 301, wall_viking=True)
    suite.add_many("12_numeric", [long_ok])

    # 13_long_run: full 700x700 horizontal snake (~244k step path)
    suite.add("13_long_run", "snake_700", make_horiz_snake(MAX_N, MAX_M, wall_viking=True))

    # 14_extreme: 700x700 tight race survive=True and survive=False
    suite.add("14_extreme", "race_yes", make_tight_race(MAX_N, MAX_M, survive=True))
    suite.add("14_extreme", "race_no", make_tight_race(MAX_N, MAX_M, survive=False))

    # 15_envelope: no trailing newline, tabs, leading zeros, CRLF, trailing blanks
    suite.add("15_envelope", "no_newline", SAMPLE.rstrip("\n"), raw=True, expected="YES\n")
    suite.add("15_envelope", "leading_zeros",
              "005 007\nY.....V\n..I....\n..IIIII\n.......\n...T...\n",
              raw=True, expected="YES\n")
    suite.add("15_envelope", "tabs_crlf",
              "5\t7\r\nY.....V\r\n..I....\r\n..IIIII\r\n.......\r\n...T...\r\n\r\n",
              raw=True, expected="YES\n")

    # 16_recursion: full 700x700 vertical snake (~244k depth)
    suite.add("16_recursion", "vsnake_700", make_vert_snake(MAX_N, MAX_M))

    # 17_memory: full 700x700 open sea maximizing BFS frontier
    suite.add("17_memory", "open_700_center",
              make_open_700((350, 350), (0, 0), (699, 699), block_v=True))

    # 18_precision & 19_collision: skipped with specific reasons
    suite.skip("18_precision",
               "All grid coordinates, step counts, and line-of-sight distances are exact integers with no floating-point arithmetic.")
    suite.skip("19_collision",
               "The solution indexes flat arrays directly by grid cell coordinates and uses no hash table or unordered container.")

    # 20_heuristic_trap: greedy / shortest-path / start-in-LOS traps (all verified YES)
    trap_detour = (
        "6 6\n"
        ".II.T.\n"
        ".II.I.\n"
        "..I...\n"
        "..IY.I\n"
        "V....I\n"
        "..I...\n"
    )
    trap_start_los = (
        "6 7\n"
        "..II..I\n"
        "..Y.V.I\n"
        "I.TI.I.\n"
        "IIII...\n"
        "II....I\n"
        "...I...\n"
    )
    trap_toward_v = (
        "7 7\n"
        ".......\n"
        "..I.II.\n"
        "IIII...\n"
        "...IV.I\n"
        "..T.I..\n"
        ".I.....\n"
        "II.IYII\n"
    )
    # Cross-check all heuristic traps against independent simulator.
    for trap in (trap_detour, trap_start_los, trap_toward_v):
        assert oracle(trap) == "YES\n" and game_oracle(trap) == "YES\n", f"trap mismatch:\n{trap}"
    suite.add_many("20_heuristic_trap", [trap_detour, trap_start_los, trap_toward_v])

    return suite


def main():
    if "--trace" in sys.argv:
        print(trace_sample(SAMPLE))
        return
    run_self_checks()
    suite = build_suite()
    report = suite.write()
    print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes "
          f"(max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B)")


if __name__ == "__main__":
    main()
