#!/usr/bin/env python3
from fractions import Fraction
import math
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite


def is_float_token(token):
    return ("." in token) or ("e" in token) or ("E" in token)


def parse_case_tokens(text):
    tokens = text.split()
    if not tokens:
        return []
    case_count = int(tokens[0])
    pos = 1
    cases = []
    for _ in range(case_count):
        vertex_count = int(tokens[pos])
        pos += 1
        raw_verts = tokens[pos : pos + 2 * vertex_count]
        pos += 2 * vertex_count
        hole_count = int(tokens[pos])
        pos += 1
        raw_holes = tokens[pos : pos + 2 * hole_count]
        pos += 2 * hole_count
        use_float = any(is_float_token(tok) for tok in raw_verts) or any(
            is_float_token(tok) for tok in raw_holes
        )
        if use_float:
            verts = [
                (Fraction(raw_verts[2 * i]), Fraction(raw_verts[2 * i + 1]))
                for i in range(vertex_count)
            ]
            holes = [
                (Fraction(raw_holes[2 * i]), Fraction(raw_holes[2 * i + 1]))
                for i in range(hole_count)
            ]
        else:
            verts = [
                (int(raw_verts[2 * i]), int(raw_verts[2 * i + 1]))
                for i in range(vertex_count)
            ]
            holes = [
                (int(raw_holes[2 * i]), int(raw_holes[2 * i + 1]))
                for i in range(hole_count)
            ]
        cases.append((use_float, verts, holes))
    return cases


def point_on_segment(px, py, ax, ay, bx, by):
    if px < (ax if ax < bx else bx) or px > (ax if ax > bx else bx):
        return False
    if py < (ay if ay < by else by) or py > (ay if ay > by else by):
        return False
    return (bx - ax) * (py - ay) - (by - ay) * (px - ax) == 0


def solve_case_exact(use_float, verts, holes):
    n = len(verts)
    if n < 3:
        return "0.000 0 1"
    origin_x, origin_y = verts[0]
    double_area = 0
    for i in range(1, n - 1):
        ax = verts[i][0] - origin_x
        ay = verts[i][1] - origin_y
        bx = verts[i + 1][0] - origin_x
        by = verts[i + 1][1] - origin_y
        double_area += ax * by - ay * bx
    if double_area < 0:
        double_area = -double_area
    has_pos = False
    has_neg = False
    for i in range(n):
        p0 = verts[i]
        p1 = verts[(i + 1) % n]
        p2 = verts[(i + 2) % n]
        turn = (p1[0] - p0[0]) * (p2[1] - p1[1]) - (p1[1] - p0[1]) * (p2[0] - p1[0])
        if turn > 0:
            has_pos = True
        elif turn < 0:
            has_neg = True
    is_convex = 0 if (has_pos and has_neg) else 1
    xs = [p[0] for p in verts]
    ys = [p[1] for p in verts]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    edges = [(verts[i], verts[(i + 1) % n]) for i in range(n)]
    inside_count = 0
    for px, py in holes:
        if px <= min_x or px >= max_x or py <= min_y or py >= max_y:
            continue
        winding = 0
        on_edge = False
        for (ax, ay), (bx, by) in edges:
            if point_on_segment(px, py, ax, ay, bx, by):
                on_edge = True
                break
            if ay <= py:
                if by > py:
                    if (bx - ax) * (py - ay) - (by - ay) * (px - ax) > 0:
                        winding += 1
            else:
                if by <= py:
                    if (bx - ax) * (py - ay) - (by - ay) * (px - ax) < 0:
                        winding -= 1
        if (not on_edge) and winding != 0:
            inside_count += 1
    if use_float:
        area_str = f"{float(double_area):.3f}"
    else:
        area_str = f"{double_area}.000"
    return f"{area_str} {inside_count} {is_convex}"


def oracle(text):
    out_lines = []
    for use_float, verts, holes in parse_case_tokens(text):
        out_lines.append(solve_case_exact(use_float, verts, holes))
    return "\n".join(out_lines) + ("\n" if out_lines else "")


