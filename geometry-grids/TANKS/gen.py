#!/usr/bin/env python3
import math
import pathlib
import random
import sys
from collections import Counter

REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

COORD_LIMIT = 100_000_000
SPEED_LIMIT = 100
MAX_TANKS = 100
MAX_CASES = 10
MAX_INPUT_BYTES = 32042
MAX_OUTPUT_BYTES = 40

SAMPLE_INPUT = """4
10 10 -1 -1
3 1 4 6
2 8 5 -1
1 3 1 4
0
"""


def norm_dir(dx, dy):
    divisor = math.gcd(abs(dx), abs(dy))
    rx = dx // divisor
    ry = dy // divisor
    if rx < 0 or (rx == 0 and ry < 0):
        rx = -rx
        ry = -ry
    return (rx, ry)


def max_collinear_points(points):
    count = len(points)
    if count <= 2:
        return count
    best = 2
    for idx in range(count):
        px, py = points[idx]
        same = 1
        slopes = Counter()
        for other in range(idx + 1, count):
            ox, oy = points[other]
            dx = ox - px
            dy = oy - py
            if dx == 0 and dy == 0:
                same += 1
            else:
                slopes[norm_dir(dx, dy)] += 1
        if same > best:
            best = same
        if slopes:
            top = same + slopes.most_common(1)[0][1]
            if top > best:
                best = top
    return best


def max_through_origin_point(tanks, time_val, origin_x, origin_y):
    same = 0
    slopes = Counter()
    for tx, ty, vx, vy in tanks:
        dx = tx + time_val * vx - origin_x
        dy = ty + time_val * vy - origin_y
        if dx == 0 and dy == 0:
            same += 1
        else:
            slopes[norm_dir(dx, dy)] += 1
    if not slopes:
        return same
    return same + slopes.most_common(1)[0][1]


def solve_case_oracle(tanks):
    count = len(tanks)
    if count <= 2:
        return count
    points_zero = [(tx, ty) for tx, ty, _, _ in tanks]
    best = max_collinear_points(points_zero)
    checked_lines = set()
    checked_points = set()
    pos_x = [tx for tx, _, _, _ in tanks]
    pos_y = [ty for _, ty, _, _ in tanks]
    vel_x = [vx for _, _, vx, _ in tanks]
    vel_y = [vy for _, _, _, vy in tanks]

    def inspect_time(time_val, idx_a, idx_b):
        nonlocal best
        ax = pos_x[idx_a] + time_val * vel_x[idx_a]
        ay = pos_y[idx_a] + time_val * vel_y[idx_a]
        bx = pos_x[idx_b] + time_val * vel_x[idx_b]
        by = pos_y[idx_b] + time_val * vel_y[idx_b]
        dx = bx - ax
        dy = by - ay
        if dx == 0 and dy == 0:
            key = (time_val, ax, ay)
            if key not in checked_points:
                checked_points.add(key)
                score = max_through_origin_point(tanks, time_val, ax, ay)
                if score > best:
                    best = score
            return
        nx, ny = norm_dir(dx, dy)
        line_c = nx * ay - ny * ax
        line_key = (time_val, nx, ny, line_c)
        if line_key in checked_lines:
            return
        checked_lines.add(line_key)
        hits = 0
        for idx in range(count):
            cx = pos_x[idx] + time_val * vel_x[idx]
            cy = pos_y[idx] + time_val * vel_y[idx]
            if nx * cy - ny * cx == line_c:
                hits += 1
        if hits > best:
            best = hits

    for i in range(count):
        xi, yi, vxi, vyi = pos_x[i], pos_y[i], vel_x[i], vel_y[i]
        for j in range(i + 1, count):
            dx1 = pos_x[j] - xi
            dy1 = pos_y[j] - yi
            dvx1 = vel_x[j] - vxi
            dvy1 = vel_y[j] - vyi
            for k in range(j + 1, count):
                dx2 = pos_x[k] - xi
                dy2 = pos_y[k] - yi
                dvx2 = vel_x[k] - vxi
                dvy2 = vel_y[k] - vyi
                coeff_a = dvx1 * dvy2 - dvy1 * dvx2
                coeff_b = (dx1 * dvy2 - dy1 * dvx2) + (dvx1 * dy2 - dvy1 * dx2)
                coeff_c = dx1 * dy2 - dy1 * dx2
                if coeff_a == 0:
                    if coeff_b == 0:
                        continue
                    if (-coeff_c) % coeff_b == 0:
                        lin_t = (-coeff_c) // coeff_b
                        if lin_t >= 0:
                            inspect_time(lin_t, i, j)
                else:
                    disc = coeff_b * coeff_b - 4 * coeff_a * coeff_c
                    if disc < 0:
                        continue
                    root = math.isqrt(disc)
                    if root * root != disc:
                        continue
                    denom = 2 * coeff_a
                    num1 = -coeff_b + root
                    if num1 % denom == 0:
                        t1 = num1 // denom
                        if t1 >= 0:
                            inspect_time(t1, i, j)
                    if root != 0:
                        num2 = -coeff_b - root
                        if num2 % denom == 0:
                            t2 = num2 // denom
                            if t2 >= 0:
                                inspect_time(t2, i, j)
    return best


