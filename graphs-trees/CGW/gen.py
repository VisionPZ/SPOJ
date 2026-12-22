#!/usr/bin/env python3
from __future__ import annotations

import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

SAMPLE = """3
3 3
.o.
.x.
o.o
4 4
....
.ox.
.xo.
....
5 5
.ooo.
.x...
..xoo
x.xoo
.ox.x
"""

MAX_INPUT_BYTES = 3803
MAX_OUTPUT_BYTES = 641
_GRID_CACHE: dict[tuple[str, ...], int] = {}


def parse_input(text: str):
    tokens = text.split()
    if not tokens:
        return []
    t = int(tokens[0])
    pos = 1
    cases = []
    for _ in range(t):
        h = int(tokens[pos])
        w = int(tokens[pos + 1])
        pos += 2
        chars = []
        while len(chars) < h * w:
            chars.extend(tokens[pos])
            pos += 1
        flat = "".join(chars[: h * w])
        grid = [flat[r * w : (r + 1) * w] for r in range(h)]
        cases.append(grid)
    return cases


def format_cases(cases) -> str:
    lines = [str(len(cases))]
    for grid in cases:
        lines.append(f"{len(grid)} {len(grid[0])}")
        lines.extend(grid)
    return "\n".join(lines) + "\n"


def brute_subset_solve(grid) -> int:
    rows = len(grid)
    cols = len(grid[0])
    dots = [(r, c) for r in range(rows) for c in range(cols) if grid[r][c] == "."]
    base = [[grid[r][c] == "o" for c in range(cols)] for r in range(rows)]
    best = 10**9
    for mask in range(1 << len(dots)):
        inside = [row[:] for row in base]
        for idx, (r, c) in enumerate(dots):
            if (mask >> idx) & 1:
                inside[r][c] = True
        edges = []
        for r in range(rows):
            for c in range(cols):
                if not inside[r][c]:
                    continue
                if r == 0 or not inside[r - 1][c]:
                    edges.append(((r, c), (r, c + 1)))
                if r == rows - 1 or not inside[r + 1][c]:
                    edges.append(((r + 1, c), (r + 1, c + 1)))
                if c == 0 or not inside[r][c - 1]:
                    edges.append(((r, c), (r + 1, c)))
                if c == cols - 1 or not inside[r][c + 1]:
                    edges.append(((r, c + 1), (r + 1, c + 1)))
        if not edges or len(edges) >= best:
            continue
        adj = {}
        for u, v in edges:
            adj.setdefault(u, []).append(v)
            adj.setdefault(v, []).append(u)
        if any(len(nbrs) != 2 for nbrs in adj.values()):
            continue
        start = next(iter(adj))
        seen = {start}
        stack = [start]
        while stack:
            u = stack.pop()
            for v in adj[u]:
                if v not in seen:
                    seen.add(v)
                    stack.append(v)
        if len(seen) == len(adj):
            best = len(edges)
    return -1 if best == 10**9 else best


