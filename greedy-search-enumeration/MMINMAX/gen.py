#!/usr/bin/env python3
import math
import random
import sys
from itertools import combinations, permutations
from pathlib import Path

ROOT = Path(__file__).resolve().parent
for candidate in ROOT.parents:
    tools_dir = candidate / "skills" / "spoj" / "tools"
    if (tools_dir / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(tools_dir))
        break
from spoj_hardcases import Suite

MAX_INPUT_BYTES = 300000
MAX_OUTPUT_BYTES = 120000


def orientation_value(first_x, first_y, second_x, second_y, third_x, third_y):
    return (second_x - first_x) * (third_y - first_y) - (second_y - first_y) * (third_x - first_x)


def point_on_segment(first_x, first_y, second_x, second_y, point_x, point_y):
    if orientation_value(first_x, first_y, second_x, second_y, point_x, point_y) != 0:
        return False
    return (min(first_x, second_x) <= point_x <= max(first_x, second_x)
            and min(first_y, second_y) <= point_y <= max(first_y, second_y))


def segments_intersect(first_x, first_y, second_x, second_y, third_x, third_y, fourth_x, fourth_y):
    first_side = orientation_value(first_x, first_y, second_x, second_y, third_x, third_y)
    second_side = orientation_value(first_x, first_y, second_x, second_y, fourth_x, fourth_y)
    third_side = orientation_value(third_x, third_y, fourth_x, fourth_y, first_x, first_y)
    fourth_side = orientation_value(third_x, third_y, fourth_x, fourth_y, second_x, second_y)
    if ((first_side > 0 > second_side) or (first_side < 0 < second_side)) and (
            (third_side > 0 > fourth_side) or (third_side < 0 < fourth_side)):
        return True
    if first_side == 0 and point_on_segment(first_x, first_y, second_x, second_y, third_x, third_y):
        return True
    if second_side == 0 and point_on_segment(first_x, first_y, second_x, second_y, fourth_x, fourth_y):
        return True
    if third_side == 0 and point_on_segment(third_x, third_y, fourth_x, fourth_y, first_x, first_y):
        return True
    if fourth_side == 0 and point_on_segment(third_x, third_y, fourth_x, fourth_y, second_x, second_y):
        return True
    return False


def point_inside_scaled(points, point_x, point_y, denominator):
    inside = False
    count = len(points)
    for index in range(count):
        start_x, start_y = points[index]
        end_x, end_y = points[(index + 1) % count]
        start_scaled_y = start_y * denominator
        end_scaled_y = end_y * denominator
        if (start_scaled_y > point_y) == (end_scaled_y > point_y):
            continue
        delta_y = end_scaled_y - start_scaled_y
        start_scaled_x = start_x * denominator
        end_scaled_x = end_x * denominator
        cross_x = start_scaled_x * delta_y + (point_y - start_scaled_y) * (end_scaled_x - start_scaled_x)
        target_x = point_x * delta_y
        if delta_y > 0:
            if cross_x > target_x:
                inside = not inside
        else:
            if cross_x < target_x:
                inside = not inside
    return inside


def vertices_are_neighbours(points, first, second):
    count = len(points)
    return (first + 1) % count == second or (second + 1) % count == first


def open_segment_inside(points, first, second):
    count = len(points)
    first_x, first_y = points[first]
    second_x, second_y = points[second]
    for other in range(count):
        if other == first or other == second:
            continue
        if point_on_segment(first_x, first_y, second_x, second_y,
                            points[other][0], points[other][1]):
            return False
    for edge_start in range(count):
        edge_end = (edge_start + 1) % count
        if edge_start in (first, second) or edge_end in (first, second):
            continue
        if segments_intersect(first_x, first_y, second_x, second_y,
                              points[edge_start][0], points[edge_start][1],
                              points[edge_end][0], points[edge_end][1]):
            return False
    return point_inside_scaled(points, first_x + second_x, first_y + second_y, 2)


def chord_is_legal(points, first, second):
    if vertices_are_neighbours(points, first, second):
        return True
    return open_segment_inside(points, first, second)


