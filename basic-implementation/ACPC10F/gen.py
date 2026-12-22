#!/usr/bin/env python3
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1] / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def parse_cases(raw_text):
    tokens = raw_text.split()
    cases = []
    pos = 0
    total = len(tokens)
    while pos + 3 < total:
        cube_count = int(tokens[pos])
        hall_x = int(tokens[pos + 1])
        hall_y = int(tokens[pos + 2])
        hall_z = int(tokens[pos + 3])
        pos += 4
        if cube_count == 0 and hall_x == 0 and hall_y == 0 and hall_z == 0:
            break
        points = []
        for _ in range(cube_count):
            points.append((int(tokens[pos]), int(tokens[pos + 1]), int(tokens[pos + 2])))
            pos += 3
        cases.append((hall_x, hall_y, hall_z, points))
    return cases


def axis_covered(intervals, limit):
    reach = 0
    for start, stop in intervals:
        if start > reach:
            return False
        if stop > reach:
            reach = stop
            if reach >= limit:
                return True
    return reach >= limit


def slab_covered(cubes, limit_x, limit_y, limit_z, witnesses):
    for wx, wy, wz in witnesses:
        covered = False
        for lx, rx, ly, ry, lz, rz in cubes:
            if (lx << 1) <= wx <= (rx << 1) and (ly << 1) <= wy <= (ry << 1) and (lz << 1) <= wz <= (rz << 1):
                covered = True
                break
        if not covered:
            return False

    order_by_z = sorted(range(len(cubes)), key=lambda idx: cubes[idx][4])
    sorted_x_intervals = sorted((cubes[idx][0], cubes[idx][1]) for idx in order_by_z)
    if not axis_covered(sorted_x_intervals, limit_x):
        return False

    x_edges = {0, limit_x}
    for lx, rx, _, _, _, _ in cubes:
        x_edges.add(lx)
        x_edges.add(rx)
    xs = sorted(x_edges)

    previous_active_count = -1
    for i in range(len(xs) - 1):
        x_left = xs[i]
        x_right = xs[i + 1]
        active_x = [idx for idx in order_by_z if cubes[idx][0] <= x_left and cubes[idx][1] >= x_right]
        if not active_x:
            witnesses.append((x_left + x_right, 1, 1))
            return False
        if i > 0 and previous_active_count == len(active_x) and active_x == previous_active:
            continue
        previous_active = active_x
        previous_active_count = len(active_x)

        y_edges = {0, limit_y}
        for idx in active_x:
            y_edges.add(cubes[idx][2])
            y_edges.add(cubes[idx][3])
        ys = sorted(y_edges)

        for j in range(len(ys) - 1):
            y_left = ys[j]
            y_right = ys[j + 1]
            reach_z = 0
            for idx in active_x:
                _, _, ly, ry, lz, rz = cubes[idx]
                if ly <= y_left and ry >= y_right:
                    if lz > reach_z:
                        break
                    if rz > reach_z:
                        reach_z = rz
                        if reach_z >= limit_z:
                            break
            if reach_z < limit_z:
                witnesses.append((x_left + x_right, y_left + y_right, (reach_z << 1) + 1))
                return False
    return True


def solve_one(hall_x, hall_y, hall_z, points):
    limit_x = hall_x << 1
    limit_y = hall_y << 1
    limit_z = hall_z << 1
    doubled = [(px << 1, py << 1, pz << 1) for px, py, pz in points]

    upper = min(
        max(px, limit_x - px, py, limit_y - py, pz, limit_z - pz)
        for px, py, pz in doubled
    )

    lower = 1
    for cx in (0, limit_x):
        for cy in (0, limit_y):
            for cz in (0, limit_z):
                best = min(max(abs(px - cx), abs(py - cy), abs(pz - cz)) for px, py, pz in doubled)
                if best > lower:
                    lower = best

    if lower >= upper:
        return upper

    witnesses = []
    while lower < upper:
        middle = (lower + upper) >> 1
        cubes = [
            (
                max(0, px - middle),
                min(limit_x, px + middle),
                max(0, py - middle),
                min(limit_y, py + middle),
                max(0, pz - middle),
                min(limit_z, pz + middle),
            )
            for px, py, pz in doubled
        ]
        if slab_covered(cubes, limit_x, limit_y, limit_z, witnesses):
            upper = middle
        else:
            lower = middle + 1
    return lower


