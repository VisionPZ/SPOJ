#!/usr/bin/env python3
import math
import random
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, "/home/pingz/Code/SPOJ/skills/spoj/tools")
from spoj_hardcases import Suite

SAMPLE_INPUT = """4
0.000 1.000
0.000 2.000
1.000 1.000
0.000 0.000
"""

SAMPLE_OUTPUT = """2.000
4.000
2.000
0.000
"""

MAX_INPUT_BYTES = 200000 * 24 + 7
MAX_OUTPUT_BYTES = 200000 * 16


def parse_points(text):
    tokens = text.split()
    count = int(tokens[0])
    points = []
    pos = 1
    for _ in range(count):
        coord_x = int((Decimal(tokens[pos]) * 1000).to_integral_exact())
        coord_y = int((Decimal(tokens[pos + 1]) * 1000).to_integral_exact())
        points.append((coord_x, coord_y))
        pos += 2
    return points


def format_dot(raw_dot):
    value = (Decimal(raw_dot) / Decimal(1000000)).quantize(
        Decimal("0.001"), rounding=ROUND_HALF_UP
    )
    return f"{value:.3f}"


def brute_dots(points):
    results = []
    for query_x, query_y in points:
        best = max(query_x * px + query_y * py for px, py in points)
        results.append(best)
    return results


def quickhull_side(left_pt, right_pt, candidates):
    stack = [(left_pt, right_pt, candidates)]
    hull = [left_pt]
    pending = []
    while stack:
        a_pt, b_pt, group = stack.pop()
        if not group:
            pending.append(b_pt)
            continue
        ax, ay = a_pt
        bx, by = b_pt
        ab_dx = bx - ax
        ab_dy = by - ay
        apex = None
        best_area = 0
        for pt in group:
            area = ab_dx * (pt[1] - ay) - ab_dy * (pt[0] - ax)
            if area > best_area:
                best_area = area
                apex = pt
            elif area == best_area and apex is not None and pt[0] < apex[0]:
                apex = pt
        if apex is None or best_area <= 0:
            pending.append(b_pt)
            continue
        cx, cy = apex
        ac_dx = cx - ax
        ac_dy = cy - ay
        cb_dx = bx - cx
        cb_dy = by - cy
        left_group = []
        right_group = []
        for pt in group:
            if pt == apex:
                continue
            if ac_dx * (pt[1] - ay) - ac_dy * (pt[0] - ax) > 0:
                left_group.append(pt)
            elif cb_dx * (pt[1] - cy) - cb_dy * (pt[0] - cx) > 0:
                right_group.append(pt)
        stack.append((apex, b_pt, right_group))
        stack.append((a_pt, apex, left_group))
    hull.extend(pending)
    return hull


def convex_bounds_quickhull(points):
    by_x = {}
    for px, py in points:
        if px not in by_x:
            by_x[px] = [py, py]
        else:
            if py < by_x[px][0]:
                by_x[px][0] = py
            if py > by_x[px][1]:
                by_x[px][1] = py
    xs = sorted(by_x)
    min_x = xs[0]
    max_x = xs[-1]
    if min_x == max_x:
        return (
            [(min_x, by_x[min_x][1])],
            [(min_x, by_x[min_x][0])],
            min_x,
            max_x,
        )
    upper_left = (min_x, by_x[min_x][1])
    upper_right = (max_x, by_x[max_x][1])
    lower_left = (min_x, by_x[min_x][0])
    lower_right = (max_x, by_x[max_x][0])

    upper_candidates = []
    ulx, uly = upper_left
    urdx = upper_right[0] - ulx
    urdy = upper_right[1] - uly
    for px in xs[1:-1]:
        py = by_x[px][1]
        if urdx * (py - uly) - urdy * (px - ulx) > 0:
            upper_candidates.append((px, py))

    lower_candidates = []
    llx, lly = lower_left
    lrdx = lower_right[0] - llx
    lrdy = lower_right[1] - lly
    for px in xs[1:-1]:
        py = by_x[px][0]
        if lrdx * (py - lly) - lrdy * (px - llx) < 0:
            lower_candidates.append((px, py))

    upper_hull = quickhull_side(upper_left, upper_right, upper_candidates)
    lower_hull = quickhull_side(lower_right, lower_left, lower_candidates)
    lower_hull.reverse()
    return upper_hull, lower_hull, min_x, max_x