def triangle_inside(points, first, second, third):
    centre_x = points[first][0] + points[second][0] + points[third][0]
    centre_y = points[first][1] + points[second][1] + points[third][1]
    if not point_inside_scaled(points, centre_x, centre_y, 3):
        return False
    for left, right in ((first, second), (second, third), (third, first)):
        if vertices_are_neighbours(points, left, right):
            continue
        if not open_segment_inside(points, left, right):
            return False
    return True


def twice_area(points, first, second, third):
    first_x, first_y = points[first]
    second_x, second_y = points[second]
    third_x, third_y = points[third]
    return abs((second_x - first_x) * (third_y - first_y) - (second_y - first_y) * (third_x - first_x))


def minimax_by_enumeration(points):
    count = len(points)
    triangle_cache = {}
    best = [None]

    def triangle_ok(first, second, third):
        key = (first, second, third)
        if key not in triangle_cache:
            triangle_cache[key] = triangle_inside(points, first, second, third)
        return triangle_cache[key]

    def layouts(left, right):
        if right == left + 1:
            yield ()
            return
        for split in range(left + 1, right):
            if not triangle_ok(left, split, right):
                continue
            for left_layout in layouts(left, split):
                for right_layout in layouts(split, right):
                    yield left_layout + right_layout + ((left, split, right),)

    for layout in layouts(0, count - 1):
        worst = 0
        for first, second, third in layout:
            area = twice_area(points, first, second, third)
            if area > worst:
                worst = area
        if best[0] is None or worst < best[0]:
            best[0] = worst
    return best[0]


def minimax_by_feasibility(points):
    count = len(points)
    legal = [[False] * count for _ in range(count)]
    splits_for = [[None] * count for _ in range(count)]
    for first in range(count):
        for second in range(first + 1, count):
            if chord_is_legal(points, first, second):
                legal[first][second] = True
                legal[second][first] = True
    for left in range(count):
        for right in range(left + 2, count):
            if not legal[left][right]:
                continue
            splits_for[left][right] = [split for split in range(left + 1, right)
                                       if legal[left][split] and legal[split][right]]
    areas = {}
    candidates = set()
    for first in range(count):
        for second in range(first + 1, count):
            for third in range(second + 1, count):
                area = twice_area(points, first, second, third)
                areas[(first, second, third)] = area
                candidates.add(area)
    ordered = sorted(candidates)

    def feasible(limit):
        reachable = [[False] * count for _ in range(count)]
        for index in range(count - 1):
            reachable[index][index + 1] = True
        for span in range(2, count):
            for left in range(0, count - span):
                right = left + span
                choices = splits_for[left][right]
                if not choices:
                    continue
                for split in choices:
                    if not reachable[left][split] or not reachable[split][right]:
                        continue
                    if areas[(left, split, right)] > limit:
                        continue
                    reachable[left][right] = True
                    break
        return reachable[0][count - 1]

    low, high = 0, len(ordered) - 1
    while low < high:
        middle = (low + high) // 2
        if feasible(ordered[middle]):
            high = middle
        else:
            low = middle + 1
    return ordered[low]


CACHE = {}


def solve(points):
    key = tuple(points)
    if key in CACHE:
        return CACHE[key]
    if len(points) <= 7:
        answer = minimax_by_enumeration(points)
        assert answer == minimax_by_feasibility(points), points
    else:
        answer = minimax_by_feasibility(points)
    CACHE[key] = answer
    return answer


def format_answer(doubled_area):
    return f"{doubled_area // 2}.{5 if doubled_area % 2 else 0}"


def oracle(text):
    tokens = [int(value) for value in text.split()]
    position = 0
    scenario_count = tokens[position]
    position += 1
    answers = []
    for _ in range(scenario_count):
        vertex_count = tokens[position]
        position += 1
        points = []
        for _ in range(vertex_count):
            points.append((tokens[position], tokens[position + 1]))
            position += 2
        answers.append(format_answer(solve(points)))
    return "\n".join(answers) + "\n"


SAMPLE = """1
6
7 0
6 2
9 5
3 5
0 3
1 1
"""
SAMPLE_OUT = """9.0
"""

