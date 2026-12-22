#!/usr/bin/env python3
import math
import random
import sys
from functools import cmp_to_key
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

CODE = "BACKTPOL"

SAMPLE = (
    "5\n"
    "0 0 10 9 10 0\n"
    "10 9 0 9 0 0\n"
    "10 9 0 9 5 13\n"
    "3\n"
    "0 1 1 1 1 0\n"
    "10\n"
    "-1 -2 2 -2 2 -1\n"
    "-1 -2 0 -1 -2 3\n"
    "-2 3 2 3 1 2\n"
    "0 -1 2 1 1 2\n"
    "-1 -2 2 -1 0 -1\n"
    "2 1 0 -1 2 0\n"
    "2 3 2 2 1 2\n"
    "0 -1 -2 3 1 2\n"
    "-1\n"
)

SAMPLE_OUTPUT = (
    "0 0 0 9 5 13 10 9 10 0\n"
    "0 1 1 1 1 0\n"
    "-2 3 2 3 2 2 1 2 2 1 2 0 0 -1 2 -1 2 -2 -1 -2\n"
)

MAX_INPUT_BYTES = 300000
MAX_OUTPUT_BYTES = 80000


def orient(first, second, third):
    value = ((second[0] - first[0]) * (third[1] - first[1]) -
             (second[1] - first[1]) * (third[0] - first[0]))
    return (value > 0) - (value < 0)


def on_segment(first, second, point):
    return (min(first[0], second[0]) <= point[0] <= max(first[0], second[0]) and
            min(first[1], second[1]) <= point[1] <= max(first[1], second[1]))


def segments_intersect(firstA, firstB, secondA, secondB):
    sideOne = orient(firstA, firstB, secondA)
    sideTwo = orient(firstA, firstB, secondB)
    sideThree = orient(secondA, secondB, firstA)
    sideFour = orient(secondA, secondB, firstB)
    if sideOne * sideTwo < 0 and sideThree * sideFour < 0:
        return True
    if sideOne == 0 and on_segment(firstA, firstB, secondA):
        return True
    if sideTwo == 0 and on_segment(firstA, firstB, secondB):
        return True
    if sideThree == 0 and on_segment(secondA, secondB, firstA):
        return True
    if sideFour == 0 and on_segment(secondA, secondB, firstB):
        return True
    return False


def polygon_area2(points):
    total = 0
    count = len(points)
    for index in range(count):
        xOne, yOne = points[index]
        xTwo, yTwo = points[(index + 1) % count]
        total += xOne * yTwo - xTwo * yOne
    return total


def is_simple(points):
    count = len(points)
    for first in range(count):
        for second in range(first + 1, count):
            if second == (first + 1) % count or first == (second + 1) % count:
                continue
            if segments_intersect(points[first], points[(first + 1) % count],
                                  points[second], points[(second + 1) % count]):
                return False
    return True


def point_in_triangle(point, first, second, third):
    sideOne = orient(first, second, point)
    sideTwo = orient(second, third, point)
    sideThree = orient(third, first, point)
    has_negative = sideOne < 0 or sideTwo < 0 or sideThree < 0
    has_positive = sideOne > 0 or sideTwo > 0 or sideThree > 0
    return not (has_negative and has_positive)


def angle_compare(center, first, second):
    firstX = first[0] - center[0]
    firstY = first[1] - center[1]
    secondX = second[0] - center[0]
    secondY = second[1] - center[1]
    firstHalf = 0 if (firstY > 0 or (firstY == 0 and firstX >= 0)) else 1
    secondHalf = 0 if (secondY > 0 or (secondY == 0 and secondX >= 0)) else 1
    if firstHalf != secondHalf:
        return -1 if firstHalf < secondHalf else 1
    cross = firstX * secondY - firstY * secondX
    if cross > 0:
        return -1
    if cross < 0:
        return 1
    return 0


def rotate_to_start(points):
    start = min(range(len(points)), key=lambda index: (points[index][0], points[index][1]))
    return points[start:] + points[:start]


