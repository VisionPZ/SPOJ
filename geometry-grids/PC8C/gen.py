#!/usr/bin/env python3
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

BIG = 1e18
SAMPLE = """6 2
4 2 -1 4 -1 4 1 2 1
3 3 0 6 -1 6 1
8 2
3 1 -1 4 -1 4 4
3 3 -4 6 1 3 1
10 7
4 0 5 4 2 5 3 4 5
3 4 -5 9 -5 9 0
4 8 -5 11 -5 11 -2 8 -2
3 8 3 16 1 11 5
4 21 -5 23 -3 20 -2 15 -4
3 22 3 26 -1 28 0
3 24 0 29 4 25 3
0 0
"""


def orientation(ax, ay, bx, by, cx, cy):
    value = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
    return (value > 0) - (value < 0)


def on_segment(ax, ay, bx, by, cx, cy):
    return (min(ax, bx) <= cx <= max(ax, bx)
            and min(ay, by) <= cy <= max(ay, by))


def segments_intersect(ax, ay, bx, by, cx, cy, dx, dy):
    first = orientation(ax, ay, bx, by, cx, cy)
    second = orientation(ax, ay, bx, by, dx, dy)
    third = orientation(cx, cy, dx, dy, ax, ay)
    fourth = orientation(cx, cy, dx, dy, bx, by)
    if first * second < 0 and third * fourth < 0:
        return True
    if first == 0 and on_segment(ax, ay, bx, by, cx, cy):
        return True
    if second == 0 and on_segment(ax, ay, bx, by, dx, dy):
        return True
    if third == 0 and on_segment(cx, cy, dx, dy, ax, ay):
        return True
    if fourth == 0 and on_segment(cx, cy, dx, dy, bx, by):
        return True
    return False


def point_segment_distance(px, py, ax, ay, bx, by):
    edge_x = float(bx - ax)
    edge_y = float(by - ay)
    length_sq = edge_x * edge_x + edge_y * edge_y
    along = 0.0
    if length_sq > 0.0:
        along = (float(px - ax) * edge_x + float(py - ay) * edge_y) / length_sq
        if along < 0.0:
            along = 0.0
        elif along > 1.0:
            along = 1.0
    closest_x = float(ax) + along * edge_x
    closest_y = float(ay) + along * edge_y
    offset_x = float(px) - closest_x
    offset_y = float(py) - closest_y
    return math.sqrt(offset_x * offset_x + offset_y * offset_y)


def segment_distance(ax, ay, bx, by, cx, cy, dx, dy):
    if segments_intersect(ax, ay, bx, by, cx, cy, dx, dy):
        return 0.0
    best = point_segment_distance(ax, ay, cx, cy, dx, dy)
    best = min(best, point_segment_distance(bx, by, cx, cy, dx, dy))
    best = min(best, point_segment_distance(cx, cy, ax, ay, bx, by))
    best = min(best, point_segment_distance(dx, dy, ax, ay, bx, by))
    return best


def polygon_distance(first, second):
    best = BIG
    for i in range(len(first)):
        a = first[i]
        b = first[(i + 1) % len(first)]
        for j in range(len(second)):
            c = second[j]
            d = second[(j + 1) % len(second)]
            best = min(best, segment_distance(a[0], a[1], b[0], b[1],
                                             c[0], c[1], d[0], d[1]))
    return best


def point_polygon_distance(px, py, poly):
    best = BIG
    for i in range(len(poly)):
        a = poly[i]
        b = poly[(i + 1) % len(poly)]
        best = min(best, point_segment_distance(px, py, a[0], a[1], b[0], b[1]))
    return best


def format_two(value):
    cents = int(math.floor(value * 100.0 + 0.5 + 1e-9))
    return f"{cents // 100}.{cents % 100:02d}"


