#!/usr/bin/env python3
from collections import deque
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

BASE_SHAPES = {
    0: [(0, 0)],
    1: [(0, 0), (1, 0), (2, 0), (3, 0)],
    5: [(0, 0), (0, 1), (1, 1), (2, 1)],
    6: [(0, 0), (1, 0), (1, 1), (2, 1)],
}
POTS = {0: 1, 1: 6, 5: 6, 6: 6}


def rotate_cw(cells, times):
    res = list(cells)
    for _ in range(times % 4):
        res = [(c, -r) for r, c in res]
    return res


def shape_offsets(r_type, orient):
    return rotate_cw(BASE_SHAPES[r_type], orient)


def parse_input(text):
    toks = text.split()
    if not toks:
        raise ValueError("empty input")
    it = iter(toks)
    t = int(next(it))
    cases = []
    for _ in range(t):
        n = int(next(it))
        m = int(next(it))
        grid = [next(it) for _ in range(n)]
        if len(grid) != n or any(len(row) != m for row in grid):
            raise ValueError(f"bad grid dimensions {n}x{m}")
        cases.append((n, m, grid))
    return cases


def verify_certificate(inp, out):
    cases = parse_input(inp)
    otoks = out.split()
    oit = iter(otoks)
    scores = []
    for tc, (n, m, grid) in enumerate(cases):
        try:
            p = int(next(oit))
            d = int(next(oit))
        except StopIteration:
            return False, f"tc={tc} missing header", []
        if p < 0 or p > n * m:
            return False, f"tc={tc} invalid p={p} for {n}x{m}", []
        occ = [[0] * m for _ in range(n)]
        d_sum = 0
        for sid in range(1, p + 1):
            try:
                w = int(next(oit))
                k = int(next(oit))
                r = int(next(oit))
                o = int(next(oit))
            except StopIteration:
                return False, f"tc={tc} truncated shelf {sid}", []
            if not (1 <= w <= n and 1 <= k <= m):
                return False, f"tc={tc} shelf {sid} anchor OOB ({w},{k})", []
            if r not in BASE_SHAPES or not (0 <= o <= 3):
                return False, f"tc={tc} shelf {sid} unverified/invalid r={r} o={o}", []
            d_sum += POTS[r]
            for dr, dc in shape_offsets(r, o):
                nr = w - 1 + dr
                nc = k - 1 + dc
                if not (0 <= nr < n and 0 <= nc < m):
                    return False, f"tc={tc} shelf {sid} cell OOB ({nr+1},{nc+1})", []
                if nr == 0 and nc == 0:
                    return False, f"tc={tc} shelf {sid} covers door", []
                if grid[nr][nc] != ".":
                    return False, f"tc={tc} shelf {sid} covers blocked ({nr+1},{nc+1})", []
                if occ[nr][nc] != 0:
                    return False, f"tc={tc} shelf {sid} overlaps at ({nr+1},{nc+1})", []
                occ[nr][nc] = sid
        if d_sum != d:
            return False, f"tc={tc} d mismatch got={d} sum={d_sum}", []
        vis = [[False] * m for _ in range(n)]
        q = deque([(0, 0)])
        vis[0][0] = True
        reach = set()
        while q:
            cr, cc = q.popleft()
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nr = cr + dr
                nc = cc + dc
                if 0 <= nr < n and 0 <= nc < m:
                    if occ[nr][nc] > 0:
                        reach.add(occ[nr][nc])
                    elif grid[nr][nc] == "." and not vis[nr][nc]:
                        vis[nr][nc] = True
                        q.append((nr, nc))
        if len(reach) != p:
            return False, f"tc={tc} unreachable shelves={p - len(reach)}", []
        scores.append(d)
    extra = list(oit)
    if extra:
        return False, f"trailing tokens: {extra[:4]}", []
    return True, "OK", scores