def format_case(verts, holes):
    parts = [str(len(verts))]
    parts.extend(f"{x} {y}" for x, y in verts)
    parts.append(str(len(holes)))
    parts.extend(f"{x} {y}" for x, y in holes)
    return "\n".join(parts)


def wrap_cases(case_strings):
    return f"{len(case_strings)}\n" + "\n".join(case_strings) + "\n"


def make_regular_polygon(count, radius, cx=0, cy=0, scale_y=1):
    verts = []
    seen = set()
    for i in range(count):
        angle = 2.0 * math.pi * i / count
        vx = cx + int(round(radius * math.cos(angle)))
        vy = cy + int(round(radius * scale_y * math.sin(angle)))
        if (vx, vy) not in seen:
            seen.add((vx, vy))
            verts.append((vx, vy))
    return verts


def make_star_polygon(count, outer_r, inner_r, cx=0, cy=0):
    verts = []
    for i in range(count):
        angle = 2.0 * math.pi * i / count
        r = outer_r if (i % 2 == 0) else inner_r
        vx = cx + int(round(r * math.cos(angle)))
        vy = cy + int(round(r * math.sin(angle)))
        if not verts or verts[-1] != (vx, vy):
            verts.append((vx, vy))
    if len(verts) > 1 and verts[0] == verts[-1]:
        verts.pop()
    return verts


def make_simple_diag_comb(max_vertices=199, base_y=0, high_y=100000, low_y=1000, x_step=1000):
    teeth = (max_vertices - 3) // 4
    right_x = (4 * teeth + 2) * x_step
    verts = [(0, base_y), (right_x, base_y)]
    for i in range(teeth - 1, -1, -1):
        base_x = (4 * i + 2) * x_step
        verts.append((base_x + 2 * x_step, high_y + 7 * i + 3))
        verts.append((base_x + x_step, low_y + 5 * i + 1))
        verts.append((base_x, low_y + 5 * i + 2))
        verts.append((base_x - x_step, high_y + 7 * i + 4))
    verts.append((0, high_y + 7 * teeth + 9))
    return verts[:max_vertices]


def make_simple_spiral_box():
    return [
        (0, 0), (10, 0), (10, 10), (2, 10), (2, 2), (8, 2),
        (8, 8), (4, 8), (4, 4), (6, 4), (6, 6), (5, 6),
        (5, 5), (7, 5), (7, 3), (3, 3), (3, 9), (9, 9),
        (9, 1), (0, 1),
    ]


def make_random_star(rng, vertex_count, min_r, max_r, cx=0, cy=0):
    angles = sorted(rng.uniform(0.0, 2.0 * math.pi) for _ in range(vertex_count))
    verts = []
    seen = set()
    for ang in angles:
        rad = rng.uniform(min_r, max_r)
        vx = cx + int(round(rad * math.cos(ang)))
        vy = cy + int(round(rad * math.sin(ang)))
        if (vx, vy) not in seen:
            seen.add((vx, vy))
            verts.append((vx, vy))
    return verts


def make_random_convex(rng, vertex_count, radius, cx=0, cy=0):
    angles = sorted(rng.uniform(0.0, 2.0 * math.pi) for _ in range(vertex_count))
    verts = []
    seen = set()
    for ang in angles:
        vx = cx + int(round(radius * math.cos(ang)))
        vy = cy + int(round(radius * math.sin(ang)))
        if (vx, vy) not in seen:
            seen.add((vx, vy))
            verts.append((vx, vy))
    if len(verts) < 3:
        return [(cx, cy), (cx + 10, cy), (cx + 5, cy + 10)]
    hull = []
    for pt in verts:
        while len(hull) >= 2:
            a, b = hull[-2], hull[-1]
            if (b[0] - a[0]) * (pt[1] - a[1]) - (b[1] - a[1]) * (pt[0] - a[0]) <= 0:
                hull.pop()
            else:
                break
        hull.append(pt)
    if len(hull) < 3:
        return [(cx, cy), (cx + 10, cy), (cx + 5, cy + 10)]
    return hull


