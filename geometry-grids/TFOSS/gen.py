#!/usr/bin/env python3
import math
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent

SAMPLE_IN = """5

1
2 -3

4
0 0
-2 2
2 2
1 0

6
-4 2
2 2
5 0
0 5
6 1
-1 -1

10
0 0
5 1
9 2
12 3
14 4
15 5
16 7
17 10
18 14
19 19

10
2 -3
-1 2
0 5
-5 -1
-4 2
4 0
1 3
4 3
-3 -4
0 -2

"""

SAMPLE_OUT = """0
16
101
722
98
"""


def cross(origin, first, second):
    return ((first[0] - origin[0]) * (second[1] - origin[1]) -
            (first[1] - origin[1]) * (second[0] - origin[0]))


def dist2(first, second):
    return (first[0] - second[0]) ** 2 + (first[1] - second[1]) ** 2


def graham_hull(points):
    unique = sorted(set(points))
    if len(unique) <= 2:
        return unique
    pivot = unique[0]

    def angle_key(point):
        return (math.atan2(point[1] - pivot[1], point[0] - pivot[0]),
                dist2(pivot, point))

    ordered = sorted(unique[1:], key=angle_key)
    stack = [pivot]
    for point in ordered:
        while len(stack) >= 2 and cross(stack[-2], stack[-1], point) <= 0:
            stack.pop()
        stack.append(point)
    return stack


def brute_diameter(points):
    best = 0
    for i in range(len(points)):
        for j in range(i + 1, len(points)):
            best = max(best, dist2(points[i], points[j]))
    return best


def calipers(hull):
    count = len(hull)
    if count <= 2:
        return brute_diameter(hull)
    best = 0
    antipodal = 1
    for vertex in range(count):
        next_vertex = (vertex + 1) % count
        while (abs(cross(hull[vertex], hull[next_vertex], hull[(antipodal + 1) % count])) >
               abs(cross(hull[vertex], hull[next_vertex], hull[antipodal]))):
            antipodal = (antipodal + 1) % count
        best = max(best, dist2(hull[vertex], hull[antipodal]),
                   dist2(hull[next_vertex], hull[antipodal]))
    return best


def oracle(text):
    tokens = text.split()
    cursor = 0
    case_count = int(tokens[cursor]); cursor += 1
    answers = []
    for _ in range(case_count):
        point_count = int(tokens[cursor]); cursor += 1
        points = []
        for _ in range(point_count):
            points.append((int(tokens[cursor]), int(tokens[cursor + 1])))
            cursor += 2
        if point_count <= 600:
            answers.append(str(brute_diameter(points)))
        else:
            answers.append(str(calipers(graham_hull(points))))
    return "\n".join(answers) + "\n"


assert oracle(SAMPLE_IN) == SAMPLE_OUT
assert brute_diameter([(0, 0), (3, 4), (-1, 1)]) == 25
assert brute_diameter([(0, 0), (0, 0), (0, 0)]) == 0
assert brute_diameter([(-50000000, -50000000), (50000000, 50000000)]) == 20_000_000_000_000_000
assert calipers(graham_hull([(0, 0), (3, 4), (-1, 1)])) == 25

rng = random.Random(20261129)
for _ in range(400):
    count = rng.randint(1, 12)
    points = [(rng.randint(-10, 10), rng.randint(-10, 10)) for _ in range(count)]
    assert calipers(graham_hull(points)) == brute_diameter(points)


def write(name, cases):
    chunks = [str(len(cases)), ""]
    for points in cases:
        chunks.append(str(len(points)))
        chunks.extend(f"{x} {y}" for x, y in points)
        chunks.append("")
    input_text = "\n".join(chunks) + "\n"
    (ROOT / "in" / f"{name}.txt").write_text(input_text)
    (ROOT / "out" / f"{name}.out").write_text(oracle(input_text))


write("1_sample", [
    [(2, -3)],
    [(0, 0), (-2, 2), (2, 2), (1, 0)],
    [(-4, 2), (2, 2), (5, 0), (0, 5), (6, 1), (-1, -1)],
    [(0, 0), (5, 1), (9, 2), (12, 3), (14, 4), (15, 5), (16, 7), (17, 10), (18, 14), (19, 19)],
    [(2, -3), (-1, 2), (0, 5), (-5, -1), (-4, 2), (4, 0), (1, 3), (4, 3), (-3, -4), (0, -2)],
])

write("2_edges", [
    [(0, 0)],
    [(0, 0), (1, 0)],
    [(0, 0), (1, 0), (2, 0)],
    [(0, 0), (0, 0), (0, 0), (1, 1)],
    [(-50000000, -50000000), (50000000, 50000000), (0, 0)],
    [(5, 5), (5, 5), (-5, -5), (5, -5)],
    [(1, 2), (1, 2), (3, 4)],
])

wide = []
wide.append([(rng.randint(-50000000, 50000000), rng.randint(-50000000, 50000000)) for _ in range(100000)])
wide.append([(0, 0)] + [(i * 499, (i * 733) % 50000000) for i in range(1, 100000)])
radius = 40000000
wide.append([(round(radius * math.cos(2 * math.pi * i / 20000)),
              round(radius * math.sin(2 * math.pi * i / 20000))) for i in range(20000)])
write("3_wide", wide)

random_cases = []
for _ in range(30):
    count = rng.randint(2, 3000)
    span = rng.choice([100, 100000, 50000000])
    random_cases.append([(rng.randint(-span, span), rng.randint(-span, span)) for _ in range(count)])
write("4_random", random_cases)

io_cases = []
for _ in range(20):
    io_cases.append([(rng.randint(-50000000, 50000000), rng.randint(-50000000, 50000000)) for _ in range(5000)])
write("5_io", io_cases)
