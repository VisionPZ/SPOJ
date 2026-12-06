#!/usr/bin/env python3
import math
import random
import sys
from itertools import combinations, permutations
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

CACHE = {}


def cross_value(ax, ay, bx, by, cx, cy):
    return (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)


def point_on_segment(ax, ay, bx, by, px, py):
    if cross_value(ax, ay, bx, by, px, py) != 0:
        return False
    return min(ax, bx) <= px <= max(ax, bx) and min(ay, by) <= py <= max(ay, by)


def segments_intersect(ax, ay, bx, by, cx, cy, dx, dy):
    first_side = cross_value(ax, ay, bx, by, cx, cy)
    second_side = cross_value(ax, ay, bx, by, dx, dy)
    third_side = cross_value(cx, cy, dx, dy, ax, ay)
    fourth_side = cross_value(cx, cy, dx, dy, bx, by)
    if ((first_side > 0 and second_side < 0) or (first_side < 0 and second_side > 0)) and (
        (third_side > 0 and fourth_side < 0) or (third_side < 0 and fourth_side > 0)
    ):
        return True
    if first_side == 0 and point_on_segment(ax, ay, bx, by, cx, cy):
        return True
    if second_side == 0 and point_on_segment(ax, ay, bx, by, dx, dy):
        return True
    if third_side == 0 and point_on_segment(cx, cy, dx, dy, ax, ay):
        return True
    if fourth_side == 0 and point_on_segment(cx, cy, dx, dy, bx, by):
        return True
    return False


def point_inside_rational(points, px_num, py_num, denominator):
    inside = False
    count = len(points)
    for index in range(count):
        x1, y1 = points[index]
        x2, y2 = points[(index + 1) % count]
        y1d = y1 * denominator
        y2d = y2 * denominator
        if (y1d > py_num) != (y2d > py_num):
            delta_y = y2d - y1d
            x1d = x1 * denominator
            x2d = x2 * denominator
            cross_x = x1d * delta_y + (py_num - y1d) * (x2d - x1d)
            target_x = px_num * delta_y
            if delta_y > 0:
                if cross_x > target_x:
                    inside = not inside
            else:
                if cross_x < target_x:
                    inside = not inside
    return inside


def adjacent_vertices(points, first, second):
    count = len(points)
    return (first + 1) % count == second or (second + 1) % count == first


def edge_inside(points, first, second):
    count = len(points)
    first_x, first_y = points[first]
    second_x, second_y = points[second]
    for vertex in range(count):
        if vertex == first or vertex == second:
            continue
        if point_on_segment(first_x, first_y, second_x, second_y,
                            points[vertex][0], points[vertex][1]):
            return False
    for edge_start in range(count):
        edge_end = (edge_start + 1) % count
        if edge_start in (first, second) or edge_end in (first, second):
            continue
        if segments_intersect(first_x, first_y, second_x, second_y,
                              points[edge_start][0], points[edge_start][1],
                              points[edge_end][0], points[edge_end][1]):
            return False
    return point_inside_rational(points, first_x + second_x, first_y + second_y, 2)


def chord_valid(points, first, second):
    if adjacent_vertices(points, first, second):
        return True
    return edge_inside(points, first, second)


def twice_area(points, first, second, third):
    x1, y1 = points[first]
    x2, y2 = points[second]
    x3, y3 = points[third]
    return abs((x2 - x1) * (y3 - y1) - (y2 - y1) * (x3 - x1))


def triangle_inside(points, first, second, third):
    centroid_x = points[first][0] + points[second][0] + points[third][0]
    centroid_y = points[first][1] + points[second][1] + points[third][1]
    if not point_inside_rational(points, centroid_x, centroid_y, 3):
        return False
    for a, b in ((first, second), (second, third), (third, first)):
        if adjacent_vertices(points, a, b):
            continue
        if not edge_inside(points, a, b):
            return False
    return True


def minimax_exhaustive(points):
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


