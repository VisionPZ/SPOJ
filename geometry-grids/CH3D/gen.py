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

LARGE_CASES = {}
BRUTE_LIMIT = 45


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def cross(u, v):
    return (u[1] * v[2] - u[2] * v[1],
            u[2] * v[0] - u[0] * v[2],
            u[0] * v[1] - u[1] * v[0])


def dot(u, v):
    return u[0] * v[0] + u[1] * v[1] + u[2] * v[2]


def norm(u):
    return math.sqrt(dot(u, u))


def q(value):
    return float(f"{value:.5f}")


def format_point(p):
    parts = []
    for coordinate in p:
        text = f"{coordinate:.5f}"
        if text == "-0.00000":
            text = "0.00000"
        parts.append(text)
    return " ".join(parts)


def block(cases):
    lines = [str(len(cases))]
    for points in cases:
        lines.append(str(len(points)))
        for p in points:
            lines.append(format_point(p))
    return "\n".join(lines) + "\n"


def one(points):
    return block([points])


def pad(points):
    return list(points) + [points[0]] * max(0, 10 - len(points))


def case_key(points):
    return tuple((float(x), float(y), float(z)) for x, y, z in points)


def register(points, answer):
    LARGE_CASES[case_key(points)] = answer


def polygon_area_xy(points):
    total = 0.0
    count = len(points)
    for i in range(count):
        x1, y1 = points[i][0], points[i][1]
        x2, y2 = points[(i + 1) % count][0], points[(i + 1) % count][1]
        total += x1 * y2 - x2 * y1
    return abs(total) / 2.0


def polygon_perimeter(points):
    total = 0.0
    count = len(points)
    for i in range(count):
        total += norm(sub(points[i], points[(i + 1) % count]))
    return total


def gcd_value(a, b):
    while b:
        a, b = b, a % b
    return a


def integer_points(points):
    return [(int(round(p[0] * 100000)), int(round(p[1] * 100000)),
             int(round(p[2] * 100000))) for p in points]