def brute_time_sweep(tanks, max_time):
    best = 0
    for time_val in range(max_time + 1):
        pts = [(tx + time_val * vx, ty + time_val * vy) for tx, ty, vx, vy in tanks]
        score = max_collinear_points(pts)
        if score > best:
            best = score
    return best


def oracle(text):
    tokens = text.split()
    pos = 0
    outputs = []
    while pos < len(tokens):
        tank_count = int(tokens[pos])
        pos += 1
        if tank_count == 0:
            break
        tanks = []
        for _ in range(tank_count):
            tx = int(tokens[pos])
            ty = int(tokens[pos + 1])
            vx = int(tokens[pos + 2])
            vy = int(tokens[pos + 3])
            pos += 4
            tanks.append((tx, ty, vx, vy))
        outputs.append(str(solve_case_oracle(tanks)))
    return "\n".join(outputs) + "\n"


def format_cases(cases):
    assert 1 <= len(cases) <= MAX_CASES
    lines = []
    for tanks in cases:
        assert 1 <= len(tanks) <= MAX_TANKS
        lines.append(str(len(tanks)))
        for tx, ty, vx, vy in tanks:
            assert tx != 0 and ty != 0 and vx != 0 and vy != 0
            assert abs(tx) <= COORD_LIMIT and abs(ty) <= COORD_LIMIT
            assert abs(vx) <= SPEED_LIMIT and abs(vy) <= SPEED_LIMIT
            lines.append(f"{tx} {ty} {vx} {vy}")
    lines.append("0")
    return "\n".join(lines) + "\n"


def nz_rand(rng, limit):
    val = rng.randint(1, limit)
    return -val if rng.random() < 0.5 else val


def make_collinear_at_time(rng, count, target_time, origin_x, origin_y, dir_x, dir_y, spread_step=1):
    tanks = []
    used = set()
    slot = 1
    while len(tanks) < count:
        pos_mul = slot * spread_step
        if slot % 2 == 0:
            pos_mul = -pos_mul
        slot += 1
        px = origin_x + pos_mul * dir_x
        py = origin_y + pos_mul * dir_y
        vx = nz_rand(rng, SPEED_LIMIT)
        vy = nz_rand(rng, SPEED_LIMIT)
        tx = px - target_time * vx
        ty = py - target_time * vy
        if tx == 0 or ty == 0:
            continue
        if abs(tx) > COORD_LIMIT or abs(ty) > COORD_LIMIT:
            continue
        tup = (tx, ty, vx, vy)
        if tup in used:
            continue
        used.add(tup)
        tanks.append(tup)
    return tanks


def make_big_disc_triple(exact=True):
    t1 = (-79, 81, 80, -80)
    t2 = (90_000_101, 90_000_081, -100, -80)
    t3 = (-90_000_079, -90_000_099, 80, 100)
    if exact:
        return [t1, t2, t3]
    return [t1, t2, (t3[0] + 1, t3[1], t3[2], t3[3])]


def make_huge_linear_exact():
    t1 = (-100_000_000, -100_000_000, 1, 1)
    t2 = (100_000_000, -100_000_000, 1, 2)
    t3 = (-100_000_000 + 1, 100_000_000, 1, 1)
    return [t1, t2, t3]