def minimax_feasibility(points):
    count = len(points)
    valid = [[False] * count for _ in range(count)]
    for first in range(count):
        for second in range(first + 1, count):
            ok = chord_valid(points, first, second)
            valid[first][second] = ok
            valid[second][first] = ok
    candidates = sorted({
        twice_area(points, first, second, third)
        for first in range(count)
        for second in range(first + 1, count)
        for third in range(second + 1, count)
    })

    def feasible(limit):
        can = [[False] * count for _ in range(count)]
        for index in range(count - 1):
            can[index][index + 1] = True
        for span in range(2, count):
            for left in range(0, count - span):
                right = left + span
                if not valid[left][right]:
                    continue
                for split in range(left + 1, right):
                    if not valid[left][split] or not valid[split][right]:
                        continue
                    if not can[left][split] or not can[split][right]:
                        continue
                    if twice_area(points, left, split, right) > limit:
                        continue
                    can[left][right] = True
                    break
        return can[0][count - 1]

    low, high = 0, len(candidates) - 1
    while low < high:
        middle = (low + high) // 2
        if feasible(candidates[middle]):
            high = middle
        else:
            low = middle + 1
    return candidates[low]


def solve(points):
    key = tuple(points)
    if key in CACHE:
        return CACHE[key]
    if len(points) <= 11:
        answer = minimax_exhaustive(points)
        assert answer == minimax_feasibility(points), (points, answer, minimax_feasibility(points))
    else:
        answer = minimax_feasibility(points)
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

assert oracle(SAMPLE) == SAMPLE_OUT
assert format_answer(solve([(0, 0), (4, 0), (0, 4)])) == "8.0"
assert format_answer(solve([(0, 0), (10, 0), (10, 10), (0, 10)])) == "50.0"
assert format_answer(solve(CONCAVE_FIVE)) == "9.0"
assert format_answer(solve([(0, 0), (9999, 0), (0, 9999)])) == "49990000.5"


def polygon_input(polygons):
    lines = [str(len(polygons))]
    for points in polygons:
        lines.append(str(len(points)))
        for x_coord, y_coord in points:
            lines.append(f"{x_coord} {y_coord}")
    return "\n".join(lines) + "\n"


def is_simple(points):
    count = len(points)
    if count < 3 or len(set(points)) != count:
        return False
    area_sum = 0
    for index in range(count):
        x1, y1 = points[index]
        x2, y2 = points[(index + 1) % count]
        area_sum += x1 * y2 - x2 * y1
    if area_sum == 0:
        return False
    for first in range(count):
        first_x, first_y = points[first]
        second_x, second_y = points[(first + 1) % count]
        if (first_x, first_y) == (second_x, second_y):
            return False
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
    center = (low + high) // 2
    span = (high - low) // 2
    for _ in range(400):
        angles = sorted(rng.uniform(0.0, 2.0 * math.pi) for _ in range(count))
        points = []
        for angle in angles:
            radius = rng.uniform(radial_low, radial_high) * span
            x_coord = int(round(center + radius * math.cos(angle)))
            y_coord = int(round(center + radius * math.sin(angle)))
            points.append((max(low, min(high, x_coord)), max(low, min(high, y_coord))))
        if is_simple(points):
            return points
    raise RuntimeError("could not build an angular polygon")


def convex_polygon(rng, count, low=0, high=10000):
    center = (low + high) / 2.0
    radius = (high - low) * 0.46
    for _ in range(200):
        offset = rng.uniform(0.0, 2.0 * math.pi)
        points = []
        for index in range(count):
            angle = offset + 2.0 * math.pi * index / count
            points.append((int(round(center + radius * math.cos(angle))),
                           int(round(center + radius * math.sin(angle)))))
        if len(set(points)) == count and is_convex(points):
            return points
    raise RuntimeError("could not build a convex polygon")


def is_convex(points):
    count = len(points)
    sign = 0
    for index in range(count):
        ax, ay = points[index]
        bx, by = points[(index + 1) % count]
        cx, cy = points[(index + 2) % count]
        value = cross_value(ax, ay, bx, by, cx, cy)
        if value == 0:
            continue
        current = 1 if value > 0 else -1
        if sign == 0:
            sign = current
        elif sign != current:
            return False
    return True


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


RECTANGLE_CHAIN = rectangle_chain_polygon(6, 1600, 1200)
assert format_answer(solve(RECTANGLE_CHAIN)) == "960000.0"


def random_polygon(rng, count, small=False):
    if small:
        return angular_polygon(rng, count, low=0, high=50, radial_low=0.3, radial_high=0.7)
    if rng.random() < 0.25:
        return convex_polygon(rng, count)
    return angular_polygon(rng, count)


