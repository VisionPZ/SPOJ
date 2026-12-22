#!/usr/bin/env python3
from bisect import bisect_left, bisect_right
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

SAMPLE_INPUT = """1
4 3 4 7
0 0
-1 3
2 3
11 5
-4 -1 5 -1
3 5 6 1
11 4 11 3
12 5 12 8
1 1
0 -2
4 4
11 2
13 5
13 7
14 5
"""

SAMPLE_EXPECTED = """3 (-1, 3) (0, 0) (2, 3)
1 (0, 0)
0
0
1 (11, 5)
0
0
"""

ROSETTE_25 = [(0, 0), (-24, -7), (0, -25), (24, -7), (15, 20), (-15, 20)]
MIN_COORD = -10000
MAX_COORD = 10000


def point_on_segment(px, py, bx, by, ex, ey):
    if (ex - bx) * (py - by) != (ey - by) * (px - bx):
        return False
    return (min(bx, ex) <= px <= max(bx, ex)) and (min(by, ey) <= py <= max(by, ey))


def segments_hit_parametric(sx, sy, px, py, bx, by, ex, ey):
    dx1 = px - sx
    dy1 = py - sy
    dx2 = ex - bx
    dy2 = ey - by
    det = dx1 * (-dy2) - dy1 * (-dx2)
    rhs_x = bx - sx
    rhs_y = by - sy
    if det != 0:
        num_t = rhs_x * (-dy2) - rhs_y * (-dx2)
        num_u = dx1 * rhs_y - dy1 * rhs_x
        if det > 0:
            return 0 <= num_t <= det and 0 <= num_u <= det
        return det <= num_t <= 0 and det <= num_u <= 0
    if rhs_x * dy1 != rhs_y * dx1:
        return False
    if abs(dx1) >= abs(dy1) and dx1 != 0:
        a0, a1 = (sx, px) if sx <= px else (px, sx)
        b0, b1 = (bx, ex) if bx <= ex else (ex, bx)
        return max(a0, b0) <= min(a1, b1)
    if dy1 != 0:
        a0, a1 = (sy, py) if sy <= py else (py, sy)
        b0, b1 = (by, ey) if by <= ey else (ey, by)
        return max(a0, b0) <= min(a1, b1)
    return point_on_segment(sx, sy, bx, by, ex, ey)


def oracle_case(sensors, radius, walls, products):
    columns = {}
    for sx, sy in sensors:
        columns.setdefault(sx, []).append(sy)
    for ys in columns.values():
        ys.sort()
    wall_boxes = [
        (bx, by, ex, ey, min(bx, ex), max(bx, ex), min(by, ey), max(by, ey))
        for bx, by, ex, ey in walls
    ]
    r_sq = radius * radius
    lines = []
    for px, py in products:
        found = []
        lo_x = max(MIN_COORD, px - radius)
        hi_x = min(MAX_COORD, px + radius)
        lo_y = py - radius
        hi_y = py + radius
        for sx in range(lo_x, hi_x + 1):
            ys = columns.get(sx)
            if not ys:
                continue
            left = bisect_left(ys, lo_y)
            right = bisect_right(ys, hi_y)
            dx = sx - px
            dx_sq = dx * dx
            for idx in range(left, right):
                sy = ys[idx]
                dy = sy - py
                dist_sq = dx_sq + dy * dy
                if dist_sq > r_sq:
                    continue
                blocked = False
                if wall_boxes:
                    s_min_x = sx if sx < px else px
                    s_max_x = px if sx < px else sx
                    s_min_y = sy if sy < py else py
                    s_max_y = py if sy < py else sy
                    hits = 0
                    for bx, by, ex, ey, w_min_x, w_max_x, w_min_y, w_max_y in wall_boxes:
                        if s_max_x < w_min_x or s_min_x > w_max_x or s_max_y < w_min_y or s_min_y > w_max_y:
                            continue
                        if segments_hit_parametric(sx, sy, px, py, bx, by, ex, ey):
                            hits += 1
                            rem = radius - hits
                            if rem < 0 or dist_sq > rem * rem:
                                blocked = True
                                break
                if not blocked:
                    found.append((sx, sy))
        found.sort()
        if not found:
            lines.append("0")
        else:
            parts = [str(len(found))]
            for sx, sy in found:
                parts.append(f"({sx}, {sy})")
            lines.append(" ".join(parts))
    return "\n".join(lines)


