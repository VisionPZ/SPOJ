#!/usr/bin/env python3
"""Generate test cases for POLYCODE - Polygon Encoder."""

import os
import sys
import math
import random

sys.set_int_max_str_digits(50000)

os.makedirs("in", exist_ok=True)
os.makedirs("out", exist_ok=True)

def pair_encode(x, y):
    s = x + y
    return s * (s + 1) // 2 + y

def pair_decode(z):
    w = (math.isqrt(8 * z + 1) - 1) // 2
    t = w * (w + 1) // 2
    y = z - t
    x = w - y
    return x, y

def tuple_encode(values):
    if len(values) == 2:
        return pair_encode(values[0], values[1])
    return pair_encode(values[0], tuple_encode(values[1:]))

def list_encode(vertex_codes):
    n = len(vertex_codes)
    if n == 1:
        return pair_encode(1, vertex_codes[0])
    return pair_encode(n, tuple_encode(vertex_codes))

def polygon_encode(vertices):
    vertex_codes = [pair_encode(x, y) for x, y in vertices]
    return list_encode(vertex_codes)

def polygon_decode(code):
    n, tuple_code = pair_decode(code)
    remaining = tuple_code
    vertex_codes = []
    for _ in range(n - 1):
        v, remaining = pair_decode(remaining)
        vertex_codes.append(v)
    vertex_codes.append(remaining)
    vertices = []
    for v in vertex_codes:
        x, y = pair_decode(v)
        vertices.append((x, y))
    return vertices

def shoelace_area(vertices):
    n = len(vertices)
    area = 0
    for i in range(n):
        x1, y1 = vertices[i]
        x2, y2 = vertices[(i + 1) % n]
        area += x1 * y2 - x2 * y1
    return abs(area) / 2.0

def format_area(area):
    return f"{int(area * 10) / 10:.1f}"

# 1_sample: the sample from the problem statement
vertices_1 = [(1, 1), (2, 0), (0, 0)]
code_1 = polygon_encode(vertices_1)
assert code_1 == 2141

vertices_1b = [(1, 1), (1, 0), (0, 0)]
code_1b = polygon_encode(vertices_1b)
assert code_1b == 206

test_vert = polygon_decode(157895330)
area_1c = shoelace_area(test_vert)
assert abs(area_1c - 1.0) < 1e-9

with open("in/1_sample.txt", "w") as f:
    f.write(f"{code_1}\n{code_1b}\n157895330\n*\n")
with open("out/1_sample.out", "w") as f:
    f.write("1.0\n0.5\n1.0\n")

# 2_edges: edge cases
cases_2 = [
    [(0, 0), (1, 0), (0, 1)],
    [(0, 0), (3, 0), (1, 0)],
    [(0, 0), (2, 0), (2, 2), (0, 2)],
    [(0, 0), (1, 0), (1, 1), (0, 1)],
    [(0, 0), (2, 0), (3, 1), (1, 3), (0, 2)],
]

with open("in/2_edges.txt", "w") as f:
    for vert in cases_2:
        f.write(f"{polygon_encode(vert)}\n")
    f.write("*\n")
with open("out/2_edges.out", "w") as f:
    for vert in cases_2:
        f.write(f"{format_area(shoelace_area(vert))}\n")

# 3_medium: small polygons
random.seed(42)
cases_3 = []
for n in range(3, 7):
    for _ in range(3):
        pts = [(random.randint(0, 5), random.randint(0, 5)) for _ in range(n)]
        cx = sum(p[0] for p in pts) / n
        cy = sum(p[1] for p in pts) / n
        pts.sort(key=lambda p: math.atan2(p[1] - cy, p[0] - cx))
        cases_3.append(pts)

with open("in/3_medium.txt", "w") as f:
    for vert in cases_3:
        f.write(f"{polygon_encode(vert)}\n")
    f.write("*\n")
with open("out/3_medium.out", "w") as f:
    for vert in cases_3:
        f.write(f"{format_area(shoelace_area(vert))}\n")

# 4_random: varied
random.seed(12345)
cases_4 = []
for _ in range(15):
    n = random.randint(3, 7)
    pts = [(random.randint(0, 8), random.randint(0, 8)) for _ in range(n)]
    cx = sum(p[0] for p in pts) / n
    cy = sum(p[1] for p in pts) / n
    pts.sort(key=lambda p: math.atan2(p[1] - cy, p[0] - cx))
    cases_4.append(pts)

with open("in/4_random.txt", "w") as f:
    for vert in cases_4:
        f.write(f"{polygon_encode(vert)}\n")
    f.write("*\n")
with open("out/4_random.out", "w") as f:
    for vert in cases_4:
        f.write(f"{format_area(shoelace_area(vert))}\n")

# 5_io: many small test cases
random.seed(77777)
cases_5 = []
for _ in range(80):
    n = 3
    pts = [(random.randint(0, 4), random.randint(0, 4)) for _ in range(n)]
    cx = sum(p[0] for p in pts) / n
    cy = sum(p[1] for p in pts) / n
    pts.sort(key=lambda p: math.atan2(p[1] - cy, p[0] - cx))
    cases_5.append(pts)

with open("in/5_io.txt", "w") as f:
    for vert in cases_5:
        f.write(f"{polygon_encode(vert)}\n")
    f.write("*\n")
with open("out/5_io.out", "w") as f:
    for vert in cases_5:
        f.write(f"{format_area(shoelace_area(vert))}\n")

print("Generated all test cases.")