def baseline_single_case(n, m, grid):
    free = [[False] * m for _ in range(n)]
    q = deque()
    if grid[0][0] == ".":
        free[0][0] = True
        q.append((0, 0))
    while q:
        r, c = q.popleft()
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < n and 0 <= nc < m and not free[nr][nc] and grid[nr][nc] == ".":
                free[nr][nc] = True
                q.append((nr, nc))

    def try_comb(horiz):
        st = [[0 if free[r][c] else -2 for c in range(m)] for r in range(n)]
        st[0][0] = -1
        if not horiz:
            for c in range(m):
                if c % 9 == 0:
                    for r in range(n):
                        if free[r][c]:
                            st[r][c] = -1
            last_c = ((m - 1) // 9) * 9
            for c in range(last_c + 1):
                if free[0][c]:
                    st[0][c] = -1
        else:
            for r in range(n):
                if r % 9 == 0:
                    for c in range(m):
                        if free[r][c]:
                            st[r][c] = -1
            last_r = ((n - 1) // 9) * 9
            for r in range(last_r + 1):
                if free[r][0]:
                    st[r][0] = -1
        vis = [[False] * m for _ in range(n)]
        qq = deque([(0, 0)])
        vis[0][0] = True
        while qq:
            cr, cc = qq.popleft()
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nr, nc = cr + dr, cc + dc
                if 0 <= nr < n and 0 <= nc < m and st[nr][nc] == -1 and not vis[nr][nc]:
                    vis[nr][nc] = True
                    qq.append((nr, nc))
        for r in range(n):
            for c in range(m):
                if st[r][c] == -1 and not vis[r][c]:
                    st[r][c] = 0
        shelves = []
        d = 0
        if not horiz:
            for r in range(n):
                for c in range(m - 3):
                    if all(st[r][c + k] == 0 for k in range(4)):
                        touch = (c > 0 and st[r][c - 1] == -1) or (c + 4 < m and st[r][c + 4] == -1)
                        if not touch:
                            touch = any((r > 0 and st[r - 1][c + k] == -1) or (r + 1 < n and st[r + 1][c + k] == -1) for k in range(4))
                        if touch:
                            for k in range(4):
                                st[r][c + k] = 2
                            shelves.append((r + 1, c + 1, 1, 3))
                            d += 6
        else:
            for c in range(m):
                for r in range(n - 3):
                    if all(st[r + k][c] == 0 for k in range(4)):
                        touch = (r > 0 and st[r - 1][c] == -1) or (r + 4 < n and st[r + 4][c] == -1)
                        if not touch:
                            touch = any((c > 0 and st[r + k][c - 1] == -1) or (c + 1 < m and st[r + k][c + 1] == -1) for k in range(4))
                        if touch:
                            for k in range(4):
                                st[r + k][c] = 2
                            shelves.append((r + 1, c + 1, 1, 0))
                            d += 6
        for r in range(n):
            for c in range(m):
                if st[r][c] == 0:
                    if any(0 <= r + dr < n and 0 <= c + dc < m and st[r + dr][c + dc] == -1 for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                        st[r][c] = 1
                        shelves.append((r + 1, c + 1, 0, 0))
                        d += 1
        return d, shelves

    best_d = -1
    best_shelves = []
    for horiz in (False, True):
        dd, sh = try_comb(horiz)
        if dd > best_d:
            best_d = dd
            best_shelves = sh
    if best_d == 0 and any(free[r][c] for r in range(n) for c in range(m) if (r, c) != (0, 0)):
        for dr, dc in ((0, 1), (1, 0)):
            if dr < n and dc < m and free[dr][dc]:
                return 1, [(dr + 1, dc + 1, 0, 0)]
    return best_d, best_shelves


def baseline_oracle(text):
    cases = parse_input(text)
    lines = []
    for n, m, grid in cases:
        d, shelves = baseline_single_case(n, m, grid)
        lines.append(f"{len(shelves)} {d}")
        for w, k, r, o in shelves:
            lines.append(f"{w} {k} {r} {o}")
    return "\n".join(lines) + "\n"


def format_case(grids):
    parts = [str(len(grids))]
    for rows in grids:
        parts.append(f"{len(rows)} {len(rows[0])}")
        parts.extend(rows)
    return "\n".join(parts) + "\n"


def make_open(n, m):
    return ["." * m for _ in range(n)]


def make_rand(rng, n, m, prob):
    rows = []
    for r in range(n):
        row = ["." if (r, c) == (0, 0) else ("X" if rng.random() < prob else ".") for c in range(m)]
        rows.append("".join(row))
    return rows


def make_teeth_3row(n=50, m=50):
    rows = []
    for r in range(n):
        if r % 3 == 0:
            rows.append("." * m)
        elif r % 3 == 1:
            rows.append("".join("." if c % 2 == 0 else "X" for c in range(m)))
        else:
            rows.append("".join("." if (c == 0 or c % 2 == 1) else "X" for c in range(m)))
    return rows


def make_teeth_4row(n=50, m=50):
    rows = []
    for r in range(n):
        if r % 4 == 0:
            rows.append("." * m)
        elif r % 4 == 2:
            rows.append("." + "X" * (m - 1))
        else:
            rows.append("".join("." if c % 2 == 0 else "X" for c in range(m)))
    return rows


def make_snake(n=50, m=50):
    rows = []
    for r in range(n):
        if r % 2 == 0:
            rows.append("." * m)
        elif (r // 2) % 2 == 0:
            rows.append("X" * (m - 1) + ".")
        else:
            rows.append("." + "X" * (m - 1))
    return rows


def make_spiral(n=50, m=50):
    grid = [["X"] * m for _ in range(n)]
    top, bot, left, right = 0, n - 1, 0, m - 1
    while top <= bot and left <= right:
        for c in range(left, right + 1):
            grid[top][c] = "."
        for r in range(top, bot + 1):
            grid[r][right] = "."
        if bot - 2 >= top:
            for c in range(right, left + 1, -1):
                grid[bot][c] = "."
        if right - 2 >= left:
            for r in range(bot, top + 1, -1):
                grid[r][left + 1] = "."
        top += 2
        bot -= 2
        left += 2
        right -= 2
    grid[0][0] = "."
    return ["".join(row) for row in grid]


def make_rooms(n=50, m=50):
    grid = [["."] * m for _ in range(n)]
    for r in range(n):
        for c in range(m):
            if (r % 10 == 5 or c % 10 == 5) and (r, c) != (0, 0):
                grid[r][c] = "X"
    for r in range(n):
        for c in range(m):
            if r % 10 == 5 and c % 10 == 2:
                grid[r][c] = "."
            if c % 10 == 5 and r % 10 == 2:
                grid[r][c] = "."
    return ["".join(row) for row in grid]


def make_islands(n=50, m=50):
    grid = [["."] * m for _ in range(n)]
    for r in range(n):
        for c in range(m):
            if (r == 20 or c == 20) and not (r == 0 or c == 0):
                grid[r][c] = "X"
    grid[20][0] = "X"
    grid[0][20] = "X"
    return ["".join(row) for row in grid]


def make_checker(n=50, m=50):
    rows = []
    for r in range(n):
        row = ["." if ((r + c) % 2 == 0 or r == 0 or c == 0) else "X" for c in range(m)]
        rows.append("".join(row))
    return rows


def make_stripes(n=50, m=50, horiz=True, step=3):
    rows = []
    for r in range(n):
        if horiz:
            if r % step == step - 1:
                rows.append("." + "X" * (m - 1))
            else:
                rows.append("." * m)
        else:
            row = ["." if (r == 0 or c % step != step - 1) else "X" for c in range(m)]
            rows.append("".join(row))
    return rows


def make_comb_trap(n=50, m=50):
    grid = [["."] * m for _ in range(n)]
    for c in range(0, m, 9):
        for r in range(1, n):
            if r % 7 == 0:
                grid[r][c] = "X"
    return ["".join(row) for row in grid]


def make_pockets_2x2(n=50, m=50):
    grid = [["."] * m for _ in range(n)]
    for r in range(n):
        for c in range(m):
            if r % 3 == 2 and c % 3 == 2:
                grid[r][c] = "X"
    return ["".join(row) for row in grid]


def make_diag_walls(n=50, m=50):
    grid = [["."] * m for _ in range(n)]
    for r in range(n):
        for c in range(m):
            if (r + c) % 8 == 4 and r % 6 != 0:
                grid[r][c] = "X"
    grid[0][0] = "."
    return ["".join(row) for row in grid]


def make_single_pair_50():
    grid = [["X"] * 50 for _ in range(50)]
    grid[0][0] = "."
    grid[0][1] = "."
    return ["".join(row) for row in grid]


def make_all_2x2_exhaustive():
    grids = []
    for mask in range(1, 8):
        b01 = "." if (mask & 1) else "X"
        b10 = "." if (mask & 2) else "X"
        b11 = "." if (mask & 4) else "X"
        if b01 == "X" and b10 == "X":
            continue
        grids.append(["." + b01, b10 + b11])
    return grids


def build_suite():
    sample = "1\n4 5\n.....\n....X\n.X...\n...X.\n"
    teeth_10 = format_case([make_teeth_3row(50, 50) for _ in range(10)])
    teeth_ref = baseline_oracle(teeth_10)
    max_out_target = len(teeth_ref.encode("utf-8"))
    max_in_target = len(format_case([make_open(50, 50) for _ in range(10)]).encode("utf-8"))

    suite = Suite(
        "SEE",
        baseline_oracle,
        HERE,
        level=2,
        min_random_seeds=32,
        max_input_bytes=max_in_target,
        max_output_bytes=max_out_target,
    )

    suite.sample(sample)

    suite.add("02_tiny", "1x2", format_case([[".."]]))
    suite.add("02_tiny", "2x1", format_case([[".", "."]]))
    suite.add("02_tiny", "2x2_open", format_case([make_open(2, 2)]))
    suite.add("02_tiny", "2x2_diag_x", format_case([[".X", ".."]]))
    suite.add("02_tiny", "3x3_open", format_case([make_open(3, 3)]))

    suite.add("03_boundary", "1x50", format_case([make_open(1, 50)]))
    suite.add("03_boundary", "50x1", format_case([make_open(50, 1)]))
    suite.add("03_boundary", "2x50", format_case([make_open(2, 50)]))
    suite.add("03_boundary", "50x2", format_case([make_open(50, 2)]))
    suite.add("03_boundary", "3x50", format_case([make_open(3, 50)]))
    suite.add("03_boundary", "50x3", format_case([make_open(50, 3)]))
    suite.add("03_boundary", "50x50_pair", format_case([make_single_pair_50()]))
    suite.add("03_boundary", "45x45_open", format_case([make_open(45, 45)]))
    suite.add("03_boundary", "46x46_open", format_case([make_open(46, 46)]))
    suite.add("03_boundary", "49x49_open", format_case([make_open(49, 49)]))

    suite.add("04_structured", "open_50", format_case([make_open(50, 50)]))
    suite.add("04_structured", "open_30x40", format_case([make_open(30, 40)]))
    suite.add("04_structured", "checker_50", format_case([make_checker(50, 50)]))
    suite.add("04_structured", "stripes_h_50", format_case([make_stripes(50, 50, True, 3)]))
    suite.add("04_structured", "stripes_v_50", format_case([make_stripes(50, 50, False, 3)]))
    suite.add("04_structured", "rooms_50", format_case([make_rooms(50, 50)]))
    suite.add("04_structured", "islands_50", format_case([make_islands(50, 50)]))
    suite.add("04_structured", "diag_50", format_case([make_diag_walls(50, 50)]))

    suite.add("05_adversarial", "comb_trap_50", format_case([make_comb_trap(50, 50)]))
    suite.add("05_adversarial", "teeth_3row_50", format_case([make_teeth_3row(50, 50)]))
    suite.add("05_adversarial", "teeth_4row_50", format_case([make_teeth_4row(50, 50)]))
    suite.add("05_adversarial", "spiral_50", format_case([make_spiral(50, 50)]))
    suite.add("05_adversarial", "pockets_2x2", format_case([make_pockets_2x2(50, 50)]))

    def make_rand_block(rng, _per):
        cnt = rng.randint(1, 3)
        grids = []
        for _ in range(cnt):
            n = rng.choice([4, 7, 9, 13, 18, 25, 33, 41, 50])
            m = rng.choice([4, 7, 9, 13, 18, 25, 33, 41, 50])
            prob = rng.choice([0.04, 0.08, 0.12, 0.18, 0.25])
            grids.append(make_rand(rng, n, m, prob))
        return format_case(grids)

    suite.random_cases(make_rand_block, seeds=32, per_seed=1)

    suite.add("07_exhaustive", "all_2x2_solvable", format_case(make_all_2x2_exhaustive()))

    suite.add("08_max_input", "10x_open_50", format_case([make_open(50, 50) for _ in range(10)]))

    suite.add("09_max_output", "10x_teeth_3row_50", teeth_10)

    fmt_text = "  1  \n\n  4   5\n.....\n\n....X\n.X...\n...X.\n\n"
    suite.add("10_format", "spare_spaces_blanks", fmt_text, raw=True)

    state_grids = [
        [".."],
        make_open(50, 50),
        make_open(3, 3),
        make_single_pair_50(),
        [".....", "....X", ".X...", "...X."],
        make_rooms(50, 50),
        make_open(2, 2),
        make_teeth_3row(50, 50),
        make_open(5, 5),
        make_open(50, 50),
    ]
    suite.add("11_state", "mixed_sizes_10", format_case(state_grids))

    suite.add("12_numeric", "max_dim_50_dense", format_case([make_open(50, 50), make_teeth_3row(50, 50)]))

    rng_lr = random.Random(202613)
    suite.add("13_long_run", "10x_open_50_alt", format_case([make_open(50, 50) if i % 2 == 0 else make_rand(rng_lr, 50, 50, 0.05) for i in range(10)]))

    rng_ex = random.Random(202614)
    extreme_grids = [
        make_open(50, 50),
        make_spiral(50, 50),
        make_snake(50, 50),
        make_rooms(50, 50),
        make_teeth_3row(50, 50),
        make_comb_trap(50, 50),
        make_checker(50, 50),
        make_diag_walls(50, 50),
        make_rand(rng_ex, 50, 50, 0.12),
        make_rand(rng_ex, 50, 50, 0.22),
    ]
    suite.add("14_extreme", "10x_mixed_max", format_case(extreme_grids))

    env_text = "1\t\r\n4\t5  \r\n.....  \r\n....X\r\n.X...\r\n...X.\r\n\r\n"
    suite.add("15_envelope", "crlf_tabs_trailing", env_text, raw=True)

    suite.add("16_recursion", "snake_50x50", format_case([make_snake(50, 50)]))

    suite.add("17_memory", "10x_full_graph_50", format_case([make_open(50, 50) if i < 9 else make_open(49, 50) for i in range(10)]))

    suite.skip(
        "18_precision",
        "All shelf counts and flowerpot sums are exact small integers with no floating-point or multi-precision arithmetic in the solver output.",
    )
    suite.skip(
        "19_collision",
        "Grid cells and candidate placements are stored in dense flat arrays bounded by 2500 cells and 22000 placements with no hash tables or keyed buckets.",
    )

    trap_5x5 = [
        ".....",
        ".XXX.",
        ".....",
        ".XXX.",
        ".....",
    ]
    suite.add("20_heuristic_trap", "sample_and_pockets", format_case([[".....", "....X", ".X...", "...X."], trap_5x5, make_open(9, 9)]))

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B")


def main():
    if len(sys.argv) == 5 and sys.argv[1] == "--compare":
        inp = Path(sys.argv[2]).read_text(encoding="utf-8")
        ref = Path(sys.argv[3]).read_text(encoding="utf-8")
        got = Path(sys.argv[4]).read_text(encoding="utf-8")
        ok_ref, msg_ref, ref_scores = verify_certificate(inp, ref)
        if not ok_ref:
            print(f"REF INVALID: {msg_ref}")
            raise SystemExit(1)
        ok_got, msg_got, got_scores = verify_certificate(inp, got)
        if not ok_got:
            print(f"GOT INVALID: {msg_got}")
            raise SystemExit(1)
        if len(ref_scores) != len(got_scores):
            print("CASE COUNT MISMATCH")
            raise SystemExit(1)
        for idx, (rs, gs) in enumerate(zip(ref_scores, got_scores)):
            if gs < rs:
                print(f"SCORE REGRESSION tc={idx}: got={gs} < ref={rs}")
                raise SystemExit(1)
        print(f"OK got={sum(got_scores)} ref={sum(ref_scores)}")
        return
    if len(sys.argv) == 4 and sys.argv[1] == "--verify":
        inp = Path(sys.argv[2]).read_text(encoding="utf-8")
        got = Path(sys.argv[3]).read_text(encoding="utf-8")
        ok, msg, scores = verify_certificate(inp, got)
        if not ok:
            print(f"INVALID: {msg}")
            raise SystemExit(1)
        print(f"OK score={sum(scores)}")
        return
    build_suite()


if __name__ == "__main__":
    main()