def canon_plug_dp(grid) -> int:
    rows = len(grid)
    cols = len(grid[0])
    if rows < cols:
        grid = ["".join(grid[r][c] for r in range(rows)) for c in range(cols)]
        rows, cols = cols, rows
    last_r = -1
    last_c = -1
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == "o":
                last_r = r
                last_c = c
    last_vr = last_r + 1
    last_vc = last_c
    inf = 10**9
    best = inf

    def canonicalize(arr):
        mapping = {}
        next_label = 1
        res = [0] * len(arr)
        for idx, val in enumerate(arr):
            if val:
                mapped = mapping.get(val)
                if mapped is None:
                    mapped = next_label
                    mapping[val] = mapped
                    next_label += 1
                res[idx] = mapped
        return tuple(res)

    dp = {(0,) * (cols + 2): 0}
    fresh_label = cols + 10
    for r in range(rows + 1):
        can_down = r < rows
        for c in range(cols + 1):
            can_right = c < cols
            need_check = (r >= 1) and (c < cols)
            cell = grid[r - 1][c] if need_check else "."
            past_last = (r > last_vr) or (r == last_vr and c > last_vc)
            ndp = {}
            for state, cost in dp.items():
                if cost >= best:
                    continue
                if need_check and cell != ".":
                    parity = 0
                    for j in range(c + 2, cols + 2):
                        if state[j]:
                            parity ^= 1
                    if cell == "o" and parity == 0:
                        continue
                    if cell == "x" and parity == 1:
                        continue
                lp = state[c]
                up = state[c + 1]
                base = list(state)
                base[c] = 0
                base[c + 1] = 0
                if lp == 0 and up == 0:
                    st0 = canonicalize(base)
                    prev = ndp.get(st0)
                    if prev is None or cost < prev:
                        ndp[st0] = cost
                    if can_down and can_right:
                        base[c] = fresh_label
                        base[c + 1] = fresh_label
                        st1 = canonicalize(base)
                        nc = cost + 2
                        prev = ndp.get(st1)
                        if prev is None or nc < prev:
                            ndp[st1] = nc
                elif lp == 0:
                    nc = cost + 1
                    if can_down:
                        b2 = base[:]
                        b2[c] = up
                        st1 = canonicalize(b2)
                        prev = ndp.get(st1)
                        if prev is None or nc < prev:
                            ndp[st1] = nc
                    if can_right:
                        b2 = base[:]
                        b2[c + 1] = up
                        st1 = canonicalize(b2)
                        prev = ndp.get(st1)
                        if prev is None or nc < prev:
                            ndp[st1] = nc
                elif up == 0:
                    nc = cost + 1
                    if can_down:
                        b2 = base[:]
                        b2[c] = lp
                        st1 = canonicalize(b2)
                        prev = ndp.get(st1)
                        if prev is None or nc < prev:
                            ndp[st1] = nc
                    if can_right:
                        b2 = base[:]
                        b2[c + 1] = lp
                        st1 = canonicalize(b2)
                        prev = ndp.get(st1)
                        if prev is None or nc < prev:
                            ndp[st1] = nc
                elif lp != up:
                    for j in range(cols + 2):
                        if base[j] == up:
                            base[j] = lp
                    st1 = canonicalize(base)
                    prev = ndp.get(st1)
                    if prev is None or cost < prev:
                        ndp[st1] = cost
                else:
                    if not any(base) and past_last:
                        if cost < best:
                            best = cost
            dp = ndp
            if not dp:
                return -1 if best == inf else best
        if r < rows:
            ndp = {}
            for state, cost in dp.items():
                if cost < best:
                    st1 = (0,) + state[:-1]
                    prev = ndp.get(st1)
                    if prev is None or cost < prev:
                        ndp[st1] = cost
            dp = ndp
    return -1 if best == inf else best


def solve_grid(grid) -> int:
    key = tuple(grid)
    cached = _GRID_CACHE.get(key)
    if cached is not None:
        return cached
    dots = sum(row.count(".") for row in grid)
    if dots <= 10 and len(grid) * len(grid[0]) <= 16:
        ans = brute_subset_solve(grid)
        check = canon_plug_dp(grid)
        assert ans == check, f"oracle mismatch on {grid}: brute={ans} canon={check}"
    else:
        ans = canon_plug_dp(grid)
    _GRID_CACHE[key] = ans
    return ans


def oracle(text: str) -> str:
    cases = parse_input(text)
    out = []
    for idx, grid in enumerate(cases, 1):
        out.append(f"Case #{idx}: {solve_grid(grid)}")
    return "\n".join(out) + "\n"


def random_grid(rng: random.Random, h: int, w: int, po: float, px: float):
    grid = []
    has_city = False
    for _ in range(h):
        row = []
        for _ in range(w):
            v = rng.random()
            if v < po:
                row.append("o")
                has_city = True
            elif v < po + px:
                row.append("x")
            else:
                row.append(".")
        grid.append(row)
    if not has_city:
        grid[rng.randrange(h)][rng.randrange(w)] = "o"
    return ["".join(row) for row in grid]


def make_comb(rows: int, cols: int):
    grid = []
    for r in range(rows):
        row = []
        for c in range(cols):
            if r == rows - 1:
                row.append("o")
            elif c % 2 == 0:
                row.append("o")
            else:
                row.append("x")
        grid.append("".join(row))
    return grid


