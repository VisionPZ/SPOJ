#!/usr/bin/env python3
import math
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MIN_COORD = -1000000
MAX_COORD = 1000000
MAX_N = 100000
MAX_INPUT_BYTES = 7 + 18 + (MAX_N - 1) * 17
MAX_OUTPUT_BYTES = 9


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    point_count = int(tokens[0])
    if point_count < 4:
        return "0\n"
    by_col = defaultdict(list)
    for idx in range(point_count):
        coord_x = int(tokens[1 + 2 * idx])
        coord_y = int(tokens[2 + 2 * idx])
        by_col[coord_x].append(coord_y)

    cols = []
    min_y = MAX_COORD + 1
    max_y = MIN_COORD - 1
    for coord_x, ys in by_col.items():
        if len(ys) < 2:
            continue
        ys.sort()
        cols.append((coord_x, ys))
        if ys[0] < min_y:
            min_y = ys[0]
        if ys[-1] > max_y:
            max_y = ys[-1]

    if len(cols) < 2:
        return "0\n"

    y_span = max_y - min_y
    if y_span <= 20000 and len(cols) <= 600:
        cols.sort(key=lambda item: item[0])
        masks = []
        for coord_x, ys in cols:
            mask = 0
            for coord_y in ys:
                mask |= 1 << (coord_y - min_y)
            masks.append((coord_x, ys[0], ys[-1], mask))
        total = 0
        col_len = len(masks)
        for left in range(col_len):
            left_x, left_lo, left_hi, left_mask = masks[left]
            left_span = left_hi - left_lo
            for right in range(left + 1, col_len):
                right_x, right_lo, right_hi, right_mask = masks[right]
                side = right_x - left_x
                if side > y_span:
                    break
                if side > left_span or side > right_hi - right_lo:
                    continue
                if right_lo > left_hi or left_lo > right_hi:
                    continue
                common = left_mask & right_mask
                if common:
                    total += (common & (common >> side)).bit_count()
        return f"{total}\n"

    threshold = max(2, math.isqrt(point_count))
    heavy = []
    light = []
    col_sets = {}
    for coord_x, ys in cols:
        y_set = set(ys)
        col_sets[coord_x] = y_set
        if len(ys) >= threshold:
            heavy.append((coord_x, ys, y_set))
        else:
            light.append((coord_x, ys))

    total = 0
    for coord_x, ys in light:
        length = len(ys)
        for i in range(length):
            y1 = ys[i]
            for j in range(i + 1, length):
                y2 = ys[j]
                right_x = coord_x + (y2 - y1)
                right_set = col_sets.get(right_x)
                if right_set is not None and y1 in right_set and y2 in right_set:
                    if len(right_set) < threshold:
                        total += 1

    heavy.sort(key=lambda item: -len(item[1]))
    done = set()
    for heavy_x, heavy_ys, heavy_set in heavy:
        min_hx = heavy_ys[0]
        max_hx = heavy_ys[-1]
        heavy_span = max_hx - min_hx
        done.add(heavy_x)
        for other_x, other_ys in cols:
            if other_x in done:
                continue
            side = abs(other_x - heavy_x)
            if side > heavy_span or side > other_ys[-1] - other_ys[0]:
                continue
            if other_ys[-1] < min_hx or other_ys[0] > max_hx:
                continue
            other_set = col_sets[other_x]
            common = heavy_set & other_set
            if len(common) < 2:
                continue
            for coord_y in common:
                if (coord_y + side) in common:
                    total += 1

    return f"{total}\n"


def format_points(points):
    lines = [str(len(points))]
    lines.extend(f"{x} {y}" for x, y in points)
    return "\n".join(lines) + "\n"


def rect_grid(width, height, x0=0, y0=0, step=1):
    return [
        (x0 + ix * step, y0 + iy * step)
        for iy in range(height)
        for ix in range(width)
    ]


