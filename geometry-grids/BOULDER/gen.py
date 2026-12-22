#!/usr/bin/env python3
from decimal import Decimal, ROUND_HALF_UP, localcontext
from functools import cmp_to_key
import math
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_T = 15
MAX_N = 100000
MAX_COORD = 1000000000
MAX_FORCE = 100000
MAX_INPUT_BYTES = 57000000
MAX_OUTPUT_BYTES = 285
SIX_PLACES = Decimal("0.000001")


def half_index(dx, dy):
    if dy > 0 or (dy == 0 and dx > 0):
        return 0
    return 1


def cmp_rays(first, second):
    first_half = half_index(first[0], first[1])
    second_half = half_index(second[0], second[1])
    if first_half != second_half:
        return -1 if first_half < second_half else 1
    cross = first[0] * second[1] - first[1] * second[0]
    if cross > 0:
        return -1
    if cross < 0:
        return 1
    return 0


def format_decimal_six(value):
    return str(value.quantize(SIX_PLACES, rounding=ROUND_HALF_UP))


def oracle_case(entries):
    ray_weights = {}
    for dx, dy, f_pull, f_push in entries:
        if dx == 0 and dy == 0:
            continue
        factor = math.gcd(abs(dx), abs(dy))
        rx = dx // factor
        ry = dy // factor
        push_key = (rx, ry)
        pull_key = (-rx, -ry)
        ray_weights[push_key] = ray_weights.get(push_key, 0) + f_push
        ray_weights[pull_key] = ray_weights.get(pull_key, 0) + f_pull

    if not ray_weights:
        return "0.000000"

    keys = sorted(ray_weights.keys(), key=cmp_to_key(cmp_rays))
    ray_count = len(keys)

    with localcontext() as ctx:
        ctx.prec = 50
        vecs_x = []
        vecs_y = []
        for rx, ry in keys:
            weight = Decimal(ray_weights[(rx, ry)])
            norm = (Decimal(rx * rx + ry * ry)).sqrt()
            vecs_x.append(Decimal(rx) * weight / norm)
            vecs_y.append(Decimal(ry) * weight / norm)

        best_sq = Decimal(0)
        sum_x = Decimal(0)
        sum_y = Decimal(0)
        right = 0
        for left in range(ray_count):
            lx, ly = keys[left]
            while right < left + ray_count:
                rx, ry = keys[right % ray_count]
                if right == left:
                    sum_x += vecs_x[right % ray_count]
                    sum_y += vecs_y[right % ray_count]
                    right += 1
                    continue
                cross = lx * ry - ly * rx
                dot = lx * rx + ly * ry
                if cross > 0 or (cross == 0 and dot > 0):
                    sum_x += vecs_x[right % ray_count]
                    sum_y += vecs_y[right % ray_count]
                    right += 1
                else:
                    break
            cand_sq = sum_x * sum_x + sum_y * sum_y
            if cand_sq > best_sq:
                best_sq = cand_sq
            sum_x -= vecs_x[left]
            sum_y -= vecs_y[left]

        return format_decimal_six(best_sq.sqrt())


def brute_case(entries):
    options = []
    with localcontext() as ctx:
        ctx.prec = 50
        for dx, dy, f_pull, f_push in entries:
            if dx == 0 and dy == 0:
                options.append([(Decimal(0), Decimal(0))])
                continue
            norm = (Decimal(dx * dx + dy * dy)).sqrt()
            ux = Decimal(dx) / norm
            uy = Decimal(dy) / norm
            options.append([
                (Decimal(0), Decimal(0)),
                (ux * Decimal(f_push), uy * Decimal(f_push)),
                (-ux * Decimal(f_pull), -uy * Decimal(f_pull)),
            ])
        best_sq = Decimal(0)

        def dfs(idx, cur_x, cur_y):
            nonlocal best_sq
            if idx == len(options):
                sq = cur_x * cur_x + cur_y * cur_y
                if sq > best_sq:
                    best_sq = sq
                return
            for ox, oy in options[idx]:
                dfs(idx + 1, cur_x + ox, cur_y + oy)

        dfs(0, Decimal(0), Decimal(0))
        return format_decimal_six(best_sq.sqrt())


