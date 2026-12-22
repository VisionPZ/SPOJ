#!/usr/bin/env python3
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def cross(origin, first, second):
    return (first[0] - origin[0]) * (second[1] - origin[1]) - (
        first[1] - origin[1]
    ) * (second[0] - origin[0])


def lower_chain(points):
    best_by_x = {}
    for x, y in points:
        if x not in best_by_x or y < best_by_x[x]:
            best_by_x[x] = y
    ordered = sorted(best_by_x.items())
    chain = []
    for pt in ordered:
        while len(chain) >= 2 and cross(chain[-2], chain[-1], pt) <= 0:
            chain.pop()
        chain.append(pt)
    return chain


def upper_chain(points):
    best_by_x = {}
    for x, y in points:
        if x not in best_by_x or y > best_by_x[x]:
            best_by_x[x] = y
    ordered = sorted(best_by_x.items())
    chain = []
    for pt in ordered:
        while len(chain) >= 2 and cross(chain[-2], chain[-1], pt) >= 0:
            chain.pop()
        chain.append(pt)
    return chain


def slope_cmp(first_vec, second_vec):
    left = first_vec[1] * second_vec[0]
    right = second_vec[1] * first_vec[0]
    if left < right:
        return -1
    if left > right:
        return 1
    return 0


def can_separate_above(lower_set, upper_set):
    upper_env = upper_chain(lower_set)
    lower_env = lower_chain(upper_set)
    rev_upper = list(reversed(upper_env))
    upper_slopes = [
        (lower_env[i + 1][0] - lower_env[i][0], lower_env[i + 1][1] - lower_env[i][1])
        for i in range(len(lower_env) - 1)
    ]
    lower_slopes = [
        (rev_upper[i][0] - rev_upper[i + 1][0], rev_upper[i][1] - rev_upper[i + 1][1])
        for i in range(len(rev_upper) - 1)
    ]
    if not upper_slopes and not lower_slopes:
        return lower_env[0][1] > rev_upper[0][1]
    upper_idx = 0
    lower_idx = 0
    while upper_idx < len(upper_slopes) or lower_idx < len(lower_slopes):
        if upper_idx == len(upper_slopes):
            slope = lower_slopes[lower_idx]
            lower_step = True
            upper_step = False
        elif lower_idx == len(lower_slopes):
            slope = upper_slopes[upper_idx]
            upper_step = True
            lower_step = False
        else:
            cmp_val = slope_cmp(upper_slopes[upper_idx], lower_slopes[lower_idx])
            if cmp_val < 0:
                slope = upper_slopes[upper_idx]
                upper_step = True
                lower_step = False
            elif cmp_val > 0:
                slope = lower_slopes[lower_idx]
                lower_step = True
                upper_step = False
            else:
                slope = upper_slopes[upper_idx]
                upper_step = True
                lower_step = True
        dx_gap = lower_env[upper_idx][0] - rev_upper[lower_idx][0]
        dy_gap = lower_env[upper_idx][1] - rev_upper[lower_idx][1]
        if dy_gap * slope[0] > slope[1] * dx_gap:
            return True
        if upper_step:
            upper_idx += 1
        if lower_step:
            lower_idx += 1
    return False


def solve_dataset(black, white):
    min_bx = min(p[0] for p in black)
    max_bx = max(p[0] for p in black)
    min_wx = min(p[0] for p in white)
    max_wx = max(p[0] for p in white)
    if max_bx < min_wx or max_wx < min_bx:
        return True
    return can_separate_above(white, black) or can_separate_above(black, white)


def brute_separable(black, white):
    directions = []
    combined = black + white
    for i in range(len(combined)):
        for j in range(i + 1, len(combined)):
            dx = combined[j][0] - combined[i][0]
            dy = combined[j][1] - combined[i][1]
            if dx != 0 or dy != 0:
                directions.append((-dy, dx))
                directions.append((dy, -dx))
    for bx, by in black:
        for wx, wy in white:
            dx = wx - bx
            dy = wy - by
            if dx != 0 or dy != 0:
                directions.append((dx, dy))
                directions.append((-dx, -dy))
    for vx, vy in directions:
        max_b = max(vx * x + vy * y for x, y in black)
        min_w = min(vx * x + vy * y for x, y in white)
        if max_b < min_w:
            return True
    return False