def brute_voxel(hall_x, hall_y, hall_z, points):
    limit_x = hall_x << 1
    limit_y = hall_y << 1
    limit_z = hall_z << 1
    doubled = [(px << 1, py << 1, pz << 1) for px, py, pz in points]
    diameter = 1
    while True:
        all_ok = True
        for ux in range(limit_x):
            probe_x = (ux << 1) + 1
            for uy in range(limit_y):
                probe_y = (uy << 1) + 1
                for uz in range(limit_z):
                    probe_z = (uz << 1) + 1
                    hit = False
                    for px, py, pz in doubled:
                        if abs(probe_x - (px << 1)) <= (diameter << 1) and \
                           abs(probe_y - (py << 1)) <= (diameter << 1) and \
                           abs(probe_z - (pz << 1)) <= (diameter << 1):
                            hit = True
                            break
                    if not hit:
                        all_ok = False
                        break
                if not all_ok:
                    break
            if not all_ok:
                break
        if all_ok:
            return diameter
        diameter += 1


def oracle(raw_text):
    cases = parse_cases(raw_text)
    lines = []
    for idx, (hall_x, hall_y, hall_z, points) in enumerate(cases, 1):
        lines.append(f"{idx}. {solve_one(hall_x, hall_y, hall_z, points)}")
    return "\n".join(lines) + ("\n" if lines else "")


def format_cases(cases):
    lines = []
    for hall_x, hall_y, hall_z, points in cases:
        lines.append(f"{len(points)} {hall_x} {hall_y} {hall_z}")
        for px, py, pz in points:
            lines.append(f"{px} {py} {pz}")
    lines.append("0 0 0 0")
    return "\n".join(lines) + "\n"


def self_check():
    assert solve_one(4, 4, 8, [(2, 2, 2), (2, 2, 6)]) == 4
    assert solve_one(4, 4, 8, [(2, 2, 2), (2, 2, 5)]) == 6
    assert solve_one(3, 1, 1, [(0, 0, 0), (3, 0, 0)]) == 3
    assert solve_one(5, 2, 2, [(1, 1, 1), (4, 1, 1)]) == 3
    assert solve_one(3, 1, 1, [(0, 0, 0), (3, 0, 0)]) == brute_voxel(3, 1, 1, [(0, 0, 0), (3, 0, 0)])
    assert solve_one(5, 2, 2, [(1, 1, 1), (4, 1, 1)]) == brute_voxel(5, 2, 2, [(1, 1, 1), (4, 1, 1)])
    assert solve_one(3, 3, 3, [(1, 1, 1)]) == brute_voxel(3, 3, 3, [(1, 1, 1)])
    rng = random.Random(9911)
    for _ in range(12):
        hx = rng.randint(1, 3)
        hy = rng.randint(1, 3)
        hz = rng.randint(1, 3)
        cnt = rng.randint(1, 5)
        pts = [(rng.randint(0, hx), rng.randint(0, hy), rng.randint(0, hz)) for _ in range(cnt)]
        assert solve_one(hx, hy, hz, pts) == brute_voxel(hx, hy, hz, pts)


def make_random_block(rng, count_hint):
    cases = []
    case_count = 6
    for idx in range(case_count):
        if idx == 0:
            hx = rng.randint(1, 10)
            hy = rng.randint(1, 10)
            hz = rng.randint(1, 10)
            cube_count = rng.randint(1, 8)
        elif idx == 1:
            hx = rng.randint(1, 1000)
            hy = rng.randint(1, 1000)
            hz = rng.randint(1, 1000)
            cube_count = rng.randint(1, 20)
        elif idx == 2:
            hx = rng.randint(10**8, 10**9)
            hy = rng.randint(10**8, 10**9)
            hz = rng.randint(10**8, 10**9)
            cube_count = rng.randint(35, 50)
        elif idx == 3:
            side = rng.randint(1, 10**9)
            hx = hy = hz = side
            cube_count = rng.randint(2, 50)
        elif idx == 4:
            hx = rng.randint(1, 10**9)
            hy = rng.randint(1, 10**9)
            hz = rng.randint(1, 10**9)
            cube_count = rng.randint(1, 15)
        else:
            hx = rng.randint(1, 100)
            hy = rng.randint(1, 100)
            hz = rng.randint(1, 100)
            cube_count = rng.randint(33, 50)
        pts = [(rng.randint(0, hx), rng.randint(0, hy), rng.randint(0, hz)) for _ in range(cube_count)]
        cases.append((hx, hy, hz, pts))
    return format_cases(cases)


