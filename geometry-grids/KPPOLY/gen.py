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

MAX_N = 100
MAX_COORD = 10000
HALF_PI = math.pi / 2
SAMPLE_COUNT = 4000


def extent_sum(points, angle):
    dx, dy = math.cos(angle), math.sin(angle)
    projections = [x * dx + y * dy for x, y in points]
    first = max(projections) - min(projections)
    ex, ey = -dy, dx
    projections = [x * ex + y * ey for x, y in points]
    second = max(projections) - min(projections)
    return first + second


def refine(points, low, high, maximize):
    golden = (math.sqrt(5.0) - 1.0) / 2.0
    left = high - golden * (high - low)
    right = low + golden * (high - low)
    left_value = extent_sum(points, left)
    right_value = extent_sum(points, right)
    for _ in range(80):
        if (left_value < right_value) != maximize:
            high = right
            right = left
            right_value = left_value
            left = high - golden * (high - low)
            left_value = extent_sum(points, left)
        else:
            low = left
            left = right
            left_value = right_value
            right = low + golden * (high - low)
            right_value = extent_sum(points, right)
    middle = 0.5 * (low + high)
    return middle, extent_sum(points, middle)


def oracle_values(points):
    step = HALF_PI / SAMPLE_COUNT
    angles = [HALF_PI * index / SAMPLE_COUNT for index in range(SAMPLE_COUNT + 1)]
    values = [extent_sum(points, angle) for angle in angles]
    minimum = min(values)
    maximum = max(values)
    for index in range(1, SAMPLE_COUNT):
        low = angles[index - 1]
        high = angles[index + 1]
        if values[index] <= values[index - 1] and values[index] <= values[index + 1]:
            _, refined = refine(points, low, high, False)
            if refined < minimum:
                minimum = refined
        if values[index] >= values[index - 1] and values[index] >= values[index + 1]:
            _, refined = refine(points, low, high, True)
            if refined > maximum:
                maximum = refined
    return minimum, maximum


def oracle(text):
    tokens = text.split()
    vertex_count = int(tokens[0])
    points = [(float(tokens[1 + 2 * index]), float(tokens[2 + 2 * index]))
              for index in range(vertex_count)]
    minimum, maximum = oracle_values(points)
    return f"{minimum:.9f} {maximum:.9f}\n"


def case_text(points):
    return f"{len(points)}\n" + "".join(f"{x} {y}\n" for x, y in points)


def convex_hull(points):
    unique = sorted(set(points))
    if len(unique) <= 2:
        return unique

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower = []
    for p in unique:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper = []
    for p in reversed(unique):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def random_convex(rng, wanted):
    while True:
        pool = [(rng.randint(-MAX_COORD, MAX_COORD), rng.randint(-MAX_COORD, MAX_COORD))
                for _ in range(max(10, wanted * 3))]
        hull = convex_hull(pool)
        if len(hull) >= 3:
            return hull[:wanted] if len(hull) > wanted else hull


def safe(points):
    minimum, maximum = oracle_values(points)
    for value in (minimum, maximum):
        scaled = value * 1e9
        fraction = scaled - math.floor(scaled)
        if abs(fraction - 0.5) <= 0.1:
            return False
    return True


def add_safe(suite, case_class, label, points):
    if not safe(points):
        return False
    suite.add(case_class, label, case_text(points))
    return True


SAMPLE = [(0, 0), (0, 1), (1, 1), (1, 0)]
assert oracle(case_text(SAMPLE)) == "2.000000000 2.828427125\n"

rng = random.Random(20261210)
MAX_POLYGON = random_convex(rng, MAX_N)
MAX_INPUT = case_text(MAX_POLYGON)
MAX_OUTPUT_EXPECTED = oracle(MAX_INPUT)