def oracle(text):
    tokens = text.split()
    pos = 0
    out = []
    while pos + 1 < len(tokens):
        black_count = int(tokens[pos])
        white_count = int(tokens[pos + 1])
        pos += 2
        if black_count == 0 and white_count == 0:
            break
        black = []
        for _ in range(black_count):
            black.append((int(tokens[pos]), int(tokens[pos + 1])))
            pos += 2
        white = []
        for _ in range(white_count):
            white.append((int(tokens[pos]), int(tokens[pos + 1])))
            pos += 2
        out.append("YES" if solve_dataset(black, white) else "NO")
    return "\n".join(out) + ("\n" if out else "")


def format_dataset(black, white, sep=" ", line_end="\n"):
    lines = [f"{len(black)}{sep}{len(white)}"]
    for x, y in black:
        lines.append(f"{x}{sep}{y}")
    for x, y in white:
        lines.append(f"{x}{sep}{y}")
    return line_end.join(lines) + line_end


def pack(datasets, terminator="0 0\n"):
    return "".join(format_dataset(b, w) for b, w in datasets) + terminator


def circle_points(count, cx, cy, rx, ry, phase=0.0):
    seen = set()
    pts = []
    k = 0
    while len(pts) < count:
        angle = phase + 2.0 * math.pi * (k / (count * 3.0))
        x = max(0, min(10000, int(round(cx + rx * math.cos(angle)))))
        y = max(0, min(10000, int(round(cy + ry * math.sin(angle)))))
        if (x, y) not in seen:
            seen.add((x, y))
            pts.append((x, y))
        k += 1
    return pts


def unique_circle(count, cx, cy, rx, ry, forbidden=None):
    used = set(forbidden) if forbidden else set()
    pts = []
    for i in range(count * 8):
        angle = 2.0 * math.pi * i / (count * 2.0)
        x = max(0, min(10000, int(round(cx + rx * math.cos(angle)))))
        y = max(0, min(10000, int(round(cy + ry * math.sin(angle)))))
        if (x, y) not in used:
            used.add((x, y))
            pts.append((x, y))
            if len(pts) == count:
                return pts
    return pts


def verify_oracle_against_brute():
    known = [
        ([(100, 100)], [(200, 100)], True),
        ([(300, 300)], [(100, 100), (500, 500)], False),
        ([(0, 0), (1000, 1000)], [(1000, 0), (0, 1000)], False),
        ([(0, 100), (4999, 102), (10000, 103)], [(5001, 102), (10000, 102), (0, 101)], False),
        ([(0, 0), (1000, 0), (0, 1000)], [(100, 100)], False),
        ([(0, 0), (500, 700)], [(1000, 1400), (1500, 2100)], True),
    ]
    for black, white, expected in known:
        got = solve_dataset(black, white)
        brute = brute_separable(black, white)
        assert got == expected, f"oracle mismatch: {got} != {expected} on {black}, {white}"
        assert brute == expected, f"brute mismatch: {brute} != {expected} on {black}, {white}"
    rng = random.Random(123456)
    for _ in range(80):
        b_cnt = rng.randint(1, 8)
        w_cnt = rng.randint(1, 8)
        used = set()
        pts = []
        while len(pts) < b_cnt + w_cnt:
            p = (rng.randint(0, 10), rng.randint(0, 10))
            if p not in used:
                used.add(p)
                pts.append(p)
        b_pts = pts[:b_cnt]
        w_pts = pts[b_cnt:]
        assert solve_dataset(b_pts, w_pts) == brute_separable(b_pts, w_pts)


SAMPLE = """3 3
100 700
200 200
600 600
500 100
500 300
800 500
3 3
100 300
400 600
400 100
600 400
500 900
300 300
3 4
300 300
500 300
400 600
100 100
200 900
500 900
800 100
1 2
300 300
100 100
500 500
1 1
100 100
200 100
2 2
0 0
500 700
1000 1400
1500 2100
2 2
0 0
1000 1000
1000 0
0 1000
3 3
0 100
4999 102
10000 103
5001 102
10000 102
0 101
3 3
100 100
200 100
100 200
0 0
400 0
0 400
3 3
2813 1640
2583 2892
2967 1916
541 3562
9298 3686
7443 7921
0 0
"""