def sample_holes_for_poly(rng, verts, count):
    xs = [p[0] for p in verts]
    ys = [p[1] for p in verts]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    holes = []
    n = len(verts)
    for i in range(count):
        mode = i % 10
        if mode == 0:
            holes.append(verts[rng.randrange(n)])
        elif mode == 1:
            a = verts[rng.randrange(n)]
            b = verts[(verts.index(a) + 1) % n]
            holes.append(((a[0] + b[0]) // 2, (a[1] + b[1]) // 2))
        elif mode == 2:
            vy = ys[rng.randrange(n)]
            holes.append((rng.randint(min_x - 2, max_x + 2), vy))
        elif mode == 3:
            holes.append((rng.randint(min_x - 10, max_x + 10), rng.randint(min_y - 10, max_y + 10)))
        else:
            holes.append((rng.randint(min_x, max_x), rng.randint(min_y, max_y)))
    return holes


def check_oracle_guards():
    sample = (
        "1\n6\n0 0\n5 0\n4 2\n5 4\n0 4\n1 2\n3\n1 1\n1 2\n5 2\n"
    )
    assert oracle(sample) == "32.000 1 0\n"
    unit_sq = "1\n4\n0 0\n2 0\n2 2\n0 2\n5\n1 1\n0 0\n1 0\n2 1\n3 1\n"
    assert oracle(unit_sq) == "8.000 1 1\n"
    l_shape = "1\n6\n0 0\n4 0\n4 2\n2 2\n2 4\n0 4\n5\n1 1\n1 3\n3 1\n3 3\n2 2\n"
    assert oracle(l_shape) == "24.000 3 0\n"
    dec_tri = "1\n3\n0.0 0.0\n2.5 0.0\n0.0 4.0\n3\n0.5 0.5\n1.25 2.0\n2.0 2.0\n"
    assert oracle(dec_tri) == "10.000 1 1\n"


def build_suite():
    check_oracle_guards()
    suite = Suite(
        "KITEPRBL",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=350000,
        max_output_bytes=30000,
    )
    suite.skip(
        "16_recursion",
        "Non-recursive iterative geometry: vertex scanning, slab sorting, and binary search use fixed loops with bounded stack depth.",
    )
    suite.skip(
        "19_collision",
        "No hash table or dictionary is used: vertices, horizontal slabs, and edge lists live in flat sorted arrays indexed by integer position.",
    )

    sample_text = "1\n6\n0 0\n5 0\n4 2\n5 4\n0 4\n1 2\n3\n1 1\n1 2\n5 2\n"
    suite.sample(sample_text)

    suite.add("02_tiny", "tri_zero_holes", wrap_cases([format_case([(0, 0), (4, 0), (0, 3)], [])]))
    suite.add("02_tiny", "tri_inside", wrap_cases([format_case([(0, 0), (4, 0), (0, 3)], [(1, 1)])]))
    suite.add("02_tiny", "tri_vertex", wrap_cases([format_case([(0, 0), (4, 0), (0, 3)], [(0, 0)])]))
    suite.add("02_tiny", "tri_edge", wrap_cases([format_case([(0, 0), (4, 0), (0, 3)], [(2, 0)])]))
    suite.add("02_tiny", "tri_outside", wrap_cases([format_case([(0, 0), (4, 0), (0, 3)], [(4, 3)])]))

    big_reg = make_regular_polygon(199, 100000, 100000, 100000)
    holes_zero = []
    suite.add("03_boundary", "x199_n0", wrap_cases([format_case(big_reg, holes_zero)]))
    sq_bbox = [(0, 0), (10, 0), (10, 10), (0, 10)]
    bbox_holes = [
        (0, 0), (10, 0), (10, 10), (0, 10),
        (5, 0), (5, 10), (0, 5), (10, 5),
        (-1, 5), (11, 5), (5, -1), (5, 11),
        (1, 1), (9, 9), (1, 9), (9, 1),
    ]
    suite.add("03_boundary", "bbox_edges", wrap_cases([format_case(sq_bbox, bbox_holes)]))
    max_holes_tri = [(1 + (i * 13) % 998, 1 + (i * 29) % 998) for i in range(19999)]
    suite.add("03_boundary", "n19999_tri", wrap_cases([format_case([(0, 0), (1000, 0), (0, 1000)], max_holes_tri)]))

    cw_sq = [(0, 0), (0, 10), (10, 10), (10, 0)]
    ccw_sq = [(0, 0), (10, 0), (10, 10), (0, 10)]
    suite.add("04_structured", "cw_square", wrap_cases([format_case(cw_sq, [(5, 5), (0, 5), (10, 5)])]))
    suite.add("04_structured", "ccw_square", wrap_cases([format_case(ccw_sq, [(5, 5), (5, 0), (5, 10)])]))
    star_verts = make_star_polygon(24, 100, 35, 100, 100)
    star_holes = [(x, y) for x in range(0, 201, 10) for y in range(0, 201, 10)]
    suite.add("04_structured", "star_24", wrap_cases([format_case(star_verts, star_holes)]))
    u_shape = [(0, 0), (10, 0), (10, 10), (8, 10), (8, 2), (2, 2), (2, 10), (0, 10)]
    u_holes = [(x, y) for x in range(-1, 12) for y in range(-1, 12)]
    suite.add("04_structured", "u_shape", wrap_cases([format_case(u_shape, u_holes)]))
    suite.add("04_structured", "diamond", wrap_cases([format_case([(5, 0), (10, 5), (5, 10), (0, 5)], [(x, y) for x in range(11) for y in range(11)])]))
    suite.add("04_structured", "spiral_box", wrap_cases([format_case(make_simple_spiral_box(), [(x, y) for x in range(11) for y in range(11)])]))

    comb_verts = make_simple_diag_comb(199, 0, 100000, 1000, 1000)
    comb_max_x = max(p[0] for p in comb_verts)
    comb_holes = [(1 + (i * 401) % (comb_max_x - 1), 1 + (i * 997) % 100500) for i in range(19999)]
    suite.add("05_adversarial", "diag_comb_max", wrap_cases([format_case(comb_verts, comb_holes)]))

    horiz_verts = [(0, 0), (100, 0), (100, 20), (80, 20), (80, 40), (60, 40), (60, 20), (40, 20), (40, 40), (20, 40), (20, 20), (0, 20)]
    horiz_holes = [(x, y) for y in (0, 20, 40) for x in range(-2, 103)]
    suite.add("05_adversarial", "horizontal_lines", wrap_cases([format_case(horiz_verts, horiz_holes)]))

    diag_mid_verts = [(0, 0), (100, 50), (50, 150)]
    diag_mid_holes = [(2 * k, k) for k in range(51)] + [(100 - k, 50 + 2 * k) for k in range(51)] + [(k, 3 * k) for k in range(51)]
    suite.add("05_adversarial", "diagonal_midpoints", wrap_cases([format_case(diag_mid_verts, diag_mid_holes)]))

    reflex_verts = [(0, 0), (10, 0), (6, 4), (10, 8), (0, 8), (4, 4)]
    reflex_holes = [(x, 4) for x in range(-1, 12)] + [(x, y) for x in range(11) for y in (0, 2, 6, 8)]
    suite.add("05_adversarial", "reflex_y_align", wrap_cases([format_case(reflex_verts, reflex_holes)]))

    all_vertex_y_holes = [(1 + (i * 73) % (comb_max_x - 1), comb_verts[i % len(comb_verts)][1]) for i in range(19999)]
    suite.add("05_adversarial", "all_on_vertex_y", wrap_cases([format_case(comb_verts, all_vertex_y_holes)]))

    def make_random_block(rng, per_seed):
        cases = []
        vcount = rng.randint(5, 45)
        if rng.random() < 0.35:
            verts = make_random_convex(rng, vcount, rng.randint(20, 5000), rng.randint(-1000, 1000), rng.randint(-1000, 1000))
        else:
            verts = make_random_star(rng, vcount, rng.randint(10, 500), rng.randint(600, 5000), rng.randint(-1000, 1000), rng.randint(-1000, 1000))
        if rng.random() < 0.5:
            verts = list(reversed(verts))
        holes = sample_holes_for_poly(rng, verts, per_seed)
        cases.append(format_case(verts, holes))
        return wrap_cases(cases)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    all_grid = [(x, y) for x in range(6) for y in range(6)]
    ex_cases = [
        ("ex_tri_right", [(0, 0), (5, 0), (0, 5)]),
        ("ex_tri_acute", [(1, 1), (5, 2), (2, 5)]),
        ("ex_rect", [(1, 1), (4, 1), (4, 4), (1, 4)]),
        ("ex_concave_arrow", [(0, 0), (5, 2), (2, 2), (2, 5)]),
        ("ex_concave_notch", [(0, 0), (5, 0), (5, 5), (3, 5), (3, 2), (2, 2), (2, 5), (0, 5)]),
        ("ex_zigzag", [(0, 0), (4, 0), (4, 2), (2, 2), (2, 3), (4, 3), (4, 5), (0, 5)]),
    ]
    for label, verts in ex_cases:
        suite.add("07_exhaustive", label, wrap_cases([format_case(verts, all_grid)]))

    huge_comb = make_simple_diag_comb(199, 10000000, 900000000, 20000000, 4000000)
    h_min_x = min(p[0] for p in huge_comb)
    h_max_x = max(p[0] for p in huge_comb)
    huge_holes = [
        (h_min_x + 1 + (i * 1234567) % (h_max_x - h_min_x - 1), 10000001 + (i * 9876543) % 889999999)
        for i in range(19999)
    ]
    suite.add("08_max_input", "huge_comb_199_19999", wrap_cases([format_case(huge_comb, huge_holes)]))

    many_out_cases = []
    for i in range(2500):
        s = 2 + (i % 7)
        if i % 2 == 0:
            many_out_cases.append(format_case([(0, 0), (s, 0), (s, s), (0, s)], [(1, 1)]))
        else:
            many_out_cases.append(format_case([(0, 0), (s + 3, 0), (s + 1, 2), (s + 3, 4), (0, 4), (1, 2)], [(2, 1), (1, 2)]))
    suite.add("09_max_output", "t2500_mixed", wrap_cases(many_out_cases))

    fmt_text = (
        "\n  2  \n\n"
        "  6 \n"
        "0\t0   5 0\n"
        "  4   2   5   4  \n"
        "0 4  1\t2\n\n"
        "3\n 1 1\t1 2\n  5  2  \n\n"
        "4\n0 0 4 0 4 4 0 4\n2\n2 2 4 2\n"
    )
    suite.add("10_format", "blanks_tabs_inline", fmt_text)

    state_cases = [
        format_case([(0, 0), (5, 0), (4, 2), (5, 4), (0, 4), (1, 2)], [(1, 1), (1, 2), (5, 2)]),
        format_case([(0, 0), (10, 0), (10, 10), (0, 10)], []),
        format_case([(0, 0), (5, 0), (4, 2), (5, 4), (0, 4), (1, 2)], [(1, 1), (1, 2), (5, 2)]),
        format_case([(0, 0), (10, 0), (10, 10), (0, 10)], [(5, 5), (2, 2)]),
        format_case([("0.0", "0.0"), ("4.5", "0.0"), ("4.5", "4.5"), ("0.0", "4.5")], [("1.25", "1.25"), ("0.0", "2.25")]),
        format_case([(0, 0), (3, 0), (0, 3)], [(1, 1)]),
    ]
    suite.add("11_state", "mixed_repeated", wrap_cases(state_cases))

    num_1e9 = [(0, 0), (1000000000, 0), (1000000000, 1000000000), (0, 1000000000)]
    suite.add("12_numeric", "overflow_1e9_square", wrap_cases([format_case(num_1e9, [(500000000, 500000000), (0, 500000000), (1000000000, 500000000)])]))
    num_neg = [(-1000, -1000), (1000, -1000), (500, 0), (1000, 1000), (-1000, 1000), (-500, 0)]
    suite.add("12_numeric", "four_quadrants", wrap_cases([format_case(num_neg, [(0, 0), (-500, 0), (500, 0), (600, 0), (-600, 0), (0, 999), (0, 1000)])]))
    offset = 10**12
    num_offset = [(offset, offset), (offset + 1000, offset), (offset + 1000, offset + 1000), (offset, offset + 1000)]
    suite.add("12_numeric", "huge_offset_1e12", wrap_cases([format_case(num_offset, [(offset + 500, offset + 500), (offset, offset), (offset + 1000, offset + 500)])]))
    big_span = 10**11
    num_wide = [(0, 0), (big_span, 0), (big_span - 1, big_span), (0, big_span)]
    suite.add("12_numeric", "wide_span_1e11", wrap_cases([format_case(num_wide, [(big_span // 2, big_span // 2), (big_span, 1), (1, big_span - 1), (10**18, 10**18)])]))
    suite.add("12_numeric", "far_outside_hole", wrap_cases([format_case([(0, 0), (10, 0), (10, 10), (0, 10)], [(5, 5), (5 * 10**18, 5), (-5 * 10**18, 5)])]))
    edge_5e17 = 4 * 10**17
    suite.add("12_numeric", "wide_int_near_5e17", wrap_cases([format_case([(-edge_5e17, -edge_5e17), (edge_5e17, -edge_5e17), (edge_5e17 // 2, 0), (edge_5e17, edge_5e17), (-edge_5e17, edge_5e17)], [(0, 0), (edge_5e17 // 2, 0), (edge_5e17 - 1, 0), (-edge_5e17 + 1, 0)])]))

    lr_cases = [
        format_case(make_simple_diag_comb(199, 0, 100000, 1000, 1000), comb_holes[:4000]),
        format_case(make_star_polygon(199, 50000, 10000, 50000, 50000), [(1 + (i * 313) % 99998, 1 + (i * 617) % 99998) for i in range(4000)]),
        format_case(make_regular_polygon(199, 50000, 50000, 50000), [(1 + (i * 419) % 99998, 1 + (i * 719) % 99998) for i in range(4000)]),
    ]
    suite.add("13_long_run", "three_max_polygons", wrap_cases(lr_cases))

    ext_comb = make_simple_diag_comb(199, -400000000, 400000000, -350000000, 2000000)
    ex_min_x = min(p[0] for p in ext_comb)
    ex_max_x = max(p[0] for p in ext_comb)
    ext_holes = [
        (ex_min_x + 1 + (i * 7919) % (ex_max_x - ex_min_x - 1), -399999999 + (i * 104729) % 799999998)
        for i in range(19999)
    ]
    suite.add("14_extreme", "combined_max_all", wrap_cases([format_case(ext_comb, ext_holes)]))

    env_crlf = "1\r\n6\r\n0 0\r\n5 0\r\n4 2\r\n5 4\r\n0 4\r\n1 2\r\n3\r\n1 1\r\n1 2\r\n5 2\r\n"
    suite.add("15_envelope", "crlf_lines", env_crlf, expected="32.000 1 0\n", raw=True)
    env_no_nl = "1\n4\n0 0\n6 0\n6 6\n0 6\n2\n3 3\n6 3"
    suite.add("15_envelope", "no_trailing_nl", env_no_nl, expected="72.000 1 1\n", raw=True)
    env_zeros_plus = "001\n+004\n+000 000\n+008 +000\n008 008\n000 +008\n002\n+004 +004\n000 004\n"
    suite.add("15_envelope", "leading_zeros_plus", env_zeros_plus, expected="128.000 1 1\n", raw=True)

    mem_comb = make_simple_diag_comb(199, 0, 200000, 1000, 500)
    mem_max_x = max(p[0] for p in mem_comb)
    mem_holes = [(1 + (i * 211) % (mem_max_x - 1), 1 + (i * 509) % 200500) for i in range(5000)]
    suite.add("17_memory", "max_slab_pressure", wrap_cases([format_case(mem_comb, mem_holes)]))

    prec_tri = [
        format_case([("0.0", "0.0"), ("1.5", "0.0"), ("0.0", "1.5")], [("0.5", "0.5"), ("0.75", "0.75"), ("0.74", "0.74"), ("0.76", "0.76")]),
        format_case([("0.0", "0.0"), ("0.5", "0.0"), ("0.5", "0.5"), ("0.0", "0.5")], [("0.25", "0.25"), ("0.5", "0.25")]),
        format_case([("0.00", "0.00"), ("1.25", "0.00"), ("1.00", "0.50"), ("1.25", "1.00"), ("0.00", "1.00"), ("0.25", "0.50")], [("0.50", "0.50"), ("0.25", "0.50"), ("1.00", "0.50"), ("1.10", "0.50")]),
        format_case([("0.0", "0.0"), ("1000000.125", "0.0"), ("0.0", "1000000.125")], [("100.5", "100.5"), ("500000.0625", "500000.0625")]),
    ]
    suite.add("18_precision", "decimals_and_ties", wrap_cases(prec_tri))
    big_fl_scale = [
        format_case([("0.00", "0.00"), ("1000000000000.00", "0.00"), ("800000000000.00", "500000000000.00"), ("1000000000000.00", "1000000000000.00"), ("0.00", "1000000000000.00")], [("500000000000.00", "500000000000.00"), ("800000000000.00", "500000000000.00"), ("900000000000.00", "500000000000.00")]),
        format_case([("0.0", "0.0"), ("1000000000.0", "0.0"), ("999000000.0", "500000000.0"), ("1000000000.0", "1000000000.0"), ("0.0", "1000000000.0")], [("500000000.0", "500000000.0"), ("999500000.0", "500000000.0")]),
        format_case([("29540.9415", "53762.7939"), ("12359.4339", "28058.2365"), ("34924.0704", "71657.2075"), ("31541.1951", "80774.2068"), ("21118.6253", "89066.8278"), ("-36023.0468", "16093.9477"), ("-36944.1719", "-3690.2895"), ("-48505.7247", "-16621.0879"), ("-35309.6175", "-29970.6365"), ("-22153.4493", "-35199.8134"), ("13050.6990", "-23595.5197"), ("45482.5471", "-55787.4492"), ("39708.9597", "-40395.5724")], [("27669.2991", "38202.9024"), ("-38078.7475", "-12518.9927"), ("43978.4602", "6277.1227")]),
    ]
    suite.add("18_precision", "big_float_concave_and_area", wrap_cases(big_fl_scale))

    trap_bbox_dent = [(0, 0), (10, 0), (10, 10), (7, 10), (7, 3), (3, 3), (3, 10), (0, 10)]
    suite.add("20_heuristic_trap", "bbox_dent", wrap_cases([format_case(trap_bbox_dent, [(5, 5), (5, 3), (5, 2), (3, 5), (7, 5)])]))
    trap_hull_pocket = [(0, 0), (20, 0), (20, 20), (10, 5), (0, 20)]
    suite.add("20_heuristic_trap", "convex_hull_pocket", wrap_cases([format_case(trap_hull_pocket, [(10, 10), (10, 5), (10, 4), (10, 18), (5, 5), (15, 5)])]))
    trap_orient = [(0, 0), (0, 10), (5, 3), (10, 10), (10, 0)]
    suite.add("20_heuristic_trap", "reverse_orientation", wrap_cases([format_case(trap_orient, [(5, 2), (5, 3), (5, 5), (1, 1), (9, 1)])]))

    report = suite.write()
    print(f"wrote {report['case_count']} cases, {report['random_seed_count']} seeds, "
          f"max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B")


if __name__ == "__main__":
    build_suite()