def random_block(rng, per_seed):
    polygons = []
    for _ in range(per_seed):
        vertex_count = rng.randint(3, 9)
        polygons.append(random_polygon(rng, vertex_count, small=rng.random() < 0.4))
    return polygon_input(polygons)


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
    grid = [(x_coord, y_coord) for x_coord in range(3) for y_coord in range(3)]
    triangles = []
    for first, second, third in combinations(grid, 3):
        if twice_area([first, second, third], 0, 1, 2) == 0:
            continue
        triangles.append([first, second, third])
    quadrangles = []
    for four in combinations(grid, 4):
        for order in cyclic_orders(list(four)):
            if is_simple(order):
                quadrangles.append(order)
    pentagons = []
    for five in combinations(grid, 5):
        for order in cyclic_orders(list(five)):
            if is_simple(order):
                pentagons.append(order)
    groups = (("tri", triangles), ("quad", quadrangles), ("pent", pentagons))
    chunk_size = 60
    for prefix, polygons in groups:
        for start in range(0, len(polygons), chunk_size):
            yield (f"{prefix}_{start // chunk_size:02d}",
                   polygon_input(polygons[start:start + chunk_size]))


def build():
    rng = random.Random(20261203)
    suite = Suite("MMINMAX", oracle, ROOT)
    suite.sample(SAMPLE)

    tiny = [
        [(0, 0), (1, 0), (0, 1)],
        [(0, 0), (0, 1), (1, 0)],
        [(0, 0), (1, 1), (2, 0)],
        [(0, 0), (2, 0), (2, 2), (0, 2)],
        [(1, 1), (2, 1), (2, 2), (1, 2)],
        [(0, 0), (4, 0), (2, 1), (0, 4)],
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
    ]
    suite.add_many("04_structured", [polygon_input([polygon]) for polygon in structured])

    adversarial = [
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
    ]
    suite.add_many("05_adversarial", [polygon_input([polygon]) for polygon in adversarial])

    suite.random_cases(random_block, seeds=16, per_seed=50)
    suite.exhaustive_cases(exhaustive_blocks)

    max_shapes = [
        convex_polygon(random.Random(61), 49),
        angular_polygon(random.Random(62), 49),
        comb_polygon(11, valley=2500),
        angular_polygon(random.Random(63), 49, low=0, high=10000, radial_low=0.30, radial_high=0.46),
    ]
    suite.add("08_max_input", "vertices", polygon_input(max_shapes * 50))

    max_triangle = [(0, 0), (10000, 0), (0, 10000)]
    suite.add("09_max_output", "lines", polygon_input([max_triangle] * 20000))

    suite.add_many("10_format", [
        "2\r\n6\r\n7 0\r\n6 2\r\n9 5\r\n3 5\r\n0 3\r\n1 1\r\n3\r\n0 0\r\n4 0\r\n0 4\r\n",
        "2\n\n  6\n 7  0\n6\t2\n9 5\n3 5\n0 3\n1 1\n\n3\n0 0\n4 0\n0 4\n",
        "1\n5\n6 5\n0 7\n1 5\n2 6\n0 2\n\n",
        "3\n3\n0 0\n10 0\n0 10\n4\n0 0\n10 0\n10 10\n0 10\n5\n6 5\n0 7\n1 5\n2 6\n0 2\n",
    ])

    suite.add_many("11_state", [
        polygon_input([CONCAVE_SIX] * 30),
        polygon_input([CONCAVE_FIVE, CONCAVE_SIX] * 15),
        polygon_input([polygon for _ in range(20)
                       for polygon in (CONCAVE_BIG, [(0, 0), (1, 0), (0, 1)])]),
        polygon_input([convex_polygon(random.Random(71), 9), CONCAVE_FIVE] * 12),
    ])

    suite.add_many("12_numeric", [
        polygon_input([[(0, 0), (10000, 0), (0, 10000)],
                       [(0, 0), (9999, 0), (0, 9999)],
                       [(0, 0), (10000, 0), (10000, 10000), (0, 10000)]]),
        polygon_input([[(10000, 0), (0, 10000), (0, 0)],
                       [(10000, 10000), (0, 0), (0, 10000)],
                       [(1, 0), (0, 1), (0, 0)]]),
        polygon_input([comb_polygon(11, height=10000, valley=9999)]),
        polygon_input([[(0, 0), (10000, 0), (10000, 10000), (0, 10000)]] * 10 +
                      [[(0, 0), (9999, 0), (0, 9999)]] * 10),
    ])

    report = suite.write()
    class_count = len(set(case["class"] for case in report["cases"]))
    print(f"{report['case_count']} cases across {class_count} classes")


build()