def make_collision_star(rng, count, meet_time, meet_x, meet_y, on_line_count):
    tanks = []
    used = set()
    slot = 1
    while len(tanks) < count:
        if len(tanks) < on_line_count:
            vx = slot
            vy = slot
            slot += 1
            if vx > SPEED_LIMIT:
                vx = -(slot - SPEED_LIMIT)
                vy = vx
        else:
            vx = nz_rand(rng, SPEED_LIMIT)
            vy = nz_rand(rng, SPEED_LIMIT)
        tx = meet_x - meet_time * vx
        ty = meet_y - meet_time * vy
        if tx == 0 or ty == 0 or abs(tx) > COORD_LIMIT or abs(ty) > COORD_LIMIT:
            continue
        tup = (tx, ty, vx, vy)
        if tup in used:
            continue
        used.add(tup)
        tanks.append(tup)
    return tanks


def make_random_batch(rng, per_seed):
    cases = []
    remaining = per_seed
    for case_idx in range(MAX_CASES):
        if case_idx == MAX_CASES - 1:
            size = min(MAX_TANKS, max(1, remaining))
        else:
            size = min(MAX_TANKS, max(1, remaining // (MAX_CASES - case_idx)))
        remaining -= size
        mode = case_idx % 4
        if mode == 0:
            tanks = [(nz_rand(rng, 20), nz_rand(rng, 20), nz_rand(rng, 5), nz_rand(rng, 5)) for _ in range(size)]
        elif mode == 1:
            target_t = rng.randint(0, 50)
            tanks = make_collinear_at_time(rng, max(3, size // 2), target_t, 5, 7, 1, 2)
            while len(tanks) < size:
                tanks.append((nz_rand(rng, 500), nz_rand(rng, 500), nz_rand(rng, 10), nz_rand(rng, 10)))
        elif mode == 2:
            tanks = [(nz_rand(rng, COORD_LIMIT), nz_rand(rng, COORD_LIMIT), nz_rand(rng, SPEED_LIMIT), nz_rand(rng, SPEED_LIMIT)) for _ in range(size)]
        else:
            meet_t = rng.randint(0, 10)
            tanks = []
            for _ in range(min(size, 6)):
                vx = nz_rand(rng, 10)
                vy = nz_rand(rng, 10)
                tx = 10 - meet_t * vx
                ty = 15 - meet_t * vy
                if tx == 0:
                    tx = 1
                if ty == 0:
                    ty = 1
                tanks.append((tx, ty, vx, vy))
            while len(tanks) < size:
                tanks.append((nz_rand(rng, 40), nz_rand(rng, 40), nz_rand(rng, 8), nz_rand(rng, 8)))
        cases.append(tanks)
    return format_cases(cases)


def verify_oracle():
    assert oracle(SAMPLE_INPUT) == "3\n"
    sample_tanks = [(10, 10, -1, -1), (3, 1, 4, 6), (2, 8, 5, -1), (1, 3, 1, 4)]
    assert brute_time_sweep(sample_tanks, 40) == 3
    huge_lin = make_huge_linear_exact()
    assert solve_case_oracle(huge_lin) == 3
    big_exact = make_big_disc_triple(exact=True)
    x1, y1, vx1, vy1 = big_exact[0]
    x2, y2, vx2, vy2 = big_exact[1]
    x3, y3, vx3, vy3 = big_exact[2]
    dx1, dy1, dvx1, dvy1 = x2 - x1, y2 - y1, vx2 - vx1, vy2 - vy1
    dx2, dy2, dvx2, dvy2 = x3 - x1, y3 - y1, vx3 - vx1, vy3 - vy1
    ca = dvx1 * dvy2 - dvy1 * dvx2
    cb = (dx1 * dvy2 - dy1 * dvx2) + (dvx1 * dy2 - dvy1 * dx2)
    cc = dx1 * dy2 - dy1 * dx2
    disc = cb * cb - 4 * ca * cc
    assert disc > (1 << 64)
    assert math.isqrt(disc) ** 2 == disc
    assert solve_case_oracle(big_exact) == 3
    big_miss = make_big_disc_triple(exact=False)
    assert solve_case_oracle(big_miss) == 2


def main():
    verify_oracle()
    root = pathlib.Path(__file__).resolve().parent
    suite = Suite(
        "TANKS",
        oracle,
        root,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )
    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "one_tank", format_cases([[(1, 1, 1, 1)]]))
    suite.add("02_tiny", "two_distinct", format_cases([[(1, 2, 3, 4), (-1, -2, -3, -4)]]))
    suite.add("02_tiny", "two_identical", format_cases([[(5, 5, 1, -1), (5, 5, 1, -1)]]))
    suite.add("02_tiny", "three_collinear_t0", format_cases([[(1, 1, 1, 2), (2, 2, -1, 3), (3, 3, 4, -5)]]))
    suite.add("02_tiny", "three_collinear_t1", format_cases([[(1, 1, 1, 1), (3, 1, -1, 1), (5, 4, -1, -2)]]))
    suite.add("02_tiny", "three_never", format_cases([[(1, 1, 1, 1), (1, 2, 1, 1), (2, 1, 1, 1)]]))
    suite.add("02_tiny", "three_past_only", format_cases([[(1, 1, -1, 1), (2, 2, 1, -1), (3, 4, -1, -1)]]))
    suite.add("02_tiny", "three_fractional", format_cases([[(1, 1, 2, 2), (3, 1, -2, 2), (2, 3, 2, -2)]]))

    rng = random.Random(20260001)
    suite.add("03_boundary", "corners", format_cases([[
        (-COORD_LIMIT, -COORD_LIMIT, -SPEED_LIMIT, -SPEED_LIMIT),
        (-COORD_LIMIT, COORD_LIMIT, -SPEED_LIMIT, SPEED_LIMIT),
        (COORD_LIMIT, -COORD_LIMIT, SPEED_LIMIT, -SPEED_LIMIT),
        (COORD_LIMIT, COORD_LIMIT, SPEED_LIMIT, SPEED_LIMIT),
        (-COORD_LIMIT, -COORD_LIMIT + 1, SPEED_LIMIT, SPEED_LIMIT),
        (COORD_LIMIT, COORD_LIMIT - 1, -SPEED_LIMIT, -SPEED_LIMIT),
    ]]))
    suite.add("03_boundary", "double_root", format_cases([[
        (1, 1, 1, 1),
        (2, 2, 2, 2),
        (3, 3, 3, 3),
        (4, 1, -1, 3),
    ]]))
    suite.add("03_boundary", "huge_linear_t", format_cases([make_huge_linear_exact()]))
    suite.add("03_boundary", "meet_t0", format_cases([[
        (5, 5, 1, 2),
        (5, 5, -1, 3),
        (5, 5, 4, -2),
        (10, 10, 1, 1),
        (10, 11, 2, -1),
    ]]))
    suite.add("03_boundary", "meet_max_t", format_cases([[
        (-COORD_LIMIT, 1, 1, 1),
        (COORD_LIMIT, 1, -1, 1),
        (1, 1, 2, 1),
        (1, 10, 1, -1),
    ]]))
    suite.add("03_boundary", "all_identical_100", format_cases([[(7, -9, 3, -4)] * 100]))
    suite.add("03_boundary", "fifty_pairs", format_cases([
        [(idx + 1, idx + 2, 1, -1) for idx in range(50)] +
        [(idx + 1, idx + 2, 1, -1) for idx in range(50)]
    ]))

    suite.add("04_structured", "all_parallel", format_cases([[
        (idx * 3 + 1, idx * 5 + 1, 7, -3) for idx in range(1, 41)
    ]]))
    suite.add("04_structured", "always_collinear", format_cases([[
        (idx, idx, idx % 10 + 1, idx % 10 + 1) for idx in range(1, 51)
    ]]))
    suite.add("04_structured", "grid_10x10", format_cases([[
        (row + 1, col + 1, 2, 3) for row in range(10) for col in range(10)
    ]]))
    suite.add("04_structured", "meet_star_100", format_cases([
        make_collision_star(rng, 100, 17, 50, 50, 100)
    ]))
    suite.add("04_structured", "two_converge", format_cases([
        make_collinear_at_time(rng, 30, 10, 100, 100, 1, 0, 2) +
        make_collinear_at_time(rng, 45, 25, -100, -100, 0, 1, 3)
    ]))

    suite.add("05_adversarial", "all_collinear_t1e6", format_cases([
        make_collinear_at_time(rng, 100, 1_000_000, 10, 10, 1, 2, 1)
    ]))
    suite.add("05_adversarial", "many_collisions", format_cases([[
        (idx * 2 + 1, idx * 3 + 1, -idx if idx % 2 == 0 else idx, 1 if idx % 3 == 0 else -1)
        for idx in range(1, 101)
    ]]))
    suite.add("05_adversarial", "always_50_plus_1", format_cases([
        [(idx, idx, 1, 1) for idx in range(1, 51)] +
        [(777 * 2 + 5, 777 * 2 + 5, -1, -1)]
    ]))
    suite.add("05_adversarial", "sample_collision_trap", format_cases([[
        (10, 10, -1, -1),
        (3, 1, 4, 6),
        (2, 8, 5, -1),
        (1, 3, 1, 4),
        (5, 20, -2, -3),
        (-10, 30, 3, -5),
        (100, -100, -1, 2),
        (-50, -50, 2, 1),
    ]]))
    suite.add("05_adversarial", "ten_dense_100", format_cases([
        make_collinear_at_time(rng, 100, 1000 + c * 73, 5, 7, 1, 1, 1)
        for c in range(10)
    ]))

    suite.random_cases(make_random_batch, seeds=32, per_seed=200)

    exhaustive = []
    signs = (-1, 1)
    for idx, (vx1, vy1, vx2, vy2) in enumerate([
        (a, b, c, d) for a in signs for b in signs for c in signs for d in signs
    ]):
        exhaustive.append((f"sign_{idx:02d}", format_cases([[
            (1, 1, vx1, vy1),
            (2, 3, vx2, vy2),
            (3, 2, -vx1, vy2),
            (4, 5, vx2, -vy1),
        ]])))
    suite.exhaustive_cases(lambda: exhaustive)

    max_in_cases = []
    for case_idx in range(MAX_CASES):
        tanks = []
        for idx in range(MAX_TANKS):
            tx = -(100_000_000 - idx * 97 - case_idx * 13)
            ty = -(100_000_000 - idx * 89 - case_idx * 17)
            vx = -100 if (idx + case_idx) % 2 == 0 else -(100 - (idx % 1))
            vy = -100 if (idx * 3 + case_idx) % 2 == 0 else -100
            if idx >= 80:
                vx = -(99 - (idx % 10))
                vy = -(99 - (case_idx % 10))
            tanks.append((tx, ty, vx, vy))
        max_in_cases.append(tanks)
    suite.add("08_max_input", "ten_full_width", format_cases(max_in_cases))

    max_out_cases = [
        make_collinear_at_time(rng, MAX_TANKS, 50 + case_idx * 17, 10, 20, 1, 2, 1)
        for case_idx in range(MAX_CASES)
    ]
    suite.add("09_max_output", "ten_all_100", format_cases(max_out_cases))

    suite.add("10_format", "blank_and_spaces", (
        "\n\n  4  \n\n"
        "  10   10   -1   -1  \n"
        "3 1 4 6\n"
        "\n2   8 5 -1\n"
        "1 3 1 4\n\n"
        "  3\n1 1 1 1\n2 2 2 2\n3 3 3 3\n\n  0  \n\n"
    ), raw=True, expected="3\n3\n")

    mixed_state = [
        [(1, 1, 1, 1)],
        make_collinear_at_time(rng, 100, 12, 1, 1, 1, 1, 1),
        [(1, 1, 1, 1), (1, 2, 1, 1), (2, 1, 1, 1)],
        make_collision_star(rng, 40, 5, 10, 10, 12),
        [(10, 10, -1, -1), (3, 1, 4, 6), (2, 8, 5, -1), (1, 3, 1, 4)],
        [(10, 10, -1, -1), (3, 1, 4, 6), (2, 8, 5, -1), (1, 3, 1, 4)],
        make_collinear_at_time(rng, 100, 12, 1, 1, 1, 1, 1),
        [(7, 7, 1, 2), (7, 7, 1, 2)],
        make_huge_linear_exact(),
        [(1, 1, -1, 1), (2, 2, 1, -1), (3, 4, -1, -1)],
    ]
    suite.add("11_state", "mixed_sizes", format_cases(mixed_state))

    suite.add("12_numeric", "disc_overflow", format_cases([
        make_big_disc_triple(exact=True),
        make_big_disc_triple(exact=False),
        make_huge_linear_exact(),
        [
            (-99_999_999, -99_999_999, -100, -100),
            (99_999_999, -99_999_999, 100, -100),
            (-99_999_999, 99_999_999, -100, 100),
            (99_999_999, 99_999_999, 100, 100),
        ],
    ]))
    suite.add("12_numeric", "large_times", format_cases([
        make_collinear_at_time(rng, 6, 2_147_483_647 // 1000, 1, 1, 1, 1, 1),
        make_collinear_at_time(rng, 6, 1_000_000, 5, 5, 2, 3, 1),
        make_collinear_at_time(rng, 6, 999_999, -5, 5, 3, -2, 1),
    ]))

    long_run_cases = []
    for case_idx in range(MAX_CASES):
        tanks = []
        lr_rng = random.Random(77000 + case_idx)
        for _ in range(MAX_TANKS):
            tanks.append((
                nz_rand(lr_rng, COORD_LIMIT),
                nz_rand(lr_rng, COORD_LIMIT),
                nz_rand(lr_rng, SPEED_LIMIT),
                nz_rand(lr_rng, SPEED_LIMIT),
            ))
        long_run_cases.append(tanks)
    suite.add("13_long_run", "ten_max_random", format_cases(long_run_cases))

    extreme_cases = []
    for case_idx in range(MAX_CASES):
        tanks = make_collinear_at_time(rng, 98, 500_000 + case_idx * 1000, 10, 20, 1, 3, 1)
        tanks.append((-COORD_LIMIT, -COORD_LIMIT, 100, 100))
        tanks.append((COORD_LIMIT, COORD_LIMIT, -100, -100))
        extreme_cases.append(tanks)
    suite.add("14_extreme", "max_all_combined", format_cases(extreme_cases))

    envelope = (
        "004\r\n"
        "\t+10\t10  -01 -1 \r\n"
        "  \t\r\n"
        "03 001 +4 6\t\r\n"
        "2\t8\t5\t-1\r\n"
        "1 3 1 4\r\n"
        "000"
    )
    suite.add("15_envelope", "crlf_tabs_no_eol", envelope, raw=True, expected="3\n")

    suite.skip(
        "16_recursion",
        "Statement defines a flat list of at most 100 independent moving tanks with iterative geometry and zero recursive structure.",
    )

    mem_cases = []
    for case_idx in range(MAX_CASES):
        tanks = []
        for idx in range(MAX_TANKS):
            tanks.append((idx * 10 + 1, idx * 20 + 1, 51 - idx if 51 - idx != 0 else 1, -50 + idx if -50 + idx != 0 else -1))
        mem_cases.append(tanks)
    suite.add("17_memory", "max_collisions_10", format_cases(mem_cases))

    suite.add("18_precision", "float64_traps", format_cases([
        make_big_disc_triple(exact=True),
        make_big_disc_triple(exact=False),
        make_huge_linear_exact(),
        [
            (1, 1, 100, 1),
            (1 + 199 * 100 + 1, 1 + 199, -99, 1),
            (1 + 100, 1 + 100, 1, -99),
        ],
        [
            (10_000_000, 10_000_000, 1, 2),
            (10_000_001, 10_000_002, 1, 2),
            (10_000_002, 10_000_005, 1, 2),
        ],
    ]))

    suite.add("19_collision", "multi_collisions", format_cases([
        make_collision_star(rng, 20, 0, 10, 10, 2),
        make_collision_star(rng, 50, 1, 20, 30, 10),
        make_collision_star(rng, 100, 900_000, 5, 5, 3),
        [
            (-COORD_LIMIT, 1, 2, 1),
            (COORD_LIMIT, 1, 1, 1),
            (1, 1, 1, 1),
            (1, 2, 2, -1),
        ],
    ]))

    suite.add("20_heuristic_trap", "greedy_traps", format_cases([
        make_collinear_at_time(rng, 8, 50_000, 5, 5, 1, 2, 1) +
        [(10, 10, -1, -1), (20, 20, -2, -2), (30, 30, -3, -3)],
        make_collision_star(rng, 5, 1, 10, 10, 2) +
        make_collinear_at_time(rng, 10, 40, -100, 200, 1, -1, 1),
        [
            (10, 10, -1, -1),
            (3, 1, 4, 6),
            (2, 8, 5, -1),
            (1, 3, 1, 4),
            (1, 100, 1, -1),
            (100, 1, -1, 1),
        ],
    ]))

    report = suite.write()
    print(f"generated {report['case_count']} cases, max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B")


if __name__ == "__main__":
    main()
