import decimal
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

decimal.getcontext().prec = 50


def grid_has_too_close(points):
    buckets = {}
    for x, y in points:
        bx = x >> 1
        by = y >> 1
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                neighbor = buckets.get((bx + dx, by + dy))
                if neighbor is not None:
                    for ox, oy in neighbor:
                        if (x - ox) * (x - ox) + (y - oy) * (y - oy) < 4:
                            return True
        buckets.setdefault((bx, by), []).append((x, y))
    return False


def solve_single_oracle(points):
    if grid_has_too_close(points):
        return "-1.000000"
    ordered = sorted(points)
    count = len(ordered)
    best_nearest = 0
    for idx in range(count):
        px, py = ordered[idx]
        nearest = None
        left = idx - 1
        while left >= 0:
            qx, qy = ordered[left]
            dx = px - qx
            dx_sq = dx * dx
            if nearest is not None and dx_sq >= nearest:
                break
            dy = py - qy
            dist_sq = dx_sq + dy * dy
            if nearest is None or dist_sq < nearest:
                nearest = dist_sq
            left -= 1
        right = idx + 1
        while right < count:
            qx, qy = ordered[right]
            dx = qx - px
            dx_sq = dx * dx
            if nearest is not None and dx_sq >= nearest:
                break
            dy = py - qy
            dist_sq = dx_sq + dy * dy
            if nearest is None or dist_sq < nearest:
                nearest = dist_sq
            right += 1
        if nearest > best_nearest:
            best_nearest = nearest
    radius = decimal.Decimal(best_nearest).sqrt() - decimal.Decimal(1)
    return f"{radius:.6f}"


def solve_naive_check(points):
    count = len(points)
    nearest = [math.inf] * count
    for i in range(count):
        for j in range(i + 1, count):
            d = math.hypot(points[i][0] - points[j][0], points[i][1] - points[j][1])
            if d < 2.0:
                return "-1.000000"
            if d < nearest[i]:
                nearest[i] = d
            if d < nearest[j]:
                nearest[j] = d
    return f"{max(nearest) - 1.0:.6f}"


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    case_count = int(tokens[0])
    pos = 1
    out = []
    for _ in range(case_count):
        point_count = int(tokens[pos])
        pos += 1
        points = []
        for _ in range(point_count):
            points.append((int(tokens[pos]), int(tokens[pos + 1])))
            pos += 2
        out.append(solve_single_oracle(points))
    return "\n".join(out) + "\n"


def format_cases(cases, sep="\n", line_end="\n", coord_sep=" ", trailing=True):
    lines = [str(len(cases))]
    for points in cases:
        lines.append(str(len(points)))
        for x, y in points:
            lines.append(f"{x}{coord_sep}{y}")
    body = line_end.join(lines)
    if trailing:
        body += line_end
    return body


def make_grid_points(count, start_x, start_y, step_x=2, step_y=2, cols=32):
    points = []
    for idx in range(count):
        row = idx // cols
        col = idx % cols
        points.append((start_x + col * step_x, start_y + row * step_y))
    return points


def make_spread_valid(count, rng, lo=-10000, hi=10000):
    chosen = []
    used = {}
    while len(chosen) < count:
        x = rng.randint(lo, hi)
        y = rng.randint(lo, hi)
        bx = x >> 1
        by = y >> 1
        ok = True
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for ox, oy in used.get((bx + dx, by + dy), ()):
                    if (x - ox) * (x - ox) + (y - oy) * (y - oy) < 4:
                        ok = False
                        break
                if not ok:
                    break
            if not ok:
                break
        if ok:
            chosen.append((x, y))
            used.setdefault((bx, by), []).append((x, y))
    return chosen


def find_near_half_micro_dist_sq(limit=800_000_000):
    candidates = []
    for d in (5, 8, 13, 17, 29, 37, 53, 89, 101, 200, 1000, 50000, 799960001, 799999999):
        root = math.sqrt(d) * 1_000_000.0
        frac = abs((root - math.floor(root)) - 0.5)
        candidates.append((frac, d))
    candidates.sort()
    return [d for _, d in candidates[:6]]


def pythagorean_pair(d_sq):
    limit = int(math.isqrt(d_sq))
    for dx in range(limit + 1):
        rem = d_sq - dx * dx
        dy = math.isqrt(rem)
        if dy * dy == rem and dx <= 20000 and dy <= 20000:
            return (dx, dy)
    return None


