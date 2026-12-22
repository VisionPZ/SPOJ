#!/usr/bin/env python3
import itertools
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1] / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_COORD = 100_000_000
MAX_N = 50_000
MAX_T = 10
MAX_INPUT_BYTES = 3 + MAX_T * (6 + 20 + (MAX_N - 1) * 19)
MAX_OUTPUT_BYTES = MAX_T * 15


def brute_force(points):
    count = 0
    num_points = len(points)
    for first in range(num_points):
        ax, ay = points[first]
        for middle in range(num_points):
            if middle == first:
                continue
            bx, by = points[middle]
            dist_ab = abs(ax - bx) + abs(ay - by)
            for last in range(num_points):
                if last == first or last == middle:
                    continue
                cx, cy = points[last]
                if dist_ab + abs(bx - cx) + abs(by - cy) == abs(ax - cx) + abs(ay - cy):
                    count += 1
    return count


def solve_points(points):
    num_points = len(points)
    if num_points < 3:
        return 0
    unique_y = sorted({y for _, y in points})
    y_to_rank = {value: index + 1 for index, value in enumerate(unique_y)}
    distinct_y = len(unique_y)

    groups = {}
    for x, y in points:
        rank = y_to_rank[y]
        groups.setdefault(x, []).append(rank)
    sorted_x = sorted(groups)
    for x in sorted_x:
        groups[x].sort()

    left_bit = [0] * (distinct_y + 1)
    right_bit = [0] * (distinct_y + 1)
    left_seen = [0] * (distinct_y + 1)
    right_seen = [0] * (distinct_y + 1)

    for x in sorted_x:
        for rank in groups[x]:
            cursor = rank
            while cursor <= distinct_y:
                right_bit[cursor] += 1
                cursor += cursor & -cursor
            right_seen[rank] += 1

    total_left = 0
    total_right = num_points
    answer = 0

    for x in sorted_x:
        col = groups[x]
        col_size = len(col)
        for rank in col:
            cursor = rank
            while cursor <= distinct_y:
                right_bit[cursor] -= 1
                cursor += cursor & -cursor
            right_seen[rank] -= 1
        total_right -= col_size

        for pos, rank in enumerate(col):
            down_eq = pos
            up_eq = col_size - 1 - pos

            cursor = rank - 1
            lt_left = 0
            while cursor > 0:
                lt_left += left_bit[cursor]
                cursor -= cursor & -cursor
            left_eq = left_seen[rank]
            le_left = lt_left + left_eq
            ge_left = total_left - lt_left

            cursor = rank - 1
            lt_right = 0
            while cursor > 0:
                lt_right += right_bit[cursor]
                cursor -= cursor & -cursor
            right_eq = right_seen[rank]
            le_right = lt_right + right_eq
            ge_right = total_right - lt_right

            south_west = le_left + down_eq
            north_west = ge_left + up_eq
            south_east = le_right + down_eq
            north_east = ge_right + up_eq
            answer += south_west * north_east + north_west * south_east - left_eq * right_eq - down_eq * up_eq

        for rank in col:
            cursor = rank
            while cursor <= distinct_y:
                left_bit[cursor] += 1
                cursor += cursor & -cursor
            left_seen[rank] += 1
        total_left += col_size

    return answer * 2


def oracle(text):
    tokens = text.split()
    num_cases = int(tokens[0])
    cursor = 1
    outputs = []
    for _ in range(num_cases):
        num_points = int(tokens[cursor])
        cursor += 1
        points = []
        for _ in range(num_points):
            x = int(tokens[cursor])
            y = int(tokens[cursor + 1])
            cursor += 2
            points.append((x, y))
        outputs.append(str(solve_points(points)))
    return "\n".join(outputs) + "\n"


def format_case(points):
    lines = [str(len(points))]
    lines.extend(f"{x} {y}" for x, y in points)
    return "\n".join(lines)


def format_input(cases):
    return "\n".join([str(len(cases))] + [format_case(points) for points in cases]) + "\n"


