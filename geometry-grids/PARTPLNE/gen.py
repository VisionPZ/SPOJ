#!/usr/bin/env python3
import math
import random
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT
while TOOLS != TOOLS.parent and not (TOOLS / "skills" / "spoj").is_dir():
    TOOLS = TOOLS.parent
sys.path.insert(0, str(TOOLS / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_COORD = 1_000_000
MAX_INPUT_BYTES = 22714
MAX_OUTPUT_BYTES = 84

SAMPLE_INPUT = """2
0
0 0
0 1
1 1
1 0
2 3
0
0 0
2 0
0 1
2 1
1 2
"""


def format_fraction(val):
    scaled = val.numerator * 1_000_000
    quot, rem = divmod(scaled, val.denominator)
    twice_rem = rem * 2
    if twice_rem > val.denominator or (twice_rem == val.denominator and (quot & 1)):
        quot += 1
    int_part, frac_part = divmod(quot, 1_000_000)
    return f"{int_part}.{frac_part:06d}"


def check_general_position(points):
    count = len(points)
    seen = set()
    for x, y in points:
        assert 0 <= x <= MAX_COORD and 0 <= y <= MAX_COORD
        assert (x, y) not in seen
        seen.add((x, y))
    for i in range(count):
        ox, oy = points[i]
        dirs = set()
        for j in range(i + 1, count):
            dx = points[j][0] - ox
            dy = points[j][1] - oy
            divisor = math.gcd(abs(dx), abs(dy))
            nx = dx // divisor
            ny = dy // divisor
            if nx < 0 or (nx == 0 and ny < 0):
                nx = -nx
                ny = -ny
            key = (nx, ny)
            assert key not in dirs
            dirs.add(key)


def sort_ccw(vecs):
    vecs.sort(key=lambda item: math.atan2(item[1], item[0]))
    count = len(vecs)
    swapped = True
    while swapped:
        swapped = False
        for i in range(count - 1):
            ax, ay = vecs[i]
            bx, by = vecs[i + 1]
            ha = 0 if (ay > 0 or (ay == 0 and ax > 0)) else 1
            hb = 0 if (by > 0 or (by == 0 and bx > 0)) else 1
            if ha > hb or (ha == hb and ax * by - ay * bx < 0):
                vecs[i], vecs[i + 1] = vecs[i + 1], vecs[i]
                swapped = True
    return vecs


def solve_points(points):
    count = len(points)
    step = (count - 1) // 4
    s2 = step * 2
    s3 = step * 3
    atan2 = math.atan2
    best_q = 10**18
    best_a = 0.0
    best_exact = None
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    for center_idx in range(count):
        ox = xs[center_idx]
        oy = ys[center_idx]
        vecs = [
            (atan2(ys[i] - oy, xs[i] - ox), xs[i] - ox, ys[i] - oy)
            for i in range(count)
            if i != center_idx
        ]
        vecs.sort()
        vec_count = count - 1
        near_tie = False
        for i in range(vec_count - 1):
            if vecs[i + 1][0] - vecs[i][0] < 1e-10:
                near_tie = True
                break
        if near_tie:
            swapped = True
            while swapped:
                swapped = False
                for i in range(vec_count - 1):
                    _, ax, ay = vecs[i]
                    _, bx, by = vecs[i + 1]
                    ha = 0 if (ay > 0 or (ay == 0 and ax > 0)) else 1
                    hb = 0 if (by > 0 or (by == 0 and bx > 0)) else 1
                    if ha > hb or (ha == hb and ax * by - ay * bx < 0):
                        vecs[i], vecs[i + 1] = vecs[i + 1], vecs[i]
                        swapped = True
        for start in range(step):
            _, x0, y0 = vecs[start]
            _, x1, y1 = vecs[start + step]
            c0 = x0 * y1 - y0 * x1
            if c0 <= 0:
                continue
            _, x2, y2 = vecs[start + s2]
            c1 = x1 * y2 - y1 * x2
            if c1 <= 0:
                continue
            _, x3, y3 = vecs[start + s3]
            c2 = x2 * y3 - y2 * x3
            if c2 <= 0:
                continue
            c3 = x3 * y0 - y3 * x0
            if c3 <= 0:
                continue
            d0 = x0 * x1 + y0 * y1
            if d0 < 0:
                d0 = -d0
            d1 = x1 * x2 + y1 * y2
            if d1 < 0:
                d1 = -d1
            d2 = x2 * x3 + y2 * y3
            if d2 < 0:
                d2 = -d2
            d3 = x3 * x0 + y3 * y0
            if d3 < 0:
                d3 = -d3
            qsum = d0 // c0 + d1 // c1 + d2 // c2 + d3 // c3
            qd = qsum - best_q
            if qd >= 4:
                continue
            approx = (d0 % c0) / c0 + (d1 % c1) / c1 + (d2 % c2) / c2 + (d3 % c3) / c3
            if qd > -4 and qd + (approx - best_a) > 1e-11:
                continue
            exact = (
                Fraction(d0, c0) + Fraction(d1, c1) + Fraction(d2, c2) + Fraction(d3, c3)
            )
            if best_exact is None or exact < best_exact:
                best_exact = exact
                best_q = qsum
                best_a = approx
    if best_exact is None:
        return "Impossible"
    return format_fraction(best_exact)


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    pos = 0
    case_count = int(tokens[pos])
    pos += 1
    outputs = []
    for _ in range(case_count):
        k_val = int(tokens[pos])
        pos += 1
        point_count = 4 * k_val + 5
        points = []
        for _ in range(point_count):
            x = int(tokens[pos])
            y = int(tokens[pos + 1])
            pos += 2
            points.append((x, y))
        outputs.append(solve_points(points))
    return "\n".join(outputs) + "\n"


def format_case(cases):
    lines = [str(len(cases))]
    for points in cases:
        k_val = (len(points) - 5) // 4
        lines.append(str(k_val))
        for x, y in points:
            lines.append(f"{x} {y}")
    return "\n".join(lines) + "\n"


def dir_key(dx, dy):
    divisor = math.gcd(abs(dx), abs(dy))
    nx = dx // divisor
    ny = dy // divisor
    if nx < 0 or (nx == 0 and ny < 0):
        return (-nx, -ny)
    return (nx, ny)


class PointBuilder:
    def __init__(self):
        self.points = []
        self.seen = set()
        self.dir_sets = []

    def try_add(self, x, y):
        if x < 0 or x > MAX_COORD or y < 0 or y > MAX_COORD:
            return False
        if (x, y) in self.seen:
            return False
        new_dirs = []
        for idx, (px, py) in enumerate(self.points):
            key = dir_key(x - px, y - py)
            if key in self.dir_sets[idx]:
                return False
            new_dirs.append(key)
        own_dirs = set(new_dirs)
        for idx, key in enumerate(new_dirs):
            self.dir_sets[idx].add(key)
        self.dir_sets.append(own_dirs)
        self.points.append((x, y))
        self.seen.add((x, y))
        return True


def make_random_points(count, lo, hi, rng):
    builder = PointBuilder()
    attempts = 0
    while len(builder.points) < count:
        attempts += 1
        if attempts > count * 200:
            raise RuntimeError("failed to place random general-position points")
        builder.try_add(rng.randint(lo, hi), rng.randint(lo, hi))
    return builder.points


def make_parabola_points(count, x_start, y_start, step=1, scale_y=1, flip_y=False):
    points = []
    for i in range(count):
        x = x_start + i * step
        offset = i * i * scale_y
        y = y_start - offset if flip_y else y_start + offset
        points.append((x, y))
    return points


def make_max_input_case(seed, mode):
    rng = random.Random(seed)
    count = 405
    if mode == 0:
        builder = PointBuilder()
        builder.try_add(MAX_COORD, 312345)
        builder.try_add(MAX_COORD, 765431)
        builder.try_add(234567, MAX_COORD)
        builder.try_add(876543, MAX_COORD)
        while len(builder.points) < count:
            builder.try_add(rng.randint(100000, 999999), rng.randint(100000, 999999))
        return builder.points
    if mode == 1:
        builder = PointBuilder()
        builder.try_add(MAX_COORD, 150003)
        builder.try_add(MAX_COORD, 891233)
        builder.try_add(199999, MAX_COORD)
        builder.try_add(800003, MAX_COORD)
        for i in range(300):
            angle = 2.0 * math.pi * i / 300.0
            rx = int(550000 + 380000 * math.cos(angle)) + rng.randint(-50, 50)
            ry = int(550000 + 380000 * math.sin(angle)) + rng.randint(-50, 50)
            builder.try_add(rx, ry)
        while len(builder.points) < count:
            builder.try_add(rng.randint(350000, 750000), rng.randint(350000, 750000))
        return builder.points
    if mode == 2:
        pts = make_parabola_points(401, 500000, 100000, step=1, scale_y=5, flip_y=False)
        builder = PointBuilder()
        builder.try_add(MAX_COORD, 200003)
        builder.try_add(MAX_COORD, 600007)
        builder.try_add(300011, MAX_COORD)
        builder.try_add(700019, MAX_COORD)
        for x, y in pts:
            if len(builder.points) < count:
                builder.try_add(x, y)
        while len(builder.points) < count:
            builder.try_add(rng.randint(100000, 999999), rng.randint(100000, 999999))
        return builder.points
    builder = PointBuilder()
    builder.try_add(MAX_COORD, 411113)
    builder.try_add(MAX_COORD, 911119)
    builder.try_add(411117, MAX_COORD)
    builder.try_add(911121, MAX_COORD)
    for i in range(count - 4):
        x = 100000 + i * 2000 + rng.randint(-30, 30)
        y = 100000 + (i * 2000) + rng.randint(-400, 400)
        if not builder.try_add(x, y):
            while not builder.try_add(rng.randint(100000, 999999), rng.randint(100000, 999999)):
                pass
    return builder.points


def make_clustered_case(count, rng):
    builder = PointBuilder()
    builder.try_add(500000, 500000)
    arms = [(900000, 500000), (500000, 900000), (100000, 500000), (500000, 100000)]
    per_arm = (count - 1) // 4
    for ax, ay in arms:
        placed = 0
        while placed < per_arm:
            if builder.try_add(ax + rng.randint(-400, 400), ay + rng.randint(-400, 400)):
                placed += 1
    while len(builder.points) < count:
        builder.try_add(rng.randint(499000, 501000), rng.randint(499000, 501000))
    return builder.points


def make_heuristic_trap():
    pts = [(97, 20), (89, 54), (43, 35), (19, 27), (97, 43), (13, 11), (48, 12), (45, 44), (77, 33)]
    check_general_position(pts)
    centroid_x = sum(p[0] for p in pts) / len(pts)
    centroid_y = sum(p[1] for p in pts) / len(pts)
    centroid_idx = min(
        range(len(pts)),
        key=lambda idx: (pts[idx][0] - centroid_x) ** 2 + (pts[idx][1] - centroid_y) ** 2,
    )
    ox, oy = pts[centroid_idx]
    vecs = [(pts[i][0] - ox, pts[i][1] - oy) for i in range(len(pts)) if i != centroid_idx]
    sort_ccw(vecs)
    centroid_best = None
    for start in range(2):
        arms = [vecs[start], vecs[start + 2], vecs[start + 4], vecs[start + 6]]
        crosses = [
            arms[r][0] * arms[(r + 1) % 4][1] - arms[r][1] * arms[(r + 1) % 4][0]
            for r in range(4)
        ]
        if all(c > 0 for c in crosses):
            val = sum(
                Fraction(
                    abs(arms[r][0] * arms[(r + 1) % 4][0] + arms[r][1] * arms[(r + 1) % 4][1]),
                    crosses[r],
                )
                for r in range(4)
            )
            if centroid_best is None or val < centroid_best:
                centroid_best = val
    opt = solve_points(pts)
    assert centroid_best is not None and opt != "Impossible" and float(opt) < float(centroid_best)
    return pts


def make_exhaustive_cases():
    results = []
    base = [(0, 0), (4, 0), (0, 4)]
    idx = 0
    cand = [(1, 1), (2, 1), (3, 1), (1, 2), (2, 2), (3, 2), (1, 3), (2, 3), (3, 3), (4, 4), (4, 3), (3, 4)]
    for i in range(len(cand)):
        for j in range(i + 1, len(cand)):
            pts = base + [cand[i], cand[j]]
            try:
                check_general_position(pts)
            except AssertionError:
                continue
            results.append((f"e{idx:02d}", format_case([pts])))
            idx += 1
            if idx >= 12:
                return results
    return results


def main():
    assert oracle(SAMPLE_INPUT) == "4.500000\nImpossible\n"
    huge_a = [(500000, 500000), (999999, 999998), (999998, 999997), (0, 1), (3, 4)]
    huge_b = [(500000, 500000), (1000000, 999999), (999998, 999997), (1, 2), (3, 4)]
    huge_c = [(500000, 500000), (999997, 999996), (1000000, 999999), (1, 2), (2, 3)]
    huge_d = [(500000, 500000), (999999, 999998), (999997, 999996), (0, 1), (2, 3)]
    for cfg in (huge_a, huge_b, huge_c, huge_d):
        check_general_position(cfg)
    assert solve_points(huge_a) == "1166657333349.666667"

    suite = Suite(
        "PARTPLNE",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "near_zero_quad", format_case([[(0, 0), (10, 1), (9, 10), (1, 9), (5, 5)]]))
    suite.add("02_tiny", "pentagon_imp", format_case([[(0, 0), (3, 0), (4, 2), (2, 4), (0, 2)]]))
    suite.add("02_tiny", "right_tri_ext", format_case([[(0, 0), (5, 0), (0, 5), (1, 1), (2, 1)]]))
    suite.add("02_tiny", "k1_small", format_case([make_random_points(9, 0, 20, random.Random(101))]))

    suite.add(
        "03_boundary",
        "corners_center",
        format_case([[(0, 0), (MAX_COORD, 1), (MAX_COORD - 1, MAX_COORD), (1, MAX_COORD - 1), (500000, 500001)]]),
    )
    suite.add(
        "03_boundary",
        "corners_imp",
        format_case([[(0, 0), (MAX_COORD, 0), (MAX_COORD, MAX_COORD), (0, MAX_COORD - 1), (500000, MAX_COORD)]]),
    )
    suite.add(
        "03_boundary",
        "tiny_scale_max_k",
        format_case([make_parabola_points(405, 0, 0, step=1, scale_y=1)]),
    )
    suite.add(
        "03_boundary",
        "shifted_square_max",
        format_case([[(1, 0), (MAX_COORD, 2), (MAX_COORD - 2, MAX_COORD), (0, MAX_COORD - 1), (500000, 499999)]]),
    )

    parab_up = make_parabola_points(45, 1000, 1000, step=10, scale_y=1, flip_y=False)
    parab_dn = make_parabola_points(45, 1000, 900000, step=10, scale_y=1, flip_y=True)
    suite.add("04_structured", "parabola_up", format_case([parab_up]))
    suite.add("04_structured", "parabola_dn", format_case([parab_dn]))
    sorted_pts = sorted(make_random_points(29, 0, 5000, random.Random(202)))
    suite.add("04_structured", "sorted_xy", format_case([sorted_pts]))
    suite.add("04_structured", "reverse_xy", format_case([list(reversed(sorted_pts))]))
    circle_rng = random.Random(203)
    circle_pts = make_clustered_case(33, circle_rng)
    suite.add("04_structured", "quad_clusters", format_case([circle_pts]))

    suite.add("05_adversarial", "huge_cot_single", format_case([huge_a]))
    suite.add("05_adversarial", "convex_k100_imp", format_case([make_parabola_points(405, 200000, 100000, step=1, scale_y=2)]))
    adv_rng = random.Random(304)
    adv_band = PointBuilder()
    for i in range(405):
        if not adv_band.try_add(100000 + i * 2000, 100000 + i * 2000 + adv_rng.randint(-50, 50)):
            while not adv_band.try_add(adv_rng.randint(100000, 900000), adv_rng.randint(100000, 900000)):
                pass
    suite.add("05_adversarial", "near_diag_k100", format_case([adv_band.points]))

    def make_random_block(rng, _per_seed):
        case_count = rng.randint(1, 4)
        cases = []
        for _ in range(case_count):
            k_val = rng.choice([0, 0, 1, 2, 3, 4, 5, 8])
            upper = rng.choice([25, 200, 5000, 50000, MAX_COORD])
            pts = make_random_points(4 * k_val + 5, 0, upper, rng)
            cases.append(pts)
        return format_case(cases)

    suite.random_cases(make_random_block, seeds=32, per_seed=1)

    suite.exhaustive_cases(make_exhaustive_cases)

    max_in_cases = [make_max_input_case(400 + mode, mode) for mode in range(4)]
    suite.add("08_max_input", "t4_k100_6digit", format_case(max_in_cases))

    suite.add("09_max_output", "t4_huge_cot", format_case([huge_a, huge_b, huge_c, huge_d]))

    fmt_text = (
        "\n\n  2  \n\n"
        "  0  \n"
        "0   0\n"
        "  0 1  \n\n"
        "1   1\n"
        "1 0\n"
        "2  3\n\n"
        "0\n"
        "0 0\n"
        "2 0\n"
        "0 1\n"
        "2 1\n"
        "1 2  \n\n"
    )
    suite.add("10_format", "blank_spaces", fmt_text, raw=True)

    state_cases = [
        huge_a,
        [(0, 0), (10, 1), (9, 10), (1, 9), (5, 5)],
        [(0, 0), (3, 0), (4, 2), (2, 4), (0, 2)],
        make_random_points(25, 0, 1000, random.Random(505)),
    ]
    suite.add("11_state", "mixed_4", format_case(state_cases))

    suite.add("12_numeric", "huge_cot_diff", format_case([huge_b, huge_c, huge_d]))
    suite.add(
        "12_numeric",
        "half_boundary",
        format_case([
            [(0, 0), (0, 1), (1, 1), (1, 0), (2, 3)],
            [(0, 0), (4, 1), (3, 4), (1, 3), (2, 2)],
            [(0, 0), (MAX_COORD, 1), (MAX_COORD - 1, MAX_COORD), (1, MAX_COORD - 1), (500000, 500001)],
        ]),
    )

    long_cases = [make_max_input_case(600 + i, 0 if i % 2 == 0 else 1) for i in range(4)]
    suite.add("13_long_run", "t4_k100_dense", format_case(long_cases))

    ext_cases = [make_max_input_case(700 + i, 3 if i % 2 == 0 else 1) for i in range(4)]
    suite.add("14_extreme", "t4_k100_combined", format_case(ext_cases))

    env_text = (
        "02\r\n"
        "\t00\r\n"
        "0000\t0000  \r\n"
        "00\t0001\r\n"
        "01 01\r\n"
        "01\t00\r\n"
        "0002 0003\r\n"
        "0\r\n"
        "0 0\r\n"
        "2 0\r\n"
        "0 1\r\n"
        "2 1\r\n"
        "1 2"
    )
    suite.add("15_envelope", "crlf_tabs_zeros_eof", env_text, raw=True)

    suite.skip(
        "16_recursion",
        "K is at most 100 (405 points) with no tree or graph structure; divide-and-conquer sort depth is at most 9.",
    )

    mem_cases = [make_max_input_case(800 + i, i) for i in range(4)]
    suite.add("17_memory", "t4_k100_full", format_case(mem_cases))

    prec_near_tie_a = [(500000, 500000), (999999, 999998), (999998, 999997), (0, 1), (3, 4)]
    prec_near_tie_b = [(500000, 500000), (999997, 999995), (999998, 999997), (1, 3), (0, 1)]
    prec_near_tie_c = [(500000, 500000), (999996, 999995), (999999, 999998), (2, 3), (0, 1)]
    prec_near_tie_d = [(500000, 500000), (999998, 999999), (999997, 999996), (0, 1), (1, 4)]
    prec_cases = [prec_near_tie_a, prec_near_tie_b, prec_near_tie_c, prec_near_tie_d]
    for cfg in prec_cases:
        check_general_position(cfg)
    suite.add("18_precision", "large_cot_exact", format_case(prec_cases))

    col_cases = [make_clustered_case(4 * 10 + 5, random.Random(900 + i)) for i in range(4)]
    suite.add("19_collision", "clustered_rays", format_case(col_cases))

    suite.add("20_heuristic_trap", "centroid_suboptimal", format_case([make_heuristic_trap()]))

    report = suite.write()
    print(
        f"generated {report['case_count']} cases, "
        f"max_in={report['max_input_bytes']}/{MAX_INPUT_BYTES}B, "
        f"max_out={report['max_output_bytes']}/{MAX_OUTPUT_BYTES}B, "
        f"total={report['total_input_bytes'] + report['total_output_bytes']}B"
    )


if __name__ == "__main__":
    main()