def brute_case(sensors, radius, walls, products):
    r_sq = radius * radius
    lines = []
    for px, py in products:
        found = []
        for sx, sy in sensors:
            dist_sq = (sx - px) ** 2 + (sy - py) ** 2
            if dist_sq > r_sq:
                continue
            hits = 0
            for bx, by, ex, ey in walls:
                if segments_hit_parametric(sx, sy, px, py, bx, by, ex, ey):
                    hits += 1
            rem = radius - hits
            if rem >= 0 and dist_sq <= rem * rem:
                found.append((sx, sy))
        found.sort()
        if not found:
            lines.append("0")
        else:
            lines.append(str(len(found)) + " " + " ".join(f"({x}, {y})" for x, y in found))
    return "\n".join(lines)


def parse_tokens(text):
    return [int(tok) for tok in text.split()]


def oracle(text):
    tokens = parse_tokens(text)
    if not tokens:
        return ""
    pos = 0
    case_count = tokens[pos]
    pos += 1
    out_lines = []
    for _ in range(case_count):
        s_cnt, radius, w_cnt, p_cnt = tokens[pos:pos + 4]
        pos += 4
        sensors = [(tokens[pos + 2 * i], tokens[pos + 2 * i + 1]) for i in range(s_cnt)]
        pos += 2 * s_cnt
        walls = [
            (tokens[pos + 4 * i], tokens[pos + 4 * i + 1], tokens[pos + 4 * i + 2], tokens[pos + 4 * i + 3])
            for i in range(w_cnt)
        ]
        pos += 4 * w_cnt
        products = [(tokens[pos + 2 * i], tokens[pos + 2 * i + 1]) for i in range(p_cnt)]
        pos += 2 * p_cnt
        out_lines.append(oracle_case(sensors, radius, walls, products))
    return "\n".join(out_lines) + "\n"


def format_case(sensors, radius, walls, products):
    parts = [f"{len(sensors)} {radius} {len(walls)} {len(products)}"]
    for sx, sy in sensors:
        parts.append(f"{sx} {sy}")
    for bx, by, ex, ey in walls:
        parts.append(f"{bx} {by} {ex} {ey}")
    for px, py in products:
        parts.append(f"{px} {py}")
    return "\n".join(parts)


def pack_cases(cases):
    return f"{len(cases)}\n" + "\n".join(format_case(*c) for c in cases) + "\n"


def run_oracle_checks():
    assert oracle(SAMPLE_INPUT) == SAMPLE_EXPECTED
    neg_case = pack_cases([([(0, 0)], 2, [(1, -1, 1, 1), (2, -1, 2, 1), (3, -1, 3, 1), (4, -1, 4, 1)], [(5, 0), (1, 0), (0, 0)])])
    assert oracle(neg_case) == "0\n1 (0, 0)\n1 (0, 0)\n"
    touch_case = pack_cases([([(0, 0)], 3, [(1, 0, 1, 5), (2, 0, 2, 5)], [(3, 0)])])
    assert oracle(touch_case) == "0\n"
    rosette_case = pack_cases([(ROSETTE_25, 25, [], [(0, 0)])])
    rosette_expected = "6 (-24, -7) (-15, 20) (0, -25) (0, 0) (15, 20) (24, -7)\n"
    assert oracle(rosette_case) == rosette_expected
    sample_check = brute_case([(0, 0), (-1, 3), (2, 3), (11, 5)], 3,
                              [(-4, -1, 5, -1), (3, 5, 6, 1), (11, 4, 11, 3), (12, 5, 12, 8)],
                              [(1, 1), (0, -2), (4, 4), (11, 2), (13, 5), (13, 7), (14, 5)]) + "\n"
    assert sample_check == SAMPLE_EXPECTED