CONCAVE_FIVE = [(6, 5), (0, 7), (1, 5), (2, 6), (0, 2)]
CONCAVE_SIX = [(6, 0), (0, 3), (5, 4), (4, 4), (0, 5), (6, 4)]
CONCAVE_BIG = [(8072, 6281), (8240, 7480), (7662, 7098), (8871, 10000), (2968, 8039), (10000, 4810)]
FLAT_QUAD = [(0, 3), (1, 0), (2, 0), (3, 0)]

assert oracle(SAMPLE) == SAMPLE_OUT
assert format_answer(solve([(0, 0), (4, 0), (0, 4)])) == "8.0"
assert format_answer(solve([(0, 0), (10, 0), (10, 10), (0, 10)])) == "50.0"
assert format_answer(solve(CONCAVE_FIVE)) == "9.0"
assert format_answer(solve(FLAT_QUAD)) == "1.5"
assert format_answer(solve([(0, 0), (9999, 0), (0, 9999)])) == "49990000.5"
assert format_answer(solve([(0, 0), (10000, 0), (0, 10000)])) == "50000000.0"


def polygon_input(polygons):
    lines = [str(len(polygons))]
    for points in polygons:
        lines.append(str(len(points)))
        for x_coord, y_coord in points:
            lines.append(f"{x_coord} {y_coord}")
    return "\n".join(lines) + "\n"


def is_simple_polygon(points):
    count = len(points)
    if count < 3 or len(set(points)) != count:
        return False
    area_sum = 0
    for index in range(count):
        first_x, first_y = points[index]
        second_x, second_y = points[(index + 1) % count]
        area_sum += first_x * second_y - second_x * first_y
        if (first_x, first_y) == (second_x, second_y):
            return False
    if area_sum == 0:
        return False
    for first in range(count):
        first_x, first_y = points[first]
        second_x, second_y = points[(first + 1) % count]
        for second in range(first + 1, count):
            if (first + 1) % count == second or (second + 1) % count == first:
                continue
            if segments_intersect(first_x, first_y, second_x, second_y,
                                  points[second][0], points[second][1],
                                  points[(second + 1) % count][0],
                                  points[(second + 1) % count][1]):
                return False
    return True


def angular_polygon(rng, count, low=0, high=10000, radial_low=0.22, radial_high=0.46):
    centre = (low + high) // 2
    span = (high - low) // 2
    for _ in range(400):
        angles = sorted(rng.uniform(0.0, 2.0 * math.pi) for _ in range(count))
        points = []
        for angle in angles:
            radius = rng.uniform(radial_low, radial_high) * span
            x_coord = int(round(centre + radius * math.cos(angle)))
            y_coord = int(round(centre + radius * math.sin(angle)))
            points.append((max(low, min(high, x_coord)), max(low, min(high, y_coord))))
        if is_simple_polygon(points):
            return points
    raise RuntimeError("could not build an angular polygon")


def convex_polygon(rng, count, low=0, high=10000):
    centre = (low + high) / 2.0
    radius = (high - low) * 0.46
    for _ in range(200):
        offset = rng.uniform(0.0, 2.0 * math.pi)
        points = [(int(round(centre + radius * math.cos(offset + 2.0 * math.pi * index / count))),
                   int(round(centre + radius * math.sin(offset + 2.0 * math.pi * index / count))))
                  for index in range(count)]
        if len(set(points)) == count and is_simple_polygon(points):
            return points
    raise RuntimeError("could not build a convex polygon")


def comb_polygon(teeth, width=10000, height=10000, valley=2000):
    period = width // teeth
    notch_width = period // 2
    points = [(0, 0), (width, 0), (width, height)]
    for index in range(teeth - 1, -1, -1):
        left_x = index * period + period // 4
        right_x = left_x + notch_width
        points.append((right_x, height))
        points.append((right_x, valley))
        points.append((left_x, valley))
        points.append((left_x, height))
    points.append((0, height))
    return points


def deep_notch_polygon():
    return [(0, 0), (10000, 0), (10000, 10000), (5100, 10000), (5100, 100),
            (4900, 100), (4900, 10000), (0, 10000)]