def oracle(text):
    tokens = text.split()
    pos = 0
    test_count = int(tokens[pos])
    pos += 1
    out_lines = []
    for _ in range(test_count):
        citizen_count = int(tokens[pos])
        pos += 1
        entries = []
        for _ in range(citizen_count):
            dx = int(tokens[pos])
            dy = int(tokens[pos + 1])
            f_pull = int(tokens[pos + 2])
            f_push = int(tokens[pos + 3])
            pos += 4
            entries.append((dx, dy, f_pull, f_push))
        out_lines.append(oracle_case(entries))
    return "\n".join(out_lines) + "\n"


def format_suite_input(cases):
    lines = [str(len(cases))]
    for entries in cases:
        lines.append(str(len(entries)))
        for dx, dy, f_pull, f_push in entries:
            lines.append(f"{dx} {dy} {f_pull} {f_push}")
    return "\n".join(lines) + "\n"


def make_coprime_directions(count):
    dirs = []
    step = 1
    while len(dirs) < count:
        x = step
        for y in range(1, step + 1):
            if math.gcd(x, y) == 1:
                dirs.append((x, y))
                if len(dirs) >= count:
                    break
        step += 1
    return dirs


def run_self_checks():
    sample_one = [(1, 0, 5, 3), (-3, 0, 12, 6), (0, 1, 4, 7)]
    sample_two = [(13, 6, 58, 24)]
    assert oracle_case(sample_one) == "16.552945"
    assert oracle_case(sample_one) == brute_case(sample_one)
    assert oracle_case(sample_two) == "58.000000"
    assert oracle_case(sample_two) == brute_case(sample_two)
    triangle = [(3, 4, 1, 10), (-4, 3, 2, 10), (3, 4, 5, 2)]
    assert oracle_case(triangle) == brute_case(triangle)
    balanced = [(1, 0, 5, 5), (-1, 0, 5, 5), (0, 1, 5, 5), (0, -1, 5, 5)]
    assert oracle_case(balanced) == brute_case(balanced)