def tilted_diamond(radius):
    pts = []
    for u in range(-radius, radius + 1):
        for v in range(-radius, radius + 1):
            x = u - v
            y = u + v
            if (x + y) % 2 == 0 and abs(u) + abs(v) <= radius:
                pts.append((x, y))
    return pts


def check_oracle_constants():
    assert oracle(format_points([(0, 0), (0, 1), (1, 0), (1, 1), (3, 0), (3, 1)])) == "1\n"
    assert oracle(format_points(rect_grid(1, 1))) == "0\n"
    assert oracle(format_points(rect_grid(2, 2))) == "1\n"
    assert oracle(format_points(rect_grid(3, 3))) == "5\n"
    assert oracle(format_points(rect_grid(4, 4))) == "14\n"
    assert oracle(format_points(rect_grid(10, 10))) == "285\n"


def build_random_case(rng, per_seed):
    mode = rng.randrange(4)
    seen = set()
    if mode == 0:
        span = rng.randint(6, 20)
        target = min(per_seed, span * span // 2 + 1)
        while len(seen) < target:
            seen.add((rng.randint(-span, span), rng.randint(-span, span)))
    elif mode == 1:
        xs = rng.sample(range(-40, 41), rng.randint(10, 20))
        ys = rng.sample(range(-40, 41), rng.randint(10, 20))
        while len(seen) < min(per_seed, len(xs) * len(ys)):
            seen.add((rng.choice(xs), rng.choice(ys)))
    elif mode == 2:
        step = rng.randint(100, 10000)
        base_x = rng.randint(-500000, 500000)
        base_y = rng.randint(-500000, 500000)
        while len(seen) < per_seed:
            seen.add((base_x + rng.randint(0, 15) * step,
                      base_y + rng.randint(0, 15) * step))
    else:
        while len(seen) < per_seed:
            seen.add((rng.randint(MIN_COORD, MAX_COORD),
                      rng.randint(MIN_COORD, MAX_COORD)))
    pts = list(seen)
    rng.shuffle(pts)
    return format_points(pts)


def build_max_input_bytes():
    pts = [(MIN_COORD, MIN_COORD)]
    for idx in range(1, 50000):
        pts.append((MIN_COORD, MIN_COORD + idx))
    for idx in range(1, 50001):
        pts.append((MIN_COORD + idx, MIN_COORD))
    return format_points(pts)


def build_max_square_grid(x0=0, y0=0):
    pts = rect_grid(316, 316, x0=x0, y0=y0)
    extra = MAX_N - len(pts)
    for ix in range(extra):
        pts.append((x0 + ix, y0 + 316))
    return pts


def build_heavy_rows_sparse(num_rows, row_size, seed):
    import random
    rng = random.Random(seed)
    ys = sorted(rng.sample(range(-50000, 50000), num_rows))
    xs = sorted(rng.sample(range(MIN_COORD, MAX_COORD + 1), row_size))
    pts = [(x, y) for y in ys for x in xs]
    return format_points(pts)


def build_heavy_light_mix():
    pts = []
    for y in range(50):
        for x in range(1000):
            pts.append((x * 2, y * 2))
    for y in range(50, 550):
        for x in range(100):
            pts.append((x * 2, y * 2))
    return format_points(pts)


def main():
    check_oracle_constants()
    suite = Suite(
        "STC05",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("6\n0 0\n0 1\n1 0\n1 1\n3 0\n3 1\n")

    suite.add("02_tiny", "one_origin", format_points([(0, 0)]))
    suite.add("02_tiny", "one_corner", format_points([(MIN_COORD, MAX_COORD)]))
    suite.add("02_tiny", "two_horizontal", format_points([(0, 0), (5, 0)]))
    suite.add("02_tiny", "three_l_shape", format_points([(0, 0), (0, 3), (3, 0)]))
    suite.add("02_tiny", "four_unit_square", format_points([(0, 0), (0, 1), (1, 0), (1, 1)]))
    suite.add("02_tiny", "four_tilted_zero", format_points([(0, 1), (1, 2), (2, 1), (1, 0)]))

    suite.add("03_boundary", "full_span_square", format_points([
        (MIN_COORD, MIN_COORD),
        (MIN_COORD, MAX_COORD),
        (MAX_COORD, MIN_COORD),
        (MAX_COORD, MAX_COORD),
    ]))
    suite.add("03_boundary", "near_miss_one_off", format_points([
        (MIN_COORD, MIN_COORD),
        (MIN_COORD, MAX_COORD),
        (MAX_COORD, MIN_COORD),
        (MAX_COORD - 1, MAX_COORD),
    ]))
    suite.add("03_boundary", "axes_crossing", format_points([
        (-1, -1), (-1, 1), (1, -1), (1, 1), (0, 0),
        (-2, -2), (-2, 2), (2, -2), (2, 2),
    ]))
    suite.add("03_boundary", "max_neg_row", format_points(
        [(MIN_COORD + i, MIN_COORD) for i in range(100)]
    ))
    suite.add("03_boundary", "max_pos_col", format_points(
        [(MAX_COORD, MAX_COORD - i) for i in range(100)]
    ))

    suite.add("04_structured", "grid_5x5", format_points(rect_grid(5, 5)))
    suite.add("04_structured", "grid_10x10", format_points(rect_grid(10, 10)))
    suite.add("04_structured", "grid_20x20", format_points(rect_grid(20, 20)))
    suite.add("04_structured", "checkerboard_20x20", format_points(
        [(x, y) for x in range(20) for y in range(20) if (x + y) % 2 == 0]
    ))
    suite.add("04_structured", "nested_concentric", format_points(
        [p for r in range(1, 21) for p in [(-r, -r), (-r, r), (r, -r), (r, r)]]
    ))
    suite.add("04_structured", "reverse_sorted", format_points(list(reversed(rect_grid(12, 12)))))
    suite.add("04_structured", "diagonal_only", format_points([(i, i) for i in range(200)]))
    suite.add("04_structured", "tilted_lattice", format_points(tilted_diamond(12)))

    suite.add("05_adversarial", "single_heavy_row", format_points(
        [(MIN_COORD + i * 19, 0) for i in range(MAX_N)]
    ))
    suite.add("05_adversarial", "single_heavy_col", format_points(
        [(0, MIN_COORD + i * 19) for i in range(MAX_N)]
    ))
    suite.add("05_adversarial", "heavy_light_mix", build_heavy_light_mix())
    suite.add("05_adversarial", "plus_shape", format_points(
        [(i, 0) for i in range(-10000, 10001)]
        + [(0, j) for j in range(-10000, 10001) if j != 0]
        + [(k, k) for k in range(1, 101)]
        + [(k, -k) for k in range(1, 101)]
        + [(-k, k) for k in range(1, 101)]
        + [(-k, -k) for k in range(1, 101)]
    ))
    suite.add("05_adversarial", "heavy_rows_312x320", build_heavy_rows_sparse(312, 320, 1337))
    suite.add("05_adversarial", "light_rows_316x315", build_heavy_rows_sparse(316, 315, 7331))

    suite.random_cases(build_random_case, seeds=32, per_seed=200)

    small_grid = [(5, 5), (5, 6), (6, 5), (6, 6)]
    for mask in range(1, 1 << 4):
        subset = [small_grid[bit] for bit in range(4) if (mask >> bit) & 1]
        suite.add("07_exhaustive", f"m{mask:02d}", format_points(subset))

    suite.add("08_max_input", "max_bytes_axes", build_max_input_bytes())

    max_out_pts = build_max_square_grid(x0=0, y0=0)
    suite.add("09_max_output", "grid_316x316_plus", format_points(max_out_pts))

    suite.add("10_format", "blank_lines_spaces",
              "\n  6  \n\n  0   0  \n0\t1\n\n1   0\n1 1\n3 0\n3 1  \n\n")
    suite.add("10_format", "crlf_lines",
              "8\r\n0 0\r\n0 2\r\n2 0\r\n2 2\r\n0 1\r\n1 0\r\n1 1\r\n1 2\r\n",
              raw=True)

    suite.add("11_state", "shifted_duplicate_shape", format_points(
        rect_grid(4, 4, x0=500, y0=-500) + rect_grid(4, 4, x0=-500, y0=500)
    ))

    suite.add("12_numeric", "max_negative_to_positive", format_points([
        (MIN_COORD, MIN_COORD),
        (MIN_COORD, MAX_COORD),
        (MAX_COORD, MIN_COORD),
        (MAX_COORD, MAX_COORD),
        (MIN_COORD + 1, MIN_COORD),
        (MIN_COORD + 1, MIN_COORD + 1),
        (MIN_COORD, MIN_COORD + 1),
    ]))
    suite.add("12_numeric", "large_side_1999999", format_points([
        (MIN_COORD, MIN_COORD),
        (MIN_COORD, MAX_COORD - 1),
        (MAX_COORD - 1, MIN_COORD),
        (MAX_COORD - 1, MAX_COORD - 1),
    ]))

    suite.add("13_long_run", "dense_316x316_shifted", format_points(
        rect_grid(316, 316, x0=-1000, y0=-1000)
    ))
    suite.add("13_long_run", "light_dense_316x315", format_points(
        rect_grid(315, 316, x0=-500, y0=-500)
    ))

    extreme_pts = build_max_square_grid(x0=MIN_COORD, y0=MIN_COORD)
    suite.add("14_extreme", "max_grid_at_min_coord", format_points(extreme_pts))

    suite.add("15_envelope", "no_trailing_newline_leading_zeros",
              "0004\t-00001\t-00001\n-00001 00001\r\n00001 -00001\n00001   00001",
              raw=True)
    suite.add("15_envelope", "tabs_crlf_trailing_spaces",
              "  0005  \r\n\t00\t00 \r\n0\t2\t\r\n2\t0 \r\n2\t2\r\n1\t1  ",
              raw=True)

    suite.skip("16_recursion",
               "Problem has no graph or tree structure and the algorithm is fully iterative with zero recursion.")

    import random
    mem_rng = random.Random(424242)
    mem_xs = mem_rng.sample(range(MIN_COORD, MAX_COORD + 1), MAX_N)
    mem_ys = mem_rng.sample(range(MIN_COORD, MAX_COORD + 1), MAX_N)
    suite.add("17_memory", "all_distinct_rows_cols",
              format_points(list(zip(mem_xs, mem_ys))))

    suite.skip("18_precision",
               "All coordinates and counts are exact integers with no floating-point arithmetic or rounding.")

    stride_pts = rect_grid(315, 316, x0=MIN_COORD, y0=MIN_COORD, step=1024)
    suite.add("19_collision", "stride_1024_grid", format_points(stride_pts))
    power2_pts = []
    for row in range(200):
        y = MIN_COORD + row * 4096
        for col in range(200):
            power2_pts.append((MIN_COORD + col * 4096, y))
    suite.add("19_collision", "stride_4096_grid", format_points(power2_pts))

    suite.add("20_heuristic_trap", "rectangles_not_squares", format_points(
        rect_grid(100, 10)
    ))
    suite.add("20_heuristic_trap", "missing_center_and_midpoints", format_points([
        (0, 0), (0, 2), (2, 0), (2, 2),
        (0, 1), (1, 0), (1, 2), (2, 1),
    ]))
    suite.add("20_heuristic_trap", "missing_one_corner_grid", format_points(
        [p for p in rect_grid(6, 6) if p != (0, 0)]
    ))

    report = suite.write()
    print(f"generated {report['case_count']} cases, "
          f"max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B")


if __name__ == "__main__":
    main()