def ternary_max_dot(hull, query_x, query_y):
    left = 0
    right = len(hull) - 1
    while right - left > 4:
        third = (right - left) // 3
        mid1 = left + third
        mid2 = right - third
        dot1 = query_x * hull[mid1][0] + query_y * hull[mid1][1]
        dot2 = query_x * hull[mid2][0] + query_y * hull[mid2][1]
        if dot1 < dot2:
            left = mid1
        else:
            right = mid2
    best = query_x * hull[left][0] + query_y * hull[left][1]
    for idx in range(left + 1, right + 1):
        cand = query_x * hull[idx][0] + query_y * hull[idx][1]
        if cand > best:
            best = cand
    return best


def oracle_dots(points):
    if len(points) <= 150:
        return brute_dots(points)
    upper_hull, lower_hull, min_x, max_x = convex_bounds_quickhull(points)
    results = []
    for query_x, query_y in points:
        if query_y > 0:
            results.append(ternary_max_dot(upper_hull, query_x, query_y))
        elif query_y < 0:
            results.append(ternary_max_dot(lower_hull, query_x, query_y))
        elif query_x > 0:
            results.append(query_x * max_x)
        elif query_x < 0:
            results.append(query_x * min_x)
        else:
            results.append(0)
    return results


def oracle(text):
    points = parse_points(text)
    dots = oracle_dots(points)
    return "\n".join(format_dot(val) for val in dots) + "\n"


def format_case(points):
    lines = [str(len(points))]
    for coord_x, coord_y in points:
        sx = "-" if coord_x < 0 else ""
        ax = abs(coord_x)
        sy = "-" if coord_y < 0 else ""
        ay = abs(coord_y)
        lines.append(f"{sx}{ax // 1000}.{ax % 1000:03d} {sy}{ay // 1000}.{ay % 1000:03d}")
    return "\n".join(lines) + "\n"


def verify_oracle():
    assert oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT
    rng = random.Random(123456)
    test_pts = [(rng.randint(-100000000, 100000000), rng.randint(-100000000, 100000000)) for _ in range(180)]
    test_pts.extend([(0, 0), (100000000, 0), (-100000000, 0), (0, 100000000), (0, -100000000)])
    test_pts.extend([(50000000, 50000000), (50000000, -50000000), (-50000000, 50000000)])
    upper_hull, lower_hull, min_x, max_x = convex_bounds_quickhull(test_pts)
    fast = []
    for query_x, query_y in test_pts:
        if query_y > 0:
            fast.append(ternary_max_dot(upper_hull, query_x, query_y))
        elif query_y < 0:
            fast.append(ternary_max_dot(lower_hull, query_x, query_y))
        elif query_x > 0:
            fast.append(query_x * max_x)
        elif query_x < 0:
            fast.append(query_x * min_x)
        else:
            fast.append(0)
    assert fast == brute_dots(test_pts)
    assert format_dot(500) == "0.001"
    assert format_dot(499) == "0.000"
    assert format_dot(2 * 10**16) == "20000000000.000"


def make_circle(count, radius, phase=0.0):
    points = []
    step = 2.0 * math.pi / count
    for idx in range(count):
        ang = phase + idx * step
        coord_x = int(round(radius * math.cos(ang)))
        coord_y = int(round(radius * math.sin(ang)))
        points.append((coord_x, coord_y))
    return points


