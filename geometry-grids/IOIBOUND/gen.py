#!/usr/bin/env python3
import math
import random
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

sys.set_int_max_str_digits(0)

CODE = "IOIBOUND"
SAMPLE = "100 1\n60 50\n5\n70 40\n75 40\n80 40\n80 50\n70 60\n"
MAX_N = 500000
MAX_R = 30000
MAX_P = 20


def orient(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def convex_hull(points):
    points = sorted(set(points))
    if len(points) <= 2:
        return points
    lower = []
    for point in points:
        while len(lower) >= 2 and orient(lower[-2], lower[-1], point) <= 0:
            lower.pop()
        lower.append(point)
    upper = []
    for point in reversed(points):
        while len(upper) >= 2 and orient(upper[-2], upper[-1], point) <= 0:
            upper.pop()
        upper.append(point)
    return lower[:-1] + upper[:-1]


def normalize(poly):
    min_x = min(point[0] for point in poly)
    min_y = min(point[1] for point in poly)
    return [(x - min_x, y - min_y) for x, y in poly]


def convex_template(vertex_count, radius):
    points = []
    for index in range(vertex_count):
        angle = 2 * math.pi * index / vertex_count
        points.append((int(round(radius * math.cos(angle))),
                       int(round(radius * math.sin(angle)))))
    hull = normalize(convex_hull(points))
    assert len(hull) == vertex_count, (vertex_count, radius, hull)
    return hull


def cone_endpoints(directions):
    start_x, start_y = directions[0]
    for delta_x, delta_y in directions:
        if start_x * delta_y - start_y * delta_x < 0:
            start_x, start_y = delta_x, delta_y
    end_x, end_y = directions[0]
    for delta_x, delta_y in directions:
        if delta_x * end_y - delta_y * end_x < 0:
            end_x, end_y = delta_x, delta_y
    return (start_x, start_y), (end_x, end_y)


def ray_perimeter(farmer, direction, fence):
    farmer_x, farmer_y = farmer
    delta_x, delta_y = direction
    perimeter = 4 * fence
    candidates = []
    if delta_x > 0:
        candidates.append(Fraction(fence - farmer_x, delta_x))
    elif delta_x < 0:
        candidates.append(Fraction(farmer_x, -delta_x))
    if delta_y > 0:
        candidates.append(Fraction(fence - farmer_y, delta_y))
    elif delta_y < 0:
        candidates.append(Fraction(farmer_y, -delta_y))
    travel = min(candidates)
    hit_x = farmer_x + travel * delta_x
    hit_y = farmer_y + travel * delta_y
    if hit_y == 0:
        position = hit_x
    elif hit_x == fence:
        position = fence + hit_y
    elif hit_y == fence:
        position = 2 * fence + (fence - hit_x)
    else:
        position = 3 * fence + (fence - hit_y)
    return position % perimeter


def merge_count(intervals, perimeter):
    intervals.sort()
    covered = 0
    left = right = None
    for start, end in intervals:
        if left is None:
            left, right = start, end
        elif start <= right:
            right = max(right, end)
        else:
            covered += right - left
            left, right = start, end
    if left is not None:
        covered += right - left
    return perimeter - covered


def oracle(text):
    values = text.split()
    position = 0
    fence = int(values[position]); position += 1
    rock_count = int(values[position]); position += 1
    farmer = (int(values[position]), int(values[position + 1])); position += 2
    perimeter = 4 * fence
    intervals = []
    for _ in range(rock_count):
        vertex_count = int(values[position]); position += 1
        directions = []
        for _ in range(vertex_count):
            vertex_x = int(values[position]); vertex_y = int(values[position + 1]); position += 2
            directions.append((vertex_x - farmer[0], vertex_y - farmer[1]))
        start, end = cone_endpoints(directions)
        start_position = ray_perimeter(farmer, start, fence)
        end_position = ray_perimeter(farmer, end, fence)
        span = (end_position - start_position) % perimeter
        first_post = (start_position.numerator + start_position.denominator - 1) // start_position.denominator
        final_position = start_position + span
        last_post = final_position.numerator // final_position.denominator
        count = last_post - first_post + 1
        if count <= 0:
            continue
        begin = first_post % perimeter
        if begin + count <= perimeter:
            intervals.append((begin, begin + count))
        else:
            intervals.append((begin, perimeter))
            intervals.append((0, begin + count - perimeter))
    return f"{merge_count(intervals, perimeter)}\n"


def on_segment(a, b, point):
    return (min(a[0], b[0]) <= point[0] <= max(a[0], b[0]) and
            min(a[1], b[1]) <= point[1] <= max(a[1], b[1]))


def segments_intersect(a, b, c, d):
    first = orient(a, b, c)
    second = orient(a, b, d)
    third = orient(c, d, a)
    fourth = orient(c, d, b)
    if first == 0 and on_segment(a, b, c):
        return True
    if second == 0 and on_segment(a, b, d):
        return True
    if third == 0 and on_segment(c, d, a):
        return True
    if fourth == 0 and on_segment(c, d, b):
        return True
    return (first > 0) != (second > 0) and (third > 0) != (fourth > 0)


def point_in_convex(point, poly):
    sign = 0
    for index in range(len(poly)):
        value = orient(poly[index], poly[(index + 1) % len(poly)], point)
        if value != 0:
            if sign == 0:
                sign = 1 if value > 0 else -1
            elif (value > 0) != (sign > 0):
                return False
    return True


def segment_hits_polygon(a, b, poly):
    if point_in_convex(a, poly) or point_in_convex(b, poly):
        return True
    for index in range(len(poly)):
        if segments_intersect(a, b, poly[index], poly[(index + 1) % len(poly)]):
            return True
    return False


def boundary_point(index, fence):
    perimeter = 4 * fence
    index %= perimeter
    if index <= fence:
        return (index, 0)
    if index <= 2 * fence:
        return (fence, index - fence)
    if index <= 3 * fence:
        return (3 * fence - index, fence)
    return (0, 4 * fence - index)


def brute(text):
    values = text.split()
    position = 0
    fence = int(values[position]); position += 1
    rock_count = int(values[position]); position += 1
    farmer = (int(values[position]), int(values[position + 1])); position += 2
    rocks = []
    for _ in range(rock_count):
        vertex_count = int(values[position]); position += 1
        poly = []
        for _ in range(vertex_count):
            poly.append((int(values[position]), int(values[position + 1]))); position += 2
        rocks.append(poly)
    visible = 0
    for index in range(4 * fence):
        post = boundary_point(index, fence)
        if not any(segment_hits_polygon(farmer, post, poly) for poly in rocks):
            visible += 1
    return f"{visible}\n"


def field_case(fence, rocks, farmer):
    lines = [f"{fence} {len(rocks)}", f"{farmer[0]} {farmer[1]}"]
    for poly in rocks:
        lines.append(str(len(poly)))
        for x, y in poly:
            lines.append(f"{x} {y}")
    return "\n".join(lines) + "\n"


def grid_rocks(origin, columns, rock_count, template, spacing_x, spacing_y):
    rocks = []
    for index in range(rock_count):
        column = index % columns
        row = index // columns
        offset_x = origin[0] + column * spacing_x
        offset_y = origin[1] + row * spacing_y
        rocks.append([(x + offset_x, y + offset_y) for x, y in template])
    return rocks


def row_rocks(start, step_x, count, template, step_y=0):
    rocks = []
    for index in range(count):
        offset_x = start[0] + index * step_x
        offset_y = start[1] + (index % 2) * step_y
        rocks.append([(x + offset_x, y + offset_y) for x, y in template])
    return rocks


def random_field(rng, rock_count):
    shapes = []
    for _ in range(rock_count):
        vertex_count = rng.randint(3, 10)
        radius = rng.randint(4 * vertex_count, 8 * vertex_count)
        shapes.append(convex_template(vertex_count, radius))
    max_width = max(max(point[0] for point in shape) for shape in shapes)
    max_height = max(max(point[1] for point in shape) for shape in shapes)
    spacing_x = max_width + rng.randint(20, 60)
    spacing_y = max_height + rng.randint(20, 60)
    columns = 15
    rows = (rock_count + columns - 1) // columns
    origin = (rng.randint(40, 120), rng.randint(40, 120))
    fence = max(origin[0] + columns * spacing_x,
                origin[1] + rows * spacing_y) + rng.randint(200, 600)
    farmer = (origin[0] + rng.randint(max_width + 5, spacing_x - 5),
              origin[1] + rng.randint(max_height + 5, spacing_y - 5))
    rocks = []
    for index, shape in enumerate(shapes):
        column = index % columns
        row = index // columns
        offset_x = origin[0] + column * spacing_x
        offset_y = origin[1] + row * spacing_y
        rocks.append([(x + offset_x, y + offset_y) for x, y in shape])
    return field_case(fence, rocks, farmer)


def ring_field(fence, rock_count, template, ring_radius, farmer):
    width = max(point[0] for point in template)
    height = max(point[1] for point in template)
    rocks = []
    for index in range(rock_count):
        angle = 2 * math.pi * index / rock_count
        center_x = farmer[0] + int(round(ring_radius * math.cos(angle)))
        center_y = farmer[1] + int(round(ring_radius * math.sin(angle)))
        offset_x = center_x - width // 2
        offset_y = center_y - height // 2
        rocks.append([(x + offset_x, y + offset_y) for x, y in template])
    return field_case(fence, rocks, farmer)


def main():
    rng = random.Random(20030001)
    cases = []

    def put(cls, label, text, seed="", raw=False):
        cases.append((cls, label, text, seed, raw))

    put("01_sample", "sample", SAMPLE)

    put("02_tiny", "triangle_four",
        field_case(4, [[(1, 1), (2, 1), (1, 2)]], (3, 3)))
    put("02_tiny", "square_five",
        field_case(5, [[(1, 1), (2, 1), (2, 2), (1, 2)]], (4, 4)))
    put("02_tiny", "corner_triangle",
        field_case(4, [[(1, 2), (2, 2), (1, 3)]], (3, 1)))

    put("03_boundary", "min_fence",
        field_case(4, [[(1, 1), (3, 1), (1, 3)]], (3, 3)))
    put("03_boundary", "far_rock",
        field_case(MAX_N, [[(499998, 499998), (499999, 499998), (499998, 499999)]], (1, 1)))
    put("03_boundary", "far_farmer",
        field_case(MAX_N, [[(1, 1), (2, 1), (1, 2)]], (499999, 499999)))
    put("03_boundary", "mixed_corners",
        field_case(MAX_N, [[(1, 499998), (2, 499998), (1, 499997)]], (499999, 1)))

    triangle = convex_template(3, 20)
    square = convex_template(4, 20)
    pentagon = convex_template(5, 20)
    put("04_structured", "row_sorted",
        field_case(400, row_rocks((30, 200), 40, 8, triangle), (200, 40)))
    put("04_structured", "row_reverse",
        field_case(400, list(reversed(row_rocks((30, 200), 40, 8, triangle))), (200, 40)))
    put("04_structured", "all_equal",
        field_case(400, row_rocks((30, 200), 40, 8, square), (200, 40)))
    put("04_structured", "alternating",
        field_case(500, row_rocks((40, 250), 50, 8, pentagon, step_y=20), (250, 40)))
    put("04_structured", "clustered",
        field_case(300, row_rocks((100, 150), 8, 12, triangle), (250, 250)))

    put("05_adversarial", "ring_around_farmer",
        ring_field(MAX_N, 4000, convex_template(8, 30), 120000, (250000, 250000)))
    put("05_adversarial", "one_direction_nest",
        field_case(MAX_N,
                   [[(300000 + index * 10, 250000), (300000 + index * 10, 250002),
                     (300002 + index * 10, 250001)] for index in range(3000)],
                   (250000, 250000)))

    for seed in range(32):
        case_rng = random.Random(20260000 + seed * 7919)
        put("06_random", f"s{seed:02d}", random_field(case_rng, 200), seed=str(seed))

    fence = 5
    farmer = (2, 2)
    points = [(x, y) for x in range(1, 4) for y in range(1, 4)]
    exhaustive_texts = []
    for first in range(len(points)):
        for second in range(first + 1, len(points)):
            for third in range(second + 1, len(points)):
                triple = [points[first], points[second], points[third]]
                if orient(triple[0], triple[1], triple[2]) == 0:
                    continue
                poly = convex_hull(triple)
                if point_in_convex(farmer, poly):
                    continue
                text = field_case(fence, [poly], farmer)
                exhaustive_texts.append(text)
                put("07_exhaustive", f"tri_{first}_{second}_{third}", text)

    template_twenty = convex_template(20, 400)
    columns = math.isqrt(MAX_R)
    spacing = 2800
    origin = (1000, 1000)
    farmer_spread = (origin[0] + spacing // 2, origin[1] + spacing // 2)
    rocks_spread = grid_rocks(origin, columns, MAX_R, template_twenty, spacing, spacing)
    put("08_max_input", "spread_field",
        field_case(MAX_N, rocks_spread, farmer_spread))

    clustered = grid_rocks((1000, 1000), columns, MAX_R,
                           convex_template(3, 60), 150, 150)
    put("09_max_output", "clustered_corner",
        field_case(MAX_N, clustered, (250000, 250000)))

    put("10_format", "extra_spaces",
        "  50   1 \n 25  25 \n 3 \n 30 20 \n 40 20 \n 30 30 \n")
    put("10_format", "tabs",
        "50\t1\n25\t25\n3\n30\t20\n40\t20\n30\t30\n")
    put("10_format", "carriage_returns",
        "50 1\r\n25 25\r\n3\r\n30 20\r\n40 20\r\n30 30\r\n")
    put("10_format", "blank_lines",
        "\n\n50 1\n\n25 25\n\n3\n\n30 20\n40 20\n30 30\n\n")
    put("10_format", "trailing_spaces",
        "50 1   \n25 25   \n3   \n30 20   \n40 20   \n30 30   \n")

    repeated = row_rocks((50, 200), 40, 5, triangle)
    put("11_state", "same_five", field_case(400, repeated, (200, 50)))
    mixed = []
    for index in range(6):
        shape = triangle if index % 2 == 0 else square
        mixed.append([(x + 60 + index * 50, y + 200) for x, y in shape])
    put("11_state", "alternating_blocks", field_case(500, mixed, (250, 40)))
    blocks = []
    for index in range(9):
        shape = pentagon if index % 3 == 0 else triangle
        blocks.append([(x + 40 + index * 45, y + 180) for x, y in shape])
    put("11_state", "mixed_blocks", field_case(600, blocks, (300, 50)))

    put("12_numeric", "wide_cross",
        field_case(MAX_N, [[(499999, 499998), (499998, 499999), (499997, 499997)]], (1, 1)))
    put("12_numeric", "opposite_corner",
        field_case(MAX_N, [[(1, 2), (2, 1), (2, 2)]], (499999, 499999)))
    put("12_numeric", "aligned_axis",
        field_case(MAX_N, [[(250000, 400000), (250001, 400000), (250000, 400001)]],
                   (250000, 250001)))

    template_thirteen = convex_template(20, 350)
    put("13_long_run", "dense_grid",
        field_case(MAX_N,
                   grid_rocks((2000, 2000), columns, MAX_R, template_thirteen, 2750, 2750),
                   (2000 + 2750 // 2, 2000 + 2750 // 2)))

    template_extreme = convex_template(20, 380)
    put("14_extreme", "all_maxima",
        field_case(MAX_N,
                   grid_rocks((3000, 3000), columns, MAX_R, template_extreme, 2800, 2800),
                   (1, 1)))

    put("15_envelope", "no_trailing_newline",
        "50 1\n25 25\n3\n30 20\n40 20\n30 30", raw=True)
    put("15_envelope", "leading_zeros",
        "000050 000001\n000025 000025\n000003\n000030 000020\n000040 000020\n000030 000030\n")
    put("15_envelope", "huge_token",
        "0" * 20000 + "50 1\n25 25\n3\n30 20\n40 20\n30 30\n")
    put("15_envelope", "crlf_tabs_spaces",
        "50\t1  \r\n25\t25  \r\n3\t\r\n30 20  \r\n40 20  \r\n30 30  \r\n")
    put("15_envelope", "blank_only",
        "\n \n50 1\n \t \n25 25\n\n \n3\n\n30 20\n \n40 20\n\n30 30\n \n")

    template_memory = convex_template(20, 420)
    put("17_memory", "max_allocation",
        field_case(MAX_N,
                   grid_rocks((500, 500), columns, MAX_R, template_memory, 2850, 2850),
                   (499999, 499999)))

    prerequisites = {
        "16_recursion": "the solution runs iterative binary searches and an interval merge with no recursive call",
        "18_precision": "all geometry uses exact integer cross products and rational perimeter positions, never floating point",
        "19_collision": "the solution stores intervals in a sorted sequence and uses no hash container",
        "20_heuristic_trap": "both the cone endpoints and the interval union are exact, so no greedy or approximate choice exists",
    }

    assert oracle(SAMPLE) == "319\n"
    for text in exhaustive_texts:
        assert oracle(text) == brute(text), text

    expected = [(cls, label, text, seed, raw, oracle(text))
                for cls, label, text, seed, raw in cases]
    max_input = max(len(text.encode("utf-8")) for _, _, text, _, _, _ in expected)
    max_output = max(len(result.encode("utf-8")) for _, _, _, _, _, result in expected)
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=max_input, max_output_bytes=max_output)
    for cls, label, text, seed, raw, result in expected:
        suite.add(cls, label, text, seed=seed, expected=result, raw=raw)
    for cls, reason in prerequisites.items():
        suite.skip(cls, reason)
    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
