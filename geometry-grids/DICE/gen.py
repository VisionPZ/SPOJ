#!/usr/bin/env python3
import itertools
import math
import pathlib
import random
import sys
from fractions import Fraction

ROOT = pathlib.Path(__file__).resolve().parent
TOOLS = ROOT
while TOOLS != TOOLS.parent and not (TOOLS / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    TOOLS = TOOLS.parent
sys.path.insert(0, str(TOOLS / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

TOTAL = 10000


def parse_cases(text):
    tokens = [int(tok) for tok in text.split()]
    cases = []
    idx = 0
    while idx + 2 < len(tokens):
        a = (tokens[idx], tokens[idx + 1], tokens[idx + 2])
        idx += 3
        if a == (0, 0, 0):
            break
        assert idx + 8 < len(tokens), "truncated test case"
        b = (tokens[idx], tokens[idx + 1], tokens[idx + 2])
        c = (tokens[idx + 3], tokens[idx + 4], tokens[idx + 5])
        p = (tokens[idx + 6], tokens[idx + 7], tokens[idx + 8])
        idx += 9
        for die in (a, b, c, p):
            assert all(0 <= v <= TOTAL for v in die), f"out of range die {die}"
            assert sum(die) == TOTAL, f"die sum != {TOTAL}: {die}"
        cases.append((a, b, c, p))
    return cases


def oracle_fraction_solver(a, b, c, p):
    rows = [
        [Fraction(a[0]), Fraction(b[0]), Fraction(c[0]), Fraction(p[0])],
        [Fraction(a[1]), Fraction(b[1]), Fraction(c[1]), Fraction(p[1])],
        [Fraction(a[2]), Fraction(b[2]), Fraction(c[2]), Fraction(p[2])],
        [Fraction(1), Fraction(1), Fraction(1), Fraction(1)],
    ]
    pivots = []
    r = 0
    for col in range(3):
        found = None
        for i in range(r, 4):
            if rows[i][col] != 0:
                found = i
                break
        if found is None:
            continue
        rows[r], rows[found] = rows[found], rows[r]
        inv = Fraction(1) / rows[r][col]
        rows[r] = [v * inv for v in rows[r]]
        for i in range(4):
            if i != r and rows[i][col] != 0:
                factor = rows[i][col]
                rows[i] = [rows[i][j] - factor * rows[r][j] for j in range(4)]
        pivots.append(col)
        r += 1
    for i in range(r, 4):
        if rows[i][3] != 0:
            return False
    rank = len(pivots)
    if rank == 3:
        return all(rows[i][3] > 0 for i in range(3))
    free_cols = [col for col in range(3) if col not in pivots]
    if rank == 1:
        return True
    assert rank == 2 and len(free_cols) == 1
    f = free_cols[0]
    u = [Fraction(0), Fraction(0), Fraction(0)]
    v = [Fraction(0), Fraction(0), Fraction(0)]
    u[f] = Fraction(0)
    v[f] = Fraction(1)
    for row_idx, pcol in enumerate(pivots):
        u[pcol] = rows[row_idx][3]
        v[pcol] = -rows[row_idx][f]
    lo = None
    hi = None
    for i in range(3):
        if v[i] == 0:
            if u[i] <= 0:
                return False
        elif v[i] > 0:
            bound = -u[i] / v[i]
            if lo is None or bound > lo:
                lo = bound
        else:
            bound = -u[i] / v[i]
            if hi is None or bound < hi:
                hi = bound
    if lo is None or hi is None:
        return False
    return lo < hi


def oracle_exact_int(a, b, c, p):
    ax, ay = a[0], a[1]
    bx, by = b[0], b[1]
    cx, cy = c[0], c[1]
    px, py = p[0], p[1]
    area = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
    if area != 0:
        d1 = (bx - px) * (cy - py) - (by - py) * (cx - px)
        d2 = (cx - px) * (ay - py) - (cy - py) * (ax - px)
        d3 = (ax - px) * (by - py) - (ay - py) * (bx - px)
        if area > 0:
            return d1 > 0 and d2 > 0 and d3 > 0
        return d1 < 0 and d2 < 0 and d3 < 0
    if (ax, ay) == (bx, by) == (cx, cy):
        return (px, py) == (ax, ay)
    pts = sorted([(ax, ay), (bx, by), (cx, cy)])
    (min_x, min_y), (max_x, max_y) = pts[0], pts[2]
    dx = max_x - min_x
    dy = max_y - min_y
    if dx * (py - min_y) - dy * (px - min_x) != 0:
        return False
    proj = (px - min_x) * dx + (py - min_y) * dy
    seg_sq = dx * dx + dy * dy
    return 0 < proj < seg_sq


def oracle_fraction(text):
    cases = parse_cases(text)
    lines = []
    for a, b, c, p in cases:
        ans = oracle_fraction_solver(a, b, c, p)
        ans_int = oracle_exact_int(a, b, c, p)
        assert ans == ans_int, f"oracle mismatch on {(a, b, c, p)}: frac={ans} int={ans_int}"
        lines.append("YES" if ans else "NO")
    return "\n".join(lines) + ("\n" if lines else "")


def oracle_fast(text):
    cases = parse_cases(text)
    lines = []
    for a, b, c, p in cases:
        lines.append("YES" if oracle_exact_int(a, b, c, p) else "NO")
    return "\n".join(lines) + ("\n" if lines else "")


def fmt_die(d):
    return f"{d[0]} {d[1]} {d[2]}"


def fmt_case(a, b, c, p):
    return "\n".join((fmt_die(a), fmt_die(b), fmt_die(c), fmt_die(p)))


def fmt_block(cases, sep="\n\n", end="\n\n0 0 0\n"):
    return sep.join(fmt_case(*c) for c in cases) + end


def make_die(x, y):
    z = TOTAL - x - y
    assert 0 <= x <= TOTAL and 0 <= y <= TOTAL and 0 <= z <= TOTAL
    return (x, y, z)


def random_die(rng):
    u = rng.randint(0, TOTAL)
    v = rng.randint(0, TOTAL)
    if u > v:
        u, v = v, u
    return (u, v - u, TOTAL - v)


def random_interior_point(rng, a, b, c):
    w1 = rng.randint(1, 5000)
    w2 = rng.randint(1, 5000)
    w3 = rng.randint(1, 5000)
    s = w1 + w2 + w3
    x = (w1 * a[0] + w2 * b[0] + w3 * c[0]) // s
    y = (w1 * a[1] + w2 * b[1] + w3 * c[1]) // s
    return make_die(x, y)


def random_collinear_triple(rng):
    a = random_die(rng)
    b = random_die(rng)
    while b == a:
        b = random_die(rng)
    dx = b[0] - a[0]
    dy = b[1] - a[1]
    g = math.gcd(abs(dx), abs(dy))
    sx = dx // g
    sy = dy // g
    k = rng.randint(0, g)
    c = make_die(a[0] + k * sx, a[1] + k * sy)
    return a, b, c, sx, sy, g


def make_random_block(rng, count):
    cases = []
    for _ in range(count):
        mode = rng.randint(0, 9)
        if mode < 3:
            a, b, c = random_die(rng), random_die(rng), random_die(rng)
            p = random_interior_point(rng, a, b, c)
            cases.append((a, b, c, p))
        elif mode < 5:
            a, b, c = random_die(rng), random_die(rng), random_die(rng)
            p = random_die(rng)
            cases.append((a, b, c, p))
        elif mode < 7:
            a, b, c, sx, sy, g = random_collinear_triple(rng)
            if rng.randint(0, 1) == 0 and g >= 2:
                k = rng.randint(0, g)
                p = make_die(a[0] + k * sx, a[1] + k * sy)
            elif rng.randint(0, 1) == 0:
                p = a if rng.randint(0, 1) == 0 else b
            else:
                p = random_die(rng)
            order = [a, b, c]
            rng.shuffle(order)
            cases.append((order[0], order[1], order[2], p))
        elif mode == 7:
            a = random_die(rng)
            b = random_die(rng)
            p = a if rng.randint(0, 1) == 0 else (b if rng.randint(0, 1) == 0 else random_die(rng))
            order = [a, a, b]
            rng.shuffle(order)
            cases.append((order[0], order[1], order[2], p))
        elif mode == 8:
            a = random_die(rng)
            p = a if rng.randint(0, 1) == 0 else random_die(rng)
            cases.append((a, a, a, p))
        else:
            a, b, c = random_die(rng), random_die(rng), random_die(rng)
            if rng.randint(0, 1) == 0:
                mid_x = (a[0] + b[0]) // 2
                mid_y = (a[1] + b[1]) // 2
                p = make_die(mid_x, mid_y)
            else:
                p = a
            cases.append((a, b, c, p))
    return fmt_block(cases)


def make_exhaustive_cases():
    out = []
    d1 = (0, 0, TOTAL)
    d2 = (0, TOTAL, 0)
    d3 = (TOTAL, 0, 0)
    grid = []
    for x in (0, 2500, 5000, 7500, 10000):
        for y in (0, 2500, 5000, 7500, 10000):
            if x + y <= TOTAL:
                grid.append(make_die(x, y))
    cases_tri = []
    for p in grid:
        cases_tri.append((d1, d2, d3, p))
    out.append(("grid_std_simplex", fmt_block(cases_tri)))

    perms = list(itertools.permutations([d1, d2, d3]))
    cases_perm = []
    for perm in perms:
        for p in ((3000, 4000, 3000), (5000, 5000, 0), (0, 0, 10000), (1, 1, 9998)):
            cases_perm.append((perm[0], perm[1], perm[2], p))
    out.append(("all_permutations", fmt_block(cases_perm)))

    line_pts = [make_die(k * 2000, TOTAL - k * 2000) for k in range(6)]
    cases_col = []
    for i in range(6):
        for j in range(6):
            for k in range(6):
                if i <= j <= k and (i, j, k) in (
                    (0, 0, 5), (0, 2, 5), (0, 5, 5), (1, 1, 1), (1, 2, 3), (2, 2, 4), (0, 0, 0), (5, 5, 5)
                ):
                    for p in line_pts:
                        cases_col.append((line_pts[i], line_pts[j], line_pts[k], p))
    out.append(("collinear_grid", fmt_block(cases_col)))

    cases_small_line = []
    base = make_die(3000, 3000)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            p = make_die(3000 + dx, 3000 + dy)
            cases_small_line.append((make_die(2999, 3000), make_die(3001, 3000), base, p))
    out.append(("neighborhood_3x3", fmt_block(cases_small_line)))
    return out


def make_max_input(rng):
    cases = []
    target_bytes = 2_050_000
    total_len = 7
    while total_len < target_bytes:
        mode = rng.randint(0, 7)
        if mode < 4:
            a = make_die(rng.randint(1000, 4500), rng.randint(1000, 4500))
            b = make_die(rng.randint(1000, 4500), rng.randint(1000, 4500))
            c = make_die(rng.randint(1000, 4500), rng.randint(1000, 4500))
            p = make_die(rng.randint(1000, 4500), rng.randint(1000, 4500))
        elif mode == 4:
            a = make_die(1000, 2000)
            b = make_die(4000, 2000)
            c = make_die(2500, 2000)
            p = make_die(rng.randint(1000, 4000), 2000 + rng.randint(-1, 1))
        elif mode == 5:
            a = make_die(1234, 4321)
            b = make_die(2345, 3456)
            c = a
            p = make_die(rng.randint(1000, 4000), rng.randint(1000, 4000))
        elif mode == 6:
            a = make_die(3333, 3333)
            p = a if rng.randint(0, 1) == 0 else make_die(3333, 3334)
            b = a
            c = a
        else:
            a = make_die(1111, 1111)
            b = make_die(5555, 1111)
            c = make_die(3333, 1112)
            p = make_die(3333, 1111)
        block = fmt_case(a, b, c, p)
        cases.append(block)
        total_len += len(block) + 2
    return "\n\n".join(cases) + "\n\n0 0 0\n"


def make_max_output():
    case_yes = fmt_case((0, 0, TOTAL), (0, TOTAL, 0), (TOTAL, 0, 0), (3333, 3333, 3334))
    n = 40500
    return "\n\n".join([case_yes] * n) + "\n\n0 0 0\n"


def make_long_run(rng):
    cases = []
    for i in range(25000):
        k = i % 5
        if k == 0:
            cases.append(((0, 0, TOTAL), (0, TOTAL, 0), (TOTAL, 0, 0), (1, 1, TOTAL - 2)))
        elif k == 1:
            cases.append(((0, 0, TOTAL), (TOTAL, 0, 0), (5000, 0, 5000), (2500, 0, 7500)))
        elif k == 2:
            cases.append(((0, 0, TOTAL), (TOTAL, 0, 0), (5000, 0, 5000), (0, 0, TOTAL)))
        elif k == 3:
            cases.append(((3000, 4000, 3000), (3000, 4000, 3000), (3000, 4000, 3000), (3000, 4000, 3000)))
        else:
            x = rng.randint(1, TOTAL - 2)
            y = rng.randint(1, TOTAL - x - 1)
            cases.append(((0, 0, TOTAL), (0, TOTAL, 0), (TOTAL, 0, 0), make_die(x, y)))
    return fmt_block(cases)


def main():
    suite = Suite(
        "DICE",
        oracle_fraction,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=2_000_000,
        max_output_bytes=160_000,
    )

    sample_text = (
        "0 0 10000\n"
        "0 10000 0\n"
        "10000 0 0\n"
        "3000 4000 3000\n"
        "\n"
        "0 0 10000\n"
        "0 10000 0\n"
        "3000 4000 3000\n"
        "10000 0 0\n"
        "\n"
        "0 0 0\n"
    )
    suite.sample(sample_text)
    assert oracle_fraction(sample_text) == "YES\nNO\n"

    suite.add("02_tiny", "all_equal_match", fmt_block([
        ((3333, 3333, 3334), (3333, 3333, 3334), (3333, 3333, 3334), (3333, 3333, 3334)),
    ]))
    suite.add("02_tiny", "all_equal_mismatch", fmt_block([
        ((3333, 3333, 3334), (3333, 3333, 3334), (3333, 3333, 3334), (3333, 3334, 3333)),
    ]))
    suite.add("02_tiny", "empty_stream", "0 0 0\n")
    suite.add("02_tiny", "single_corner_dice", fmt_block([
        ((TOTAL, 0, 0), (TOTAL, 0, 0), (TOTAL, 0, 0), (TOTAL, 0, 0)),
        ((0, TOTAL, 0), (0, TOTAL, 0), (0, TOTAL, 0), (0, TOTAL, 0)),
        ((0, 0, TOTAL), (0, 0, TOTAL), (0, 0, TOTAL), (0, 0, TOTAL)),
        ((TOTAL, 0, 0), (TOTAL, 0, 0), (TOTAL, 0, 0), (0, TOTAL, 0)),
    ]))

    suite.add("03_boundary", "edges_and_vertices", fmt_block([
        ((0, 0, TOTAL), (0, TOTAL, 0), (TOTAL, 0, 0), (0, 0, TOTAL)),
        ((0, 0, TOTAL), (0, TOTAL, 0), (TOTAL, 0, 0), (0, TOTAL, 0)),
        ((0, 0, TOTAL), (0, TOTAL, 0), (TOTAL, 0, 0), (TOTAL, 0, 0)),
        ((0, 0, TOTAL), (0, TOTAL, 0), (TOTAL, 0, 0), (0, 5000, 5000)),
        ((0, 0, TOTAL), (0, TOTAL, 0), (TOTAL, 0, 0), (5000, 0, 5000)),
        ((0, 0, TOTAL), (0, TOTAL, 0), (TOTAL, 0, 0), (5000, 5000, 0)),
        ((0, 0, TOTAL), (0, TOTAL, 0), (TOTAL, 0, 0), (1, 1, TOTAL - 2)),
        ((0, 0, TOTAL), (0, TOTAL, 0), (TOTAL, 0, 0), (1, TOTAL - 2, 1)),
        ((0, 0, TOTAL), (0, TOTAL, 0), (TOTAL, 0, 0), (TOTAL - 2, 1, 1)),
        ((0, 0, TOTAL), (0, TOTAL, 0), (TOTAL, 0, 0), (1, 0, TOTAL - 1)),
        ((0, 0, TOTAL), (0, TOTAL, 0), (TOTAL, 0, 0), (0, 1, TOTAL - 1)),
    ]))
    suite.add("03_boundary", "collinear_endpoints", fmt_block([
        ((0, 0, TOTAL), (TOTAL, 0, 0), (5000, 0, 5000), (0, 0, TOTAL)),
        ((0, 0, TOTAL), (TOTAL, 0, 0), (5000, 0, 5000), (1, 0, TOTAL - 1)),
        ((0, 0, TOTAL), (TOTAL, 0, 0), (5000, 0, 5000), (TOTAL - 1, 0, 1)),
        ((0, 0, TOTAL), (TOTAL, 0, 0), (5000, 0, 5000), (TOTAL, 0, 0)),
        ((0, TOTAL, 0), (0, 0, TOTAL), (0, 5000, 5000), (0, 1, TOTAL - 1)),
        ((0, TOTAL, 0), (0, 0, TOTAL), (0, 5000, 5000), (0, TOTAL - 1, 1)),
        ((0, TOTAL, 0), (0, 0, TOTAL), (0, 5000, 5000), (0, 0, TOTAL)),
        ((0, TOTAL, 0), (0, 0, TOTAL), (0, 5000, 5000), (0, TOTAL, 0)),
        ((TOTAL, 0, 0), (0, TOTAL, 0), (3000, 7000, 0), (1, TOTAL - 1, 0)),
        ((TOTAL, 0, 0), (0, TOTAL, 0), (3000, 7000, 0), (TOTAL - 1, 1, 0)),
        ((TOTAL, 0, 0), (0, TOTAL, 0), (3000, 7000, 0), (TOTAL, 0, 0)),
        ((TOTAL, 0, 0), (0, TOTAL, 0), (3000, 7000, 0), (0, TOTAL, 0)),
    ]))
    suite.add("03_boundary", "one_unit_inside_and_outside_slanted", fmt_block([
        ((1000, 1000, 8000), (7000, 1000, 2000), (4000, 4000, 2000), (4000, 1001, 4999)),
        ((1000, 1000, 8000), (7000, 1000, 2000), (4000, 4000, 2000), (4000, 1000, 5000)),
        ((1000, 1000, 8000), (7000, 1000, 2000), (4000, 4000, 2000), (4000, 999, 5001)),
        ((1000, 1000, 8000), (7000, 1000, 2000), (4000, 4000, 2000), (2500, 2500, 5000)),
        ((1000, 1000, 8000), (7000, 1000, 2000), (4000, 4000, 2000), (2501, 2500, 4999)),
        ((1000, 1000, 8000), (7000, 1000, 2000), (4000, 4000, 2000), (2499, 2500, 5001)),
    ]))

    suite.add("04_structured", "orientations_and_duplicates", fmt_block([
        ((0, 0, TOTAL), (TOTAL, 0, 0), (0, TOTAL, 0), (2000, 2000, 6000)),
        ((0, 0, TOTAL), (0, TOTAL, 0), (TOTAL, 0, 0), (2000, 2000, 6000)),
        ((2000, 2000, 6000), (2000, 2000, 6000), (6000, 2000, 2000), (4000, 2000, 4000)),
        ((2000, 2000, 6000), (2000, 2000, 6000), (6000, 2000, 2000), (2000, 2000, 6000)),
        ((2000, 2000, 6000), (2000, 2000, 6000), (6000, 2000, 2000), (6000, 2000, 2000)),
        ((2000, 2000, 6000), (6000, 2000, 2000), (6000, 2000, 2000), (4000, 2000, 4000)),
        ((2000, 2000, 6000), (6000, 2000, 2000), (6000, 2000, 2000), (6000, 2000, 2000)),
        ((2000, 2000, 6000), (2000, 6000, 2000), (2000, 4000, 4000), (2000, 5000, 3000)),
        ((2000, 2000, 6000), (2000, 6000, 2000), (2000, 4000, 4000), (2001, 4000, 3999)),
        ((1000, 2000, 7000), (3000, 6000, 1000), (2000, 4000, 4000), (2500, 5000, 2500)),
        ((1000, 2000, 7000), (3000, 6000, 1000), (2000, 4000, 4000), (2500, 5001, 2499)),
    ]))
    suite.add("04_structured", "swapped_collinear_orders", fmt_block([
        ((1000, 2000, 7000), (5000, 2000, 3000), (3000, 2000, 5000), (2000, 2000, 6000)),
        ((5000, 2000, 3000), (1000, 2000, 7000), (3000, 2000, 5000), (2000, 2000, 6000)),
        ((3000, 2000, 5000), (1000, 2000, 7000), (5000, 2000, 3000), (4999, 2000, 3001)),
        ((3000, 2000, 5000), (5000, 2000, 3000), (1000, 2000, 7000), (1000, 2000, 7000)),
        ((3000, 2000, 5000), (5000, 2000, 3000), (1000, 2000, 7000), (5000, 2000, 3000)),
        ((3000, 2000, 5000), (5000, 2000, 3000), (1000, 2000, 7000), (3000, 2000, 5000)),
    ]))

    suite.add("05_adversarial", "skinny_and_near_collinear", fmt_block([
        ((0, 0, TOTAL), (TOTAL, 0, 0), (5000, 1, 4999), (5000, 1, 4999)),
        ((0, 0, TOTAL), (TOTAL, 0, 0), (5000, 1, 4999), (5000, 0, 5000)),
        ((0, 0, TOTAL), (TOTAL, 0, 0), (5000, 2, 4998), (5000, 1, 4999)),
        ((0, 0, TOTAL), (TOTAL - 1, 1, 0), (1, 0, TOTAL - 1), (5000, 1, 4999)),
        ((0, 0, TOTAL), (9999, 1, 0), (9998, 2, 0), (4999, 1, 5000)),
        ((0, 0, TOTAL), (9999, 1, 0), (9998, 2, 0), (5000, 1, 4999)),
        ((0, 0, TOTAL), (9999, 1, 0), (9997, 1, 2), (9998, 1, 1)),
        ((0, 0, TOTAL), (1, TOTAL - 1, 0), (2, TOTAL - 2, 0), (1, 4999, 5000)),
        ((0, 0, TOTAL), (1, TOTAL - 1, 0), (0, TOTAL, 0), (1, 5000, 4999)),
        ((0, 0, TOTAL), (1, 0, TOTAL - 1), (0, 1, TOTAL - 1), (1, 0, TOTAL - 1)),
        ((0, 0, TOTAL), (2, 0, TOTAL - 2), (0, 2, TOTAL - 2), (1, 1, TOTAL - 2)),
        ((0, 0, TOTAL), (3, 0, TOTAL - 3), (0, 3, TOTAL - 3), (1, 1, TOTAL - 2)),
    ]))
    suite.add("05_adversarial", "diagonal_slope_and_off_by_one", fmt_block([
        ((1000, 1000, 8000), (4999, 5000, 1), (2000, 2000, 6000), (3000, 3001, 3999)),
        ((1000, 1000, 8000), (4999, 5000, 1), (2000, 2000, 6000), (3000, 3000, 4000)),
        ((1000, 1000, 8000), (4999, 5000, 1), (2999, 3000, 4001), (3000, 3001, 3999)),
        ((1000, 1000, 8000), (4999, 5000, 1), (3000, 3000, 4000), (2999, 3000, 4001)),
        ((1000, 1000, 8000), (4999, 5000, 1), (3000, 3000, 4000), (3000, 3000, 4000)),
        ((0, 0, TOTAL), (9998, 1, 1), (4999, 0, 5001), (4999, 1, 5000)),
    ]))

    suite.random_cases(lambda rng, n: make_random_block(rng, n), seeds=36, per_seed=40)
    suite.exhaustive_cases(make_exhaustive_cases)

    rng_big = random.Random(20261222)
    max_in_text = make_max_input(rng_big)
    max_in_cases = parse_cases(max_in_text)
    for case in max_in_cases[:200]:
        assert oracle_fraction_solver(*case) == oracle_exact_int(*case)
    suite.add("08_max_input", "max_2mb_mixed", max_in_text, expected=oracle_fast(max_in_text))
    max_out_text = make_max_output()
    suite.add("09_max_output", "max_160kb_yes", max_out_text, expected="YES\n" * 40500)

    suite.add("10_format", "extra_whitespace_and_blank_lines", (
        "\n\n"
        "  0   0\t10000  \n"
        "0 10000 0\n"
        "10000 0 0\n"
        "3000 4000 3000\n"
        "\n\n\n"
        "0 0 10000\n"
        "0 10000 0\n"
        "3000 4000 3000\n"
        "10000 0 0\n"
        "0 0 10000\n"
        "0 10000 0\n"
        "10000 0 0\n"
        "3333 3333 3334\n"
        "\n   0   0   0   \n"
    ))

    suite.add("11_state", "state_transitions_and_lookalikes", fmt_block([
        ((0, 0, TOTAL), (0, TOTAL, 0), (TOTAL, 0, 0), (3333, 3333, 3334)),
        ((0, 0, TOTAL), (0, 0, TOTAL), (0, 0, TOTAL), (0, 0, TOTAL)),
        ((0, 0, TOTAL), (0, 0, TOTAL), (0, 0, TOTAL), (1, 0, TOTAL - 1)),
        ((0, 0, TOTAL), (TOTAL, 0, 0), (5000, 0, 5000), (2500, 0, 7500)),
        ((0, 0, TOTAL), (TOTAL, 0, 0), (5000, 0, 5000), (0, 0, TOTAL)),
        ((0, 0, TOTAL), (0, TOTAL, 0), (TOTAL, 0, 0), (0, 0, TOTAL)),
        ((0, 0, TOTAL), (0, TOTAL, 0), (TOTAL, 0, 0), (2500, 2500, 5000)),
        ((TOTAL, 0, 0), (0, TOTAL, 0), (0, 0, TOTAL), (2500, 2500, 5000)),
        ((0, TOTAL, 0), (0, 0, TOTAL), (TOTAL, 0, 0), (0, TOTAL, 0)),
        ((1000, 1000, 8000), (1000, 1000, 8000), (5000, 5000, 0), (3000, 3000, 4000)),
    ]))

    suite.add("12_numeric", "extreme_cross_and_dot_products", fmt_block([
        ((0, 0, TOTAL), (TOTAL, 0, 0), (0, TOTAL, 0), (1, 1, TOTAL - 2)),
        ((0, 0, TOTAL), (0, TOTAL, 0), (TOTAL, 0, 0), (1, 1, TOTAL - 2)),
        ((TOTAL, 0, 0), (0, TOTAL, 0), (5000, 5000, 0), (4999, 5001, 0)),
        ((TOTAL, 0, 0), (0, TOTAL, 0), (5000, 5000, 0), (0, TOTAL, 0)),
        ((TOTAL, 0, 0), (0, TOTAL, 0), (5000, 5000, 0), (TOTAL, 0, 0)),
        ((0, 0, TOTAL), (9999, 0, 1), (0, 9999, 1), (1, 1, TOTAL - 2)),
        ((0, 0, TOTAL), (9999, 1, 0), (9998, 2, 0), (9997, 1, 2)),
        ((10000, 0, 0), (0, 0, 10000), (5000, 0, 5000), (1, 0, 9999)),
        ((0, 10000, 0), (0, 0, 10000), (0, 5000, 5000), (0, 9999, 1)),
    ]))

    long_run_text = make_long_run(random.Random(20261223))
    suite.add("13_long_run", "repeated_mixed_25k", long_run_text, expected=oracle_fast(long_run_text))

    suite.add("14_extreme", "combined_max_span_cases", fmt_block([
        ((0, 0, TOTAL), (TOTAL, 0, 0), (0, TOTAL, 0), (1, 1, TOTAL - 2)),
        ((0, 0, TOTAL), (TOTAL, 0, 0), (0, TOTAL, 0), (1, TOTAL - 2, 1)),
        ((0, 0, TOTAL), (TOTAL, 0, 0), (0, TOTAL, 0), (TOTAL - 2, 1, 1)),
        ((TOTAL, 0, 0), (0, TOTAL, 0), (0, 0, TOTAL), (0, 1, TOTAL - 1)),
        ((TOTAL, 0, 0), (0, TOTAL, 0), (5000, 5000, 0), (1, TOTAL - 1, 0)),
        ((TOTAL, 0, 0), (0, TOTAL, 0), (5000, 5000, 0), (TOTAL - 1, 1, 0)),
        ((TOTAL, 0, 0), (0, TOTAL, 0), (5000, 5000, 0), (TOTAL, 0, 0)),
        ((0, 0, TOTAL), (9999, 1, 0), (5000, 1, 4999), (5000, 1, 4999)),
        ((0, 0, TOTAL), (9999, 1, 0), (5000, 0, 5000), (5000, 1, 4999)),
        ((0, 0, TOTAL), (0, 0, TOTAL), (0, 0, TOTAL), (0, 0, TOTAL)),
        ((TOTAL, 0, 0), (TOTAL, 0, 0), (TOTAL, 0, 0), (TOTAL, 0, 0)),
        ((0, TOTAL, 0), (0, TOTAL, 0), (0, TOTAL, 0), (0, TOTAL, 0)),
    ]))

    env_text = (
        "00000\t00000\t10000   \r\n"
        "00000 10000 00000\r\n"
        "10000\t00000\t00000\r\n"
        "03000 04000 03000   \r\n"
        "\r\n"
        "00000 00000 10000\r\n"
        "00000 10000 00000\r\n"
        "03000 04000 03000\r\n"
        "10000 00000 00000\r\n"
        "\r\n"
        "000 000 000"
    )
    suite.add("15_envelope", "crlf_tabs_leading_zeros_no_eof_nl", env_text, expected="YES\nNO\n", raw=True)

    suite.skip(
        "16_recursion",
        "Each test case has exactly three dice and one target with no graph, tree, or recursive structure.",
    )
    suite.skip(
        "17_memory",
        "Every test case uses constant memory for four integer triples processed online without storing input.",
    )

    precision_cases = []
    for k in (1, 2, 3, 5, 7, 11, 13, 9997, 9998, 9999):
        a = (0, 0, TOTAL)
        b = (9999, 1, 0)
        c = (k, 0, TOTAL - k)
        precision_cases.append((a, b, c, (k, 1, TOTAL - k - 1)))
        precision_cases.append((a, b, c, (k + 1, 1, TOTAL - k - 2) if k + 1 <= 9999 else (k, 0, TOTAL - k)))
    precision_cases.append(((0, 0, TOTAL), (9999, 1, 0), (1, 0, TOTAL - 1), (4999, 0, 5001)))
    precision_cases.append(((0, 0, TOTAL), (9999, 1, 0), (1, 0, TOTAL - 1), (5000, 1, 4999)))
    precision_cases.append(((0, 0, TOTAL), (9999, 1, 0), (4999, 0, 5001), (5000, 1, 4999)))
    precision_cases.append(((1, 1, 9998), (9997, 2, 1), (4999, 1, 5000), (4999, 2, 4999)))
    precision_cases.append(((1, 1, 9998), (9997, 2, 1), (4999, 2, 4999), (4999, 1, 5000)))
    suite.add("18_precision", "exact_rational_boundaries", fmt_block(precision_cases))

    suite.skip(
        "19_collision",
        "The algorithm uses direct integer geometry on four points without hash tables, maps, or key lookups.",
    )

    suite.add("20_heuristic_trap", "classic_swerc_traps", fmt_block([
        ((3000, 3000, 4000), (3000, 3000, 4000), (3000, 3000, 4000), (3000, 3000, 4000)),
        ((3000, 3000, 4000), (3000, 3000, 4000), (6000, 1000, 3000), (3000, 3000, 4000)),
        ((3000, 3000, 4000), (3000, 3000, 4000), (6000, 1000, 3000), (4000, 2333, 3667)),
        ((0, 0, TOTAL), (0, TOTAL, 0), (TOTAL, 0, 0), (2000, 0, 8000)),
        ((0, 0, TOTAL), (0, TOTAL, 0), (TOTAL, 0, 0), (0, 0, TOTAL)),
        ((0, 0, TOTAL), (0, TOTAL, 0), (0, 5000, 5000), (0, 2500, 7500)),
        ((0, 0, TOTAL), (0, TOTAL, 0), (0, 5000, 5000), (0, 0, TOTAL)),
        ((0, 0, TOTAL), (0, TOTAL, 0), (0, 5000, 5000), (0, TOTAL, 0)),
        ((0, 0, TOTAL), (0, TOTAL, 0), (TOTAL, 0, 0), (3000, 4000, 3000)),
        ((0, 0, TOTAL), (TOTAL, 0, 0), (0, TOTAL, 0), (3000, 4000, 3000)),
        ((5000, 0, 5000), (5000, 1000, 4000), (5000, 5000, 0), (5000, 2000, 3000)),
        ((5000, 0, 5000), (5000, 1000, 4000), (5000, 5000, 0), (5001, 2000, 2999)),
    ]))

    suite.write()


if __name__ == "__main__":
    main()