def make_random_block(rng, per_seed):
    cases = []
    test_count = rng.randint(1, 6)
    remaining = per_seed
    for idx in range(test_count):
        if idx == test_count - 1:
            count = max(1, remaining)
        else:
            max_take = max(1, remaining - (test_count - idx - 1))
            count = rng.randint(1, min(max_take, 80))
        remaining -= count
        entries = []
        mode = rng.randint(0, 3)
        for _ in range(count):
            if mode == 0:
                dx = rng.randint(-10, 10)
                dy = rng.randint(-10, 10)
                while dx == 0 and dy == 0:
                    dx = rng.randint(-10, 10)
                    dy = rng.randint(-10, 10)
                f_pull = rng.randint(1, 50)
                f_push = rng.randint(1, 50)
            elif mode == 1:
                dx = rng.randint(-MAX_COORD, MAX_COORD)
                dy = rng.randint(-MAX_COORD, MAX_COORD)
                while dx == 0 and dy == 0:
                    dx = rng.randint(-MAX_COORD, MAX_COORD)
                f_pull = rng.randint(1, MAX_FORCE)
                f_push = rng.randint(1, MAX_FORCE)
            elif mode == 2:
                base = rng.choice([(1, 0), (0, 1), (1, 1), (1, -1), (3, 4), (5, 12)])
                scale = rng.choice([-1000, -3, -1, 1, 2, 7, 100000])
                dx, dy = base[0] * scale, base[1] * scale
                f_pull = rng.randint(1, MAX_FORCE)
                f_push = rng.randint(1, MAX_FORCE)
            else:
                dx = rng.choice([-MAX_COORD, -MAX_COORD + 1, MAX_COORD - 1, MAX_COORD])
                dy = rng.randint(-5, 5)
                if dx == 0 and dy == 0:
                    dy = 1
                f_pull = rng.choice([1, MAX_FORCE // 2, MAX_FORCE - 1, MAX_FORCE])
                f_push = rng.choice([1, MAX_FORCE // 2, MAX_FORCE - 1, MAX_FORCE])
            entries.append((dx, dy, f_pull, f_push))
        cases.append(entries)
    return format_suite_input(cases)


def main():
    run_self_checks()
    suite = Suite(
        "BOULDER",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
        max_total_bytes=200 * 1024 * 1024,
    )

    sample_text = "2\n3\n1 0 5 3\n-3 0 12 6\n0 1 4 7\n1\n13 6 58 24\n"
    suite.sample(sample_text)

    suite.add("02_tiny", "single_axes", format_suite_input([
        [(1, 0, 1, 1)],
        [(-1, 0, 1, 2)],
        [(0, 1, 5, 3)],
        [(0, -1, 7, 7)],
        [(1, 0, 1, 1), (-1, 0, 1, 1)],
        [(1, 0, 3, 1), (0, 1, 4, 2)],
    ]))
    suite.add("02_tiny", "minimal_two", format_suite_input([
        [(1, 1, 1, 1)],
        [(1, 1, 1, 2), (-1, -1, 3, 4)],
        [(2, 3, 1, 100000), (4, 6, 100000, 1)],
    ]))

    suite.add("03_boundary", "coord_extremes", format_suite_input([
        [
            (MAX_COORD, 0, 1, MAX_FORCE),
            (-MAX_COORD, 0, MAX_FORCE, 1),
            (0, MAX_COORD, 1, 1),
            (0, -MAX_COORD, MAX_FORCE, MAX_FORCE),
            (MAX_COORD, MAX_COORD, MAX_FORCE, 1),
            (-MAX_COORD, -MAX_COORD, 1, MAX_FORCE),
            (MAX_COORD, -MAX_COORD, MAX_FORCE, MAX_FORCE),
            (-MAX_COORD, MAX_COORD, 1, 1),
        ],
        [
            (MAX_COORD, MAX_COORD - 1, MAX_FORCE, MAX_FORCE - 1),
            (-MAX_COORD, MAX_COORD - 1, MAX_FORCE - 1, MAX_FORCE),
            (1, MAX_COORD, 1, MAX_FORCE),
            (-1, -MAX_COORD, MAX_FORCE, 1),
        ],
        [(1, 0, 1, 1)] * 100,
    ]))

    reg_poly = [(round(100000 * math.cos(2 * math.pi * i / 36)),
                 round(100000 * math.sin(2 * math.pi * i / 36)),
                 100, 100) for i in range(36)]
    sorted_rays = [(1000, i, i + 1, 200 - i) for i in range(1, 201)]
    reverse_rays = list(reversed(sorted_rays))
    alternating = []
    for i in range(1, 101):
        alternating.append((i, 1, 1000, 1))
        alternating.append((-i, -1, 1, 1000))
    suite.add("04_structured", "shapes", format_suite_input([
        reg_poly,
        sorted_rays,
        reverse_rays,
        alternating,
        [(1, 2, 50, 50)] * 250,
    ]))

    near_collinear = [
        (MAX_COORD, 1, MAX_FORCE, 1),
        (MAX_COORD, 2, MAX_FORCE, 1),
        (MAX_COORD, 3, 1, MAX_FORCE),
        (-MAX_COORD, -1, 1, MAX_FORCE),
        (-MAX_COORD + 1, -1, MAX_FORCE, 1),
        (0, 1, 50000, 50000),
    ]
    anti_qsort = []
    for i in range(1, 501):
        anti_qsort.append((1000, i if i % 2 == 0 else 1001 - i, 10 + i, 500 - i % 400))
    giant_plus_tiny = [(1, 0, 100000, 100000)] + [
        (MAX_COORD, i, 1, 2) for i in range(1, 500)
    ]
    opposing_clusters = [
        (MAX_COORD, i, MAX_FORCE, MAX_FORCE) for i in range(-100, 101)
    ] + [
        (-MAX_COORD, i, MAX_FORCE, MAX_FORCE) for i in range(-100, 101)
    ]
    suite.add("05_adversarial", "hard_shapes", format_suite_input([
        near_collinear,
        anti_qsort,
        giant_plus_tiny,
        opposing_clusters,
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        base_dirs = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, 1)]
        idx = 0
        for d1_idx in range(len(base_dirs)):
            for d2_idx in range(d1_idx, len(base_dirs)):
                batch = []
                for p1 in (1, 3):
                    for q1 in (1, 2):
                        entries = [
                            (base_dirs[d1_idx][0], base_dirs[d1_idx][1], p1, q1),
                            (base_dirs[d2_idx][0], base_dirs[d2_idx][1], q1, p1),
                        ]
                        if idx < 12:
                            assert oracle_case(entries) == brute_case(entries)
                        batch.append(entries)
                yield f"pair_{idx:02d}", format_suite_input(batch)
                idx += 1

    suite.exhaustive_cases(make_exhaustive)

    max_line_block = "\n".join(
        [str(MAX_N)] + [
            f"-1000000000 -{999999900 + (i % 101)} 100000 100000"
            for i in range(MAX_N)
        ]
    )
    max_input_text = f"{MAX_T}\n" + "\n".join([max_line_block] * MAX_T) + "\n"
    suite.add("08_max_input", "full_bounds", max_input_text, raw=True)

    pyth_dirs = [
        (1, 0), (0, 1), (-1, 0), (0, -1),
        (3, 4), (4, 3), (-3, 4), (3, -4),
        (5, 12), (12, 5), (-5, 12), (5, -12),
        (7, 24), (24, 7), (8, 15),
    ]
    max_out_cases = []
    for dx, dy in pyth_dirs:
        block = "\n".join([str(MAX_N)] + [f"{dx} {dy} 1 100000"] * MAX_N)
        max_out_cases.append(block)
    max_out_text = f"{MAX_T}\n" + "\n".join(max_out_cases) + "\n"
    expected_max_out = "10000000000.000000\n" * MAX_T
    suite.add("09_max_output", "max_magnitude_15", max_out_text, expected=expected_max_out)

    suite.add(
        "10_format",
        "blank_lines_spaces",
        "\n  2 \n\n  3\n   1   0   5   3  \n\n  -3  0  12  6\n  0  1  4  7  \n\n\n  1\n  13  6  58  24  \n\n",
        raw=True,
    )

    state_big = [(i, 1000 - i, (i * 7) % 1000 + 1, (i * 13) % 1000 + 1) for i in range(1, 1000)]
    state_small = [(1, 0, 5, 3)]
    suite.add("11_state", "mixed_sizes", format_suite_input([
        state_big, state_small, state_big, [(0, -1, 1, 99999)], state_small,
        [(1000000000, 1000000000, 100000, 1)], state_small,
    ]))

    suite.add("12_numeric", "int64_cross_and_big_sum", format_suite_input([
        [
            (MAX_COORD, MAX_COORD - 1, MAX_FORCE, MAX_FORCE),
            (MAX_COORD - 1, MAX_COORD, MAX_FORCE, MAX_FORCE),
            (-MAX_COORD, MAX_COORD - 1, MAX_FORCE, MAX_FORCE),
            (-MAX_COORD + 1, MAX_COORD, MAX_FORCE, MAX_FORCE),
            (MAX_COORD, -MAX_COORD + 1, MAX_FORCE, MAX_FORCE),
        ],
        [(MAX_COORD, MAX_COORD, MAX_FORCE, MAX_FORCE)] * 1000,
        [(123456789, 987654321, 1, MAX_FORCE)] * 5000 +
        [(123456789, 987654321, MAX_FORCE, 1)] * 5000,
        [(999999937, 999999929, MAX_FORCE, 1)] * 1000,
    ]))

    coprime_100k = make_coprime_directions(MAX_N)
    long_run_lines = [str(MAX_T)]
    for case_idx in range(MAX_T):
        long_run_lines.append(str(MAX_N))
        offset = case_idx * 17
        for i in range(MAX_N):
            dx, dy = coprime_100k[(i * 997 + offset) % MAX_N]
            if (i + case_idx) & 1:
                dx = -dx
                dy = -dy
            long_run_lines.append(f"{dx} {dy} {(i % 997) + 1} {((i * 3) % 997) + 1}")
    suite.add("13_long_run", "distinct_100k_x15", "\n".join(long_run_lines) + "\n")

    extreme_lines = [str(MAX_T)]
    for case_idx in range(MAX_T):
        extreme_lines.append(str(MAX_N))
        base_x = MAX_COORD - case_idx
        for i in range(MAX_N):
            extreme_lines.append(f"-{base_x} -{MAX_COORD - i} 100000 100000")
    suite.add("14_extreme", "combined_maxima", "\n".join(extreme_lines) + "\n")

    env_crlf = "2\r\n3\r\n+1\t0\t0005\t0003   \r\n-3\t+0\t12\t6\r\n0\t1\t4\t7\r\n1\r\n13\t6\t58\t24"
    suite.add("15_envelope", "crlf_tabs_no_eol", env_crlf,
              expected="16.552945\n58.000000\n", raw=True)

    suite.skip(
        "16_recursion",
        "Non-recursive polar sweep and iterative bottom-up merge sort; the statement defines flat citizen vector lists with no tree or graph nesting.",
    )

    mem_lines = ["1", str(MAX_N)]
    for i, (dx, dy) in enumerate(coprime_100k):
        mem_lines.append(f"{dx} {dy} {(i % MAX_FORCE) + 1} {((i * 7) % MAX_FORCE) + 1}")
    suite.add("17_memory", "max_distinct_table", "\n".join(mem_lines) + "\n")

    prec_cancel = (
        [(123456789, 987654321, 1, 100000)] * 50000 +
        [(-123456789, -987654321, 1, 100000)] * 50000
    )
    prec_giant = [(999999937, 999999929, 100000, 100000)] * 100000
    prec_triples = [
        (3, 4, 1, 5), (5, 12, 1, 13), (7, 24, 1, 25),
        (8, 15, 1, 17), (9, 40, 1, 41), (20, 21, 1, 29),
    ]
    prec_tiny_diff = [
        (MAX_COORD, 1, 100000, 100000),
        (MAX_COORD - 1, 1, 100000, 100000),
        (1, MAX_COORD, 1, 100000),
        (-1, MAX_COORD, 100000, 1),
    ]
    suite.add("18_precision", "cancellation_and_giant_sum", format_suite_input([
        prec_cancel,
        prec_giant,
        prec_triples,
        prec_tiny_diff,
    ]))

    suite.skip(
        "19_collision",
        "No hash table is used; identical directions are merged after exact integer cross-product sorting on the upper half-plane.",
    )

    trap_pull_beats_push = [(1, 0, 100, 1), (0, 1, 100, 1), (1, 1, 100, 1)]
    trap_fight_group = [
        (1, 0, 10, 9),
        (1, 0, 10, 9),
        (1, 0, 10, 9),
        (100, 1, 1, 5),
        (100, -1, 1, 5),
    ]
    trap_unnormalized = [
        (1000000, 0, 1, 1),
        (0, 1, 1000, 1000),
    ]
    trap_narrow_spike = [
        (1, 0, 10000, 10000),
        (-1, 0, 10000, 10000),
        (1000000, 1, 1, 50000),
        (-1000000, 1, 50000, 1),
    ]
    trap_tiny_angle = [
        (MAX_COORD, 1, 100000, 1),
        (MAX_COORD - 1, 1, 1, 100000),
        (0, 1, 50, 1),
    ]
    suite.add("20_heuristic_trap", "greedy_and_angle_traps", format_suite_input([
        trap_pull_beats_push,
        trap_fight_group,
        trap_unnormalized,
        trap_narrow_spike,
        trap_tiny_angle,
    ]))

    report = suite.write()
    print(
        f"generated {report['case_count']} cases "
        f"(max_in={report['max_input_bytes']}B/{report['max_input_target']}B, "
        f"max_out={report['max_output_bytes']}B/{report['max_output_target']}B)"
    )


if __name__ == "__main__":
    main()