def rectangle_chain_polygon(columns, cell_width, height):
    points = []
    for column in range(columns + 1):
        points.append((column * cell_width, 0))
    for column in range(columns, -1, -1):
        points.append((column * cell_width, height))
    return points


def serpentine_polygon(teeth, width=10000, height=10000, low=2000, high=8000):
    period = width // teeth
    points = [(0, 0)]
    for index in range(teeth):
        left = index * period
        points.append((left + period // 2, low))
        points.append((left + period, 0))
    points.append((width, height))
    for index in range(teeth - 1, -1, -1):
        left = index * period
        points.append((left + period // 2, high))
        points.append((left, height))
    return points


def zigzag_polygon(teeth, width=10000, height=10000, valley=2000):
    period = width // teeth
    points = [(0, 0), (width, 0), (width, height)]
    for index in range(teeth, 0, -1):
        left = (index - 1) * period
        points.append((left + period // 2, valley))
        points.append((left, height))
    return points


def star_polygon(spikes, low_radius, high_radius, low=0, high=10000):
    centre = (low + high) / 2.0
    points = []
    for index in range(spikes * 2):
        angle = math.pi * index / spikes
        radius = high_radius if index % 2 == 0 else low_radius
        points.append((int(round(centre + radius * math.cos(angle))),
                       int(round(centre + radius * math.sin(angle)))))
    return points


def repeat_polygon(points, copies):
    return [points for _ in range(copies)]


def packed_scenarios(polygons, target_bytes):
    scenario_texts = []
    total_bytes = 0
    index = 0
    while total_bytes < target_bytes:
        points = polygons[index % len(polygons)]
        index += 1
        block = [str(len(points))]
        for x_coord, y_coord in points:
            block.append(f"{x_coord} {y_coord}")
        chunk = "\n".join(block) + "\n"
        total_bytes += len(chunk)
        scenario_texts.append(chunk)
    return str(len(scenario_texts)) + "\n" + "".join(scenario_texts)


def cyclic_orders(items):
    first = items[0]
    rest = items[1:]
    seen = set()
    for permutation in permutations(rest):
        order = (first,) + permutation
        reverse = (first,) + tuple(reversed(permutation))
        canonical = min(order, reverse)
        if canonical in seen:
            continue
        seen.add(canonical)
        yield list(order)


def exhaustive_blocks():
    lattice = [(x_coord, y_coord) for x_coord in range(3) for y_coord in range(3)]
    triangles = []
    for first, second, third in combinations(lattice, 3):
        candidate = [first, second, third]
        if twice_area(candidate, 0, 1, 2) != 0:
            triangles.append(candidate)
    quadrangles = []
    for four in combinations(lattice, 4):
        for order in cyclic_orders(list(four)):
            if is_simple_polygon(order):
                quadrangles.append(order)
    pentagons = []
    for five in combinations(lattice, 5):
        for order in cyclic_orders(list(five)):
            if is_simple_polygon(order):
                pentagons.append(order)
    groups = (("tri", triangles), ("quad", quadrangles), ("pent", pentagons))
    chunk_size = 80
    for prefix, polygons in groups:
        for start in range(0, len(polygons), chunk_size):
            yield (f"{prefix}_{start // chunk_size:02d}",
                   polygon_input(polygons[start:start + chunk_size]))


def random_polygon(rng, count, small):
    if small:
        return angular_polygon(rng, count, low=0, high=60, radial_low=0.30, radial_high=0.70)
    if rng.random() < 0.25:
        return convex_polygon(rng, count)
    return angular_polygon(rng, count)


def random_block(rng, per_seed):
    polygons = []
    for _ in range(per_seed):
        vertex_count = rng.randint(3, 8)
        polygons.append(random_polygon(rng, vertex_count, rng.random() < 0.4))
    return polygon_input(polygons)


def heuristic_trap_polygon():
    return [(0, 0), (10, 0), (10, 2), (8, 5), (10, 8), (10, 10), (0, 10), (-2, 5)]


def build():
    rng = random.Random(20261207)
    suite = Suite("MMINMAX", oracle, ROOT, level=2,
                  max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES)
    suite.sample(SAMPLE)

    tiny = [
        [(0, 0), (1, 0), (0, 1)],
        [(0, 0), (0, 1), (1, 0)],
        [(0, 0), (1, 1), (2, 0)],
        [(0, 0), (2, 0), (2, 2), (0, 2)],
        [(1, 1), (2, 1), (2, 2), (1, 2)],
        [(0, 0), (4, 0), (2, 1), (0, 4)],
        FLAT_QUAD,
        list(reversed(FLAT_QUAD)),
        [(0, 0), (3, 0), (3, 3), (0, 3)],
        [(10000, 10000), (0, 10000), (0, 0)],
    ]
    suite.add_many("02_tiny", [polygon_input([polygon]) for polygon in tiny])

    boundary = [
        [(0, 0), (10000, 0), (0, 10000)],
        [(0, 0), (9999, 0), (0, 9999)],
        [(0, 0), (10000, 0), (10000, 10000), (0, 10000)],
        [(0, 0), (10000, 1000), (10000, 10000), (1000, 10000)],
        [(10000, 10000), (0, 10000), (0, 0), (10000, 0)],
        convex_polygon(random.Random(31), 49),
        comb_polygon(10),
        [(0, 0), (10000, 0), (5000, 1)],
        [(0, 0), (10000, 0), (10000, 9999)],
        [(0, 0), (5000, 0), (10000, 0), (10000, 10000), (0, 10000)],
        [(0, 0), (10000, 0), (10000, 5000), (10000, 10000), (0, 10000)],
    ]
    suite.add_many("03_boundary", [polygon_input([polygon]) for polygon in boundary])

    structured = [
        convex_polygon(random.Random(41), 12),
        list(reversed(convex_polygon(random.Random(41), 12))),
        angular_polygon(random.Random(42), 10, radial_low=0.12, radial_high=0.46),
        angular_polygon(random.Random(43), 10, radial_low=0.40, radial_high=0.46),
        comb_polygon(7),
        rectangle_chain_polygon(6, 1600, 1200),
        rectangle_chain_polygon(10, 900, 300),
        angular_polygon(random.Random(44), 30, radial_low=0.20, radial_high=0.23),
        angular_polygon(random.Random(45), 12, low=0, high=1200),
        serpentine_polygon(3),
        zigzag_polygon(6),
        star_polygon(8, 2500, 4600),
    ]
    suite.add_many("04_structured", [polygon_input([polygon]) for polygon in structured])

    adversarial_shapes = [
        CONCAVE_FIVE,
        CONCAVE_SIX,
        CONCAVE_BIG,
        deep_notch_polygon(),
        comb_polygon(11, valley=1500),
        angular_polygon(random.Random(51), 49, radial_low=0.08, radial_high=0.46),
        angular_polygon(random.Random(52), 49, radial_low=0.08, radial_high=0.46),
        angular_polygon(random.Random(53), 12, radial_low=0.05, radial_high=0.46),
        comb_polygon(4, valley=800),
        deep_notch_polygon()[::-1],
        serpentine_polygon(4),
        star_polygon(12, 1200, 4600),
    ]
    suite.add_many("05_adversarial", [polygon_input([polygon]) for polygon in adversarial_shapes])

    suite.random_cases(random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(exhaustive_blocks)

    max_fillers = [
        convex_polygon(random.Random(61), 49),
        convex_polygon(random.Random(62), 49),
        [(0, 0), (10000, 0), (0, 10000)],
        convex_polygon(random.Random(63), 49),
    ]
    suite.add("08_max_input", "packed",
              packed_scenarios(max_fillers + adversarial_shapes[:1], MAX_INPUT_BYTES))

    max_area_triangle = [(0, 0), (10000, 0), (0, 10000)]
    suite.add("09_max_output", "lines", polygon_input([max_area_triangle] * 11000))

    suite.add_many("10_format", [
        "2\r\n6\r\n7 0\r\n6 2\r\n9 5\r\n3 5\r\n0 3\r\n1 1\r\n3\r\n0 0\r\n4 0\r\n0 4\r\n",
        "2\n\n  6\n 7  0\n6\t2\n9 5\n3 5\n0 3\n1 1\n\n3\n0 0\n4 0\n0 4\n",
        "1\n5\n6 5\n0 7\n1 5\n2 6\n0 2\n\n",
        "3\n3\n0 0\n10 0\n0 10\n4\n0 0\n10 0\n10 10\n0 10\n5\n6 5\n0 7\n1 5\n2 6\n0 2\n",
        "2\n3\n0 0\n10 0\n0 10\n3\n0000000000 000\n0000010 000\n0000 0000010\n",
    ])

    suite.add_many("11_state", [
        polygon_input(repeat_polygon(CONCAVE_SIX, 30)),
        polygon_input(repeat_polygon(CONCAVE_FIVE, 15) + repeat_polygon(CONCAVE_SIX, 15)),
        polygon_input(repeat_polygon(CONCAVE_BIG, 20) + repeat_polygon([(0, 0), (1, 0), (0, 1)], 20)),
        polygon_input(repeat_polygon(convex_polygon(random.Random(71), 9), 12)
                      + repeat_polygon(CONCAVE_FIVE, 12)),
        polygon_input(repeat_polygon(CONCAVE_SIX, 100)),
    ])

    suite.add_many("12_numeric", [
        polygon_input([[(0, 0), (10000, 0), (0, 10000)],
                       [(0, 0), (9999, 0), (0, 9999)],
                       [(0, 0), (10000, 0), (10000, 10000), (0, 10000)]]),
        polygon_input([[(10000, 0), (0, 10000), (0, 0)],
                       [(10000, 10000), (0, 0), (0, 10000)],
                       [(1, 0), (0, 1), (0, 0)]]),
        polygon_input([comb_polygon(11, height=10000, valley=9999)]),
        polygon_input(repeat_polygon([(0, 0), (10000, 0), (10000, 10000), (0, 10000)], 10)
                      + repeat_polygon([(0, 0), (9999, 0), (0, 9999)], 10)),
        polygon_input([[(0, 0), (9999, 0), (0, 9999)],
                       [(0, 0), (1, 0), (0, 1)],
                       [(9999, 0), (0, 9999), (0, 0)],
                       [(0, 0), (9999, 1), (0, 9999)]]),
    ])

    suite.add("13_long_run", "repeat", polygon_input(max_fillers[:1] * 20
                                                    + adversarial_shapes[5:7] * 20))

    suite.add("14_extreme", "combined", polygon_input(
        repeat_polygon(adversarial_shapes[5], 30) + repeat_polygon(adversarial_shapes[6], 30)))

    suite.add("15_envelope", "crlf_tabs",
              "2\r\n5\r\n6 5\r\n0 7\r\n1 5\r\n2 6\r\n0 2\r\n3\r\n0 0\r\n\t4 0\r\n0 4\r\n")
    envelope_no_newline = "1\n6\n7 0\n6 2\n9 5\n3 5\n0 3\n1 1"
    suite.add("15_envelope", "no_final_newline", envelope_no_newline, raw=True,
              expected=oracle(envelope_no_newline))

    suite.skip("16_recursion",
               "the interval DP is iterative over span length, so no recursion depth exists")
    suite.add("17_memory", "broad", polygon_input(repeat_polygon(max_fillers[0], 400)))
    suite.add("18_precision", "half_areas", polygon_input([
        [(0, 0), (1, 0), (0, 1)],
        [(0, 0), (3, 0), (0, 3)],
        [(0, 0), (9999, 0), (0, 9999)],
        [(0, 0), (7, 0), (0, 7)],
        [(0, 0), (4, 0), (1, 3), (0, 3)],
    ]))
    suite.skip("19_collision",
               "the program keeps integer tables and no hash container, so key collisions cannot occur")
    suite.add("20_heuristic_trap", "greedy", polygon_input([heuristic_trap_polygon()]))

    report = suite.write()
    class_count = len(set(case["class"] for case in report["cases"]))
    print(f"{report['case_count']} cases across {class_count} classes, "
          f"max input {report['max_input_bytes']} bytes, "
          f"max output {report['max_output_bytes']} bytes, "
          f"seeds {report['random_seed_count']}")


build()