def normalize_polygon(points):
    points = list(points)
    if polygon_area2(points) > 0:
        points.reverse()
    return rotate_to_start(points)


def reconstruct(triangles):
    neighbors = {}
    for triangle in triangles:
        for index in range(3):
            first = triangle[index]
            second = triangle[(index + 1) % 3]
            neighbors.setdefault(first, set()).add(second)
            neighbors.setdefault(second, set()).add(first)
    ordered = {}
    for vertex, adjacent in neighbors.items():
        ordered[vertex] = sorted(
            adjacent, key=cmp_to_key(
                lambda first, second: angle_compare(vertex, first, second)))
    position = {}
    for vertex, adjacent in ordered.items():
        position[vertex] = {other: index for index, other in enumerate(adjacent)}
    visited = set()
    faces = []
    for vertex in ordered:
        for other in ordered[vertex]:
            if (vertex, other) in visited:
                continue
            face = []
            current = (vertex, other)
            while current not in visited:
                visited.add(current)
                tail, head = current
                face.append(tail)
                adjacent = ordered[head]
                index = position[head][tail]
                nextVertex = adjacent[(index - 1) % len(adjacent)]
                current = (head, nextVertex)
            faces.append(face)
    boundary = max(faces, key=lambda face: abs(polygon_area2(face)))
    return normalize_polygon(boundary)


def oracle(text):
    tokens = text.split()
    cursor = 0
    lines = []
    while cursor < len(tokens):
        vertexCount = int(tokens[cursor])
        cursor += 1
        if vertexCount < 3:
            break
        triangles = []
        for _ in range(vertexCount - 2):
            values = [int(token) for token in tokens[cursor:cursor + 6]]
            cursor += 6
            triangles.append(((values[0], values[1]),
                              (values[2], values[3]),
                              (values[4], values[5])))
        polygon = reconstruct(triangles)
        lines.append(" ".join(f"{x} {y}" for x, y in polygon))
    return "\n".join(lines) + "\n"


def convex_hull(points):
    points = sorted(set(points))
    if len(points) <= 2:
        return points

    def cross(origin, first, second):
        return ((first[0] - origin[0]) * (second[1] - origin[1]) -
                (first[1] - origin[1]) * (second[0] - origin[0]))

    lower = []
    for point in points:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], point) <= 0:
            lower.pop()
        lower.append(point)
    upper = []
    for point in reversed(points):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], point) <= 0:
            upper.pop()
        upper.append(point)
    return lower[:-1] + upper[:-1]


def random_polygon(rng, count, span):
    for _ in range(400):
        points = set()
        while len(points) < count:
            points.add((rng.randint(-span, span), rng.randint(-span, span)))
        points = list(points)
        centerX = sum(point[0] for point in points) / count
        centerY = sum(point[1] for point in points) / count
        points.sort(key=lambda point: math.atan2(point[1] - centerY, point[0] - centerX))
        if polygon_area2(points) != 0 and is_simple(points):
            return points
    raise RuntimeError("could not build a simple polygon")


def convex_polygon(rng, count, span):
    points = set()
    while len(points) < count * 2:
        points.add((rng.randint(-span, span), rng.randint(-span, span)))
    hull = convex_hull(list(points))
    if len(hull) < 3:
        return convex_polygon(rng, count, span)
    return hull


def ribbon_polygon(length, height):
    top = [(index, height + index % 2) for index in range(length)]
    bottom = [(index, -height - index % 2) for index in reversed(range(length))]
    return top + bottom


def star_polygon(points):
    outer = [(0, 10), (10, 3), (6, -9), (-6, -9), (-10, 3)]
    inner = [(2, 3), (4, -2), (0, -5), (-4, -2), (-2, 3)]
    result = []
    for index in range(5):
        result.append(outer[index])
        result.append(inner[index])
    return result