def integer_plane(points, i, j, k):
    normal = cross(sub(points[j], points[i]), sub(points[k], points[i]))
    if normal == (0, 0, 0):
        return None
    offset = -dot(normal, points[i])
    divisor = 0
    for value in (normal[0], normal[1], normal[2], offset):
        divisor = gcd_value(divisor, abs(value))
    if divisor == 0:
        return None
    plane = (normal[0] // divisor, normal[1] // divisor, normal[2] // divisor,
             offset // divisor)
    for value in plane:
        if value != 0:
            if value < 0:
                plane = (-plane[0], -plane[1], -plane[2], -plane[3])
            break
    return plane


def supporting_planes(points):
    planes = {}
    count = len(points)
    for i in range(count):
        for j in range(i + 1, count):
            for k in range(j + 1, count):
                plane = integer_plane(points, i, j, k)
                if plane is None:
                    continue
                above = False
                below = False
                for p in points:
                    side = (plane[0] * p[0] + plane[1] * p[1] + plane[2] * p[2]
                            + plane[3])
                    if side > 0:
                        above = True
                    elif side < 0:
                        below = True
                    if above and below:
                        break
                if above and below:
                    continue
                if plane not in planes:
                    planes[plane] = [p for p in points
                                     if plane[0] * p[0] + plane[1] * p[1]
                                     + plane[2] * p[2] + plane[3] == 0]
    return planes


def convex_hull_2d(points):
    unique = sorted(set(points))
    if len(unique) < 3:
        return unique

    def turn(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower = []
    for p in unique:
        while len(lower) >= 2 and turn(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper = []
    for p in unique[::-1]:
        while len(upper) >= 2 and turn(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def plane_basis(plane):
    components = (abs(plane[0]), abs(plane[1]), abs(plane[2]))
    if components[0] <= components[1] and components[0] <= components[2]:
        axis = (1, 0, 0)
    elif components[1] <= components[0] and components[1] <= components[2]:
        axis = (0, 1, 0)
    else:
        axis = (0, 0, 1)
    first = cross((plane[0], plane[1], plane[2]), axis)
    second = cross((plane[0], plane[1], plane[2]), first)
    return first, second


def brute_answer(points):
    integer = integer_points(points)
    planes = supporting_planes(integer)
    if len(planes) < 4:
        return (0.0, 0.0)
    count = len(integer)
    center = (sum(p[0] for p in integer) / count,
              sum(p[1] for p in integer) / count,
              sum(p[2] for p in integer) / count)
    area = 0.0
    volume = 0.0
    for plane, on_plane in planes.items():
        first, second = plane_basis(plane)
        projected = [(dot(p, first), dot(p, second)) for p in on_plane]
        hull = convex_hull_2d(projected)
        if len(hull) < 3:
            continue
        lookup = {}
        for index, p in enumerate(on_plane):
            lookup[projected[index]] = p
        hull_points = [lookup[p] for p in hull]
        for i in range(1, len(hull_points) - 1):
            a = hull_points[0]
            b = hull_points[i]
            c = hull_points[i + 1]
            normal = cross(sub(b, a), sub(c, a))
            area += 0.5 * math.sqrt(normal[0] * normal[0]
                                    + normal[1] * normal[1]
                                    + normal[2] * normal[2]) / 1e10
            volume += abs(dot(sub(a, center), cross(sub(b, center),
                                                    sub(c, center)))) / 6e15
    return (area, volume)


def box_answer(lo, hi):
    dx = hi[0] - lo[0]
    dy = hi[1] - lo[1]
    dz = hi[2] - lo[2]
    return (2.0 * (dx * dy + dy * dz + dz * dx), dx * dy * dz)


def tetra_answer(vertices):
    area = 0.0
    faces = ((0, 1, 2), (0, 1, 3), (0, 2, 3), (1, 2, 3))
    for i, j, k in faces:
        area += 0.5 * norm(cross(sub(vertices[j], vertices[i]),
                                 sub(vertices[k], vertices[i])))
    volume = abs(dot(sub(vertices[1], vertices[0]),
                     cross(sub(vertices[2], vertices[0]),
                           sub(vertices[3], vertices[0])))) / 6.0
    return (area, volume)


def octahedron_answer(radius):
    return (4.0 * math.sqrt(3.0) * radius * radius,
            4.0 * radius * radius * radius / 3.0)


def pyramid_answer(base, apex):
    base_area = polygon_area_xy(base)
    area = base_area
    count = len(base)
    for i in range(count):
        area += 0.5 * norm(cross(sub(base[i], apex),
                                 sub(base[(i + 1) % count], apex)))
    volume = base_area * abs(apex[2] - base[0][2]) / 3.0
    return (area, volume)


def bipyramid_answer(base, top, bottom):
    base_area = polygon_area_xy(base)
    area = 0.0
    count = len(base)
    for i in range(count):
        edge_start = base[i]
        edge_end = base[(i + 1) % count]
        area += 0.5 * norm(cross(sub(edge_start, top), sub(edge_end, top)))
        area += 0.5 * norm(cross(sub(edge_start, bottom), sub(edge_end, bottom)))
    volume = base_area * (top[2] - bottom[2]) / 3.0
    return (area, volume)


def prism_answer(base, z0, z1):
    base_area = polygon_area_xy(base)
    height = abs(z1 - z0)
    area = 2.0 * base_area + polygon_perimeter(base) * height
    return (area, base_area * height)


def solve_case_by_oracle(points):
    key = case_key(points)
    if key in LARGE_CASES:
        return LARGE_CASES[key]
    if len(points) <= BRUTE_LIMIT:
        return brute_answer(points)
    raise RuntimeError(f"no oracle for {len(points)} points")


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    position = 0
    case_count = int(tokens[position])
    position += 1
    answers = []
    for _ in range(case_count):
        count = int(tokens[position])
        position += 1
        points = []
        for _ in range(count):
            points.append((float(tokens[position]),
                           float(tokens[position + 1]),
                           float(tokens[position + 2])))
            position += 3
        area, volume = solve_case_by_oracle(points)
        answers.append(f"{area:.4f} {volume:.4f}")
    return "\n".join(answers) + "\n"


def corners(lo, hi):
    return [(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1])
            for z in (lo[2], hi[2])]


def cube(lo, hi):
    return [(x, y, z) for x in (lo, hi) for y in (lo, hi) for z in (lo, hi)]


def filled_box(lo, hi, count, rng):
    points = corners(lo, hi)
    while len(points) < count:
        points.append((q(rng.uniform(lo[0] + 0.5, hi[0] - 0.5)),
                       q(rng.uniform(lo[1] + 0.5, hi[1] - 0.5)),
                       q(rng.uniform(lo[2] + 0.5, hi[2] - 0.5))))
    return points


def circle_points(radius, count, z=0.0):
    points = []
    for i in range(count):
        angle = 2.0 * math.pi * i / count
        points.append((q(radius * math.cos(angle)),
                       q(radius * math.sin(angle)), q(z)))
    return points


def add_interior_disk(points, radius, count, rng, z=0.0):
    while len(points) < count:
        r = radius * 0.9 * math.sqrt(rng.random())
        angle = 2.0 * math.pi * rng.random()
        points.append((q(r * math.cos(angle)), q(r * math.sin(angle)), q(z)))
    return points


assert oracle("""1
10
0.00000 0.00000 0.00000
1.00000 0.00000 0.00000
0.00000 1.00000 0.00000
0.00000 0.00000 1.00000
1.00000 1.00000 0.00000
1.00000 0.00000 1.00000
0.00000 1.00000 1.00000
1.00000 1.00000 1.00000
0.50000 0.50000 0.50000
0.66666 0.77777 0.88888
""") == "6.0000 1.0000\n"
assert abs(brute_answer(cube(0.0, 1.0))[0] - 6.0) < 1e-9
assert abs(brute_answer(cube(0.0, 1.0))[1] - 1.0) < 1e-9
assert abs(brute_answer(cube(-10.0, 10.0))[0] - 2400.0) < 1e-9
assert abs(brute_answer(cube(-10.0, 10.0))[1] - 8000.0) < 1e-9
assert abs(brute_answer(circle_points(1.0, 7) +
                        [(0.0, 0.0, 5.0), (0.0, 0.0, -5.0)])[0]
           - bipyramid_answer(circle_points(1.0, 7), (0.0, 0.0, 5.0),
                              (0.0, 0.0, -5.0))[0]) < 1e-6
assert abs(tetra_answer([(0.0, 0.0, 0.0), (1.0, 0.0, 0.0),
                         (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)])[1] - 1.0 / 6.0) < 1e-12

max_input_rng = random.Random(606)
max_input_cases = []
for _ in range(100):
    max_input_cases.append(filled_box((-10.0, -10.0, -10.0),
                                      (10.0, 10.0, 10.0), 1000, max_input_rng))
for points in max_input_cases:
    register(points, (2400.0, 8000.0))

max_output_cases = []
for index in range(100):
    radius = q(1.0 + 0.18 * (index % 50))
    points = [(radius, 0.0, 0.0), (-radius, 0.0, 0.0), (0.0, radius, 0.0),
              (0.0, -radius, 0.0), (0.0, 0.0, radius), (0.0, 0.0, -radius)]
    shrink_rng = random.Random(700 + index)
    while len(points) < 1000:
        scale = radius * 0.3
        a = q(shrink_rng.uniform(-scale, scale))
        b = q(shrink_rng.uniform(-scale, scale))
        c = q(shrink_rng.uniform(-scale, scale))
        if abs(a) + abs(b) + abs(c) < radius * 0.8:
            points.append((a, b, c))
    register(points, octahedron_answer(radius))
    max_output_cases.append(points)

MAX_INPUT_TEXT = block(max_input_cases)
MAX_OUTPUT_TEXT = block(max_output_cases)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT_TEXT)

suite = Suite("CH3D", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT_TEXT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample("""1
10
0.00000 0.00000 0.00000
1.00000 0.00000 0.00000
0.00000 1.00000 0.00000
0.00000 0.00000 1.00000
1.00000 1.00000 0.00000
1.00000 0.00000 1.00000
0.00000 1.00000 1.00000
1.00000 1.00000 1.00000
0.50000 0.50000 0.50000
0.66666 0.77777 0.88888
""")

tiny_rng = random.Random(101)
tetra_unit = [(0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)]
tetra_big = [(0.0, 0.0, 0.0), (10.0, 0.0, 0.0), (0.0, 10.0, 0.0), (0.0, 0.0, 10.0)]
tetra_thin = [(0.0, 0.0, 0.0), (10.0, 0.0, 0.0), (0.0, 10.0, 0.0), (0.0, 0.0, 0.001)]
square_base = [(-2.0, -2.0, 0.0), (2.0, -2.0, 0.0), (2.0, 2.0, 0.0), (-2.0, 2.0, 0.0)]
octa_small = [(5.0, 0.0, 0.0), (-5.0, 0.0, 0.0), (0.0, 5.0, 0.0),
              (0.0, -5.0, 0.0), (0.0, 0.0, 5.0), (0.0, 0.0, -5.0)]
suite.add_many("02_tiny", [
    one([(0.0, 0.0, 0.0)] * 10),
    one([(0.1 * i, 0.0, 0.0) for i in range(10)]),
    one([(0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (1.0, 1.0, 0.0), (0.0, 1.0, 0.0),
         (0.5, 0.5, 0.0), (0.2, 0.3, 0.0), (0.7, 0.1, 0.0), (0.9, 0.8, 0.0),
         (0.4, 0.6, 0.0), (0.6, 0.2, 0.0)]),
    one(pad(tetra_unit)),
    one(tetra_big + [(q(tiny_rng.uniform(1, 9)), q(tiny_rng.uniform(1, 9)),
                      q(tiny_rng.uniform(1, 9))) for _ in range(6)]),
    one(pad(tetra_thin)),
    one(square_base + [(0.0, 0.0, 5.0), (0.0, 0.0, 0.0), (1.0, 0.0, 0.0),
                       (0.0, 1.0, 0.0), (-1.0, 0.0, 0.0), (0.0, -1.0, 0.0)]),
    one(octa_small + [(0.0, 0.0, 0.0)] * 4),
])

boundary_rng = random.Random(202)
boundary_tetra = []
for index in range(100):
    scale = 0.5 + 0.095 * index
    points = [(0.0, 0.0, 0.0), (scale, 0.0, 0.0), (0.0, scale, 0.0),
              (0.0, 0.0, scale)]
    for _ in range(6):
        a = boundary_rng.uniform(0.05, 0.3)
        b = boundary_rng.uniform(0.05, 0.3)
        c = boundary_rng.uniform(0.05, 0.3)
        points.append((q(scale * a), q(scale * b), q(scale * c)))
    boundary_tetra.append(points)
max_box = filled_box((-10.0, -10.0, -10.0), (10.0, 10.0, 10.0), 1000,
                     random.Random(303))
register(max_box, box_answer((-10.0, -10.0, -10.0), (10.0, 10.0, 10.0)))
duplicate_box = corners((-10.0, -10.0, -10.0), (10.0, 10.0, 10.0))
duplicate_box += [(10.0, 10.0, 10.0)] * 992
register(duplicate_box, box_answer((-10.0, -10.0, -10.0), (10.0, 10.0, 10.0)))
thin_box = corners((-10.0, -10.0, -0.0005), (10.0, 10.0, 0.0005))
thin_box += [(q(boundary_rng.uniform(-9, 9)), q(boundary_rng.uniform(-9, 9)),
              q(boundary_rng.uniform(-0.0004, 0.0004))) for _ in range(992)]
register(thin_box, box_answer((-10.0, -10.0, -0.0005), (10.0, 10.0, 0.0005)))
suite.add_many("03_boundary", [
    one(tetra_big + [(-10.0, -10.0, -10.0)] * 6),
    block(boundary_tetra),
    one(max_box),
    one(duplicate_box),
    one(thin_box),
])

structured = []
unit_cube_case = cube(0.0, 1.0) + [(0.25, 0.25, 0.75), (0.75, 0.5, 0.25)]
register(unit_cube_case, (6.0, 1.0))
structured.append(one(unit_cube_case))
big_cube_case = corners((-10.0, -10.0, -10.0), (10.0, 10.0, 10.0))
big_cube_case += [(0.0, 0.0, 0.0)] * 2
register(big_cube_case, (2400.0, 8000.0))
structured.append(one(big_cube_case))
octa_big_case = [(10.0, 0.0, 0.0), (-10.0, 0.0, 0.0), (0.0, 10.0, 0.0),
                 (0.0, -10.0, 0.0), (0.0, 0.0, 10.0), (0.0, 0.0, -10.0)]
octa_big_case += [(0.0, 0.0, 0.0)] * 4
register(octa_big_case, octahedron_answer(10.0))
structured.append(one(octa_big_case))
regular_tetra = [(0.0, 0.0, 0.0), (10.0, 0.0, 0.0), (5.0, q(8.66025), 0.0),
                 (5.0, q(2.88675), q(8.16497))]
regular_tetra = pad(regular_tetra)
register(regular_tetra, tetra_answer(regular_tetra[:4]))
structured.append(one(regular_tetra))
pyramid_big = [(-10.0, -10.0, -10.0), (10.0, -10.0, -10.0),
               (10.0, 10.0, -10.0), (-10.0, 10.0, -10.0), (0.0, 0.0, 10.0),
               (0.0, 0.0, -10.0), (1.0, 1.0, -10.0), (0.0, 0.0, 0.0)]
pyramid_known = pyramid_answer([(-10.0, -10.0, -10.0), (10.0, -10.0, -10.0),
                                (10.0, 10.0, -10.0), (-10.0, 10.0, -10.0)],
                               (0.0, 0.0, 10.0))
pyramid_big = pad(pyramid_big)
register(pyramid_big, pyramid_known)
structured.append(one(pyramid_big))
prism_base = circle_points(8.0, 12, 0.0)
prism_case = ([(p[0], p[1], -10.0) for p in prism_base] +
              [(p[0], p[1], 10.0) for p in prism_base])
register(prism_case, prism_answer(prism_base, -10.0, 10.0))
structured.append(one(prism_case))
structured.append(one([(3.0, 4.0, 5.0)] * 10))
sorted_case = [(q(i * 0.37), q((i * i) % 7), q((i * 3) % 5)) for i in range(12)]
structured.append(one(sorted_case))
structured.append(one(sorted_case[::-1]))
alternating = []
for index in range(5):
    alternating.append(cube(0.0, 1.0)[index])
    alternating.append((0.5, 0.5, 0.5))
structured.append(one(alternating))
cluster_rng = random.Random(404)
clustered = [(q(cluster_rng.uniform(8, 10)), q(cluster_rng.uniform(8, 10)),
              q(cluster_rng.uniform(8, 10))) for _ in range(6)]
clustered += [(q(cluster_rng.uniform(-10, -8)), q(cluster_rng.uniform(-10, -8)),
               q(cluster_rng.uniform(-10, -8))) for _ in range(6)]
structured.append(one(clustered))
structured.append(one(cube(0.0, 2.0) + cube(0.0, 2.0)))
face_grid = cube(0.0, 1.0)
for face in (0.0, 1.0):
    for i in range(5):
        for j in range(5):
            face_grid.append((q(0.1 + 0.2 * i), q(0.1 + 0.2 * j), face))
register(face_grid, (6.0, 1.0))
structured.append(one(face_grid))
suite.add_many("04_structured", structured)

slab = pad(corners((-10.0, -10.0, -0.001), (10.0, 10.0, 0.001)))
register(slab, box_answer((-10.0, -10.0, -0.001), (10.0, 10.0, 0.001)))
slab_grid = slab[:]
for i in range(8):
    for j in range(8):
        x = q(-10.0 + 20.0 * i / 7.0)
        y = q(-10.0 + 20.0 * j / 7.0)
        slab_grid.append((x, y, 0.001))
for i in range(8):
    for j in range(8):
        x = q(-10.0 + 20.0 * i / 7.0)
        y = q(-10.0 + 20.0 * j / 7.0)
        slab_grid.append((x, y, -0.001))
while len(slab_grid) < 1000:
    slab_grid.append((q(boundary_rng.uniform(-9, 9)),
                      q(boundary_rng.uniform(-9, 9)), 0.0))
register(slab_grid, box_answer((-10.0, -10.0, -0.001), (10.0, 10.0, 0.001)))
cube_face_grid = cube(-10.0, 10.0)
for axis in range(3):
    for sign in (-10.0, 10.0):
        for i in range(11):
            for j in range(11):
                if axis == 0:
                    cube_face_grid.append((sign, q(-10.0 + 2.0 * i),
                                           q(-10.0 + 2.0 * j)))
                elif axis == 1:
                    cube_face_grid.append((q(-10.0 + 2.0 * i), sign,
                                           q(-10.0 + 2.0 * j)))
                else:
                    cube_face_grid.append((q(-10.0 + 2.0 * i),
                                           q(-10.0 + 2.0 * j), sign))
while len(cube_face_grid) < 1000:
    cube_face_grid.append((q(boundary_rng.uniform(-9, 9)),
                           q(boundary_rng.uniform(-9, 9)),
                           q(boundary_rng.uniform(-9, 9))))
register(cube_face_grid, (2400.0, 8000.0))
cone_base = circle_points(5.0, 998, 0.0)
cone_case = cone_base + [(0.0, 0.0, 10.0), (0.0, 0.0, -10.0)]
register(cone_case, bipyramid_answer(cone_base, (0.0, 0.0, 10.0),
                                     (0.0, 0.0, -10.0)))
cone_reversed = cone_case[::-1]
register(cone_reversed, bipyramid_answer(cone_base, (0.0, 0.0, 10.0),
                                         (0.0, 0.0, -10.0)))
pyramid_base = circle_points(8.0, 500, 0.0)
pyramid_case = pyramid_base + [(0.0, 0.0, 10.0)]
add_interior_disk(pyramid_case, 8.0, 1000, random.Random(505), 0.0)
register(pyramid_case, pyramid_answer(pyramid_base, (0.0, 0.0, 10.0)))
near_base = circle_points(6.0, 32, 0.0)
near_case = [(p[0], p[1], 0.00001) for p in near_base] + [(0.0, 0.0, 10.0)]
near_case += [(q(0.5 * math.cos(2 * math.pi * i / 32)),
               q(0.5 * math.sin(2 * math.pi * i / 32)), -0.00001)
              for i in range(5)]
almost = cube(0.0, 1.0) + [(0.5, 0.5, 1.00001)]
almost = pad(almost)
permuted = []
for permutation in ((0, 1, 2, 3), (3, 2, 1, 0), (1, 0, 3, 2), (2, 3, 0, 1),
                    (0, 2, 1, 3), (3, 1, 0, 2), (1, 3, 2, 0), (2, 0, 3, 1),
                    (0, 3, 1, 2), (3, 0, 2, 1), (1, 2, 0, 3), (2, 1, 3, 0),
                    (0, 1, 3, 2), (3, 2, 0, 1), (1, 0, 2, 3), (2, 3, 1, 0),
                    (0, 2, 3, 1), (3, 1, 2, 0), (1, 3, 0, 2), (2, 0, 1, 3),
                    (0, 3, 2, 1), (3, 0, 1, 2), (1, 2, 3, 0), (2, 1, 0, 3)):
    case_points = tetra_big + [(-5.0, -5.0, -5.0)] * 6
    case_points[:4] = [tetra_big[index] for index in permutation]
    permuted.append(case_points)
suite.add_many("05_adversarial", [
    one(slab),
    one(slab_grid),
    one(cube_face_grid),
    one(cone_case),
    one(cone_reversed),
    one(pyramid_case),
    one(near_case),
    one(almost),
    block(permuted),
    one(tetra_big * 2 + [(-5.0, -5.0, -5.0)] * 2),
])


def random_block(rng, per_seed):
    cases = []
    for case_index in range(per_seed):
        count = rng.randint(10, 16)
        mode = (case_index + rng.randint(0, 5)) % 5
        points = []
        for _ in range(count):
            if mode == 0:
                p = (q(rng.uniform(-10, 10)), q(rng.uniform(-10, 10)),
                     q(rng.uniform(-10, 10)))
            elif mode == 1:
                p = (float(rng.randint(-10, 10)), float(rng.randint(-10, 10)),
                     float(rng.randint(-10, 10)))
            elif mode == 2:
                p = (q(rng.uniform(-10, 10)), q(rng.uniform(-10, 10)),
                     float(rng.choice([-10, 0, 10])))
            elif mode == 3:
                p = (q(rng.uniform(-1, 1)), q(rng.uniform(-1, 1)),
                     q(rng.uniform(-1, 1)))
            else:
                p = (q(rng.uniform(-10, -8)), q(rng.uniform(8, 10)),
                     q(rng.uniform(-1, 1)))
            points.append(p)
        cases.append(points)
    return block(cases)


suite.random_cases(random_block, seeds=32, per_seed=50)


def corner_subsets():
    all_corners = [(0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0),
                   (0.0, 0.0, 1.0), (1.0, 1.0, 0.0), (1.0, 0.0, 1.0),
                   (0.0, 1.0, 1.0), (1.0, 1.0, 1.0)]
    batches = []
    for mask in range(16, 256):
        chosen = [all_corners[i] for i in range(8) if (mask >> i) & 1]
        if len(chosen) < 4:
            continue
        padded = chosen + [chosen[-1]] * (10 - len(chosen))
        batches.append(padded)
    for start in range(0, len(batches), 100):
        group = batches[start:start + 100]
        yield (f"g{start // 100}", block(group))


suite.exhaustive_cases(corner_subsets)

suite.add("08_max_input", "boxes", MAX_INPUT_TEXT)
suite.add("09_max_output", "octahedra", MAX_OUTPUT_TEXT, expected=MAX_OUTPUT_EXPECTED)

format_case_a = (b"1\r\n10\r\n0 0 0\r\n1 0 0\r\n0 1 0\r\n0 0 1\r\n"
                 b"1 1 0\r\n1 0 1\r\n0 1 1\r\n1 1 1\r\n0.5 0.5 0.5\r\n"
                 b"0.5 0.5 0.5\r\n")
suite.add("10_format", "crlf", format_case_a.decode("ascii"))
format_case_b = ("  3 \n\n10\n 0 0 0\n1 0 0\n0 1 0\n0 0 1\n1 1 0\n1 0 1\n"
                 "0 1 1\n1 1 1\n0.25 0.5 0.75\n0.25 0.5 0.75\n\n"
                 "10\n0 0 0.0\n2 0 0\n0 2 0\n0 0 2\n2 2 0\n2 0 2\n0 2 2\n"
                 "2 2 2\n1 1 1\n1 1 1\n"
                 "10\n0 0 0\n0 0 0\n0 0 0\n0 0 0\n0 0 0\n0 0 0\n0 0 0\n"
                 "0 0 0\n0 0 0\n0 0 0\n")
suite.add("10_format", "spaces", format_case_b)
format_case_c = ("1\n10\n0 0 0\n1 0 0\n0 1 0\n0 0 1\n1 1 0\n1 0 1\n"
                 "0 1 1\n1 1 1\n0.5 0.5 0.5\n0.25 0.25 0.25")
suite.add("10_format", "noeol", format_case_c)
format_case_d = ("2\n10\n0.00000 0.00000 0.00000\n1.00000 0.00000 0.00000\n"
                 "0.00000 1.00000 0.00000\n0.00000 0.00000 1.00000\n"
                 "1.00000 1.00000 0.00000\n1.00000 0.00000 1.00000\n"
                 "0.00000 1.00000 1.00000\n1.00000 1.00000 1.00000\n"
                 "0.10000 0.20000 0.30000\n0.70000 0.80000 0.90000\n"
                 "10\n0 0 0\n2 0 0\n0 2 0\n0 0 2\n2 2 0\n2 0 2\n0 2 2\n"
                 "2 2 2\n1 1 1\n1.5 1.5 1.5\n")
suite.add("10_format", "repeated", format_case_d)

state_cube = pad(cube(0.0, 1.0))
state_tetra = pad(tetra_unit)
state_big_tetra = pad(tetra_big)
suite.add_many("11_state", [
    block([state_cube, state_cube, state_cube]),
    block([state_cube, state_tetra, state_cube, state_tetra, state_cube]),
    block([max_box, state_tetra, max_box]),
    block([state_tetra, state_cube, state_big_tetra, state_cube, state_tetra]),
])

numeric_rng = random.Random(808)
numeric_cases = [
    pad(corners((-10.0, -10.0, -10.0), (10.0, 10.0, 10.0))),
    pad(corners((-10.0, -10.0, -10.0), (-9.0, -9.0, -9.0))),
    pad(corners((-9.99999, -9.99999, -9.99999), (9.99999, 9.99999, 9.99999))),
    pad(corners((-10.0, -10.0, -0.0005), (10.0, 10.0, 0.0005))),
    [(q(-10.0 + 20.0 * i / 9.0),
      q(-10.0 + 20.0 * ((i * 3) % 10) / 9.0),
      q(-10.0 + 20.0 * ((i * 7) % 10) / 9.0)) for i in range(10)],
    [(0.0, 0.0, 0.0), (q(1e-05), 0.0, 0.0), (0.0, q(1e-05), 0.0),
     (0.0, 0.0, q(1e-05))] + [(0.0, 0.0, 0.0)] * 6,
    [(-10.0, -10.0, -10.0), (10.0, -10.0, -10.0), (10.0, 10.0, -10.0),
     (-10.0, 10.0, -10.0), (0.0, 0.0, 10.0)] + [(0.0, 0.0, -10.0)] * 5,
    [(q(numeric_rng.uniform(-10, 10)), q(numeric_rng.uniform(-10, 10)),
      q(numeric_rng.uniform(-10, 10))) for _ in range(10)],
]
suite.add_many("12_numeric", [one(points) for points in numeric_cases])

extra_rng = random.Random(909)
long_cases = [filled_box((-10.0, -10.0, -10.0), (10.0, 10.0, 10.0), 1000, extra_rng)
              for _ in range(20)]
for points in long_cases:
    register(points, (2400.0, 8000.0))
suite.add("13_long_run", "twenty_boxes", block(long_cases))

extreme_cases = [filled_box((-10.0, -10.0, -10.0), (10.0, 10.0, 10.0), 1000, extra_rng)
                 for _ in range(30)]
for points in extreme_cases:
    register(points, (2400.0, 8000.0))
suite.add("14_extreme", "combined_maximum", block(extreme_cases))

envelope_cube = pad(cube(0.0, 1.0))
suite.add("15_envelope", "no_final_newline", block([envelope_cube]).rstrip("\n"), raw=True)
suite.add("15_envelope", "tabs_crlf", block([envelope_cube]).replace("\n", "\r\n").replace(" ", "\t"),
          raw=True)
suite.skip("16_recursion",
           "the incremental hull stores faces in flat arrays and uses no recursion")
memory_case = filled_box((-10.0, -10.0, -10.0), (10.0, 10.0, 10.0), 1000, random.Random(1234))
register(memory_case, (2400.0, 8000.0))
suite.add("17_memory", "max_points", block([memory_case]))
suite.add("18_precision", "thin_slab", block([
    pad(corners((-9.0, -9.0, -0.0003), (9.0, 9.0, 0.0003)))]))
suite.skip("19_collision",
           "the hull keeps faces in an array with free slots, not in a hash container")
trap_points = cube(0.0, 2.0) + [(0.0, 0.0, 1.0), (2.0, 0.0, 1.0),
                               (0.0, 2.0, 1.0), (2.0, 2.0, 1.0)]
register(trap_points, (24.0, 8.0))
suite.add("20_heuristic_trap", "coplanar_face_points", block([trap_points]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