def oracle(text):
    tokens = text.split()
    cursor = 0

    def take():
        nonlocal cursor
        value = int(tokens[cursor])
        cursor += 1
        return value

    lines = []
    while True:
        width = take()
        obstacle_count = take()
        if width == 0 and obstacle_count == 0:
            break
        polygons = []
        for _ in range(obstacle_count):
            vertex_count = take()
            polygons.append([(take(), take()) for _ in range(vertex_count)])
        top_node = obstacle_count
        bottom_node = obstacle_count + 1
        half = width / 2.0
        edges = []
        for first in range(obstacle_count):
            for second in range(first + 1, obstacle_count):
                edges.append((polygon_distance(polygons[first], polygons[second]) / 2.0,
                              first, second))
            highest = max(y for _, y in polygons[first])
            lowest = min(y for _, y in polygons[first])
            edges.append(((half - highest) / 2.0, first, top_node))
            edges.append(((lowest + half) / 2.0, first, bottom_node))
        edges.append((half, top_node, bottom_node))
        edges.sort()
        parent = list(range(obstacle_count + 2))

        def find(node):
            while parent[node] != node:
                parent[node] = parent[parent[node]]
                node = parent[node]
            return node

        barrier = BIG
        for weight, left, right in edges:
            root_left = find(left)
            root_right = find(right)
            if root_left != root_right:
                parent[root_left] = root_right
                if find(top_node) == find(bottom_node):
                    barrier = weight
                    break
        start_clearance = min((point_polygon_distance(0, 0, poly)
                               for poly in polygons), default=BIG)
        if barrier <= 0.0:
            lines.append("impossible")
        else:
            lines.append(format_two(min(barrier, start_clearance)))
    return "\n".join(lines) + "\n"


def case_text(width, polygons):
    parts = [f"{width} {len(polygons)}"]
    for poly in polygons:
        parts.append(str(len(poly)) + " " + " ".join(f"{x} {y}" for x, y in poly))
    return "\n".join(parts) + "\n"


def bundle(*cases):
    return "".join(cases) + "0 0\n"


def rectangle(x1, y1, x2, y2):
    return [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]


def triangle(ax, ay, bx, by, cx, cy):
    points = [(ax, ay), (bx, by), (cx, cy)]
    area = ((bx - ax) * (cy - ay) - (by - ay) * (cx - ax))
    if area < 0:
        points.reverse()
    return points


def convex_polygon(center_x, center_y, radius, count):
    points = []
    for index in range(count):
        angle = 2.0 * math.pi * index / count
        points.append((int(round(center_x + radius * math.cos(angle))),
                       int(round(center_y + radius * math.sin(angle)))))
    assert len(set(points)) == count
    return points


def random_polygon(rng, half, max_x=40):
    x0 = rng.randint(1, max_x - 6)
    if half <= 2:
        y0 = 0
    else:
        y0 = rng.randint(-half + 1, half - 2)
    if rng.randint(0, 1) == 0:
        width = rng.randint(1, 5)
        height = rng.randint(1, 5)
        x1 = min(max_x, x0 + width)
        y1 = min(half, y0 + height)
        if y1 <= y0:
            y1 = y0 + 1
        return rectangle(x0, y0, x1, y1)
    base_y = min(half - 2, max(-half + 2, y0))
    return triangle(x0, base_y, x0 + 3, base_y, x0 + 1, base_y + 2)


def random_block(rng, count):
    parts = []
    for _ in range(count):
        width = rng.randrange(2, 21) * 2
        half = width // 2
        obstacles = [random_polygon(rng, half) for _ in range(rng.randint(0, 5))]
        parts.append(case_text(width, obstacles))
    return "".join(parts) + "0 0\n"


def max_input_text():
    polygons = []
    for index in range(100):
        center_x = 30 + (index * 9) % 940
        center_y = -470 + (index * 97) % 940
        radius = 12 + index % 9
        polygons.append(convex_polygon(center_x, center_y, radius, 10))
    return bundle(case_text(1000, polygons))


