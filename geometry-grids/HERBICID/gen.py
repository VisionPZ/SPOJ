#!/usr/bin/env python3
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT
while TOOLS != TOOLS.parent and not (TOOLS / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    TOOLS = TOOLS.parent
sys.path.insert(0, str(TOOLS / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def on_segment(ax, ay, bx, by, px, py):
    cross = (bx - ax) * (py - ay) - (by - ay) * (px - ax)
    if cross != 0:
        return False
    return min(ax, bx) <= px <= max(ax, bx) and min(ay, by) <= py <= max(ay, by)


def point_in_polygon(points, poly, px, py):
    count = len(poly)
    inside = False
    for idx in range(count):
        ax, ay = points[poly[idx]]
        bx, by = points[poly[(idx + 1) % count]]
        if on_segment(ax, ay, bx, by, px, py):
            return True
        if (ay > py) != (by > py):
            num = (py - ay) * (bx - ax)
            den = by - ay
            if den > 0:
                if (px - ax) * den < num:
                    inside = not inside
            else:
                if (px - ax) * den > num:
                    inside = not inside
    return inside


def signed_area2(points, poly):
    total = 0
    count = len(poly)
    for idx in range(count):
        ax, ay = points[poly[idx]]
        bx, by = points[poly[(idx + 1) % count]]
        total += ax * by - ay * bx
    return total


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    pos = 0
    test_count = int(tokens[pos])
    pos += 1
    out_lines = []
    for case_idx in range(1, test_count + 1):
        weed_count = int(tokens[pos])
        pos += 1
        points = []
        for _ in range(weed_count):
            px = int(tokens[pos])
            py = int(tokens[pos + 1])
            pos += 2
            points.append((px, py))
        poly_count = int(tokens[pos])
        pos += 1
        out_lines.append(f"Case #{case_idx}:")
        for _ in range(poly_count):
            poly_len = int(tokens[pos])
            pos += 1
            poly = [int(tokens[pos + i]) - 1 for i in range(poly_len)]
            pos += poly_len
            covered = 0
            for px, py in points:
                if point_in_polygon(points, poly, px, py):
                    covered += 1
            out_lines.append(str(covered))
    return "\n".join(out_lines) + "\n"


def format_case(points, polys, two_lines=False):
    lines = [str(len(points))]
    for px, py in points:
        lines.append(f"{px} {py}")
    lines.append(str(len(polys)))
    for poly in polys:
        if two_lines:
            lines.append(str(len(poly)))
            lines.append(" ".join(str(v) for v in poly))
        else:
            lines.append(f"{len(poly)} " + " ".join(str(v) for v in poly))
    return "\n".join(lines)


def make_strict_convex_polygon(count, seed_offset=0):
    vectors = []
    seen = set()
    limit = 1
    while len(vectors) < count // 4:
        for dx in range(1, limit + 1):
            for dy in range(1, limit + 1):
                if math.gcd(dx, dy) == 1 and (dx, dy) not in seen:
                    seen.add((dx, dy))
                    vectors.append((dx, dy))
        limit += 1
    vectors.sort(key=lambda v: v[1] / v[0])
    chosen = vectors[: count // 4]
    ring = []
    for dx, dy in chosen:
        ring.append((dx, dy))
    for dx, dy in chosen:
        ring.append((-dy, dx))
    for dx, dy in chosen:
        ring.append((-dx, -dy))
    for dx, dy in chosen:
        ring.append((dy, -dx))
    cur_x = 0
    cur_y = 0
    raw = []
    for dx, dy in ring:
        raw.append((cur_x, cur_y))
        cur_x += dx
        cur_y += dy
    min_x = min(p[0] for p in raw)
    max_x = max(p[0] for p in raw)
    min_y = min(p[1] for p in raw)
    max_y = max(p[1] for p in raw)
    shift_x = -(min_x + max_x) // 2 + (seed_offset % 17) - 8
    shift_y = -(min_y + max_y) // 2 + ((seed_offset // 17) % 17) - 8
    pts = [(p[0] + shift_x, p[1] + shift_y) for p in raw]
    assert len(pts) == count
    assert len(set(pts)) == count
    assert all(-10000 <= x <= 10000 and -10000 <= y <= 10000 for x, y in pts)
    for i in range(count):
        ax, ay = pts[i]
        bx, by = pts[(i + 1) % count]
        cx, cy = pts[(i + 2) % count]
        assert (bx - ax) * (cy - ay) - (by - ay) * (cx - ax) > 0
    return pts


def make_star_poly(rng, pts, idxs):
    k = len(idxs)
    sum_x = sum(pts[i][0] for i in idxs)
    sum_y = sum(pts[i][1] for i in idxs)
    by_dir = {}
    for i in idxs:
        dx = pts[i][0] * k - sum_x
        dy = pts[i][1] * k - sum_y
        if dx == 0 and dy == 0:
            continue
        g = math.gcd(abs(dx), abs(dy))
        key = (dx // g, dy // g)
        dist = dx * dx + dy * dy
        if key not in by_dir or dist < by_dir[key][0]:
            by_dir[key] = (dist, i)
    if len(by_dir) < 3:
        return None
    items = list(by_dir.values())
    items.sort(key=lambda pair: math.atan2(pts[pair[1]][1] * k - sum_y, pts[pair[1]][0] * k - sum_x))
    poly = [pair[1] for pair in items]
    if rng.random() < 0.5:
        poly.reverse()
    if signed_area2(pts, poly) == 0:
        return None
    return poly


def make_random_subcase(rng, weed_count, poly_count, lo, hi):
    seen = set()
    pts = []
    while len(pts) < weed_count:
        pt = (rng.randint(lo, hi), rng.randint(lo, hi))
        if pt not in seen:
            seen.add(pt)
            pts.append(pt)
    polys = []
    attempts = 0
    while len(polys) < poly_count and attempts < poly_count * 10:
        attempts += 1
        pick = rng.randint(3, min(weed_count, 16))
        idxs = rng.sample(range(weed_count), pick)
        poly = make_star_poly(rng, pts, idxs)
        if poly is not None and len(poly) >= 3:
            polys.append([v + 1 for v in poly])
    return format_case(pts, polys, two_lines=(rng.random() < 0.5))


def make_grid_subcase(rng, gx, gy, poly_count):
    pts = [(x, y) for x in range(gx) for y in range(gy)]
    idx_map = {pt: i + 1 for i, pt in enumerate(pts)}
    polys = []
    for _ in range(poly_count):
        x0, x1 = sorted(rng.sample(range(gx), 2))
        y0, y1 = sorted(rng.sample(range(gy), 2))
        top = [(x, y1) for x in range(x0, x1 + 1)]
        right = [(x1, y) for y in range(y1 - 1, y0 - 1, -1)]
        bot = [(x, y0) for x in range(x1 - 1, x0 - 1, -1)]
        left = [(x0, y) for y in range(y0 + 1, y1)]
        corners = {(x0, y0), (x1, y0), (x1, y1), (x0, y1)}
        ring = [p for p in top + right + bot + left if p in corners or rng.random() < 0.5]
        if rng.random() < 0.5:
            ring.reverse()
        polys.append([idx_map[p] for p in ring])
    return format_case(pts, polys, two_lines=True)


def build_max_input_case(convex_pts):
    lines = ["2"]
    exp_lines = []
    base = [i + 1 for i in range(1000)]
    rev = list(reversed(base))
    for t in range(1, 3):
        lines.append("1000")
        for x, y in convex_pts:
            lines.append(f"{x} {y}")
        lines.append("1000")
        exp_lines.append(f"Case #{t}:")
        for m in range(1000):
            src = base if (m + t) % 2 == 0 else rev
            rot = src[m:] + src[:m]
            lines.append("1000\n" + " ".join(str(v) for v in rot))
            exp_lines.append("1000")
    return "\n".join(lines) + "\n", "\n".join(exp_lines) + "\n"


def build_max_output_case():
    rng = random.Random(20261222)
    tri = [(-10000, -10000), (10000, -10000), (0, 10000)]
    lines = ["100"]
    exp_lines = []
    for t in range(1, 101):
        pts = list(tri)
        seen = set(pts)
        while len(pts) < 1000:
            y = rng.randint(-9990, 9990)
            half_w = (10000 - y) // 2 - 2
            if half_w < 1:
                continue
            x = rng.randint(-half_w, half_w)
            if (x, y) not in seen:
                seen.add((x, y))
                pts.append((x, y))
        lines.append("1000")
        for x, y in pts:
            lines.append(f"{x} {y}")
        lines.append("1000")
        exp_lines.append(f"Case #{t}:")
        for m in range(1000):
            if m % 2 == 0:
                lines.append("3 1 2 3")
            else:
                lines.append("3 1 3 2")
            exp_lines.append("1000")
    return "\n".join(lines) + "\n", "\n".join(exp_lines) + "\n"


def build_long_run_case(convex_pts):
    lines = ["100"]
    exp_lines = []
    for t in range(1, 101):
        shift = (t * 7) % 1000
        pts = convex_pts[shift:] + convex_pts[:shift]
        lines.append("1000")
        for x, y in pts:
            lines.append(f"{x} {y}")
        lines.append("1000")
        exp_lines.append(f"Case #{t}:")
        for m in range(1000):
            a = m + 1
            b = (m + 1) % 1000 + 1
            c = (m + 2) % 1000 + 1
            if (m + t) % 2 == 0:
                lines.append(f"3 {a} {b} {c}")
            else:
                lines.append(f"3 {a} {c} {b}")
            exp_lines.append("3")
    return "\n".join(lines) + "\n", "\n".join(exp_lines) + "\n"


def build_extreme_case(convex_pts):
    lines = ["1"]
    lines.append("1000")
    for x, y in convex_pts:
        lines.append(f"{x} {y}")
    lines.append("1000")
    exp_lines = ["Case #1:"]
    base = [i + 1 for i in range(1000)]
    for m in range(1000):
        k = 1000 - (m % 3)
        chosen = sorted(base[:k])
        if m % 2 == 1:
            chosen.reverse()
        lines.append(f"{k}\r\n" + " ".join(str(v) for v in chosen))
        exp_lines.append(str(k))
    return "\r\n".join(lines) + "\r\n", "\n".join(exp_lines) + "\n"


def build_memory_case(convex_pts):
    lines = ["1", "1000"]
    for x, y in convex_pts:
        lines.append(f"{x} {y}")
    lines.append("1000")
    exp_lines = ["Case #1:"]
    base = [i + 1 for i in range(1000)]
    for m in range(1000):
        rot = base[m:] + base[:m]
        if m % 2 == 1:
            rot.reverse()
        lines.append("1000 " + " ".join(str(v) for v in rot))
        exp_lines.append("1000")
    return "\n".join(lines) + "\n", "\n".join(exp_lines) + "\n"


def make_comb_case():
    pts = []
    poly_idx = []
    for k in range(8):
        x_base = k * 4
        pts.append((x_base, 0))
        poly_idx.append(len(pts))
        pts.append((x_base + 2, 0))
        poly_idx.append(len(pts))
        pts.append((x_base + 2, 10))
        poly_idx.append(len(pts))
        pts.append((x_base + 4, 10))
        poly_idx.append(len(pts))
    pts.append((32, 14))
    poly_idx.append(len(pts))
    pts.append((0, 14))
    poly_idx.append(len(pts))
    for k in range(8):
        pts.append((k * 4 + 1, 0))
        pts.append((k * 4 + 1, 5))
        pts.append((k * 4 + 3, 5))
        pts.append((k * 4 + 2, 5))
        pts.append((k * 4 + 1, 14))
    rev_idx = list(reversed(poly_idx))
    return "1\n" + format_case(pts, [poly_idx, rev_idx], two_lines=True)


def make_precision_case():
    pts = [
        (-10000, -10000),
        (9999, 9998),
        (10000, 9999),
        (9999, 9999),
        (10000, 10000),
        (-9999, -9998),
        (0, 0),
        (-10000, 10000),
        (10000, -10000),
        (9998, 9997),
        (9997, 9997),
        (9998, 9999),
        (9999, 10000),
        (1, 0),
        (0, 1),
    ]
    polys = [
        [1, 2, 3, 4, 5],
        [1, 5, 4, 3, 2],
        [1, 2, 5, 6],
        [1, 9, 5, 8],
        [1, 8, 5, 9],
        [1, 3, 5],
        [1, 5, 3],
        [1, 10, 2, 3, 4, 13, 12],
        [1, 14, 9, 3, 15, 8],
    ]
    return "1\n" + format_case(pts, polys, two_lines=True)


def make_collision_case():
    pts = []
    for line in range(-2, 3):
        for step in range(-4, 5):
            pts.append((step * 2, step * 3 + line * 5))
    for x in [-12, -6, 0, 6, 12]:
        for y in [-25, -20, 20, 25]:
            pts.append((x, y))
    idx_map = {p: i + 1 for i, p in enumerate(pts)}
    polys = [
        [idx_map[(-8, -22)], idx_map[(8, 2)], idx_map[(8, 22)], idx_map[(-8, -2)]],
        [idx_map[(-8, -2)], idx_map[(8, 22)], idx_map[(8, 2)], idx_map[(-8, -22)]],
        [idx_map[(-12, -25)], idx_map[(12, -25)], idx_map[(12, 25)], idx_map[(-12, 25)]],
        [idx_map[(-8, -12)], idx_map[(-2, -3)], idx_map[(4, 6)], idx_map[(8, 12)], idx_map[(8, 22)], idx_map[(-8, -2)]],
        [idx_map[(-6, -20)], idx_map[(6, -20)], idx_map[(6, 20)], idx_map[(0, 20)], idx_map[(-6, 20)]],
    ]
    return "1\n" + format_case(pts, polys, two_lines=True)


def make_exhaustive_cases():
    out = []
    pts3 = [(x, y) for x in range(3) for y in range(3)]
    tris = []
    for i in range(9):
        for j in range(i + 1, 9):
            for k in range(j + 1, 9):
                poly = [i, j, k]
                if signed_area2(pts3, poly) != 0:
                    tris.append([i + 1, j + 1, k + 1])
                    tris.append([i + 1, k + 1, j + 1])
    chunk_size = 20
    for idx in range(0, len(tris), chunk_size):
        out.append((f"tri3x3_{idx // chunk_size:02d}", "1\n" + format_case(pts3, tris[idx: idx + chunk_size])))
    return out


def main():
    convex_pts = make_strict_convex_polygon(1000, seed_offset=0)
    max_in_text, max_in_exp = build_max_input_case(convex_pts)
    max_out_text, max_out_exp = build_max_output_case()
    long_run_text, long_run_exp = build_long_run_case(convex_pts)
    extreme_text, extreme_exp = build_extreme_case(convex_pts)
    memory_text, memory_exp = build_memory_case(convex_pts)

    suite = Suite(
        "HERBICID",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=len(max_in_text.encode("utf-8")),
        max_output_bytes=len(max_out_exp.encode("utf-8")),
    )

    sample = (
        "1\n"
        "6\n"
        "1 1\n"
        "3 2\n"
        "2 3\n"
        "1 -1\n"
        "-1 -2\n"
        "-1 1\n"
        "3\n"
        "3 5 4 3\n"
        "3 1 5 6\n"
        "5 5 4 2 3 6\n"
    )
    suite.sample(sample)
    assert oracle(sample) == "Case #1:\n4\n3\n6\n"

    suite.add("02_tiny", "tri_ccw", "1\n3\n0 0\n2 0\n0 2\n1\n3\n1 2 3\n")
    suite.add("02_tiny", "tri_cw", "1\n3\n0 0\n2 0\n0 2\n1\n3\n1 3 2\n")
    suite.add("02_tiny", "zero_polys", "1\n3\n0 0\n1 0\n0 1\n0\n")
    suite.add("02_tiny", "collinear_4", "1\n4\n0 0\n1 0\n2 0\n1 2\n2\n3 1 3 4\n4 1 2 3 4\n")
    suite.add("02_tiny", "vertical_edge", "1\n5\n0 0\n0 1\n0 2\n2 1\n1 1\n2\n3 1 4 3\n4 1 2 3 4\n")

    suite.add(
        "03_boundary",
        "coord_extremes",
        "1\n8\n-10000 -10000\n10000 -10000\n10000 10000\n-10000 10000\n0 -10000\n10000 0\n0 10000\n-10000 0\n"
        "4\n4 1 2 3 4\n4 1 4 3 2\n8 1 5 2 6 3 7 4 8\n3 1 2 3\n",
    )
    suite.add(
        "03_boundary",
        "narrow_vertical_strip",
        "1\n6\n-10000 -10000\n-10000 0\n-10000 10000\n-9999 -10000\n-9999 0\n-9999 10000\n"
        "3\n4 1 4 6 3\n4 1 3 6 4\n6 1 4 5 6 3 2\n",
    )
    suite.add(
        "03_boundary",
        "narrow_horizontal_strip",
        "1\n6\n-10000 10000\n0 10000\n10000 10000\n-10000 9999\n0 9999\n10000 9999\n"
        "3\n4 4 6 3 1\n4 4 1 3 6\n6 4 5 6 3 2 1\n",
    )

    rng_struct = random.Random(777)
    suite.add("04_structured", "grid_4x4", "1\n" + make_grid_subcase(rng_struct, 4, 4, 24))
    suite.add("04_structured", "grid_5x5", "1\n" + make_grid_subcase(rng_struct, 5, 5, 24))
    suite.add("04_structured", "concentric_squares", (
        "1\n12\n"
        "-3 -3\n3 -3\n3 3\n-3 3\n"
        "-2 -2\n2 -2\n2 2\n-2 2\n"
        "-1 -1\n1 -1\n1 1\n-1 1\n"
        "6\n4 1 2 3 4\n4 4 3 2 1\n4 5 6 7 8\n4 8 7 6 5\n4 9 10 11 12\n4 12 11 10 9\n"
    ))

    suite.add("05_adversarial", "comb_cw_ccw", make_comb_case())
    suite.add("05_adversarial", "grid_dense_collinear", "1\n" + make_grid_subcase(random.Random(999), 6, 6, 40))

    def make_random_block(rng, per_seed):
        sub_count = 3
        parts = [str(sub_count)]
        parts.append(make_grid_subcase(rng, rng.randint(3, 5), rng.randint(3, 5), 10))
        parts.append(make_random_subcase(rng, rng.randint(5, 25), 12, -6, 6))
        parts.append(make_random_subcase(rng, rng.randint(5, 30), 12, -10000, 10000))
        return "\n".join(parts)

    suite.random_cases(make_random_block, seeds=32, per_seed=3)
    suite.exhaustive_cases(make_exhaustive_cases)

    suite.add("08_max_input", "two_convex_1000gons", max_in_text, expected=max_in_exp, raw=True)
    suite.add("09_max_output", "t100_m1000_all_1000", max_out_text, expected=max_out_exp, raw=True)

    suite.add(
        "10_format",
        "mixed_whitespace_and_leading_zeros",
        "\n  01\t\n\n  006\n +1  +1 \n 3\t2\n 2  3\n 1 -1\n -1  -2\n -1\t1\n\n 003\n 3\n 05 04 03\n\n 3 1 5 6\n 5\n 5 4 2 3 6  \n",
    )

    state_parts = [make_random_subcase(random.Random(500 + i), 3 + (i % 15), 8, -10, 10) for i in range(15)]
    suite.add("11_state", "repeated_15_cases", "15\n" + "\n".join(state_parts))

    suite.add(
        "12_numeric",
        "max_area_and_cross",
        "1\n10\n"
        "-10000 -10000\n10000 -10000\n10000 10000\n-10000 10000\n"
        "-9999 -9999\n9999 -9999\n9999 9999\n-9999 9999\n0 0\n-1 1\n"
        "4\n4 1 2 3 4\n4 4 3 2 1\n4 5 6 7 8\n3 1 3 4\n",
    )

    suite.add("13_long_run", "t100_n1000_m1000_all_rows", long_run_text, expected=long_run_exp, raw=True)
    suite.add("14_extreme", "max_n_m_s_crlf", extreme_text, expected=extreme_exp, raw=True)

    envelope_text = (
        "01\r\n"
        "06\t\r\n"
        " +1\t +1 \r\n"
        "3   2\r\n"
        "2\t3\r\n"
        "1 -1\r\n"
        "-1\t-2\r\n"
        "-1 1\r\n"
        "03\r\n"
        "03\r\n"
        "05 04 03\r\n"
        "3 1 5 6\r\n"
        "5 5 4 2 3 6"
    )
    suite.add("15_envelope", "crlf_tabs_no_eol", envelope_text, expected="Case #1:\n4\n3\n6\n", raw=True)

    suite.skip(
        "16_recursion",
        "The solution is purely iterative over flat arrays with no recursive calls, and input polygons are flat vertex lists without tree or graph depth.",
    )
    suite.add("17_memory", "full_n1000_m1000_s1000", memory_text, expected=memory_exp, raw=True)
    suite.add("18_precision", "min_slope_gap_extreme_coords", make_precision_case())
    suite.add("19_collision", "shared_slopes_and_vertical_lines", make_collision_case())
    suite.skip(
        "20_heuristic_trap",
        "The problem asks for exact weed counts inside simple polygons with no optimization objective, greedy choice, or heuristic approximation.",
    )

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, {report['unique_inputs']} unique, "
        f"seeds={report['random_seed_count']}, max_in={report['max_input_bytes']}B, "
        f"max_out={report['max_output_bytes']}B, total={report['total_input_bytes'] + report['total_output_bytes']}B"
    )


if __name__ == "__main__":
    main()