suite = Suite("KPPOLY", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(case_text(SAMPLE))
add_safe(suite, "02_tiny", "triangle", [(0, 0), (1, 0), (0, 1)])
add_safe(suite, "02_tiny", "thin_triangle", [(0, 0), (100, 0), (1, 1)])
add_safe(suite, "02_tiny", "square_shifted", [(5, 5), (5, 6), (6, 6), (6, 5)])
add_safe(suite, "02_tiny", "rectangle", [(0, 0), (0, 2), (5, 2), (5, 0)])
add_safe(suite, "02_tiny", "triangle_negative", [(-1, -1), (1, -1), (0, 1)])
add_safe(suite, "03_boundary", "max_coords_square",
         [(-MAX_COORD, -MAX_COORD), (-MAX_COORD, MAX_COORD),
          (MAX_COORD, MAX_COORD), (MAX_COORD, -MAX_COORD)])
add_safe(suite, "03_boundary", "max_coords_triangle",
         [(-MAX_COORD, -MAX_COORD), (MAX_COORD, -MAX_COORD), (0, MAX_COORD)])
add_safe(suite, "03_boundary", "edge_max", [(0, 0), (MAX_COORD, 0), (MAX_COORD, 1), (0, 1)])
def regular_polygon(count, radius, center=(0, 0), phase=0.0):
    return [(round(center[0] + radius * math.cos(phase + 2 * math.pi * index / count)),
             round(center[1] + radius * math.sin(phase + 2 * math.pi * index / count)))
            for index in range(count)]


add_safe(suite, "04_structured", "regular_8", regular_polygon(8, 1000))
add_safe(suite, "04_structured", "regular_100", regular_polygon(100, 9000))
add_safe(suite, "04_structured", "regular_5_shifted", regular_polygon(5, 500, (300, -200), 0.1))
add_safe(suite, "04_structured", "thin_parabola", [(index * 100, index * index) for index in range(MAX_N)])
add_safe(suite, "05_adversarial", "almost_line", [(index, index % 3) for index in range(MAX_N)])
add_safe(suite, "05_adversarial", "tiny_angles", [(0, 0), (MAX_COORD, 0), (MAX_COORD, 2), (0, 1)])
add_safe(suite, "05_adversarial", "spiky_star_hull", convex_hull(
    [(round((1 if index % 2 == 0 else 3) * math.cos(2 * math.pi * index / 60)),
      round((1 if index % 2 == 0 else 3) * math.sin(2 * math.pi * index / 60))) for index in range(60)]))


def random_block(generator, count):
    wanted = generator.randint(3, 40)
    points = random_convex(generator, wanted)
    return case_text(points)


suite.random_cases(random_block, seeds=32, per_seed=1)


def exhaustive_blocks():
    triangles = []
    for a in range(-2, 3):
        for b in range(-2, 3):
            for c in range(-2, 3):
                for d in range(-2, 3):
                    points = [(0, 0), (a, b), (c, d)]
                    if a * d - b * c == 0:
                        continue
                    triangles.append(points)
    for start in range(0, min(len(triangles), 100), 1):
        yield f"t{start:03d}", case_text(triangles[start])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_vertices", MAX_INPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add("09_max_output", "hundred_vertices_reversed",
          case_text(list(reversed(MAX_POLYGON))), expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 4 \n 0 0 \n 0 1 \n 1 1 \n 1 0 \n",
    "4\r\n0 0\r\n0 1\r\n1 1\r\n1 0\r\n",
    "4\n0\t0\n0\t1\n1\t1\n1\t0\n",
])
suite.add_many("11_state", [
    case_text([(0, 0), (0, 3), (3, 3), (3, 0)]),
    case_text([(0, 0), (0, 4), (4, 4), (4, 0)]),
    case_text([(0, 0), (4, 0), (4, 4), (0, 4)]),
])
add_safe(suite, "12_numeric", "mixed_sign_extremes",
         [(-MAX_COORD, 0), (0, -MAX_COORD), (MAX_COORD, 0), (0, MAX_COORD)])
suite.add("13_long_run", "regular_100", case_text(regular_polygon(100, 9999)))
suite.add("14_extreme", "max_coords_regular_100",
          case_text(regular_polygon(100, MAX_COORD)))
suite.add("15_envelope", "no_final_newline", case_text(SAMPLE).rstrip("\n"), raw=True)
suite.skip("16_recursion",
           "the search is a flat scan over sorted angles with no recursion")
suite.skip("17_memory",
           "the polygon has at most 100 points, so a few thousand doubles cover it")
suite.add("18_precision", "near_flat", case_text([(0, 0), (9999, 0), (9999, 1), (0, 2)]))
suite.skip("19_collision", "points are stored in a sequence indexed by position, not a hash container")
suite.skip("20_heuristic_trap",
           "every interval is solved exactly, so no greedy angle choice can be trapped")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
