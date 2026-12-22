#!/usr/bin/env python3
import itertools
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
sys.path.insert(0, str(REPO_ROOT / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def intersection_point(point_one, point_two, point_three, point_four):
    dx1 = point_two[0] - point_one[0]
    dy1 = point_two[1] - point_one[1]
    dx2 = point_four[0] - point_three[0]
    dy2 = point_four[1] - point_three[1]
    denom = dx1 * dy2 - dy1 * dx2
    if denom == 0:
        return None
    off_x = point_three[0] - point_one[0]
    off_y = point_three[1] - point_one[1]
    num_first = off_x * dy2 - off_y * dx2
    num_second = off_x * dy1 - off_y * dx1
    if denom > 0:
        if not (0 < num_first < denom and 0 < num_second < denom):
            return None
        signed_denom = denom
        signed_num = num_first
    else:
        if not (denom < num_first < 0 and denom < num_second < 0):
            return None
        signed_denom = -denom
        signed_num = -num_first
    pos_x = point_one[0] * signed_denom + signed_num * dx1
    pos_y = point_one[1] * signed_denom + signed_num * dy1
    divisor = math.gcd(math.gcd(abs(pos_x), abs(pos_y)), signed_denom)
    return (pos_x // divisor, pos_y // divisor, signed_denom // divisor)


def solve_single_case(city_count, bridge_cost, points, matrix):
    edge_lookup = {}
    edge_prices = []
    edge_endpoints = []
    edge_index = 0
    for row_idx in range(city_count):
        for col_idx in range(row_idx + 1, city_count):
            edge_lookup[(row_idx, col_idx)] = edge_index
            edge_lookup[(col_idx, row_idx)] = edge_index
            edge_prices.append(matrix[row_idx][col_idx])
            edge_endpoints.append((row_idx, col_idx))
            edge_index += 1

    point_groups = {}
    edge_total = len(edge_endpoints)
    for first_edge in range(edge_total):
        first_u, first_v = edge_endpoints[first_edge]
        for second_edge in range(first_edge + 1, edge_total):
            second_u, second_v = edge_endpoints[second_edge]
            if first_u == second_u or first_u == second_v or first_v == second_u or first_v == second_v:
                continue
            hit = intersection_point(points[first_u], points[first_v], points[second_u], points[second_v])
            if hit is not None:
                point_groups[hit] = point_groups.get(hit, 0) | (1 << first_edge) | (1 << second_edge)

    group_masks = list(point_groups.values())
    best_cost = None
    for perm in itertools.permutations(range(1, city_count)):
        if perm[0] > perm[-1]:
            continue
        prev_city = 0
        road_total = 0
        edge_mask = 0
        for next_city in perm:
            chosen = edge_lookup[(prev_city, next_city)]
            road_total += edge_prices[chosen]
            edge_mask |= 1 << chosen
            prev_city = next_city
        closing = edge_lookup[(prev_city, 0)]
        road_total += edge_prices[closing]
        edge_mask |= 1 << closing
        bypass_pairs = 0
        for group_mask in group_masks:
            hits = (edge_mask & group_mask).bit_count()
            if hits >= 2:
                bypass_pairs += hits * (hits - 1) // 2
        total = road_total + bypass_pairs * bridge_cost
        if best_cost is None or total < best_cost:
            best_cost = total
    return best_cost


def oracle(text):
    tokens = text.split()
    cursor = 0
    lines = []
    case_number = 0
    while cursor + 1 < len(tokens):
        city_count = int(tokens[cursor])
        bridge_cost = int(tokens[cursor + 1])
        cursor += 2
        if city_count == 0 and bridge_cost == 0:
            break
        points = []
        for _ in range(city_count):
            coord_x = int(tokens[cursor])
            coord_y = int(tokens[cursor + 1])
            cursor += 2
            points.append((coord_x, coord_y))
        matrix = []
        for _ in range(city_count):
            row = [int(tokens[cursor + col_idx]) for col_idx in range(city_count)]
            cursor += city_count
            matrix.append(row)
        case_number += 1
        assert 2 < city_count < 9
        assert 0 < bridge_cost <= 1000000
        assert general_position(points)
        answer = solve_single_case(city_count, bridge_cost, points, matrix)
        lines.append(f"{case_number}. {answer}")
    return "\n".join(lines) + ("\n" if lines else "")


def is_collinear(first_pt, second_pt, third_pt):
    return (second_pt[0] - first_pt[0]) * (third_pt[1] - first_pt[1]) == (
        second_pt[1] - first_pt[1]
    ) * (third_pt[0] - first_pt[0])


def general_position(points):
    point_count = len(points)
    if len(set(points)) != point_count:
        return False
    for first_idx in range(point_count):
        for second_idx in range(first_idx + 1, point_count):
            for third_idx in range(second_idx + 1, point_count):
                if is_collinear(points[first_idx], points[second_idx], points[third_idx]):
                    return False
    return True


def format_case(city_count, bridge_cost, points, matrix):
    lines = [f"{city_count} {bridge_cost}"]
    for coord_x, coord_y in points:
        lines.append(f"{coord_x} {coord_y}")
    for row in matrix:
        lines.append(" ".join(str(value) for value in row))
    return "\n".join(lines)


def format_input(cases):
    body = [format_case(*entry) for entry in cases]
    body.append("0 0")
    return "\n".join(body) + "\n"


def symmetric_matrix(city_count, rng, low_val=1, high_val=1000000):
    matrix = [[0] * city_count for _ in range(city_count)]
    for row_idx in range(city_count):
        for col_idx in range(row_idx + 1, city_count):
            val = rng.randint(low_val, high_val)
            matrix[row_idx][col_idx] = val
            matrix[col_idx][row_idx] = val
    return matrix


def uniform_matrix(city_count, value):
    matrix = [[value] * city_count for _ in range(city_count)]
    for idx in range(city_count):
        matrix[idx][idx] = 0
    return matrix


def random_points(city_count, rng, coord_limit=1000):
    points = []
    while len(points) < city_count:
        candidate = (rng.randint(-coord_limit, coord_limit), rng.randint(-coord_limit, coord_limit))
        if candidate in points:
            continue
        ok = True
        for first_idx in range(len(points)):
            for second_idx in range(first_idx + 1, len(points)):
                if is_collinear(points[first_idx], points[second_idx], candidate):
                    ok = False
                    break
            if not ok:
                break
        if ok:
            points.append(candidate)
    return points


def circle_points(city_count, radius=1000, rotation=0):
    base = [
        (1000, 0),
        (960, 280),
        (800, 600),
        (600, 800),
        (280, 960),
        (0, 1000),
        (-280, 960),
        (-600, 800),
        (-800, 600),
        (-960, 280),
        (-1000, 0),
        (-960, -280),
        (-800, -600),
        (-600, -800),
        (-280, -960),
        (0, -1000),
        (280, -960),
        (600, -800),
        (800, -600),
        (960, -280),
    ]
    scaled = [(px * radius // 1000, py * radius // 1000) for px, py in base]
    shifted = scaled[rotation % len(scaled) :] + scaled[: rotation % len(scaled)]
    step = len(shifted) // city_count
    chosen = [shifted[idx * step] for idx in range(city_count)]
    return chosen


def antipodal_six(scale=40):
    pts = [
        (25 * scale, 0),
        (-25 * scale, 0),
        (24 * scale, 7 * scale),
        (-24 * scale, -7 * scale),
        (20 * scale, 15 * scale),
        (-20 * scale, -15 * scale),
    ]
    return pts


def antipodal_eight(scale=40):
    return [
        (25 * scale, 0),
        (-25 * scale, 0),
        (24 * scale, 7 * scale),
        (-24 * scale, -7 * scale),
        (20 * scale, 15 * scale),
        (-20 * scale, -15 * scale),
        (15 * scale, 20 * scale),
        (-15 * scale, -20 * scale),
    ]


def make_random_case(rng, fixed_n=None, force_max=False):
    city_count = fixed_n if fixed_n is not None else rng.randint(3, 8)
    if force_max:
        bridge_cost = rng.randint(100000, 1000000)
        points = random_points(city_count, rng, 1000)
        matrix = symmetric_matrix(city_count, rng, 100000, 1000000)
        return (city_count, bridge_cost, points, matrix)
    bucket = rng.randint(0, 3)
    if bucket == 0:
        bridge_cost = rng.randint(1, 20)
        matrix = symmetric_matrix(city_count, rng, 1, 50)
    elif bucket == 1:
        bridge_cost = rng.randint(1, 1000000)
        matrix = symmetric_matrix(city_count, rng, 1, 1000000)
    elif bucket == 2:
        bridge_cost = rng.randint(500000, 1000000)
        matrix = symmetric_matrix(city_count, rng, 1, 100)
    else:
        bridge_cost = rng.randint(1, 10)
        matrix = symmetric_matrix(city_count, rng, 500000, 1000000)
    coord_span = rng.choice([5, 20, 200, 1000])
    points = random_points(city_count, rng, coord_span)
    return (city_count, bridge_cost, points, matrix)


def verify_oracle_constants():
    diamond_pts = [(1, 2), (0, 1), (2, 1), (1, 0)]
    diamond_mat = [
        [0, 1, 8, 3],
        [1, 0, 3, 9],
        [8, 3, 0, 2],
        [3, 9, 2, 0],
    ]
    assert solve_single_case(4, 1, diamond_pts, diamond_mat) == 10
    assert solve_single_case(4, 100, diamond_pts, diamond_mat) == 20

    tri_pts = [(0, 0), (1, 0), (0, 1)]
    tri_mat = [[0, 2, 3], [2, 0, 5], [3, 5, 0]]
    assert solve_single_case(3, 1000000, tri_pts, tri_mat) == 10

    hex_pts = antipodal_six(1)
    assert general_position(hex_pts)
    hex_mat = uniform_matrix(6, 100)
    for pair_u, pair_v in ((0, 1), (2, 3), (4, 5)):
        hex_mat[pair_u][pair_v] = 1
        hex_mat[pair_v][pair_u] = 1
    assert solve_single_case(6, 10, hex_pts, hex_mat) == 303 + 30


def build_suite():
    verify_oracle_constants()
    suite = Suite(
        "ACPC10I",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=300000,
        max_output_bytes=7500,
    )

    sample_text = (
        "4 1\n"
        "1 2\n"
        "0 1\n"
        "2 1\n"
        "1 0\n"
        "0 1 8 3\n"
        "1 0 3 9\n"
        "8 3 0 2\n"
        "3 9 2 0\n"
        "4 100\n"
        "1 2\n"
        "0 1\n"
        "2 1\n"
        "1 0\n"
        "0 1 8 3\n"
        "1 0 3 9\n"
        "8 3 0 2\n"
        "3 9 2 0\n"
        "0 0\n"
    )
    suite.sample(sample_text)

    suite.add(
        "02_tiny",
        "min_triangle_unit",
        format_input([(3, 1, [(0, 0), (1, 0), (0, 1)], [[0, 1, 1], [1, 0, 1], [1, 1, 0]])]),
    )
    suite.add(
        "02_tiny",
        "min_triangle_negative",
        format_input(
            [(3, 1000000, [(-1000, -1000), (1000, -999), (-999, 1000)], [[0, 1000000, 999999], [1000000, 0, 999998], [999999, 999998, 0]])]
        ),
    )
    suite.add(
        "02_tiny",
        "small_quad_convex",
        format_input([(4, 5, [(0, 0), (2, 0), (2, 2), (0, 2)], [[0, 2, 10, 2], [2, 0, 2, 10], [10, 2, 0, 2], [2, 10, 2, 0]])]),
    )
    suite.add(
        "02_tiny",
        "small_quad_concave",
        format_input([(4, 50, [(0, 0), (10, 0), (2, 2), (0, 10)], [[0, 1, 10, 1], [1, 0, 1, 10], [10, 1, 0, 1], [1, 10, 1, 0]])]),
    )

    suite.add(
        "03_boundary",
        "c_min_n8",
        format_input([(8, 1, circle_points(8, 1000), uniform_matrix(8, 1))]),
    )
    suite.add(
        "03_boundary",
        "c_max_n8",
        format_input([(8, 1000000, circle_points(8, 1000), uniform_matrix(8, 1000000))]),
    )
    diamond_pts = [(1, 2), (0, 1), (2, 1), (1, 0)]
    diamond_mat = [[0, 1, 8, 3], [1, 0, 3, 9], [8, 3, 0, 2], [3, 9, 2, 0]]
    suite.add(
        "03_boundary",
        "crossover_below",
        format_input([(4, 10, diamond_pts, diamond_mat)]),
    )
    suite.add(
        "03_boundary",
        "crossover_exact",
        format_input([(4, 11, diamond_pts, diamond_mat)]),
    )
    suite.add(
        "03_boundary",
        "crossover_above",
        format_input([(4, 12, diamond_pts, diamond_mat)]),
    )
    suite.add(
        "03_boundary",
        "extreme_coords_n8",
        format_input(
            [
                (
                    8,
                    500000,
                    [(-1000, -1000), (-1000, 1000), (1000, 1000), (1000, -1000), (-999, 0), (0, 999), (999, 1), (1, -999)],
                    uniform_matrix(8, 1000000),
                )
            ]
        ),
    )

    hex_pts = antipodal_six(40)
    hex_mat = uniform_matrix(6, 1000)
    for pair_u, pair_v in ((0, 1), (2, 3), (4, 5)):
        hex_mat[pair_u][pair_v] = 1
        hex_mat[pair_v][pair_u] = 1
    suite.add("04_structured", "triple_concurrent_hex_low_c", format_input([(6, 10, hex_pts, hex_mat)]))
    suite.add("04_structured", "triple_concurrent_hex_mid_c", format_input([(6, 998, hex_pts, hex_mat)]))
    suite.add("04_structured", "triple_concurrent_hex_high_c", format_input([(6, 10000, hex_pts, hex_mat)]))

    oct_pts = antipodal_eight(40)
    oct_mat = uniform_matrix(8, 5000)
    for pair_u, pair_v in ((0, 1), (2, 3), (4, 5), (6, 7)):
        oct_mat[pair_u][pair_v] = 1
        oct_mat[pair_v][pair_u] = 1
    suite.add("04_structured", "triple_concurrent_oct_low_c", format_input([(8, 50, oct_pts, oct_mat)]))
    suite.add("04_structured", "triple_concurrent_oct_high_c", format_input([(8, 1000000, oct_pts, oct_mat)]))

    suite.add("04_structured", "convex_n8_equal_costs", format_input([(8, 77, circle_points(8, 800, 1), uniform_matrix(8, 777))]))
    sorted_mat = [[0 if r == c else (r + 1) * 10 + (c + 1) * 10 for c in range(8)] for r in range(8)]
    suite.add("04_structured", "sorted_costs_n8", format_input([(8, 15, circle_points(8, 1000, 2), sorted_mat)]))
    reversed_pts = list(reversed(circle_points(8, 1000, 0)))
    suite.add("04_structured", "reversed_circle_n8", format_input([(8, 15, reversed_pts, sorted_mat)]))

    near_collinear_pts = [(step * 250, step * 245 + step * step) for step in range(-3, 5)]
    assert general_position(near_collinear_pts)
    near_mat = [[0 if r == c else 100 + abs(r - c) * 37 for c in range(8)] for r in range(8)]
    suite.add("05_adversarial", "near_collinear_det1", format_input([(8, 1000, near_collinear_pts, near_mat)]))

    star_pts = [
        (0, 1000),
        (0, -1000),
        (1000, 1),
        (-1000, -1),
        (700, 700),
        (-701, -699),
        (701, -699),
        (-700, 700),
    ]
    assert general_position(star_pts)
    star_mat = uniform_matrix(8, 1000000)
    for row_idx in range(8):
        next_idx = (row_idx + 3) % 8
        star_mat[row_idx][next_idx] = 1
        star_mat[next_idx][row_idx] = 1
    suite.add("05_adversarial", "cheap_star_low_c", format_input([(8, 1, star_pts, star_mat)]))
    suite.add("05_adversarial", "cheap_star_mid_c", format_input([(8, 100000, star_pts, star_mat)]))
    suite.add("05_adversarial", "cheap_star_high_c", format_input([(8, 1000000, star_pts, star_mat)]))

    suite.add(
        "05_adversarial",
        "equal_all_max_n8",
        format_input([(8, 1000000, oct_pts, uniform_matrix(8, 1000000))]),
    )
    suite.add(
        "05_adversarial",
        "triple_bypass_edge_case",
        format_input([(6, 333, hex_pts, hex_mat)]),
    )

    def make_random_block(rng, per_seed):
        cases = [make_random_case(rng) for _ in range(per_seed)]
        return format_input(cases)

    suite.random_cases(make_random_block, seeds=32, per_seed=5)

    def make_exhaustive():
        items = []
        base_pts = [(1, 2), (0, 1), (2, 1), (1, 0)]
        base_mat = [[0, 1, 8, 3], [1, 0, 3, 9], [8, 3, 0, 2], [3, 9, 2, 0]]
        for perm_idx, perm in enumerate(itertools.permutations(range(4))):
            permuted_pts = [base_pts[idx] for idx in perm]
            permuted_mat = [[base_mat[row_i][col_i] for col_i in perm] for row_i in perm]
            items.append((f"diam_p{perm_idx:02d}", format_input([(4, 1, permuted_pts, permuted_mat)])))
        return items

    suite.exhaustive_cases(make_exhaustive)

    rng_max_in = random.Random(20268801)
    max_in_cases = [make_random_case(rng_max_in, fixed_n=8, force_max=True) for _ in range(600)]
    suite.add("08_max_input", "six_hundred_n8_max", format_input(max_in_cases))

    rng_max_out = random.Random(20268802)
    max_out_cases = [make_random_case(rng_max_out, fixed_n=8, force_max=True) for _ in range(620)]
    suite.add("09_max_output", "six_twenty_n8_max", format_input(max_out_cases))

    spaced_text = (
        "\n\n  4   1  \n\n"
        "  1   2\n"
        "0   1  \n"
        "  2 1\n"
        "1   0\n\n"
        "0   1  8   3\n"
        "  1 0  3 9\n"
        "8 3   0 2\n"
        "3   9 2   0\n\n"
        "3 500 0 0 1 0 0 1 0 10 20 10 0 30 20 30 0\n\n"
        "  0   0  \n"
    )
    suite.add("10_format", "blank_lines_and_spaces", spaced_text)
    suite.add("10_format", "single_line_case", "3 7 0 0 5 1 2 7 0 4 9 4 0 6 9 6 0 0 0\n")

    state_cases = [
        (8, 1000000, oct_pts, oct_mat),
        (3, 1, [(0, 0), (1, 0), (0, 1)], [[0, 1, 1], [1, 0, 1], [1, 1, 0]]),
        (6, 500, hex_pts, hex_mat),
        (4, 1, diamond_pts, diamond_mat),
        (4, 100, diamond_pts, diamond_mat),
        (8, 1, star_pts, star_mat),
        (3, 1000000, [(-1000, -1000), (1000, 1000), (1000, -1000)], [[0, 1000000, 1000000], [1000000, 0, 1000000], [1000000, 1000000, 0]]),
        (7, 42, circle_points(7, 900, 3), uniform_matrix(7, 50)),
    ]
    suite.add("11_state", "mixed_sizes_sequence", format_input(state_cases * 3))

    suite.add(
        "12_numeric",
        "max_sum_and_cross",
        format_input(
            [
                (
                    8,
                    1000000,
                    [(-1000, -1000), (1000, 1000), (-1000, 999), (1000, -999), (-999, 1000), (999, -1000), (-998, -999), (998, 999)],
                    uniform_matrix(8, 1000000),
                )
            ]
        ),
    )
    suite.add(
        "12_numeric",
        "tie_at_crossover",
        format_input(
            [
                (4, 11, [(1, 2), (0, 1), (2, 1), (1, 0)], [[0, 1, 8, 3], [1, 0, 3, 9], [8, 3, 0, 2], [3, 9, 2, 0]]),
                (4, 11, [(-1000, 1000), (-1000, -1000), (1000, 1000), (1000, -1000)], [[0, 1, 8, 3], [1, 0, 3, 9], [8, 3, 0, 2], [3, 9, 2, 0]]),
            ]
        ),
    )
    suite.add(
        "12_numeric",
        "all_negative_coords",
        format_input([(5, 1000000, [(-1000, -1000), (-900, -800), (-700, -950), (-600, -600), (-850, -500)], uniform_matrix(5, 1000000))]),
    )

    rng_long = random.Random(20269901)
    long_cases = []
    for idx in range(600):
        if idx % 3 == 0:
            long_cases.append((8, 1000000, circle_points(8, 1000, idx % 10), uniform_matrix(8, 1000000)))
        elif idx % 3 == 1:
            long_cases.append((8, rng_long.randint(1, 1000000), oct_pts, symmetric_matrix(8, rng_long, 1, 1000000)))
        else:
            long_cases.append(make_random_case(rng_long, fixed_n=8, force_max=True))
    suite.add("13_long_run", "six_hundred_mixed_hard_n8", format_input(long_cases))

    extreme_cases = []
    for idx in range(50):
        pts = oct_pts if idx % 3 == 0 else (star_pts if idx % 3 == 1 else near_collinear_pts)
        mat = uniform_matrix(8, 1000000)
        extreme_cases.append((8, 1000000, pts, mat))
    suite.add("14_extreme", "combined_maxima_n8", format_input(extreme_cases))

    envelope_text = (
        "\t04\t000001\t \r\n"
        " 001   002 \r\n"
        "000\t001\r\n"
        "002 001\r\n"
        "001 000\r\n"
        "000 001 008 003\r\n"
        "001 000 003 009\r\n"
        "008 003 000 002\r\n"
        "003 009 002 000\r\n"
        "\r\n"
        "00 00"
    )
    suite.add("15_envelope", "leading_zeros_tabs_crlf_eof", envelope_text, expected=oracle(envelope_text), raw=True)

    suite.skip(
        "16_recursion",
        "statement bounds 2 < N < 9 so recursion depth over remaining cities is at most 7",
    )
    suite.skip(
        "17_memory",
        "statement bounds 2 < N < 9 so the graph has at most 8 cities and 28 edges in static arrays",
    )
    suite.skip(
        "18_precision",
        "coordinates, costs, bridge constant C, and orientation products are exact bounded integers",
    )
    suite.skip(
        "19_collision",
        "dense 8-city cost matrix and 28-edge bitmask solver use no hash tables or keyed lookups",
    )

    greedy_trap_pts = [(0, 100), (-100, 0), (100, 0), (0, -100)]
    greedy_trap_mat = [
        [0, 100, 1, 1000],
        [100, 0, 1, 1],
        [1, 1, 0, 1000],
        [1000, 1, 1000, 0],
    ]
    suite.add("20_heuristic_trap", "cheap_crossing_trapped_by_high_c", format_input([(4, 500, greedy_trap_pts, greedy_trap_mat)]))
    suite.add("20_heuristic_trap", "avoid_crossing_worse_for_low_c", format_input([(4, 1, greedy_trap_pts, greedy_trap_mat)]))
    suite.add("20_heuristic_trap", "greedy_edge_forces_triple_crossing", format_input([(6, 2000, hex_pts, hex_mat)]))

    report = suite.write()
    print(
        f"generated {report['case_count']} cases, "
        f"max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B"
    )


if __name__ == "__main__":
    build_suite()