def make_random_block(rng, per_seed):
    datasets = []
    for _ in range(per_seed):
        if rng.random() < 0.03:
            b_cnt = rng.randint(20, 60)
            w_cnt = rng.randint(20, 60)
            coord_max = 10000
        elif rng.random() < 0.45:
            b_cnt = rng.randint(1, 6)
            w_cnt = rng.randint(1, 6)
            coord_max = 12
        else:
            b_cnt = rng.randint(1, 10)
            w_cnt = rng.randint(1, 10)
            coord_max = 10000
        used = set()
        if rng.random() < 0.2:
            cx_b = rng.randint(0, coord_max)
            cy_b = rng.randint(0, coord_max)
            cx_w = rng.randint(0, coord_max)
            cy_w = rng.randint(0, coord_max)
            spread = max(2, coord_max // 3)
            b_pts = []
            while len(b_pts) < b_cnt:
                p = (
                    max(0, min(coord_max, cx_b + rng.randint(-spread, spread))),
                    max(0, min(coord_max, cy_b + rng.randint(-spread, spread))),
                )
                if p not in used:
                    used.add(p)
                    b_pts.append(p)
            w_pts = []
            while len(w_pts) < w_cnt:
                p = (
                    max(0, min(coord_max, cx_w + rng.randint(-spread, spread))),
                    max(0, min(coord_max, cy_w + rng.randint(-spread, spread))),
                )
                if p not in used:
                    used.add(p)
                    w_pts.append(p)
        else:
            pts = []
            while len(pts) < b_cnt + w_cnt:
                p = (rng.randint(0, coord_max), rng.randint(0, coord_max))
                if p not in used:
                    used.add(p)
                    pts.append(p)
            b_pts = pts[:b_cnt]
            w_pts = pts[b_cnt:]
        datasets.append((b_pts, w_pts))
    return pack(datasets)


def make_convex_pair(count, gap, center_y=5000):
    black = []
    white = []
    for i in range(count):
        angle = 2.0 * math.pi * i / count
        bx = int(round(2500 + 2000 * math.cos(angle)))
        by = int(round(center_y + 2000 * math.sin(angle)))
        wx = int(round(6500 + gap + 2000 * math.cos(angle)))
        wy = int(round(center_y + 2000 * math.sin(angle)))
        black.append((bx, by))
        white.append((wx, wy))
    return black, white


def make_nonoverlap_max(count, seed_offset):
    rng = random.Random(9000 + seed_offset)
    used = set()
    black = []
    while len(black) < count:
        p = (rng.randint(1000, 4999), rng.randint(1000, 9999))
        if p not in used:
            used.add(p)
            black.append(p)
    white = []
    while len(white) < count:
        p = (rng.randint(5001, 9999), rng.randint(1000, 9999))
        if p not in used:
            used.add(p)
            white.append(p)
    return black, white


def build_suite():
    verify_oracle_against_brute()
    suite = Suite(
        "SPOINTS",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=240000,
        max_output_bytes=4000,
    )
    suite.sample(SAMPLE)

    suite.add("02_tiny", "adjacent_pair", pack([([(0, 0)], [(1, 0)])]))
    suite.add("02_tiny", "diagonal_pair", pack([([(0, 0)], [(1, 1)])]))
    suite.add("02_tiny", "vertical_pair", pack([([(5, 1)], [(5, 9)])]))
    suite.add("02_tiny", "collinear_inside", pack([([(2, 2)], [(1, 1), (3, 3)])]))
    suite.add("02_tiny", "collinear_outside", pack([([(4, 4)], [(1, 1), (3, 3)])]))
    suite.add(
        "02_tiny",
        "two_vs_one_mix",
        pack([
            ([(1, 1), (3, 3)], [(2, 2)]),
            ([(1, 1), (3, 3)], [(0, 0)]),
            ([(0, 0), (1, 0)], [(0, 1), (1, 1)]),
            ([(0, 0), (1, 1)], [(0, 1), (1, 0)]),
        ]),
    )

    suite.add(
        "03_boundary",
        "corners_and_extremes",
        pack([
            ([(0, 0)], [(10000, 10000)]),
            ([(0, 0), (10000, 10000)], [(0, 10000), (10000, 0)]),
            ([(0, 0), (10000, 0)], [(5000, 0)]),
            ([(0, 0), (0, 10000)], [(0, 5000)]),
            ([(0, 0), (10000, 0)], [(0, 1), (10000, 1)]),
            ([(10000, 0), (10000, 10000)], [(9999, 0), (9999, 10000)]),
        ]),
    )
    suite.add(
        "03_boundary",
        "max_one_side",
        pack([
            ([(i * 100, 0) for i in range(100)], [(5000, 1)]),
            ([(i * 100, 0) for i in range(100)], [(5050, 0)]),
            ([(0, i * 100) for i in range(100)], [(1, 5000)]),
            ([(0, i * 100) for i in range(100)], [(0, 5050)]),
            ([(5000, 1)], [(i * 100, 0) for i in range(100)]),
        ]),
    )
    suite.add(
        "03_boundary",
        "single_unit_gaps",
        pack([
            ([(4999, 5000), (5000, 4999)], [(5000, 5000), (5001, 5000)]),
            ([(4999, 5000), (5001, 5000)], [(5000, 4999), (5000, 5001)]),
            ([(4999, 4999), (5000, 5000)], [(5001, 5001), (5002, 5002)]),
            ([(0, 0), (10000, 9999)], [(0, 1), (10000, 10000)]),
            ([(0, 0), (9999, 10000)], [(1, 0), (10000, 10000)]),
        ]),
    )

    suite.add(
        "04_structured",
        "checkerboard",
        pack([
            (
                [(i * 100, j * 100) for i in range(6) for j in range(6) if (i + j) % 2 == 0],
                [(i * 100, j * 100) for i in range(6) for j in range(6) if (i + j) % 2 == 1],
            ),
            (
                [(i * 100, j * 100) for i in range(10) for j in range(5)],
                [(i * 100, j * 100) for i in range(10) for j in range(5, 10)],
            ),
            (
                [(i * 100, j * 100) for i in range(5) for j in range(10)],
                [(i * 100, j * 100) for i in range(5, 10) for j in range(10)],
            ),
        ]),
    )
    suite.add(
        "04_structured",
        "collinear_patterns",
        pack([
            ([(i * 2, i * 2) for i in range(100)], [(i * 2 + 1, i * 2 + 1) for i in range(100)]),
            ([(i, i) for i in range(100)], [(i + 100, i + 100) for i in range(100)]),
            ([(i * 3, 100) for i in range(50)], [(i * 3 + 150, 100) for i in range(50)]),
            ([(500, i * 3) for i in range(50)], [(500, i * 3 + 2) for i in range(50)]),
        ]),
    )
    suite.add(
        "04_structured",
        "concentric_and_l_shapes",
        pack([
            (unique_circle(50, 5000, 5000, 4000, 4000), unique_circle(50, 5000, 5000, 2000, 2000)),
            ([(0, i) for i in range(20)] + [(i, 0) for i in range(1, 20)], [(i, i) for i in range(1, 20)]),
            ([(0, i) for i in range(20)] + [(i, 0) for i in range(1, 20)], [(100 + i, 100 + i) for i in range(20)]),
        ]),
    )

    suite.add(
        "05_adversarial",
        "near_parallel_cross",
        pack([
            ([(0, 100), (4999, 102), (10000, 103)], [(0, 101), (5001, 102), (10000, 102)]),
            ([(0, 0), (10000, 1)], [(0, 1), (10000, 0)]),
            ([(0, 0), (9999, 1)], [(0, 1), (10000, 2)]),
            ([(0, 0), (10000, 9999)], [(1, 1), (9999, 9998)]),
            ([(0, 0), (5000, 5000), (10000, 10000)], [(5001, 5000), (10000, 9999)]),
        ]),
    )
    suite.add(
        "05_adversarial",
        "kissing_convex_hulls",
        pack([
            make_convex_pair(100, -1),
            make_convex_pair(100, 0),
            make_convex_pair(100, 1),
            make_convex_pair(100, 2),
        ]),
    )
    suite.add(
        "05_adversarial",
        "point_on_long_diagonal",
        pack([
            ([(0, 0), (9999, 10000)], [(3333, 3333)]),
            ([(0, 0), (10000, 10000)], [(3333, 3333)]),
            ([(0, 0), (9998, 10000)], [(4999, 5000)]),
            ([(0, 0), (9998, 10000)], [(4999, 5001)]),
            ([(0, 0), (9998, 10000)], [(4999, 4999)]),
            ([(0, 0), (9999, 9999)], [(10000, 10000)]),
        ]),
    )

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        items = []
        tiny_grid = [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1), (0, 2), (1, 2), (2, 2)]
        mask_sets = []
        for idx in range(1, 256, 37):
            sub = tiny_grid[:6]
            b = [sub[i] for i in range(6) if (idx >> i) & 1]
            w = [sub[i] for i in range(6) if not ((idx >> i) & 1)]
            if b and w:
                mask_sets.append((b, w))
        items.append(("grid_3x2_all", pack(mask_sets)))
        line_cases = []
        for mask in range(1, (1 << 6) - 1):
            b = [(i, 0) for i in range(6) if (mask >> i) & 1]
            w = [(i, 0) for i in range(6) if not ((mask >> i) & 1)]
            line_cases.append((b, w))
        items.append(("collinear_6_all", pack(line_cases)))
        square_cases = []
        corners = [(0, 0), (1, 0), (0, 1), (1, 1)]
        for mask in range(1, (1 << 4) - 1):
            b = [corners[i] for i in range(4) if (mask >> i) & 1]
            w = [corners[i] for i in range(4) if not ((mask >> i) & 1)]
            square_cases.append((b, w))
        items.append(("unit_square_all", pack(square_cases)))
        return items

    suite.exhaustive_cases(make_exhaustive)

    max_in_datasets = [make_nonoverlap_max(100, i) for i in range(120)]
    suite.add("08_max_input", "hundred_max_datasets", pack(max_in_datasets))

    max_out_datasets = []
    for i in range(1000):
        x0 = (i * 7) % 9900
        y0 = (i * 13) % 9900
        if i % 5 == 0:
            max_out_datasets.append(([(x0, y0)], [(x0 + 2, y0)]))
        elif i % 5 == 1:
            max_out_datasets.append(([(x0, y0), (x0 + 2, y0 + 2)], [(x0 + 1, y0 + 1)]))
        else:
            max_out_datasets.append(([(x0, y0)], [(x0, y0 + 1)]))
    suite.add("09_max_output", "thousand_datasets", pack(max_out_datasets))

    fmt_text = (
        "\n\n  3   3  \n"
        "  100  700\n200\t200\n600 600\n"
        "\n500 100 \n500 300\n800 500\n\n"
        "2 2\n0 0\n1000 1000\n1000 0\n0 1000\n\n"
        "  0   0  \n"
    )
    suite.add("10_format", "blank_and_tabs", fmt_text)

    state_datasets = []
    for rep in range(8):
        if rep % 2 == 0:
            state_datasets.append(make_convex_pair(100, 10))
            state_datasets.append(([(0, 0)], [(1, 1)]))
        else:
            state_datasets.append(make_convex_pair(100, -50))
            state_datasets.append(([(0, 0), (10, 10)], [(5, 5)]))
    suite.add("11_state", "alternating_large_small", pack(state_datasets))
    identical_yes = ([(10, 10), (20, 10), (10, 20)], [(50, 50), (60, 50), (50, 60)])
    identical_no = ([(10, 10), (30, 10), (20, 30)], [(20, 15)])
    suite.add("11_state", "repeated_identical", pack([identical_yes, identical_no] * 25))

    suite.add(
        "12_numeric",
        "max_cross_products",
        pack([
            ([(0, 0), (10000, 10000)], [(0, 10000), (10000, 0)]),
            ([(0, 0), (10000, 9999), (9999, 10000)], [(10000, 10000)]),
            ([(0, 0), (10000, 9999)], [(1, 1), (9999, 9998)]),
            ([(0, 1), (9999, 10000)], [(1, 0), (10000, 9999)]),
            ([(0, 0), (1, 10000)], [(1, 0), (2, 10000)]),
            ([(0, 0), (1, 10000)], [(10000, 0), (9999, 10000)]),
        ]),
    )

    long_run_datasets = []
    for i in range(100):
        gap = -2 if i % 2 == 0 else 2
        long_run_datasets.append(make_convex_pair(100, gap, center_y=4500 + (i % 10) * 100))
    suite.add("13_long_run", "hundred_hull_pairs", pack(long_run_datasets))

    extreme_datasets = []
    for i in range(50):
        black = unique_circle(100, 3000, 5000, 2999, 4999)
        white = unique_circle(100, 7000, 5000, 2999, 4999, forbidden=black)
        extreme_datasets.append((black, white))
        b2 = unique_circle(100, 4000, 5000, 3999, 4999)
        w2 = unique_circle(100, 6000, 5000, 3999, 4999, forbidden=b2)
        extreme_datasets.append((b2, w2))
    suite.add("14_extreme", "max_hulls_full_span", pack(extreme_datasets))

    crlf_text = (
        "3 3\r\n100 700\r\n200 200\r\n600 600\r\n500 100\r\n500 300\r\n800 500\r\n"
        "2 2\r\n0 0\r\n1000 1000\r\n1000 0\r\n0 1000\r\n"
        "0 0\r\n"
    )
    suite.add("15_envelope", "crlf_lines", crlf_text, raw=True, expected="YES\nNO\n")
    no_eol_text = "1 1\n0 0\n1 0\n1 2\n3 3\n1 1\n5 5\n0 0"
    suite.add("15_envelope", "no_trailing_newline", no_eol_text, raw=True, expected="YES\nNO\n")
    leading_zeros = (
        "0003 0003\n"
        "00100 00700\n00200 00200\n00600 00600\n"
        "00500 00100\n00500 00300\n00800 00500\n"
        "00 00\n"
    )
    suite.add("15_envelope", "leading_zeros", leading_zeros)
    tabs_trailing = "1\t2   \n  300\t300\n100 100  \n500\t500\n   \n0\t0  "
    suite.add("15_envelope", "tabs_trailing_eof", tabs_trailing, raw=True, expected="NO\n")

    suite.skip(
        "16_recursion",
        "All algorithms are iterative monotone chain and segment tests with no recursion or graph depth in the statement.",
    )

    mem_datasets = [make_convex_pair(100, (i % 5) - 2) for i in range(60)]
    suite.add("17_memory", "repeated_max_hulls", pack(mem_datasets))

    suite.add(
        "18_precision",
        "rational_near_misses",
        pack([
            ([(0, 0), (9999, 9998)], [(3333, 3333)]),
            ([(0, 0), (9999, 9998)], [(3333, 3332)]),
            ([(0, 0), (9997, 9999)], [(4998, 4999)]),
            ([(0, 0), (9997, 9999)], [(4999, 5000)]),
            ([(0, 0), (10000, 3)], [(3333, 1), (6667, 2)]),
            ([(0, 0), (10000, 3)], [(3334, 1), (6666, 2)]),
            ([(0, 0), (9999, 1)], [(5000, 0), (5000, 1)]),
        ]),
    )

    suite.skip(
        "19_collision",
        "The problem compares integer coordinates geometrically and uses no hash table, hash map, or keyed bucket container.",
    )

    suite.add(
        "20_heuristic_trap",
        "bbox_centroid_star",
        pack([
            ([(0, 0), (1000, 1000), (100, 900)], [(900, 100), (1000, 0), (100, 0)]),
            ([(0, 0), (100, 0), (50, 100)], [(0, 100), (100, 100), (50, 0)]),
            ([(0, 0), (1000, 1000)], [(0, 1000), (1000, 0)]),
            ([(0, 0)] + [(i * 10, 1000) for i in range(1, 50)], [(5, 500)]),
            ([(0, 0), (2, 100), (100, 0)], [(1, 1), (99, 99), (100, 100)]),
            ([(i, i) for i in range(50)], [(i, i + 1) for i in range(50)]),
            ([(0, 0), (100, 100), (0, 200)], [(100, 0), (200, 100), (100, 200)]),
        ]),
    )

    report = suite.write()
    print(
        f"SPOINTS suite written: level={report['suite_level']} "
        f"cases={report['case_count']} seeds={report['random_seed_count']} "
        f"max_in={report['max_input_bytes']} max_out={report['max_output_bytes']}"
    )


if __name__ == "__main__":
    build_suite()