def random_distinct_points(rng, num_points, max_x=MAX_COORD, max_y=MAX_COORD, min_x=0, min_y=0):
    seen = set()
    points = []
    while len(points) < num_points:
        x = rng.randint(min_x, max_x)
        y = rng.randint(min_y, max_y)
        if (x, y) not in seen:
            seen.add((x, y))
            points.append((x, y))
    return points


def make_grid(width, height, x_step=1, y_step=1, x_offset=0, y_offset=0):
    return [
        (x_offset + col * x_step, y_offset + row * y_step)
        for col in range(width)
        for row in range(height)
    ]


def verify_oracle():
    samples = [
        [(0, 0), (1, 1), (2, 2)],
        [(0, 0), (1, 2), (2, 1)],
        [(0, 0), (0, 1), (1, 0), (1, 1)],
        [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1)],
    ]
    for pts in samples:
        assert solve_points(pts) == brute_force(pts)
    rng = random.Random(42)
    for size in (1, 2, 3, 5, 10, 18):
        pts = random_distinct_points(rng, size, max_x=8, max_y=8)
        assert solve_points(pts) == brute_force(pts)
    collinear = [(i, 0) for i in range(15)]
    assert solve_points(collinear) == 15 * 14 * 13 // 3


def main():
    verify_oracle()
    suite = Suite(
        "TRIEQUAL",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample(
        "2\n"
        "3\n"
        "0 0\n"
        "1 1\n"
        "2 2\n"
        "3\n"
        "0 0\n"
        "1 2\n"
        "2 1\n"
    )

    suite.add("02_tiny", "n1", format_input([[(0, 0)]]))
    suite.add("02_tiny", "n2_diag", format_input([[(0, 0), (10, 10)]]))
    suite.add("02_tiny", "n2_horiz", format_input([[(5, 7), (100, 7)]]))
    suite.add("02_tiny", "n3_horiz", format_input([[(0, 5), (3, 5), (9, 5)]]))
    suite.add("02_tiny", "n3_vert", format_input([[(4, 0), (4, 8), (4, 15)]]))
    suite.add("02_tiny", "n3_lshape", format_input([[(0, 0), (0, 5), (5, 0)]]))
    suite.add("02_tiny", "n3_anti", format_input([[(0, 5), (2, 3), (5, 0)]]))
    suite.add("02_tiny", "mixed_tiny", format_input([
        [(0, 0)],
        [(0, 0), (1, 0)],
        [(0, 0), (1, 2), (2, 1)],
        [(0, 0), (1, 1), (2, 2)],
    ]))

    suite.add("03_boundary", "corners", format_input([[
        (0, 0),
        (0, MAX_COORD),
        (MAX_COORD, 0),
        (MAX_COORD, MAX_COORD),
    ]]))
    suite.add("03_boundary", "corners_center", format_input([[
        (0, 0),
        (0, MAX_COORD),
        (MAX_COORD, 0),
        (MAX_COORD, MAX_COORD),
        (MAX_COORD // 2, MAX_COORD // 2),
    ]]))
    suite.add("03_boundary", "axis_extremes", format_input([[
        (0, 0), (1, 0), (MAX_COORD, 0),
        (0, 1), (0, MAX_COORD),
    ]]))
    suite.add("03_boundary", "near_max_square", format_input([[
        (MAX_COORD - 1, MAX_COORD - 1),
        (MAX_COORD - 1, MAX_COORD),
        (MAX_COORD, MAX_COORD - 1),
        (MAX_COORD, MAX_COORD),
    ]]))

    suite.add("04_structured", "grid_5x5", format_input([make_grid(5, 5)]))
    suite.add("04_structured", "grid_10x10", format_input([make_grid(10, 10, 7, 13)]))
    suite.add("04_structured", "horiz_200", format_input([[(i * 3, 42) for i in range(200)]]))
    suite.add("04_structured", "vert_200", format_input([[(42, i * 3) for i in range(200)]]))
    suite.add("04_structured", "diag_asc_200", format_input([[(i, i) for i in range(200)]]))
    suite.add("04_structured", "diag_desc_200", format_input([[(i, 200 - i) for i in range(200)]]))
    suite.add("04_structured", "cross_101", format_input([
        [(i, 50) for i in range(101)] + [(50, j) for j in range(101) if j != 50]
    ]))
    suite.add("04_structured", "checkerboard", format_input([
        [(x, y) for x in range(16) for y in range(16) if (x + y) % 2 == 0]
    ]))
    suite.add("04_structured", "staircase", format_input([
        [(i, i) for i in range(100)] + [(i, i + 1) for i in range(100)]
    ]))
    suite.add("04_structured", "two_clusters", format_input([
        make_grid(8, 8, 1, 1, 0, 0) + make_grid(8, 8, 1, 1, 10_000, 10_000)
    ]))

    suite.add("05_adversarial", "full_horiz_50k", format_input([[(i, 0) for i in range(MAX_N)]]))
    suite.add("05_adversarial", "full_vert_50k", format_input([[(0, i) for i in range(MAX_N)]]))
    suite.add("05_adversarial", "full_diag_50k", format_input([[(i, i) for i in range(MAX_N)]]))
    suite.add("05_adversarial", "full_anti_50k", format_input([[(i, MAX_N - i) for i in range(MAX_N)]]))
    suite.add("05_adversarial", "full_grid_200x250", format_input([make_grid(200, 250)]))
    suite.add("05_adversarial", "full_cross_50k", format_input([
        [(i, 25000) for i in range(25001)] + [(12500, j) for j in range(24999)]
    ]))

    def make_random_block(rng, per_seed):
        num_cases = rng.randint(1, 4)
        cases = []
        for _ in range(num_cases):
            mode = rng.randint(0, 3)
            if mode == 0:
                size = rng.randint(3, 60)
                points = random_distinct_points(rng, size, max_x=20, max_y=20)
            elif mode == 1:
                size = rng.randint(30, 300)
                points = random_distinct_points(rng, size, max_x=MAX_COORD, max_y=MAX_COORD)
            elif mode == 2:
                size = rng.randint(40, 250)
                xs = [rng.randint(0, 15) * 1000 for _ in range(10)]
                ys = [rng.randint(0, 15) * 1000 for _ in range(10)]
                target = min(size, len(set(xs)) * len(set(ys)))
                seen = set()
                points = []
                while len(points) < target:
                    pair = (rng.choice(xs), rng.choice(ys))
                    if pair not in seen:
                        seen.add(pair)
                        points.append(pair)
            else:
                size = rng.randint(50, 200)
                span = rng.randint(10, 50)
                size = min(size, (span + 1) * (span + 1))
                points = random_distinct_points(rng, size, max_x=span, max_y=span)
            cases.append(points)
        return format_input(cases)

    suite.random_cases(make_random_block, seeds=36, per_seed=50)

    def make_exhaustive():
        base = [(x, y) for x in range(3) for y in range(2)]
        yield "grid3x2_all3_a", format_input([list(combo) for combo in itertools.combinations(base, 3)][:10])
        yield "grid3x2_all3_b", format_input([list(combo) for combo in itertools.combinations(base, 3)][10:])
        yield "grid3x2_all4_a", format_input([list(combo) for combo in itertools.combinations(base, 4)][:8])
        yield "grid3x2_all4_b", format_input([list(combo) for combo in itertools.combinations(base, 4)][8:])
        yield "grid3x2_all5", format_input([list(combo) for combo in itertools.combinations(base, 5)])
        yield "grid3x2_all6", format_input([base])

    suite.exhaustive_cases(make_exhaustive)

    max_input_cases = []
    for seed in range(MAX_T):
        rng = random.Random(9000 + seed)
        max_input_cases.append(random_distinct_points(
            rng, MAX_N,
            min_x=90_000_000, max_x=MAX_COORD,
            min_y=90_000_000, max_y=MAX_COORD,
        ))
    suite.add("08_max_input", "t10_n50k_sparse", format_input(max_input_cases))

    max_output_cases = [
        [(MAX_COORD, MAX_COORD - i) for i in range(MAX_N)]
        for _ in range(MAX_T)
    ]
    suite.add("09_max_output", "t10_n50k_vert", format_input(max_output_cases))

    suite.add(
        "10_format",
        "spaced_blank",
        "  2 \n\n  3\n   0    0  \n\t1\t1\t\n  2 2 \n\n\n  4  \n 0 0\n 0 10\n 10 0\n 10 10\n\n",
        raw=True,
    )

    state_rng = random.Random(777)
    suite.add("11_state", "alternating_10", format_input([
        [(0, 0)],
        [(i, 0) for i in range(500)],
        [(1, 2), (2, 1)],
        [(0, i) for i in range(500)],
        random_distinct_points(state_rng, 400, max_x=50, max_y=50),
        [(i, i) for i in range(300)],
        [(0, 0), (1, 2), (2, 1)],
        make_grid(20, 20),
        [(i, 1000 - i) for i in range(300)],
        [(5, 5), (5, 6), (6, 5)],
    ]))

    suite.add("12_numeric", "overflow_64bit", format_input([
        [(i, 0) for i in range(2000)],
        [(0, i * 50000) for i in range(5000)],
        [(i * 2000, i * 2000) for i in range(10000)],
        [(0, 0), (MAX_COORD, 0), (MAX_COORD, MAX_COORD), (0, MAX_COORD)],
    ]))

    long_run_rng = random.Random(2026)
    long_run_cases = [
        [(i, 12345) for i in range(MAX_N)],
        [(54321, i) for i in range(MAX_N)],
        [(i, i) for i in range(MAX_N)],
        [(i, MAX_N - i) for i in range(MAX_N)],
        make_grid(200, 250),
        make_grid(250, 200),
        [(i, 25000) for i in range(25001)] + [(12500, j) for j in range(24999)],
        random_distinct_points(long_run_rng, MAX_N, max_x=MAX_COORD, max_y=MAX_COORD),
        [(i * 1000, (i % 50) * 1000) for i in range(MAX_N)],
        [(i % 100, i) for i in range(MAX_N)],
    ]
    suite.add("13_long_run", "t10_n50k_mixed", format_input(long_run_cases))

    extreme_cases = [
        [(MAX_COORD - i, MAX_COORD) for i in range(MAX_N)]
        for _ in range(MAX_T)
    ]
    suite.add("14_extreme", "t10_n50k_horiz_max", format_input(extreme_cases))

    envelope_raw = (
        "02\r\n"
        "\r\n"
        "0003\t\r\n"
        "0000\t0000\r\n"
        "0001  0001\r\n"
        "0002 0002   \r\n"
        "04\r\n"
        "0 0\r\n"
        "0 00100000000\r\n"
        "00100000000 0\r\n"
        "100000000 100000000"
    )
    suite.add("15_envelope", "crlf_zeros_eof", envelope_raw, expected=oracle(envelope_raw), raw=True)

    suite.skip(
        "16_recursion",
        "TRIEQUAL uses an iterative coordinate-compressed Fenwick sweep with no recursive structure.",
    )

    mem_rng = random.Random(314159)
    suite.add("17_memory", "n50k_random_coords", format_input([
        random_distinct_points(mem_rng, MAX_N, max_x=MAX_COORD, max_y=MAX_COORD)
    ]))

    suite.skip(
        "18_precision",
        "TRIEQUAL counts exact integer triplets under integer Manhattan distance with no floating point.",
    )

    collision_points = []
    seen = set()
    stride = 2048
    for row in range(100):
        x_val = (row * stride) % MAX_COORD
        for col in range(500):
            y_val = (col * stride) % MAX_COORD
            if (x_val, y_val) not in seen:
                seen.add((x_val, y_val))
                collision_points.append((x_val, y_val))
    suite.add("19_collision", "radix_mod2048_grid", format_input([collision_points]))

    trap_cross_and_noncollinear = [
        [(0, 0), (1, 0), (2, 0), (3, 0), (1, 1), (1, -1 + 10), (1, 2), (2, 1), (2, 2)],
        [(0, 0), (1, 1), (2, 0), (2, 2), (0, 2)],
        [(0, 0), (2, 1), (4, 3), (6, 2), (8, 5)],
    ]
    suite.add("20_heuristic_trap", "axis_overlap_and_euclid", format_input(trap_cross_and_noncollinear))

    suite.write()


if __name__ == "__main__":
    main()