def main():
    verify_oracle()
    suite = Suite(
        "DPMAX",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "single_origin", format_case([(0, 0)]))
    suite.add("02_tiny", "single_positive", format_case([(1234, 5678)]))
    suite.add("02_tiny", "single_negative", format_case([(-9876, -5432)]))
    suite.add("02_tiny", "two_opposite", format_case([(5000, -3000), (-5000, 3000)]))
    suite.add("02_tiny", "two_identical", format_case([(7777, 7777), (7777, 7777)]))
    suite.add("02_tiny", "two_orthogonal", format_case([(0, 10000), (10000, 0)]))
    suite.add("02_tiny", "three_collinear", format_case([(-1000, -1000), (0, 0), (2000, 2000)]))

    suite.add("03_boundary", "all_corners", format_case([
        (100000000, 100000000),
        (100000000, -100000000),
        (-100000000, 100000000),
        (-100000000, -100000000),
    ]))
    suite.add("03_boundary", "tiny_milli", format_case([
        (1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (0, 0)
    ]))
    suite.add("03_boundary", "axes_only", format_case([
        (100000000, 0), (-100000000, 0), (0, 100000000), (0, -100000000), (500, 0), (0, -500)
    ]))
    suite.add("03_boundary", "vertical_line", format_case([
        (12345, -90000000), (12345, -1000), (12345, 0), (12345, 1000), (12345, 90000000)
    ]))
    suite.add("03_boundary", "horizontal_line", format_case([
        (-90000000, -12345), (-1000, -12345), (0, -12345), (1000, -12345), (90000000, -12345)
    ]))
    suite.add("03_boundary", "single_max", format_case([(-100000000, 100000000)]))

    suite.add("04_structured", "sorted_x", format_case([(idx * 1000, (idx * 37) % 10000 - 5000) for idx in range(1, 80)]))
    suite.add("04_structured", "reverse_x", format_case([((80 - idx) * 1000, (idx * 53) % 10000 - 5000) for idx in range(80)]))
    suite.add("04_structured", "all_equal_nonzero", format_case([(42000, -17000)] * 50))
    suite.add("04_structured", "duplicate_clusters", format_case([(-10000, 10000)] * 25 + [(10000, -10000)] * 25 + [(0, 5000)] * 25))
    suite.add("04_structured", "alternating_signs", format_case([((-1) ** idx * (idx + 1) * 1000, (-1) ** (idx + 1) * (idx + 2) * 500) for idx in range(60)]))
    suite.add("04_structured", "collinear_diagonal", format_case([(idx * 1234, idx * 2468) for idx in range(-40, 41)]))
    suite.add("04_structured", "square_grid", format_case([(gx * 5000, gy * 5000) for gx in range(-4, 5) for gy in range(-4, 5)]))

    circle_200k = make_circle(200000, 99999000, phase=0.00013)
    suite.add("05_adversarial", "circle_200k", format_case(circle_200k))
    parabola_5k = [(idx * 1000 - 2500000, 50000000 - ((idx - 2500) ** 2) * 7) for idx in range(5000)]
    suite.add("05_adversarial", "parabola_5k", format_case(parabola_5k))
    diamond_5k = []
    for idx in range(1250):
        offset = idx * 40000
        diamond_5k.append((offset, 50000000 - offset))
        diamond_5k.append((50000000 - offset, -offset))
        diamond_5k.append((-offset, -50000000 + offset))
        diamond_5k.append((-50000000 + offset, offset))
    suite.add("05_adversarial", "diamond_5k", format_case(diamond_5k))

    def make_random(rng, per_seed):
        mode = rng.randrange(4)
        count = rng.randint(150, per_seed)
        pts = []
        if mode == 0:
            for _ in range(count):
                pts.append((rng.randint(-100000000, 100000000), rng.randint(-100000000, 100000000)))
        elif mode == 1:
            for _ in range(count):
                pts.append((rng.randint(-50, 50) * 1000, rng.randint(-50, 50) * 1000))
        elif mode == 2:
            for _ in range(count):
                pts.append((rng.randint(-100000000, -1), rng.randint(-100000000, -1)))
        else:
            for _ in range(count):
                if rng.randrange(10) == 0:
                    pts.append((rng.randint(-100000000, 100000000), rng.randint(-100000000, 100000000)))
                else:
                    pts.append((rng.randint(-5000, 5000), rng.randint(-5000, 5000)))
        return format_case(pts)

    suite.random_cases(make_random, seeds=32, per_seed=350)

    def make_exhaustive():
        basis = [(-1000, -1000), (-1000, 1000), (0, 0), (1000, 0), (1000, 1000), (0, -1000)]
        items = []
        idx = 0
        for first_idx in range(len(basis)):
            for second_idx in range(first_idx, len(basis)):
                items.append((f"pair_{idx:02d}", format_case([basis[first_idx], basis[second_idx]])))
                idx += 1
        return items

    suite.exhaustive_cases(make_exhaustive)

    max_input_pts = [(-100000000, -100000000)] * 200000
    suite.add("08_max_input", "corners_200k", format_case(max_input_pts))

    max_output_pts = []
    for idx in range(200000):
        delta = idx % 1000
        sign_x = -1 if (idx // 1000) % 2 == 0 else 1
        sign_y = -1 if (idx // 2000) % 2 == 0 else 1
        max_output_pts.append((sign_x * (100000000 - delta), sign_y * (100000000 - ((idx * 7) % 1000))))
    suite.add("09_max_output", "spread_200k", format_case(max_output_pts))

    suite.add("10_format", "blank_and_spaces", "\n  3  \n\n  0.000   1.000\n   2.5   -0.5  \n\n  +1   +.25\n")
    suite.add("10_format", "short_decimals", "4\n1 2\n-3.5 0\n.5 -.5\n0002.10 000.00\n")

    suite.add("11_state", "multi_quadrant_a", format_case([(1000, 2000), (-3000, 4000), (5000, -6000), (-7000, -8000)]))
    suite.add("11_state", "multi_quadrant_b", format_case([(8000, -1000), (-2000, -9000), (0, 10000), (-10000, 0)]))

    suite.add("12_numeric", "max_dot_cancel", format_case([
        (100000000, 100000000),
        (100000000, -100000000),
        (-100000000, 100000000),
        (1, 0),
        (0, -1),
    ]))
    suite.add("12_numeric", "large_cross", format_case([
        (-100000000, -100000000),
        (0, 100000000),
        (100000000, -100000000),
        (100000000, 100000000),
        (0, -100000000),
    ]))
    suite.add("12_numeric", "near_zero_product", format_case([
        (1, 1), (1, -1), (-1, 1), (-1, -1), (20, 0), (0, 25), (500, 0)
    ]))

    spiral_200k = []
    step = 2.0 * math.pi / 200000
    for idx in range(200000):
        ang = idx * step
        rad = 90000000 + (idx % 9999000)
        spiral_200k.append((int(round(rad * math.cos(ang))), int(round(rad * math.sin(ang)))))
    suite.add("13_long_run", "spiral_200k", format_case(spiral_200k))

    combo_200k = [
        (100000000, 100000000),
        (100000000, -100000000),
        (-100000000, 100000000),
        (-100000000, -100000000),
        (100000000, 0),
        (-100000000, 0),
        (0, 100000000),
        (0, -100000000),
        (0, 0),
        (1, 1),
        (-1, -1),
        (1, -1),
        (-1, 1),
    ]
    combo_200k.extend(make_circle(200000 - len(combo_200k), 99995000, phase=0.00027))
    suite.add("14_extreme", "combo_200k", format_case(combo_200k))

    crlf_text = "3\r\n00001.200\t-000.000  \r\n-0002.500\t0003.000\r\n00000.000\t0000.000\r\n"
    suite.add("15_envelope", "crlf_tabs_zeros", crlf_text, expected=oracle(crlf_text), raw=True)
    no_eof_nl = "2\n 1.000  2.000 \n-1.000  0.000"
    suite.add("15_envelope", "no_eof_newline", no_eof_nl, expected=oracle(no_eof_nl), raw=True)

    suite.skip(
        "16_recursion",
        "problem computes convex hull iteratively with monotone chain and binary search, so no deep recursion exists for N <= 200000",
    )

    distinct_200k = []
    for idx in range(200000):
        coord_x = -99999000 + idx * 1000
        norm_x = idx - 100000
        coord_y = 99999000 - (norm_x * norm_x) // 100
        distinct_200k.append((coord_x, coord_y))
    suite.add("17_memory", "distinct_200k", format_case(distinct_200k))

    suite.add("18_precision", "half_boundaries", format_case([
        (1, 0), (499, 0), (500, 0), (501, 0), (0, 20), (0, 25), (0, 26), (10, 50)
    ]))
    suite.add("18_precision", "large_half_tie", format_case([
        (99999000, 1),
        (99999000, 500),
        (99999000, 499),
        (99999000, 501),
        (-99999000, -500),
    ]))

    collision_strip = []
    for idx in range(1000):
        collision_strip.append((16384 * 5, (idx - 500) * 100000))
        collision_strip.append((16384 * 5 + 16384, (idx - 500) * 90000))
    suite.add("19_collision", "radix_bucket_strip", format_case(collision_strip))
    collision_same_x = [(0, idx * 1000 - 500000) for idx in range(1000)]
    suite.add("19_collision", "all_same_zero_x", format_case(collision_same_x))

    suite.add("20_heuristic_trap", "norm_trap", format_case([
        (1000, 1000),
        (100000, 0),
        (0, 100000),
        (60000, 60000),
    ]))
    suite.add("20_heuristic_trap", "angle_trap", format_case([
        (1000, 0),
        (10000, 100000),
        (11000, 0),
        (10000, -100000),
    ]))

    report = suite.write()
    print(f"wrote {report['case_count']} cases, total={report['total_input_bytes'] + report['total_output_bytes']} bytes")


if __name__ == "__main__":
    main()