def main():
    self_check()
    sample_text = (
        "2 4 4 8\n"
        "2 2 2\n"
        "2 2 6\n"
        "2 4 4 8\n"
        "2 2 2\n"
        "2 2 5\n"
        "0 0 0 0\n"
    )
    max_input_target = 1_100_000
    max_output_target = 340_000
    suite = Suite(
        "ACPC10F",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=max_input_target,
        max_output_bytes=max_output_target,
    )
    suite.sample(sample_text)

    suite.add(
        "02_tiny",
        "unit_and_degenerate",
        format_cases([
            (1, 1, 1, [(0, 0, 0)]),
            (1, 1, 1, [(1, 1, 1)]),
            (1, 1, 1, [(1, 0, 1)]),
            (1, 1, 1, [(0, 0, 0), (1, 1, 1)]),
            (1, 1, 100, [(0, 0, 50)]),
            (1, 100, 1, [(0, 25, 0), (1, 75, 1)]),
            (100, 1, 1, [(10, 0, 0), (40, 1, 0), (80, 0, 1)]),
            (5, 6, 7, [(2, 3, 4)] * 5),
            (2, 2, 2, [(1, 1, 1)]),
            (3, 3, 3, [(1, 1, 1)]),
        ]),
    )

    million_limit = 10**9
    half_limit = million_limit // 2
    odd_limit = million_limit - 1
    corner_cases = [
        (million_limit, million_limit, million_limit, [(cx, cy, cz)])
        for cx in (0, million_limit)
        for cy in (0, million_limit)
        for cz in (0, million_limit)
    ]
    corner_cases.extend([
        (million_limit, million_limit, million_limit, [(half_limit, half_limit, half_limit)]),
        (million_limit, million_limit, million_limit, [(half_limit - 1, half_limit, half_limit)]),
        (million_limit, million_limit, million_limit, [(half_limit, half_limit + 1, half_limit)]),
        (million_limit, million_limit, million_limit, [(0, 0, 0), (million_limit, million_limit, million_limit)]),
        (odd_limit, odd_limit, odd_limit, [
            (cx, cy, cz)
            for cx in (0, odd_limit)
            for cy in (0, odd_limit)
            for cz in (0, odd_limit)
        ]),
        (million_limit, million_limit, million_limit, [
            (cx, cy, cz)
            for cx in (0, million_limit)
            for cy in (0, million_limit)
            for cz in (0, million_limit)
        ]),
        (odd_limit, 1, 1, [(0, 0, 0), (odd_limit, 0, 0)]),
        (million_limit, 1, 1, [(0, 0, 0), (million_limit, 0, 0)]),
    ])
    suite.add("03_boundary", "corners_and_off_by_one", format_cases(corner_cases))

    bit_boundary_points = [(i * 2, i * 3, i * 4) for i in range(50)]
    bit_boundary_cases = [
        (200, 200, 200, bit_boundary_points),
        (100, 100, 200, [(0, 0, 0)] + [(i * 2, 100 - i * 2, 4 * i) for i in range(1, 50)]),
        (100, 100, 130, [(50, 50, i * 2 + (i % 2)) for i in range(33)]),
        (100, 100, 130, [(50, 50, i * 2 + (i % 2)) for i in range(32)]),
        (100, 100, 130, [(50, 50, i * 2) for i in range(34)]),
    ]
    suite.add("03_boundary", "bit64_transitions", format_cases(bit_boundary_cases))

    odd_near_max_cases = [
        (odd_limit, odd_limit, odd_limit, [(0, half_limit, half_limit), (odd_limit, half_limit, half_limit)]),
        (odd_limit, odd_limit, odd_limit, [(half_limit, 0, half_limit), (half_limit, odd_limit, half_limit)]),
        (odd_limit, odd_limit, odd_limit, [(half_limit, half_limit, 0), (half_limit, half_limit, odd_limit)]),
        (million_limit, million_limit, odd_limit, [(0, 0, 0), (million_limit, million_limit, odd_limit)]),
    ]
    suite.add("03_boundary", "odd_d_near_max", format_cases(odd_near_max_cases))

    structured_cases = [
        (100, 100, 100, [(i * 2, i * 2, i * 2) for i in range(50)]),
        (100, 100, 100, [(100 - i * 2, 100 - i * 2, 100 - i * 2) for i in range(50)]),
        (100, 100, 100, [(50, 50, 50)] * 50),
        (100, 100, 100, [(0 if i % 2 == 0 else 100, 0 if i % 3 == 0 else 100, i * 2) for i in range(50)]),
        (90, 90, 90, [(15 + 30 * ix, 15 + 30 * iy, 15 + 30 * iz) for ix in range(3) for iy in range(3) for iz in range(3)]),
        (120, 120, 90, [(15 + 30 * ix, 15 + 30 * iy, 15 + 30 * iz) for ix in range(4) for iy in range(4) for iz in range(3)]),
        (100, 100, 100, [(10 + 20 * ix, 10 + 20 * iy, 25 + 50 * iz) for ix in range(5) for iy in range(5) for iz in range(2)]),
        (500, 100, 100, [(i * 10, 50, 50) for i in range(50)]),
        (100, 500, 100, [(50, i * 10, 50) for i in range(50)]),
        (100, 100, 500, [(50, 50, i * 10) for i in range(50)]),
    ]
    suite.add("04_structured", "patterns_and_lattices", format_cases(structured_cases))

    shifted_lattice_cases = [
        (91, 91, 91, [(15 + 30 * ix, 15 + 30 * iy, 15 + 30 * iz) for ix in range(3) for iy in range(3) for iz in range(3)]),
        (121, 121, 91, [(15 + 30 * ix, 15 + 30 * iy, 15 + 30 * iz) for ix in range(4) for iy in range(4) for iz in range(3)]),
        (101, 101, 101, [(10 + 20 * ix, 10 + 20 * iy, 25 + 50 * iz) for ix in range(5) for iy in range(5) for iz in range(2)]),
    ]
    suite.add("04_structured", "shifted_odd_lattices", format_cases(shifted_lattice_cases))

    adversarial_cases = [
        (1000, 1000, 1000, [
            (cx, cy, cz)
            for cx in (0, 1000)
            for cy in (0, 1000)
            for cz in (0, 1000)
        ] + [
            (1000 if i % 2 == 0 else 0, 500, 500) for i in range(20)
        ] + [
            (500, 1000 if i % 2 == 0 else 0, 500) for i in range(20)
        ]),
        (1000000, 1000000, 1000000, [
            (
                (i * 19997) % 1000000,
                (i * 39989) % 1000000,
                (i * 59999) % 1000000,
            )
            for i in range(50)
        ]),
        (100, 100, 100, [
            (25, 25, 25), (75, 25, 25), (25, 75, 25), (75, 75, 25),
            (25, 25, 75), (75, 25, 75), (25, 75, 75), (75, 75, 75),
        ] + [(50 + (i % 5) - 2, 50 + (i // 5) % 5 - 2, i * 2) for i in range(42)]),
        (1000, 1000, 1000, [
            (i * 20, i * 20, i * 20) for i in range(25)
        ] + [
            ((i + 1) * 20, 1000 - i * 20, (i * 37) % 1000) for i in range(25)
        ]),
        (500, 500, 500, [
            (cx, cy, cz)
            for cx in (0, 500)
            for cy in (0, 500)
            for cz in (0, 500)
        ] + [(125 + i * 7, 125 + (i * 13) % 250, 125 + (i * 17) % 250) for i in range(42)]),
    ]
    shared_edge_pts = []
    for i in range(50):
        shared_edge_pts.append(((i % 10) * 10, (i // 10) * 20, (i * 19) % 100))
    adversarial_cases.append((100, 100, 100, shared_edge_pts))
    suite.add("05_adversarial", "pockets_and_bit_edges", format_cases(adversarial_cases))

    leave_enter_cases = [
        (100, 100, 100, [
            (25, 25, 25), (25, 75, 25), (25, 25, 75), (25, 75, 75),
            (75, 25, 25), (75, 75, 25), (75, 25, 75), (75, 75, 75),
        ]),
        (100, 100, 100, [
            (20, 50, 50), (40, 20, 50), (40, 80, 50),
            (60, 50, 20), (60, 50, 80), (80, 50, 50),
        ]),
        (120, 40, 40, [
            (20, 20, 20), (60, 20, 20), (100, 20, 20),
            (20, 0, 0), (60, 40, 40), (100, 0, 40),
        ]),
    ]
    suite.add("05_adversarial", "x_leave_equals_enter", format_cases(leave_enter_cases))

    suite.random_cases(make_random_block, seeds=42, per_seed=6)

    exhaustive_one = [
        (2, 2, 2, [(px, py, pz)])
        for px in range(3)
        for py in range(3)
        for pz in range(3)
    ]
    suite.add("07_exhaustive", "all_single_in_2x2x2", format_cases(exhaustive_one))

    exhaustive_pairs_even = [
        (4, 1, 1, [(first, 0, 0), (second, 0, 0)])
        for first in range(5)
        for second in range(first, 5)
    ]
    suite.add("07_exhaustive", "all_pairs_in_4x1x1", format_cases(exhaustive_pairs_even))

    exhaustive_pairs_odd = [
        (5, 1, 1, [(first, 0, 0), (second, 0, 0)])
        for first in range(6)
        for second in range(first, 6)
    ]
    suite.add("07_exhaustive", "all_pairs_in_5x1x1", format_cases(exhaustive_pairs_odd))

    rng_max = random.Random(20261222)
    max_input_cases = []
    for tc in range(60):
        pts = [(rng_max.randint(100_000_000, million_limit),
                rng_max.randint(100_000_000, million_limit),
                rng_max.randint(100_000_000, million_limit)) for _ in range(50)]
        max_input_cases.append((million_limit, million_limit, million_limit, pts))
    suite.add("08_max_input", "sixty_max_n_cases", format_cases(max_input_cases))

    rng_out = random.Random(20269999)
    max_output_lines = []
    max_output_expected = []
    for idx in range(1, 20001):
        cx = 0 if (idx & 1) else million_limit
        cy = 0 if (idx & 2) else million_limit
        cz = 0 if (idx & 4) else million_limit
        if idx % 17 == 0:
            cx = rng_out.randint(0, million_limit)
            cy = rng_out.randint(0, million_limit)
            cz = rng_out.randint(0, million_limit)
            ans = max(cx, million_limit - cx, cy, million_limit - cy, cz, million_limit - cz) * 2
        else:
            ans = 2_000_000_000
        max_output_lines.append(f"1 {million_limit} {million_limit} {million_limit}\n{cx} {cy} {cz}\n")
        max_output_expected.append(f"{idx}. {ans}\n")
    max_output_lines.append("0 0 0 0\n")
    suite.add(
        "09_max_output",
        "twenty_thousand_cases",
        "".join(max_output_lines),
        expected="".join(max_output_expected),
    )

    format_text = (
        "\n\n  2   4\t4   8  \n"
        "  2 2\t2\n"
        "\n"
        "2  2  6   \n\n"
        "\t2\t4\t4\t8\t\n"
        "   2   2   2   \n"
        "   2   2   5   \n\n"
        "  0  0\t0  0  \n\n"
    )
    suite.add("10_format", "blank_lines_and_tabs", format_text)

    state_cases = [
        (100, 100, 100, [(i * 2, (i * 11) % 100, (i * 23) % 100) for i in range(50)]),
        (1, 1, 1, [(0, 0, 0)]),
        (million_limit, million_limit, million_limit, [(1, 2, 3), (million_limit - 1, million_limit - 2, million_limit - 3)]),
        (3, 3, 3, [(1, 1, 1)]),
        (500, 500, 500, [(i * 10, (i * 37) % 500, (i * 71) % 500) for i in range(50)]),
        (1, 1, 1, [(1, 1, 1)]),
        (4, 4, 8, [(2, 2, 2), (2, 2, 6)]),
        (4, 4, 8, [(2, 2, 2), (2, 2, 5)]),
    ]
    suite.add("11_state", "alternating_sizes", format_cases(state_cases))

    numeric_cases = [
        (million_limit, million_limit, million_limit, [(million_limit, million_limit, million_limit)]),
        (million_limit, million_limit, million_limit, [(0, 0, 0)]),
        (million_limit, million_limit, million_limit, [(half_limit, half_limit, half_limit)]),
        (odd_limit, odd_limit, odd_limit, [(half_limit, half_limit, half_limit)]),
        (odd_limit, odd_limit, odd_limit, [(0, 0, 0), (odd_limit, odd_limit, odd_limit)]),
        (million_limit, 1, 1, [(half_limit, 0, 0)]),
        (million_limit, 1, 1, [(half_limit - 1, 0, 0)]),
        (million_limit, million_limit, million_limit, [
            (million_limit, 0, 0),
            (0, million_limit, 0),
            (0, 0, million_limit),
            (million_limit, million_limit, million_limit),
        ]),
        (million_limit - 2, million_limit - 1, million_limit, [
            (1, 1, 1),
            (million_limit - 3, million_limit - 2, million_limit - 1),
            (half_limit, half_limit, half_limit),
        ]),
    ]
    suite.add("12_numeric", "int32_overflow_bounds", format_cases(numeric_cases))

    rng_long = random.Random(20265555)
    long_run_cases = []
    for tc in range(250):
        hx = rng_long.randint(10, 10000)
        hy = rng_long.randint(10, 10000)
        hz = rng_long.randint(10, 10000)
        cnt = rng_long.randint(1, 12)
        pts = [(rng_long.randint(0, hx), rng_long.randint(0, hy), rng_long.randint(0, hz)) for _ in range(cnt)]
        long_run_cases.append((hx, hy, hz, pts))
    suite.add("13_long_run", "two_hundred_fifty_mixed", format_cases(long_run_cases))

    rng_ext = random.Random(20267777)
    extreme_cases = []
    for _ in range(15):
        pts = [
            (cx, cy, cz)
            for cx in (0, million_limit)
            for cy in (0, million_limit)
            for cz in (0, million_limit)
        ]
        for _ in range(42):
            pts.append((
                rng_ext.randint(0, million_limit),
                rng_ext.randint(0, million_limit),
                rng_ext.randint(0, million_limit),
            ))
        extreme_cases.append((million_limit, million_limit, million_limit, pts))
    for _ in range(10):
        pts = [(
            rng_ext.randint(0, million_limit),
            rng_ext.randint(0, million_limit),
            rng_ext.randint(0, million_limit),
        ) for _ in range(50)]
        extreme_cases.append((million_limit, million_limit, million_limit, pts))
    suite.add("14_extreme", "combined_maxima", format_cases(extreme_cases))

    envelope_text = (
        "0002\t00004 00004 00008  \r\n"
        "002\t002 002\r\n"
        "02 02\t06   \r\n"
        "00002 00004 00004 00008\r\n"
        "0002 0002 0002\r\n"
        "0002 0002 0005  \r\n"
        "0000 0000\t0000 0000"
    )
    suite.add("15_envelope", "crlf_leading_zeros_no_eof_nl", envelope_text, expected="1. 4\n2. 6\n", raw=True)

    suite.skip(
        "16_recursion",
        "Statement caps N <= 50 and the solution is fully iterative with no recursive call path",
    )
    suite.skip(
        "17_memory",
        "Statement caps N <= 50 so working arrays stay under 16 KiB regardless of test case count",
    )
    suite.skip(
        "18_precision",
        "All coordinates and D are integers in [0, 10^9] solved with exact doubled integer arithmetic",
    )
    suite.skip(
        "19_collision",
        "No hash tables or string keys are used because focal points are indexed directly from 0 to N-1",
    )

    trap_cases = [
        (10, 10, 10, [
            (5, 0, 0), (5, 10, 0), (5, 0, 10), (5, 10, 10),
            (0, 5, 0), (10, 5, 0), (0, 5, 10), (10, 5, 10),
            (0, 0, 5), (10, 0, 5), (0, 10, 5), (10, 10, 5),
        ]),
        (10, 10, 10, [
            (5, 0, 0), (5, 10, 0), (5, 0, 10), (5, 10, 10),
            (0, 5, 0), (10, 5, 0), (0, 5, 10), (10, 5, 10),
            (0, 0, 5), (10, 0, 5), (0, 10, 5), (10, 10, 5),
            (0, 0, 0), (10, 0, 0), (0, 10, 0), (10, 10, 0),
            (0, 0, 10), (10, 0, 10), (0, 10, 10), (10, 10, 10),
        ]),
        (3, 1, 1, [(0, 0, 0), (3, 0, 0)]),
        (5, 2, 2, [(1, 1, 1), (4, 1, 1)]),
        (100, 100, 100, [
            (0, 0, 0), (100, 100, 100), (50, 50, 50),
        ]),
        (100, 100, 100, [
            (cx, cy, cz)
            for cx in (10, 90)
            for cy in (10, 90)
            for cz in (10, 90)
        ]),
        (100, 100, 100, [
            (cx, cy, cz)
            for cx in (25, 75)
            for cy in (25, 75)
            for cz in (25, 75)
        ]),
        (100, 100, 100, [
            (cx, cy, cz)
            for cx in (0, 100)
            for cy in (0, 100)
            for cz in (0, 100)
        ] + [(50, 50, 50)]),
    ]
    suite.add("20_heuristic_trap", "interior_gaps_and_odd_d", format_cases(trap_cases))

    suite.write()


if __name__ == "__main__":
    main()