def on_any_wall(px, py, walls):
    for bx, by, ex, ey in walls:
        if point_on_segment(px, py, bx, by, ex, ey):
            return True
    return False


def make_valid_random_case(rng, max_sensors, max_products, box_half=None, force_r=None, force_w=None):
    radius = force_r if force_r is not None else rng.randint(1, 25)
    wall_count = force_w if force_w is not None else rng.randint(0, 10)
    if box_half is None:
        box_half = rng.choice([8, 20, 45, 120, 1000, 10000])
    lo = max(MIN_COORD, -box_half)
    hi = min(MAX_COORD, box_half)
    walls = []
    for _ in range(wall_count):
        while True:
            if box_half <= 60:
                bx = rng.randint(lo, hi)
                by = rng.randint(lo, hi)
                ex = rng.randint(lo, hi)
                ey = rng.randint(lo, hi)
            else:
                bx = rng.randint(lo, hi)
                by = rng.randint(lo, hi)
                span = rng.randint(1, min(60, box_half))
                ex = max(MIN_COORD, min(MAX_COORD, bx + rng.randint(-span, span)))
                ey = max(MIN_COORD, min(MAX_COORD, by + rng.randint(-span, span)))
            if bx != ex or by != ey:
                walls.append((bx, by, ex, ey))
                break
    r_sq = radius * radius
    grid_buckets = {}
    sensors = []
    attempts = 0
    max_attempts = max(200, max_sensors * 8)
    while len(sensors) < max_sensors and attempts < max_attempts:
        attempts += 1
        sx = rng.randint(lo, hi)
        sy = rng.randint(lo, hi)
        if on_any_wall(sx, sy, walls):
            continue
        cx = (sx + 10000) // radius
        cy = (sy + 10000) // radius
        ok = True
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for ox, oy in grid_buckets.get((cx + dx, cy + dy), ()):
                    if (sx - ox) * (sx - ox) + (sy - oy) * (sy - oy) < r_sq:
                        ok = False
                        break
                if not ok:
                    break
            if not ok:
                break
        if ok:
            sensors.append((sx, sy))
            grid_buckets.setdefault((cx, cy), []).append((sx, sy))
    if not sensors:
        for sx in range(lo, hi + 1):
            for sy in range(lo, hi + 1):
                if not on_any_wall(sx, sy, walls):
                    sensors.append((sx, sy))
                    break
            if sensors:
                break
    products = []
    while len(products) < max_products:
        if sensors and rng.random() < 0.7:
            base_x, base_y = rng.choice(sensors)
            px = max(MIN_COORD, min(MAX_COORD, base_x + rng.randint(-radius - 2, radius + 2)))
            py = max(MIN_COORD, min(MAX_COORD, base_y + rng.randint(-radius - 2, radius + 2)))
        else:
            px = rng.randint(lo, hi)
            py = rng.randint(lo, hi)
        if not on_any_wall(px, py, walls):
            products.append((px, py))
    return (sensors, radius, walls, products)


def make_random_block(rng, per_seed):
    choice = rng.randint(0, 3)
    if choice == 0:
        return pack_cases([make_valid_random_case(rng, per_seed, per_seed, box_half=40)])
    if choice == 1:
        cases = [make_valid_random_case(rng, 25, 40, box_half=25) for _ in range(5)]
        return pack_cases(cases)
    if choice == 2:
        return pack_cases([make_valid_random_case(rng, per_seed, per_seed, box_half=100, force_w=10)])
    return pack_cases([make_valid_random_case(rng, per_seed, per_seed, box_half=10000)])


def make_grid_sensors(count, step, start_x, start_y, max_cols):
    sensors = []
    for idx in range(count):
        col = idx % max_cols
        row = idx // max_cols
        sensors.append((start_x + col * step, start_y + row * step))
    return sensors