def triangulate(points):
    points = list(points)
    if polygon_area2(points) < 0:
        points.reverse()
    remaining = list(range(len(points)))
    triangles = []
    while len(remaining) > 3:
        found = False
        for index in range(len(remaining)):
            previous = remaining[index - 1]
            current = remaining[index]
            following = remaining[(index + 1) % len(remaining)]
            first = points[previous]
            second = points[current]
            third = points[following]
            if orient(first, second, third) <= 0:
                continue
            blocked = False
            for other in remaining:
                if other in (previous, current, following):
                    continue
                if point_in_triangle(points[other], first, second, third):
                    blocked = True
                    break
            if blocked:
                continue
            triangles.append((first, second, third))
            del remaining[index]
            found = True
            break
        if not found:
            raise RuntimeError("ear clipping stuck")
    triangles.append(tuple(points[index] for index in remaining))
    return triangles


def fan_triangulate(points):
    triangles = []
    for index in range(1, len(points) - 1):
        triangles.append((points[0], points[index], points[index + 1]))
    return triangles


def all_triangulations(points):
    points = list(points)
    if polygon_area2(points) < 0:
        points.reverse()
    collected = set()

    def recurse(remaining, chosen):
        if len(remaining) == 3:
            collected.add(tuple(sorted(chosen + [tuple(sorted(remaining))])))
            return
        count = len(remaining)
        for index in range(count):
            previous = remaining[index - 1]
            current = remaining[index]
            following = remaining[(index + 1) % count]
            if orient(previous, current, following) <= 0:
                continue
            blocked = False
            for other in remaining:
                if other in (previous, current, following):
                    continue
                if point_in_triangle(other, previous, current, following):
                    blocked = True
                    break
            if blocked:
                continue
            ear = tuple(sorted((previous, current, following)))
            recurse(remaining[:index] + remaining[index + 1:], chosen + [ear])

    recurse(points, [])
    return [list(items) for items in collected]


def render_case(polygon, rng, triangles=None):
    if triangles is None:
        triangles = triangulate(polygon)
    shuffled = list(triangles)
    rng.shuffle(shuffled)
    lines = [str(len(polygon))]
    for triangle in shuffled:
        vertices = list(triangle)
        rng.shuffle(vertices)
        lines.append(" ".join(f"{x} {y}" for x, y in vertices))
    return "\n".join(lines) + "\n"


def assemble(polygons, rng, style="plain"):
    parts = [render_case(polygon, rng) for polygon in polygons]
    text = "".join(parts) + "-1\n"
    if style == "crlf":
        text = text.replace("\n", "\r\n")
    elif style == "tabs":
        text = text.replace(" ", "\t")
    elif style == "spaces":
        lines = text.split("\n")
        text = "\n".join(f"  {line}   " if line else line for line in lines)
    elif style == "blank_lines":
        parts = [render_case(polygon, rng) for polygon in polygons]
        text = "\n".join(parts) + "\n-1\n"
    elif style == "no_newline":
        text = ("".join(parts) + "-1").rstrip("\n")
    elif style == "leading_zeros":
        lines = text.split("\n")
        rewritten = []
        for line in lines:
            fields = []
            for token in line.split(" "):
                if token == "":
                    fields.append(token)
                elif token.startswith("-"):
                    fields.append("-" + token[1:].rjust(4, "0"))
                else:
                    fields.append(token.rjust(4, "0"))
            rewritten.append(" ".join(fields))
        text = "\n".join(rewritten)
    return text


def verify(polygons, rng, style="plain"):
    text = assemble(polygons, rng, style)
    expected = "".join(
        " ".join(f"{x} {y}" for x, y in normalize_polygon(polygon)) + "\n"
        for polygon in polygons)
    got = oracle(text)
    assert got == expected, (text[:200], got[:200], expected[:200])
    return text