def max_output_text():
    parts = []
    for index in range(45):
        width = 10 + (index % 7) * 2
        half = width // 2
        polygons = [rectangle(5 + index % 5, -half + 1, 8 + index % 5, half - 1),
                    triangle(15 + index, -half + 1, 20 + index, -half + 1, 17 + index, 0)]
        parts.append(case_text(width, polygons))
    return "".join(parts) + "0 0\n"


def main():
    target_input = max_input_text()
    target_output = max_output_text()
    suite = Suite("PC8C", oracle, ROOT, level=2,
                  max_input_bytes=len(target_input.encode()),
                  max_output_bytes=len(oracle(target_output).encode()))

    suite.sample(SAMPLE)

    suite.add_many("02_tiny", [
        bundle(case_text(2, [])),
        bundle(case_text(4, [])),
        bundle(case_text(2, [rectangle(5, -1, 6, 0)])),
        bundle(case_text(4, [triangle(3, -1, 6, -1, 4, 1)])),
        bundle(case_text(6, [rectangle(1, -1, 2, 1)])),
        bundle(case_text(10, [])),
    ])

    suite.add_many("03_boundary", [
        bundle(case_text(2, [rectangle(10, -1, 11, 0)])),
        bundle(case_text(1000, [])),
        bundle(case_text(1000, [rectangle(500, -500, 600, 500)])),
        bundle(case_text(1000, [rectangle(999, -500, 1000, -498)])),
        bundle(case_text(1000, [rectangle(0, 498, 1000, 500)])),
        bundle(case_text(2, [rectangle(5, -1, 6, 1)])),
        bundle(case_text(1000, [triangle(1000, -500, 1000, 500, 999, 0)])),
        bundle(case_text(1000, [rectangle(1, -1, 2, 1)])),
    ])

    suite.add_many("04_structured", [
        bundle(case_text(20, [rectangle(2 + index * 8, -10, 6 + index * 8, 10)
                              for index in range(10)])),
        bundle(case_text(40, [rectangle(2 + index * 4, 18 - (index % 2) * 36,
                                        4 + index * 4, 20 - (index % 2) * 36)
                              for index in range(20)])),
        bundle(case_text(20, [rectangle(5, -5, 10, 5)] * 8)),
        bundle(case_text(30, [rectangle(3 + index * 2, -8 + index, 8 + index * 2, 0 + index)
                              for index in range(12)])),
        bundle(case_text(1000, [rectangle(100 + (index % 9) * 90, -400 + (index % 5) * 150,
                                         140 + (index % 9) * 90, -350 + (index % 5) * 150)
                                for index in range(20)])),
    ])

    suite.add_many("05_adversarial", [
        bundle(case_text(20, [rectangle(30, -10, 40, -1), rectangle(30, 1, 40, 10)])),
        bundle(case_text(20, [rectangle(30, -10, 40, -1), rectangle(30, 1, 40, 10),
                              rectangle(10, 9, 12, 10)])),
        bundle(case_text(100, [rectangle(50 + index * 6, -50 if index % 2 == 0 else 48,
                                         52 + index * 6, 50 if index % 2 == 0 else -48)
                               for index in range(16)])),
        bundle(case_text(1000, [rectangle(100 + index * 20, -500, 110 + index * 20, 0)
                                for index in range(40)])),
        bundle(case_text(50, [rectangle(10 + index * 5, -25, 12 + index * 5, 24)
                              for index in range(30)])),
    ])

    suite.random_cases(random_block, seeds=32, per_seed=200)

    def exhaustive_cases():
        for x0 in (1, 2, 3):
            for y0 in (-2, -1, 0):
                yield (f"square_{x0}_{y0}",
                       bundle(case_text(6, [rectangle(x0, y0, x0 + 1, y0 + 1)])))

    suite.exhaustive_cases(exhaustive_cases)

    suite.add("08_max_input", "full", target_input)
    suite.add("09_max_output", "full", target_output)

    base = bundle(case_text(10, [rectangle(3, -2, 6, 2)]))
    suite.add_many("10_format", [
        ("blank_lines", "6 1\n\n4 2 -1 4 -1 4 1 2 1\n\n0 0\n", ""),
        ("spaces", "6   1\n 4  2 -1  4 -1 4 1 2 1 \n0 0\n", ""),
        ("crlf", "6 1\r\n4 2 -1 4 -1 4 1 2 1\r\n0 0\r\n", ""),
        ("repeat", base * 3, ""),
        ("tabs", "6 1\n4\t2\t-1\t4\t-1\t4\t1\t2\t1\n0 0\n", ""),
    ])

    cycle_a = case_text(20, [rectangle(5, -3, 9, 3)])
    cycle_b = case_text(30, [rectangle(12, -8, 16, 8), triangle(20, -4, 24, -4, 22, 4)])
    suite.add_many("11_state", [
        bundle(*([cycle_a] * 30)),
        bundle(*(cycle_a + cycle_b) * 10),
        bundle(*([cycle_b, cycle_a] * 10)),
    ])

    suite.add_many("12_numeric", [
        bundle(case_text(1000, [rectangle(998, -500, 1000, 500)])),
        bundle(case_text(1000, [rectangle(0, -500, 2, 500)])),
        bundle(case_text(1000, [rectangle(0, 497, 1000, 500)])),
        bundle(case_text(1000, [rectangle(0, -500, 1000, -497)])),
        bundle(case_text(1000, [rectangle(500, -500, 501, 500)])),
    ])

    long_case = case_text(1000, [convex_polygon(40 + index * 9, -400 + (index * 131) % 800,
                                                10 + index % 7, 10) for index in range(100)])
    suite.add("13_long_run", "many_max", bundle(*([long_case] * 8)))

    extreme = bundle(case_text(1000, [convex_polygon(30 + index * 9, -480 + (index * 89) % 960,
                                                    14 + index % 11, 10) for index in range(100)]),
                     case_text(1000, [rectangle(0, -500, 1000, -490),
                                      rectangle(0, 490, 1000, 500)]))
    suite.add("14_extreme", "combined", extreme)

    suite.add_many("15_envelope", [
        ("no_newline", "6 1\n4 2 -1 4 -1 4 1 2 1\n0 0", ""),
        ("leading_zeros", "0006 0001\n0004 0002 -0001 0004 -0001 0004 0001 0002 0001\n0 0\n", ""),
        ("trailing_spaces", "6 1\n4 2 -1 4 -1 4 1 2 1  \n0 0  \n", ""),
        ("crlf", "10 1\r\n4 0 5 4 2 5 3 4 5\r\n0 0\r\n", ""),
        ("blank_only", "\n\n6 1\n\n4 2 -1 4 -1 4 1 2 1\n\n0 0\n\n", ""),
    ])

    suite.add_many("18_precision", [
        bundle(case_text(1000, [rectangle(100, -500, 200, 500)])),
        bundle(case_text(1000, [rectangle(100, -500, 200, 0), rectangle(300, 0, 400, 500)])),
        bundle(case_text(1000, [rectangle(100, -500, 200, 1), rectangle(300, -1, 400, 500)])),
        bundle(case_text(2, [rectangle(999, -1, 1000, 1)])),
        bundle(case_text(1000, [triangle(500, -500, 500, 500, 501, 0)])),
    ])

    suite.skip("16_recursion", "The statement describes flat polygons and a geometric path; nothing recurses, so stack depth cannot overflow.")
    suite.skip("17_memory", "The largest legal case is a hundred small polygons; the program stores a 102 by 102 table, far below the judge memory cap.")
    suite.skip("19_collision", "The solution uses no hash container, only dense arrays indexed by obstacle number, so there are no keys to collide.")
    suite.skip("20_heuristic_trap", "The solution computes the exact bottleneck path with a minimax search; it makes no greedy or approximate choice to trap.")

    report = suite.write()
    print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")


assert oracle(SAMPLE) == "1.00\nimpossible\n1.33\n"
assert oracle("2 0\n0 0\n") == "1.00\n"
assert oracle("1000 0\n0 0\n") == "500.00\n"

if __name__ == "__main__":
    main()