def make_zigzag(rows: int, cols: int):
    grid = []
    for r in range(rows):
        if r % 2 == 0:
            grid.append("o" * cols)
        elif (r // 2) % 2 == 0:
            grid.append("x" * (cols - 1) + "o")
        else:
            grid.append("o" + "x" * (cols - 1))
    return grid


def make_rotated(grid, times: int):
    cur = [list(row) for row in grid]
    for _ in range(times % 4):
        h = len(cur)
        w = len(cur[0])
        nxt = [[cur[h - 1 - r][c] for r in range(h)] for c in range(w)]
        cur = nxt
    return ["".join(row) for row in cur]


def make_flip_h(grid):
    return [row[::-1] for row in grid]


def make_flip_v(grid):
    return grid[::-1]


def make_corners_with_enemies():
    return [
        "o......o",
        "........",
        "..x..x..",
        "........",
        "........",
        "..x..x..",
        "........",
        "o......o",
    ]


def verify_sample_and_small():
    sample_out = oracle(SAMPLE)
    expected_sample = "Case #1: 14\nCase #2: -1\nCase #3: 28\n"
    assert sample_out == expected_sample, f"sample mismatch: {sample_out!r}"
    assert solve_grid(make_corners_with_enemies()) == 44
    rng = random.Random(12345)
    for _ in range(40):
        h = rng.randint(1, 4)
        w = rng.randint(1, 4)
        if h * w > 12:
            continue
        g = random_grid(rng, h, w, 0.3, 0.3)
        assert brute_subset_solve(g) == canon_plug_dp(g)


def make_random_block(rng: random.Random, _per_seed: int):
    t = rng.randint(1, 10)
    cases = []
    for _ in range(t):
        h = rng.randint(1, 8)
        w = rng.randint(1, 8)
        po = rng.uniform(0.05, 0.45)
        px = rng.uniform(0.05, 0.45)
        if po + px > 0.85:
            px = 0.85 - po
        cases.append(random_grid(rng, h, w, po, px))
    return format_cases(cases)


def build_suite() -> Suite:
    verify_sample_and_small()
    suite = Suite(
        "CGW",
        oracle,
        ROOT,
        level=2,
        min_random_seeds=32,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )
    suite.sample(SAMPLE)

    suite.add("02_tiny", "single_city", format_cases([["o"]]))
    suite.add("02_tiny", "pair_grids", format_cases([
        ["o."],
        ["ox"],
        ["oo"],
        ["o", "x"],
        ["o", "."],
        ["o.", ".."],
        ["ox", "xo"],
        ["oo", "oo"],
        ["o.", ".o"],
        ["ox", ".."],
        ["ox", "x."],
    ]))

    corners_8 = []
    for cr, cc in ((0, 0), (0, 7), (7, 0), (7, 7), (3, 3), (3, 4)):
        g = [["." for _ in range(8)] for _ in range(8)]
        g[cr][cc] = "o"
        corners_8.append(["".join(row) for row in g])
    surrounded_ok = [["x" for _ in range(8)] for _ in range(8)]
    surrounded_ok[4][4] = "o"
    surrounded_bad = [["x" for _ in range(8)] for _ in range(8)]
    surrounded_bad[1][1] = "o"
    surrounded_bad[6][6] = "o"
    all_o_hole_border = [["o" for _ in range(8)] for _ in range(8)]
    all_o_hole_border[0][4] = "x"
    all_o_hole_inner = [["o" for _ in range(8)] for _ in range(8)]
    all_o_hole_inner[4][4] = "x"
    suite.add("03_boundary", "corners_8x8", format_cases(corners_8))
    suite.add("03_boundary", "strips_1x8_8x1", format_cases([
        ["o" + "." * 6 + "o"],
        ["o", ".", ".", ".", ".", ".", ".", "o"],
        ["o..x..o."],
        ["o", ".", ".", "x", ".", ".", "o", "."],
    ]))
    suite.add("03_boundary", "surrounded_and_full", format_cases([
        ["o" * 8] * 8,
        ["".join(row) for row in surrounded_ok],
        ["".join(row) for row in surrounded_bad],
        ["".join(row) for row in all_o_hole_border],
        ["".join(row) for row in all_o_hole_inner],
    ]))

    comb8 = make_comb(8, 8)
    zig8 = make_zigzag(8, 8)
    checker_imp = ["".join("o" if (r + c) % 2 == 0 else "x" for c in range(8)) for r in range(8)]
    ring_imp = [
        "oooooooo",
        "o......o",
        "o.o..o.o",
        "o..xx..o",
        "o..xx..o",
        "o.o..o.o",
        "o......o",
        "oooooooo",
    ]
    stripes_v = ["o.x.o.x."] * 8
    stripes_v[7] = "o.x.o.x."
    stripes_v_conn = ["o.x.o.x."] * 7 + ["o...o..."]
    suite.add("04_structured", "combs", format_cases([
        comb8,
        make_rotated(comb8, 1),
        make_rotated(comb8, 2),
        make_rotated(comb8, 3),
    ]))
    suite.add("04_structured", "zigzags", format_cases([
        zig8,
        make_flip_h(zig8),
        make_flip_v(zig8),
    ]))
    suite.add("04_structured", "stripes_and_rings", format_cases([
        checker_imp,
        ring_imp,
        stripes_v,
        stripes_v_conn,
        ["o" * 8] * 1,
        ["o"] * 8,
        ["o" * 7 + "x"] * 7 + ["o" * 8],
        ["o" * 7 + "."] * 7 + ["o" * 8],
    ]))

    adv_cases = [
        make_corners_with_enemies(),
        [
            "o..x..o.",
            "...x....",
            ".x.x.x..",
            "........",
            "..x.x.x.",
            "....x...",
            ".o..x..o",
            "........",
        ],
        [
            "o......o",
            ".x.x.x.x",
            "........",
            "x.x.x.x.",
            "........",
            ".x.x.x.x",
            "........",
            "o......o",
        ],
        [
            ".o.o.o.o",
            ".x.x.x.x",
            "o.o.o.o.",
            "x.x.x.x.",
            ".o.o.o.o",
            ".x.x.x.x",
            "o.o.o.o.",
            "........",
        ],
        [
            "........",
            ".o....o.",
            "..x..x..",
            "...oo...",
            "...oo...",
            "..x..x..",
            ".o....o.",
            "........",
        ],
        [
            "o.o.o.o.",
            "........",
            "x.x.x.x.",
            "........",
            "o.o.o.o.",
            "........",
            "x.x.x.x.",
            "o.o.o.o.",
        ],
        [
            ".......o",
            ".xxxxxx.",
            ".x....x.",
            ".x.oo.x.",
            ".x.o..x.",
            ".x.xxxx.",
            ".x......",
            "o.......",
        ],
        [
            "o......o",
            ".xxxxxx.",
            "x......x",
            "x..oo..x",
            "x..oo..x",
            "x......x",
            ".xxxxxx.",
            "o......o",
        ],
        [
            ".oo..oo.",
            "o..xx..o",
            "o.x..x.o",
            ".x....x.",
            ".x....x.",
            "o.x..x.o",
            "o..xx..o",
            ".oo..oo.",
        ],
        [
            ".ooo.",
            ".x...",
            "..xoo",
            "x.xoo",
            ".ox.x",
        ],
    ]
    suite.add("05_adversarial", "traps_part1", format_cases(adv_cases[:5]))
    suite.add("05_adversarial", "traps_part2", format_cases(adv_cases[5:]))

    suite.random_cases(make_random_block, seeds=32, per_seed=1)

    all_2x2 = []
    symbols = (".", "o", "x")
    for a in symbols:
        for b in symbols:
            for c in symbols:
                for d in symbols:
                    if "o" not in (a, b, c, d):
                        continue
                    all_2x2.append([a + b, c + d])
    suite.add("07_exhaustive", "all_2x2_part1", format_cases(all_2x2[:33]))
    suite.add("07_exhaustive", "all_2x2_part2", format_cases(all_2x2[33:]))
    all_1x3 = [[a + b + c] for a in symbols for b in symbols for c in symbols if "o" in (a, b, c)]
    suite.add("07_exhaustive", "all_1x3", format_cases(all_1x3))
    all_3x1 = [[a, b, c] for a in symbols for b in symbols for c in symbols if "o" in (a, b, c)]
    suite.add("07_exhaustive", "all_3x1", format_cases(all_3x1))

    rng_max = random.Random(20269901)
    max_in_cases = [make_corners_with_enemies(), comb8, zig8]
    while len(max_in_cases) < 50:
        max_in_cases.append(random_grid(rng_max, 8, 8, 0.22, 0.22))
    suite.add("08_max_input", "t50_8x8", format_cases(max_in_cases))

    max_out_cases = [
        comb8,
        make_rotated(comb8, 1),
        make_rotated(comb8, 2),
        make_rotated(comb8, 3),
        zig8,
        make_flip_h(zig8),
        make_flip_v(zig8),
        make_rotated(zig8, 1),
        make_rotated(zig8, 3),
        make_corners_with_enemies(),
        checker_imp,
        ring_imp,
    ]
    rng_out = random.Random(20269902)
    while len(max_out_cases) < 50:
        if len(max_out_cases) % 3 == 0:
            g = make_comb(8, 8)
            g = list(map(list, g))
            for _ in range(rng_out.randint(1, 3)):
                rr = rng_out.randrange(7)
                cc = rng_out.randrange(4) * 2 + 1
                g[rr][cc] = rng_out.choice(["x", "."])
            max_out_cases.append(["".join(row) for row in g])
        elif len(max_out_cases) % 3 == 1:
            g = make_zigzag(8, 8)
            g = list(map(list, g))
            rr = rng_out.choice([1, 3, 5, 7])
            cc = rng_out.randrange(8)
            if g[rr][cc] == "x":
                g[rr][cc] = "."
            max_out_cases.append(["".join(row) for row in g])
        else:
            max_out_cases.append(random_grid(rng_out, 8, 8, 0.40, 0.30))
    # Verify every case produces at least a 2-char answer (-1 or >= 10)
    verified_out = []
    for g in max_out_cases:
        val = solve_grid(g)
        if 0 <= val < 10:
            verified_out.append(make_comb(8, 8))
        else:
            verified_out.append(g)
    # Keep uniqueness by replacing any duplicates with perturbed combs/zigzags
    seen_out = set()
    final_out = []
    idx_patch = 0
    for g in verified_out:
        t = tuple(g)
        if t in seen_out:
            while True:
                cand = random_grid(rng_out, 8, 8, 0.35, 0.35)
                if tuple(cand) not in seen_out and (solve_grid(cand) == -1 or solve_grid(cand) >= 10):
                    g = cand
                    t = tuple(g)
                    break
                idx_patch += 1
        seen_out.add(t)
        final_out.append(g)
    suite.add("09_max_output", "t50_max_bytes", format_cases(final_out))

    fmt_text = (
        "\n  4  \n\n"
        "  3   3  \n"
        " . o . \n"
        "\n"
        " . x . \n"
        " o . o \n\n"
        "1  1\n"
        "o\n\n"
        "2\t2\n"
        "o x\n"
        "x o\n\n"
        "1 8\n"
        "o . . x . . . o\n\n"
    )
    suite.add("10_format", "blank_lines_spaces", fmt_text)
    suite.add("10_format", "wide_spacing", "2\n\n  2   2\n  o   .\n\n  .   o\n\n\n  3   2\n  o .\n  x .\n  . o\n")

    state_cases = []
    cycle = [
        ["o"],
        ["ox", "xo"],
        ["o" * 8] * 8,
        comb8,
        ["o..x..o."],
        ["o", ".", ".", "x", ".", ".", "o"],
        make_corners_with_enemies(),
        ["o" * 4] * 4,
        checker_imp,
        zig8,
    ]
    for i in range(50):
        base_g = cycle[i % len(cycle)]
        state_cases.append(make_rotated(base_g, i // len(cycle)))
    suite.add("11_state", "mixed_50", format_cases(state_cases))

    suite.add("12_numeric", "min_and_max_perimeter", format_cases([
        ["o"],
        comb8,
        zig8,
        checker_imp,
        ["o" * 8] * 8,
        ["o" + "." * 6 + "o", *["." * 8 for _ in range(6)], "o" + "." * 6 + "o"],
    ]))

    rng_lr = random.Random(20269903)
    lr_cases = [random_grid(rng_lr, 8, 8, 0.18, 0.18) for _ in range(50)]
    suite.add("13_long_run", "t50_sparse_8x8", format_cases(lr_cases))

    rng_ex = random.Random(20269904)
    ex_cases = [
        make_corners_with_enemies(),
        comb8,
        zig8,
        checker_imp,
        ring_imp,
        ["o" * 7 + "x"] * 7 + ["o" * 8],
        adv_cases[1],
        adv_cases[2],
        adv_cases[3],
        adv_cases[4],
    ]
    while len(ex_cases) < 50:
        ex_cases.append(random_grid(rng_ex, 8, 8, 0.15, 0.12))
    suite.add("14_extreme", "combined_maxima", format_cases(ex_cases))

    env_text = (
        "03\r\n"
        "03\t03  \r\n"
        ".o.  \r\n"
        ".x.\t\r\n"
        "o.o\r\n"
        "04 04\r\n"
        "....\r\n"
        ".ox.\r\n"
        ".xo.\r\n"
        "....\r\n"
        "05\t05\r\n"
        ".ooo.\r\n"
        ".x...\r\n"
        "..xoo\r\n"
        "x.xoo\r\n"
        ".ox.x"
    )
    suite.add("15_envelope", "crlf_tabs_leading_zeros_eof", env_text, expected=oracle(env_text), raw=True)
    env_single = "01\r\n08\t08\r\n" + "\r\n".join(make_comb(8, 8))
    suite.add("15_envelope", "single_crlf_eof", env_single, expected=oracle(env_single), raw=True)

    suite.skip(
        "16_recursion",
        "Iterative dynamic programming uses no recursion; every grid is at most 8 by 8 with 81 vertices.",
    )

    rng_mem = random.Random(20269905)
    mem_cases = []
    for _ in range(50):
        g = [["." for _ in range(8)] for _ in range(8)]
        g[0][0] = "o"
        g[7][7] = "o"
        for _ in range(rng_mem.randint(0, 6)):
            rr = rng_mem.randint(1, 6)
            cc = rng_mem.randint(1, 6)
            g[rr][cc] = rng_mem.choice(["x", "."])
        mem_cases.append(["".join(row) for row in g])
    suite.add("17_memory", "peak_motzkin_frontier", format_cases(mem_cases))

    suite.skip(
        "18_precision",
        "All answers are exact integer polygon perimeters from 4 to 80 or -1; no floating point exists.",
    )

    col_cases = [
        [
            "o.o.o.o.",
            "........",
            "........",
            "........",
            "........",
            "........",
            "........",
            "o.o.o.o.",
        ],
        [
            "o..o..oo",
            "........",
            ".x.x.x..",
            "........",
            "..x.x.x.",
            "........",
            "........",
            "o..o..oo",
        ],
        [
            "o.o..o.o",
            "........",
            "........",
            "...xx...",
            "...xx...",
            "........",
            "........",
            "o.o..o.o",
        ],
        [
            ".o.o.o..",
            "........",
            "o..x..o.",
            "........",
            ".o..x..o",
            "........",
            "..o.o.o.",
            "........",
        ],
    ]
    suite.add("19_collision", "nested_arches", format_cases(col_cases))

    trap_cases = [
        make_corners_with_enemies(),
        [
            ".ooo.",
            ".x...",
            "..xoo",
            "x.xoo",
            ".ox.x",
        ],
        [
            "o...x..o",
            "....x...",
            "....x...",
            "........",
            "...x....",
            "...x....",
            "...x....",
            "o..x...o",
        ],
        [
            "o.x.o",
            "..x..",
            "..o..",
            ".....",
            "o...o",
        ],
        [
            "o..x",
            "....",
            "....",
            "x..o",
        ],
        [
            ".o..",
            ".xo.",
            "..x.",
            "...o",
        ],
        [
            "o..o",
            ".xx.",
            ".xx.",
            "o..o",
        ],
        [
            "o...o",
            ".x.x.",
            "..x..",
            ".x.x.",
            "o...o",
        ],
    ]
    suite.add("20_heuristic_trap", "four_corner_h_shape", format_cases([make_corners_with_enemies()]))
    suite.add("20_heuristic_trap", "diagonal_pinch", format_cases(trap_cases[1:5]))
    suite.add("20_heuristic_trap", "detour_traps", format_cases(trap_cases[5:]))

    report = suite.write()
    print(
        f"generated level={report['suite_level']} cases={report['case_count']} "
        f"unique={report['unique_inputs']} seeds={report['random_seed_count']} "
        f"max_in={report['max_input_bytes']}/{report['max_input_target']} "
        f"max_out={report['max_output_bytes']}/{report['max_output_target']}"
    )


if __name__ == "__main__":
    build_suite()