def main():
    assert solve_single_oracle([(1, 1), (3, 1)]) == "1.000000"
    assert solve_single_oracle([(1, 1), (2, 1)]) == "-1.000000"
    assert solve_single_oracle([(0, 0), (2, 0), (10, 0)]) == "7.000000"
    assert solve_single_oracle([(-10000, -10000), (10000, 10000)]) == solve_naive_check(
        [(-10000, -10000), (10000, 10000)]
    )

    suite = Suite(
        "MAXRAD",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=700253,
        max_output_bytes=650,
    )

    suite.sample(
        "2\n"
        "2\n"
        "1 1\n"
        "3 1\n"
        "2\n"
        "1 1\n"
        "2 1\n"
    )

    suite.add("02_tiny", "dist_two_valid", format_cases([[(0, 0), (2, 0)]]))
    suite.add("02_tiny", "duplicate_origin", format_cases([[(0, 0), (0, 0)]]))
    suite.add("02_tiny", "diag_sqrt2_fail", format_cases([[(0, 0), (1, 1)]]))
    suite.add("02_tiny", "knight_sqrt5", format_cases([[(0, 0), (1, 2)]]))
    suite.add("02_tiny", "triple_chain", format_cases([[(0, 0), (2, 0), (10, 0)]]))

    suite.add(
        "03_boundary",
        "opposite_corners",
        format_cases([
            [(-10000, -10000), (10000, 10000)],
            [(-10000, 10000), (10000, -10000)],
            [(-10000, 0), (10000, 0)],
            [(0, -10000), (0, 10000)],
        ]),
    )
    suite.add(
        "03_boundary",
        "min_dist_edges",
        format_cases([
            [(-10000, -10000), (-9998, -10000)],
            [(10000, 10000), (10000, 9998)],
            [(-10000, -10000), (-9999, -9999)],
            [(10000, 10000), (10000, 10000)],
        ]),
    )
    suite.add(
        "03_boundary",
        "single_valid_among_dup",
        format_cases([
            [(-10000, -10000), (-9998, -10000), (-10000, -10000)],
            [(0, 0), (0, 2), (10000, 10000), (10000, 10000)],
        ]),
    )

    suite.add(
        "04_structured",
        "grid_step2_valid",
        format_cases([make_grid_points(100, -100, -100, 2, 2, 10)]),
    )
    suite.add(
        "04_structured",
        "checkerboard_fail",
        format_cases([[(r, c) for r in range(10) for c in range(10) if (r + c) % 2 == 0]]),
    )
    suite.add(
        "04_structured",
        "sorted_and_reversed_line",
        format_cases([
            [(i * 3, 0) for i in range(50)],
            [(i * 3, 0) for i in range(49, -1, -1)],
            [(0, i * 2) for i in range(50)] + [(0, 1000)],
        ]),
    )
    suite.add(
        "04_structured",
        "duplicate_positions",
        format_cases([
            [(i * 4, i * 4) for i in range(20)] + [(0, 0)],
            [(0, 0)] + [(i * 4, i * 4) for i in range(1, 21)],
            [(7, -7) for _ in range(10)],
        ]),
    )

    vert_base = [(-10000, -10000 + i * 2) for i in range(999)]
    suite.add(
        "05_adversarial",
        "vertical_line_outlier",
        format_cases([vert_base + [(10000, 10000)]]),
    )
    late_fail = make_grid_points(998, -1000, -1000, 2, 2, 32) + [(5000, 5000), (5001, 5001)]
    suite.add("05_adversarial", "late_fail_last_pair", format_cases([late_fail]))
    first_outlier = [(10000, 10000)] + make_grid_points(999, -10000, -10000, 2, 2, 32)
    suite.add("05_adversarial", "first_point_outlier", format_cases([first_outlier]))
    suite.add(
        "05_adversarial",
        "repeated_vertical_lines",
        format_cases([
            [(x, -500 + i * 2) for i in range(500)] + [(x + 100, 500)]
            for x in range(-5000, -4000, 200)
        ]),
    )

    def make_random_block(rng, per_seed):
        cases = []
        created = 0
        while created < per_seed:
            mode = rng.randint(0, 4)
            if mode == 0:
                n = rng.randint(2, 12)
                pts = [(rng.randint(-5, 5), rng.randint(-5, 5)) for _ in range(n)]
            elif mode == 1:
                n = rng.randint(2, 30)
                pts = make_spread_valid(n, rng, -200, 200)
            elif mode == 2:
                n = rng.randint(2, 30)
                pts = make_spread_valid(n, rng, -10000, 10000)
            elif mode == 3:
                n = rng.randint(3, 25)
                pts = make_spread_valid(n - 1, rng, -500, 500)
                dup = pts[rng.randint(0, len(pts) - 1)]
                pts.append((dup[0] + rng.choice([-1, 0, 1]), dup[1] + rng.choice([-1, 0, 1])))
                rng.shuffle(pts)
            else:
                n = rng.randint(2, 20)
                pts = make_spread_valid(n - 1, rng, -100, 100)
                pts.append((rng.choice([-10000, 10000]), rng.choice([-10000, 10000])))
                rng.shuffle(pts)
            cases.append(pts)
            created += n
        return format_cases(cases[:50])

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        pair_cases = [
            [(0, 0), (dx, dy)]
            for dx in range(-2, 3)
            for dy in range(-2, 3)
        ]
        yield ("all_pairs_5x5", format_cases(pair_cases))
        triple_cases = []
        grid = [(x, y) for x in (0, 2, 4) for y in (0, 2)]
        for i in range(len(grid)):
            for j in range(i + 1, len(grid)):
                for k in range(j + 1, len(grid)):
                    triple_cases.append([grid[i], grid[j], grid[k]])
        yield ("all_triples_3x2", format_cases(triple_cases))

    suite.exhaustive_cases(make_exhaustive)

    max_in_case = [(-10000, -10000)] * 1000
    suite.add("08_max_input", "fifty_full_neg_max", format_cases([max_in_case] * 50))

    max_out_case = [(-10000, -10000), (10000, 10000)]
    suite.add("09_max_output", "fifty_max_diameters", format_cases([max_out_case] * 50))

    suite.add(
        "10_format",
        "blank_lines_and_spaces",
        "  3 \n\n  2\n   1    1  \n  3   1 \n\n"
        " 2 \n  -10000   -10000 \n  10000   10000 \n\n"
        " 2 \n 1 1\n 2 1\n",
    )

    suite.add(
        "11_state",
        "alternating_valid_fail",
        format_cases([
            [(0, 0), (1, 0)],
            [(-10000, -10000), (10000, 10000)],
            [(0, 0), (0, 0)],
            [(0, 0), (2, 0), (100, 0)],
            [(5, 5), (6, 6)],
            [(0, 0), (2, 0)],
            [(0, 0), (1, 1)],
        ] * 4),
    )

    suite.add(
        "12_numeric",
        "pythagorean_and_max",
        format_cases([
            [(0, 0), (3, 4)],
            [(0, 0), (5, 12)],
            [(0, 0), (8, 15)],
            [(-10000, 0), (10000, 0)],
            [(-6000, -8000), (6000, 8000)],
            [(-10000, -10000), (10000, 10000)],
            [(-10000, -10000), (9999, 10000)],
            [(0, 0), (-1, 0)],
        ]),
    )

    long_run_base = make_grid_points(999, -9998, -9998, 2, 2, 32)
    suite.add(
        "13_long_run",
        "fifty_valid_full_pairs",
        format_cases([
            long_run_base + [(9000 + (t * 17) % 1000, 9000 + (t * 31) % 1000)]
            for t in range(50)
        ]),
    )

    extreme_cases = []
    for t in range(50):
        base = make_grid_points(999, -10000, -10000, 2, 2, 32)
        base.append((10000 - (t % 5), 10000 - (t // 5)))
        extreme_cases.append(base)
    suite.add("14_extreme", "max_n_t_in_out", format_cases(extreme_cases))

    suite.add(
        "15_envelope",
        "crlf_tabs_no_nl",
        "4\r\n"
        "2\r\n"
        "+00001\t\t+00001\r\n"
        "00003\t00001\r\n\r\n"
        "2\r\n"
        "-00010\t00000\r\n"
        "+00010\t00000\r\n"
        "2\r\n"
        "-0\t-0\r\n"
        "00001\t00001\r\n"
        "3\r\n"
        "-10000\t-10000\r\n"
        "-9998\t-10000\r\n"
        "10000\t10000",
        raw=True,
        expected=oracle(
            "4\n2\n1 1\n3 1\n2\n-10 0\n10 0\n2\n0 0\n1 1\n3\n-10000 -10000\n-9998 -10000\n10000 10000\n"
        ),
    )

    suite.skip(
        "16_recursion",
        "Statement gives flat 2D point lists with no tree or graph structure, so the algorithm uses only flat loops and zero recursion.",
    )

    suite.add(
        "17_memory",
        "max_allocation_50x1000",
        format_cases([
            [(x, -10000 + i * 20) for i in range(1000)]
            for x in range(-10000, -10000 + 50 * 400, 400)
        ]),
    )

    precision_cases = []
    for d_sq in (4, 5, 8, 9, 13, 16, 17, 25, 29, 37, 53, 89, 100, 101, 200, 1000, 50000, 799960001, 800000000):
        pair = pythagorean_pair(d_sq)
        if pair is not None:
            dx, dy = pair
            precision_cases.append([(-10000, -10000), (-10000 + dx, -10000 + dy)])
    for d_sq in find_near_half_micro_dist_sq():
        pair = pythagorean_pair(d_sq)
        if pair is not None:
            dx, dy = pair
            precision_cases.append([(0, 0), (dx, dy)])
    precision_cases.append([(-10000, -10000), (10000, 9999)])
    precision_cases.append([(-10000, -10000), (9999, 9999)])
    suite.add("18_precision", "sqrt_rounding_edges", format_cases(precision_cases))

    collision_points = []
    for k in range(250):
        collision_points.append((-10000 + k * 2, -10000 + k * 2))
        collision_points.append((-10000 + k * 2, 10000 - k * 2))
        collision_points.append((10000 - k * 2, -10000 + k * 2))
        collision_points.append((10000 - k * 2, 10000 - k * 2))
    suite.add("19_collision", "symmetric_diagonals", format_cases([collision_points]))

    suite.add(
        "20_heuristic_trap",
        "anti_diameter_and_invalid",
        format_cases([
            [(0, 0), (2, 0), (100, 0), (102, 0)],
            [(0, 0), (100, 0), (100, 1), (1000, 0)],
            [(0, 0), (2, 0), (100, 0), (100, 2)],
            [(0, 0), (2, 0), (2, 2), (0, 2), (100, 100)],
            [(0, 0), (10, 0), (11, 0), (100, 0)],
        ]),
    )

    suite.write()


if __name__ == "__main__":
    main()