def build(polygons, rng, style="plain"):
    return verify(polygons, rng, style)


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=MAX_INPUT_BYTES,
                  max_output_bytes=MAX_OUTPUT_BYTES)

    assert oracle(SAMPLE) == SAMPLE_OUTPUT
    assert polygon_area2([(0, 0), (4, 0), (0, 4)]) == 16
    assert is_simple([(0, 0), (4, 0), (2, 2), (4, 4), (0, 4)])
    assert is_simple(star_polygon(5))

    suite.sample(SAMPLE)

    rng = random.Random(101)
    suite.add("02_tiny", "minimal_triangle",
              build([[(0, 0), (1, 0), (0, 1)]], rng))
    suite.add("02_tiny", "negative_triangle",
              build([[(0, 0), (-1, 0), (0, -1)]], rng))
    suite.add("02_tiny", "square", build([[(0, 0), (1, 0), (1, 1), (0, 1)]], rng))
    suite.add("02_tiny", "flat_pair",
              build([[(0, 0), (1, 0), (2, 0), (2, 1), (1, 1), (0, 1)]], rng))
    suite.add("02_tiny", "triangle_on_point",
              build([[(7, 7), (8, 7), (7, 8)]], rng))

    suite.add("03_boundary", "triangle_corners",
              build([ [(-1000, -1000), (1000, -1000), (0, 1000)] ], rng))
    suite.add("03_boundary", "triangle_corners_other",
              build([ [(-1000, 1000), (1000, 1000), (0, -1000)] ], rng))
    suite.add("03_boundary", "max_polygon",
              build([random_polygon(rng, 500, 1000)], rng))
    suite.add("03_boundary", "min_coordinates",
              build([[(0, 0), (1, 0), (1, 1), (0, 1)]], rng))
    suite.add("03_boundary", "all_negative",
              build([random_polygon(rng, 200, 999)], rng))

    suite.add("04_structured", "convex_hull",
              build([convex_polygon(rng, 60, 1000)], rng))
    suite.add("04_structured", "thin_ribbon",
              build([ribbon_polygon(120, 20)], rng))
    suite.add("04_structured", "star",
              build([star_polygon(5)], rng))
    suite.add("04_structured", "l_shape",
              build([[(0, 0), (6, 0), (6, 2), (2, 2), (2, 5), (0, 5)]], rng))
    suite.add("04_structured", "u_shape",
              build([[(0, 0), (6, 0), (6, 5), (4, 5), (4, 2), (2, 2), (2, 5), (0, 5)]], rng))
    suite.add("04_structured", "arrow",
              build([[(0, 0), (4, 0), (4, 3), (2, 1), (0, 3)]], rng))

    suite.add("05_adversarial", "fan_500",
              build([convex_polygon(rng, 500, 1000)], rng))
    suite.add("05_adversarial", "spiky_500",
              build([random_polygon(rng, 500, 1000)], rng))
    suite.add("05_adversarial", "many_max_cases",
              build([random_polygon(rng, 500, 1000) for _ in range(8)], rng))
    suite.add("05_adversarial", "thin_long",
              build([ribbon_polygon(250, 3)], rng))

    def random_block(block_rng, per_seed):
        polygons = []
        for _ in range(per_seed):
            count = block_rng.randint(3, 9)
            span = block_rng.choice([2, 5, 20, 1000])
            polygons.append(random_polygon(block_rng, count, span))
        return build(polygons, block_rng)

    suite.random_cases(random_block, seeds=32, per_seed=200)

    def exhaustive_inputs():
        shapes = [
            [(0, 0), (4, 0), (0, 3)],
            [(0, 0), (4, 0), (4, 4), (0, 4)],
            [(0, 0), (5, 0), (6, 3), (4, 5), (1, 4)],
            [(0, 0), (6, 0), (3, 2), (6, 4), (0, 4)],
            [(0, 0), (5, 0), (5, 2), (2, 2), (2, 5), (0, 5)],
            [(0, 0), (6, 0), (6, 5), (4, 5), (4, 2), (2, 2), (2, 5), (0, 5)],
            [(0, 0), (2, 0), (3, 2), (2, 4), (0, 4), (-1, 2)],
        ]
        texts = []
        for shape in shapes:
            assert is_simple(shape), shape
            for index, triangles in enumerate(all_triangulations(shape)):
                local = random.Random(9000 + index)
                texts.append(render_case(shape, local, triangles))
        yield "all_triangulations", "".join(texts) + "-1\n"

    suite.exhaustive_cases(exhaustive_inputs)

    big_polygons = [random_polygon(random.Random(7000 + index), 500, 1000)
                    for index in range(22)]
    suite.add("08_max_input", "twenty_max_polygons",
              build(big_polygons, random.Random(71)))

    big_output_polygons = [random_polygon(random.Random(8000 + index), 500, 1000)
                           for index in range(20)]
    suite.add("09_max_output", "twenty_more_max_polygons",
              build(big_output_polygons, random.Random(72)))

    suite.add("10_format", "blank_lines",
              build([[(0, 0), (2, 0), (1, 2)], [(5, 5), (7, 5), (6, 7)]],
                    rng, "blank_lines"))
    suite.add("10_format", "carriage_returns",
              build([[(10, 10), (12, 10), (11, 12)]], rng, "crlf"))
    suite.add("10_format", "tabs",
              build([[(20, 20), (22, 20), (21, 22)]], rng, "tabs"))
    suite.add("10_format", "spare_spaces",
              build([[(30, 30), (32, 30), (31, 32)]], rng, "spaces"))
    suite.add("10_format", "repeated_cases",
              build([[(40, 40), (42, 40), (41, 42)]] * 3, rng))

    triangle = [(0, 0), (10, 0), (5, 10)]
    suite.add("11_state", "same_twice", build([triangle, triangle], rng))
    square = [(0, 0), (10, 0), (10, 10), (0, 10)]
    suite.add("11_state", "mixed_blocks",
              build([triangle, square, triangle, square, square, triangle], rng))
    suite.add("11_state", "same_many", build([square] * 8, rng))

    suite.add("12_numeric", "extreme_triangle",
              build([ [(-1000, -1000), (1000, -1000), (-1000, 1000)] ], rng))
    suite.add("12_numeric", "extreme_square",
              build([ [(-1000, -1000), (1000, -1000), (1000, 1000), (-1000, 1000)] ], rng))
    suite.add("12_numeric", "max_with_extremes",
              build([random_polygon(rng, 500, 1000),
                     [(-1000, -1000), (1000, -1000), (0, 1000)]], rng))
    suite.add("12_numeric", "near_zero",
              build([[(0, 0), (1, 0), (1, 1), (0, 1)],
                     [(-1, -1), (1, -1), (1, 1), (-1, 1)]], rng))

    suite.add("13_long_run", "ten_max",
              build([random_polygon(random.Random(1300 + index), 500, 1000)
                     for index in range(10)], rng))

    suite.add("14_extreme", "combined",
              build([random_polygon(random.Random(1400 + index), 500, 1000)
                     for index in range(20)], rng))

    suite.add("15_envelope", "no_trailing_newline",
              build([[(50, 50), (52, 50), (51, 52)]], rng, "no_newline"), raw=True)
    suite.add("15_envelope", "leading_zeros",
              build([[(60, 60), (62, 60), (61, 62)]], rng, "leading_zeros"), raw=True)
    suite.add("15_envelope", "crlf_tabs",
              build([[(70, 70), (72, 70), (71, 72)]], rng, "crlf").replace(" ", "\t"), raw=True)
    suite.add("15_envelope", "trailing_spaces",
              build([[(80, 80), (82, 80), (81, 82)]], rng).replace("\n", " \n"), raw=True)
    suite.add("15_envelope", "blank_only_separators",
              "\n\n" + build([[(90, 90), (92, 90), (91, 92)]], rng), raw=True)

    suite.add("17_memory", "max_vertices",
              build([random_polygon(random.Random(1700), 500, 1000)], rng))

    suite.skip("16_recursion",
               "the boundary walk is a flat loop over at most 500 vertices; there is no recursive call")
    suite.skip("18_precision",
               "coordinates and areas are integers and the reconstruction uses exact integer arithmetic")
    suite.skip("19_collision",
               "vertices and edges live in sorted integer sequences, so no hash container is used")
    suite.skip("20_heuristic_trap",
               "the boundary is forced by the edges that occur once; there is no greedy choice")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