def make_max_input_case():
    sensors = make_grid_sensors(250000, 25, -9975, -9975, 400)
    walls = [
        (-9980, -9001, -100, -9001),
        (-9980, -8001, -100, -8001),
        (-9980, -7001, -100, -7001),
        (-9980, -6001, -100, -6001),
        (-9980, -5001, -100, -5001),
        (-9001, -9980, -9001, 5000),
        (-8001, -9980, -8001, 5000),
        (-7001, -9980, -7001, 5000),
        (-6001, -9980, -6001, 5000),
        (-5001, -9980, -5001, 5000),
    ]
    products = []
    for idx in range(10000):
        px = -9962 + (idx % 100) * 90
        py = -9962 + (idx // 100) * 90
        while on_any_wall(px, py, walls):
            px += 1
        products.append((px, py))
    return pack_cases([(sensors, 25, walls, products)])


def make_max_output_case():
    sensors = []
    products = []
    for gx in range(100):
        cx = -9900 + gx * 60
        for gy in range(100):
            cy = -9900 + gy * 60
            products.append((cx, cy))
            for dx, dy in ROSETTE_25:
                sensors.append((cx + dx, cy + dy))
    return pack_cases([(sensors, 25, [], products)])


def make_long_run_hundred_cases():
    cases = []
    rng = random.Random(20261301)
    for idx in range(100):
        radius = (idx % 25) + 1
        walls = []
        base_x = -9000 + (idx % 10) * 1800
        base_y = -9000 + (idx // 10) * 1800
        for w_idx in range(10):
            wx = base_x + w_idx * 40 + 5
            walls.append((wx, base_y - 20, wx, base_y + 1500))
        sensors = []
        step = max(radius, 25)
        for sx_i in range(50):
            for sy_i in range(50):
                sx = base_x + sx_i * step
                sy = base_y + sy_i * step
                if sx <= MAX_COORD and sy <= MAX_COORD and not on_any_wall(sx, sy, walls):
                    sensors.append((sx, sy))
        products = []
        for p_i in range(100):
            px = base_x + (p_i % 10) * 40 + 12 + rng.randint(0, 10)
            py = base_y + (p_i // 10) * 40 + 12
            if not on_any_wall(px, py, walls):
                products.append((px, py))
        cases.append((sensors, radius, walls, products))
    return pack_cases(cases)


def make_extreme_dense_case():
    sensors = make_grid_sensors(250000, 25, -10000, -10000, 500)
    walls = [
        (-9990 + i * 2, -10000, -9990 + i * 2, 10000) for i in range(5)
    ] + [
        (-10000, -9990 + i * 2, 10000, -9990 + i * 2) for i in range(5)
    ]
    products = []
    for idx in range(10000):
        col = idx % 100
        row = idx // 100
        px = -9987 + col * 25
        py = -9987 + row * 25
        while on_any_wall(px, py, walls):
            px += 1
            py += 1
        products.append((px, py))
    return pack_cases([(sensors, 25, walls, products)])


def make_memory_r1_case():
    walls = [
        (-9995, -9995 + i * 3, -9500, -9995 + i * 3) for i in range(10)
    ]
    wall_ys = {-9995 + i * 3 for i in range(10)}
    sensors = []
    y_val = -10000
    while len(sensors) < 250000:
        if y_val not in wall_ys:
            for x_val in range(-10000, -9500):
                sensors.append((x_val, y_val))
                if len(sensors) == 250000:
                    break
        y_val += 1
    products = []
    for idx in range(10000):
        px = -9999 + (idx % 100) * 4
        py = -9999 + (idx // 100) * 4
        while on_any_wall(px, py, walls):
            py += 1
        products.append((px, py))
    return pack_cases([(sensors, 1, walls, products)])


def make_collision_case():
    sensors = []
    for idx in range(200000):
        col = idx % 625
        row = idx // 625
        sx = -9984 + col * 32
        sy = -9984 + row * 64
        if sx <= MAX_COORD and sy <= MAX_COORD:
            sensors.append((sx, sy))
    walls = [(-10000, -9968, 10000, -9968), (-9968, -10000, -9968, 10000)]
    products = [(-9984 + (i % 100) * 32, -9984 + (i // 100) * 64) for i in range(2000)]
    return pack_cases([(sensors, 25, walls, products)])


def make_precision_case():
    cases = [
        (
            [(0, 0)],
            25,
            [],
            [(25, 0), (24, 7), (20, 15), (15, 20), (7, 24), (0, 25),
             (-24, -7), (-20, -15), (25, 1), (24, 8), (20, 16), (16, 20)],
        ),
        (
            [(0, 0)],
            25,
            [(-10000, -10000, 10000, 9999), (-10000, 10000, 10000, -9999)],
            [(1, 0), (0, 1), (10, 10), (24, 7), (-24, -7), (15, 20), (20, 15)],
        ),
        (
            [(0, 0)],
            25,
            [(1, -10, 1, 10), (2, -10, 2, 10), (3, -10, 3, 10), (4, -10, 4, 10), (5, -10, 5, 10)],
            [(15, 16), (16, 12), (20, 0), (21, 0), (12, 16), (13, 16)],
        ),
        (
            [(0, 0)],
            13,
            [(1, -5, 1, 5), (2, -5, 2, 5), (3, -5, 3, 5)],
            [(5, 12), (12, 5), (6, 8), (8, 6), (10, 0), (11, 0)],
        ),
    ]
    return pack_cases(cases)


def make_exhaustive_cases():
    result = []
    sensors_pool = [(0, 0), (1, 0), (0, 1), (1, 1), (2, 0), (0, 2)]
    all_products = [(x, y) for x in range(-1, 4) for y in range(-1, 3)]
    for radius in (1, 2):
        r_sq = radius * radius
        for mask in range(1, 1 << len(sensors_pool)):
            chosen = [sensors_pool[b] for b in range(len(sensors_pool)) if (mask >> b) & 1]
            if len(chosen) > 3:
                continue
            valid = True
            for i in range(len(chosen)):
                for j in range(i + 1, len(chosen)):
                    dx = chosen[i][0] - chosen[j][0]
                    dy = chosen[i][1] - chosen[j][1]
                    if dx * dx + dy * dy < r_sq:
                        valid = False
                        break
                if not valid:
                    break
            if not valid:
                continue
            wall = (1, -2, 1, 3)
            if any(point_on_segment(pt[0], pt[1], *wall) for pt in chosen):
                continue
            safe_s = chosen
            safe_p = [pt for pt in all_products if not point_on_segment(pt[0], pt[1], *wall)]
            text = pack_cases([(safe_s, radius, [wall], safe_p)])
            result.append((f"r{radius}_m{mask:02d}", text))
            if len(result) <= 8:
                expected_fast = oracle(text)
                expected_brute = brute_case(safe_s, radius, [wall], safe_p) + "\n"
                assert expected_fast == expected_brute
    return result


def build_suite():
    run_oracle_checks()
    suite = Suite(
        "NWERC11I",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=3200000,
        max_output_bytes=900000,
    )
    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "min_hit_same_point", pack_cases([([(0, 0)], 1, [], [(0, 0)])]))
    suite.add("02_tiny", "min_hit_exact_r1", pack_cases([([(0, 0)], 1, [], [(1, 0), (-1, 0), (0, 1), (0, -1)])]))
    suite.add("02_tiny", "min_miss_diag", pack_cases([([(0, 0)], 1, [], [(1, 1), (-1, 1), (1, -1), (-1, -1)])]))
    suite.add("02_tiny", "min_wall_blocks", pack_cases([([(0, 0)], 2, [(1, -1, 1, 1)], [(2, 0), (1, 2)])]))

    suite.add("03_boundary", "corners_10000", pack_cases([
        ([(-10000, -10000), (-10000, 10000), (10000, -10000), (10000, 10000)],
         25,
         [(-9990, -10000, -9990, -9980), (9980, 9990, 10000, 9990)],
         [(-10000, -9975), (-9975, -10000), (10000, 9975), (9975, 10000), (0, 0)]),
    ]))
    suite.add("03_boundary", "r1_five_neighbors", pack_cases([
        ([(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)], 1, [], [(0, 0), (1, 0), (2, 0), (1, 1)]),
    ]))
    suite.add("03_boundary", "ten_parallel_walls", pack_cases([
        ([(0, 0)], 10, [(i, -5, i, 5) for i in range(1, 11)], [(11, 0), (12, 0), (-10, 0), (1, 10)]),
    ]))
    suite.add("03_boundary", "ten_walls_exact_zero_range", pack_cases([
        ([(0, 0)], 10, [(i, -10, i, 10) for i in range(1, 11)], [(11, 0), (0, 10), (0, -10), (-10, 0)]),
    ]))
    suite.add("03_boundary", "negative_range_clamp", pack_cases([
        ([(0, 0)], 3, [(i, -5, i, 5) for i in range(1, 10)], [(10, 0), (11, 0), (0, 3), (0, 2), (0, -3)]),
    ]))

    suite.add("04_structured", "hex_rosette_r25", pack_cases([
        (ROSETTE_25, 25, [], [(0, 0), (0, -1), (1, 0), (-1, 0), (0, 1)]),
    ]))
    suite.add("04_structured", "same_x_sort_y", pack_cases([
        ([(5, 20), (5, -20), (5, 0), (5, 10), (5, -10)], 10, [], [(5, 0), (5, 5), (5, -5), (15, 0)]),
    ]))
    suite.add("04_structured", "reverse_sorted_grid", pack_cases([
        (list(reversed([(x * 5, y * 5) for x in range(-4, 5) for y in range(-4, 5)])),
         5, [], [(x * 5 + 2, y * 5 + 2) for x in range(-4, 4) for y in range(-4, 4)]),
    ]))
    suite.add("04_structured", "collinear_all", pack_cases([
        ([(-25, 0), (0, 0), (25, 0), (50, 0)], 25,
         [(-10, 0, -5, 0), (5, 0, 10, 0), (30, 0, 35, 0)],
         [(-20, 0), (0, 0), (1, 0), (20, 0), (40, 0)]),
    ]))
    diag_walls = [(-19, -20, 21, 20), (-19, 20, 21, -20)]
    suite.add("04_structured", "diagonal_walls_lattice", pack_cases([
        ([(x * 4, y * 4) for x in range(-5, 6) for y in range(-5, 6)], 4,
         diag_walls,
         [(x * 4 + 1, y * 4 - 1) for x in range(-5, 5) for y in range(-5, 5)
          if not on_any_wall(x * 4 + 1, y * 4 - 1, diag_walls)]),
    ]))

    suite.add("05_adversarial", "stacked_collinear_walls", pack_cases([
        ([(0, 0), (25, 0)], 25,
         [(i * 2 + 1, 0, i * 2 + 2, 0) for i in range(10)],
         [(22, 0), (24, 0), (26, 0), (0, 1), (-1, 0)]),
    ]))
    suite.add("05_adversarial", "shared_endpoint_star_walls", pack_cases([
        ([(0, 0), (25, 0), (-25, 0), (0, 25), (0, -25)], 25,
         [(10, 0, 10 + i, 5 + i) for i in range(1, 6)] + [(10, 0, 10 - i, -5 - i) for i in range(1, 6)],
         [(11, 0), (15, 0), (16, 0), (10, 1), (10, -1)]),
    ]))
    suite.add("05_adversarial", "all_blocked_dense_r25", pack_cases([
        (ROSETTE_25, 25,
         [(1, -30, 1, 30), (-1, -30, -1, 30), (-30, 1, 30, 1), (-30, -1, 30, -1)],
         [(2, 2), (-2, 2), (2, -2), (-2, -2), (10, 10), (-10, -10)]),
    ]))
    suite.add("05_adversarial", "grazing_wall_endpoints", pack_cases([
        ([(0, 0), (0, 10)], 10,
         [(5, 0, 5, 5), (5, 5, 8, 5), (1, 10, 9, 10), (-9, 0, -1, 0)],
         [(10, 0), (9, 0), (8, 0), (10, 10), (-10, 0)]),
    ]))
    suite.add("05_adversarial", "ten_walls_single_crossing", pack_cases([
        ([(0, 0), (2, 0), (0, -25)], 2,
         [(1, -1, 1, 1)] + [(0, -k, 2, k) for k in range(1, 10)],
         [(2, 0), (1, 2), (0, 2), (-2, 0)]),
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(make_exhaustive_cases)

    suite.add("08_max_input", "max_250k_sensors", make_max_input_case())
    suite.add("09_max_output", "max_10k_rosettes", make_max_output_case())

    format_text = (
        "\n  2  \n\n"
        "  4   3   4   7  \n"
        "0 0\n  -1   3\n2 3  \n11 5\n\n"
        "-4 -1 5 -1\n3 5 6 1\n11 4 11 3\n12 5 12 8\n"
        "1 1\n0 -2\n4 4\n11 2\n13 5\n13 7\n14 5\n\n"
        "1 1 0 1\n0 0\n0 0\n"
    )
    suite.add("10_format", "blank_lines_and_spaces", format_text)

    state_cases = [
        ([(0, 0), (1, 0)], 1, [], [(0, 0), (1, 0)]),
        ([(0, 0), (1, 0)], 1, [], [(0, 0), (1, 0)]),
        ([(100, 100)], 25, [(110, 90, 110, 110)], [(120, 100), (124, 100), (125, 100)]),
        ([(0, 0)], 5, [], [(3, 4), (5, 0), (6, 0)]),
        ([(-5000, -5000)], 25, [(-4990, -5020, -4990, -4980)], [(-4980, -5000), (-4976, -5000), (-4975, -5000)]),
        ([(0, 0)], 2, [(1, -1, 1, 1), (2, -2, 2, 2), (3, -3, 3, 3)], [(4, 0), (0, 1)]),
        ([(0, 0)], 1, [], [(0, 0), (1, 1)]),
        ([(1000, 1000), (1025, 1000)], 25, [], [(1000, 1000), (1012, 1000), (1025, 1000)]),
    ]
    suite.add("11_state", "repeated_and_mixed", pack_cases(state_cases))

    suite.add("12_numeric", "full_span_walls_and_pythag", pack_cases([
        ([(0, 0), (7, 24), (-15, -20)], 25,
         [(-10000, -9999, 9999, 10000), (-10000, 9999, 9999, -10000)],
         [(1, 0), (0, 2), (24, 7), (7, 24), (25, 0), (-15, -20), (15, 20)]),
        ([(0, 0)], 3, [(i, -10, i, 10) for i in range(1, 10)], [(10, 0), (0, 3), (0, -2)]),
    ]))

    suite.add("13_long_run", "hundred_cases_max_t", make_long_run_hundred_cases())
    suite.add("14_extreme", "max_250k_dense_walls", make_extreme_dense_case())

    raw_no_nl = (
        "1\r\n"
        "0004\t0003  0004\t0007  \r\n\r\n"
        "0000\t0000 \r\n"
        "-0001  0003\r\n"
        "0002\t0003\r\n"
        "0011 0005\r\n"
        "-0004 -0001 0005 -0001\r\n"
        "0003 0005 0006 0001\r\n"
        "0011 0004 0011 0003\r\n"
        "0012 0005 0012 0008\r\n"
        "0001\t0001\r\n"
        "0000 -0002\r\n"
        "0004 0004\r\n"
        "0011 0002\r\n"
        "0013 0005\r\n"
        "0013 0007\r\n"
        "0014 0005"
    )
    suite.add("15_envelope", "crlf_tabs_leading_zeros_no_nl", raw_no_nl, expected=SAMPLE_EXPECTED, raw=True)

    suite.skip(
        "16_recursion",
        "NWERC11I uses flat iterative spatial hash grid lookups and iterative wall scans with no recursion or tree traversal.",
    )
    suite.add("17_memory", "max_250k_r1_distinct_cells", make_memory_r1_case())
    suite.add("18_precision", "exact_pythag_and_near_collinear", make_precision_case())
    suite.add("19_collision", "stride_power_of_two_grid", make_collision_case())
    suite.skip(
        "20_heuristic_trap",
        "NWERC11I asks for the exact set of sensors within wall-reduced Euclidean range with no optimization or greedy choice.",
    )

    report = suite.write()
    print(
        f"generated {report['case_count']} cases, "
        f"max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B"
    )


if __name__ == "__main__":
    build_suite()
