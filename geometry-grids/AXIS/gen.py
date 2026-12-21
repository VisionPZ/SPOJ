#!/usr/bin/env python3
import random
import sys
from fractions import Fraction
from math import gcd
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

CODE = "AXIS"
SAMPLE = """4
-10 0
10 0
10 10
10 -10
4
-10 0
10 1
10 10
10 -10
6
-1000 30
-100 20
-10 10
1000 30
100 20
10 10
-1
"""


def has_axis(points):
    n = len(points)
    sum_x = sum(x for x, y in points)
    sum_y = sum(y for x, y in points)
    scaled = [(n * x - sum_x, n * y - sum_y) for x, y in points]
    point_set = set(scaled)
    farthest = max(scaled, key=lambda point: point[0] ** 2 + point[1] ** 2)
    radius_squared = farthest[0] ** 2 + farthest[1] ** 2
    candidates = set()
    for point in scaled:
        if point[0] ** 2 + point[1] ** 2 != radius_squared:
            continue
        if point == farthest:
            dx, dy = farthest
            if dx == 0 and dy == 0:
                continue
        else:
            dx, dy = farthest[1] - point[1], point[0] - farthest[0]
        divisor = gcd(abs(dx), abs(dy))
        if divisor:
            dx //= divisor
            dy //= divisor
        if dx < 0 or (dx == 0 and dy < 0):
            dx, dy = -dx, -dy
        candidates.add((dx, dy))
    for dx, dy in candidates:
        norm = dx * dx + dy * dy
        valid = True
        for x, y in scaled:
            dot = x * dx + y * dy
            num_x = 2 * dot * dx - norm * x
            num_y = 2 * dot * dy - norm * y
            if num_x % norm or num_y % norm or (num_x // norm, num_y // norm) not in point_set:
                valid = False
                break
        if valid:
            return True
    return False


def reflect(point, center, direction):
    px, py = point
    cx, cy = center
    ux, uy = direction
    norm = ux * ux + uy * uy
    dot = (px - cx) * ux + (py - cy) * uy
    proj_x = Fraction(cx) + Fraction(dot * ux, norm)
    proj_y = Fraction(cy) + Fraction(dot * uy, norm)
    return 2 * proj_x - px, 2 * proj_y - py


def has_axis_brute(points):
    n = len(points)
    point_set = set(points)
    for i in range(n):
        for j in range(i + 1, n):
            xi, yi = points[i]
            xj, yj = points[j]
            candidates = [
                ((Fraction(xi), Fraction(yi)), (xj - xi, yj - yi)),
                ((Fraction(xi + xj, 2), Fraction(yi + yj, 2)), (yi - yj, xj - xi)),
            ]
            for center, direction in candidates:
                if direction == (0, 0):
                    continue
                if all(reflect(point, center, direction) in point_set for point in points):
                    return True
    return False


def oracle(text):
    tokens = text.split()
    index = 0
    lines = []
    while index < len(tokens):
        count = int(tokens[index])
        index += 1
        if count == -1:
            break
        points = []
        for _ in range(count):
            points.append((int(tokens[index]), int(tokens[index + 1])))
            index += 2
        lines.append("Y" if has_axis(points) else "N")
    return "\n".join(lines) + "\n"


def test_text(point_sets):
    parts = []
    for points in point_sets:
        parts.append(str(len(points)))
        for x, y in points:
            parts.append(f"{x} {y}")
    parts.append("-1")
    return "\n".join(parts) + "\n"


def random_block(rng, per_seed):
    sets = []
    for _ in range(8):
        count = rng.randint(3, per_seed)
        span = rng.choice([3, 10, 2000])
        points = set()
        while len(points) < count:
            points.add((rng.randint(-span, span), rng.randint(-span, span)))
        if rng.random() < 0.4:
            half = list(points)[:count // 2]
            mirrored = half + [(x, -y) for x, y in half]
            while len(mirrored) < count:
                mirrored.append((rng.randint(-span, span), rng.randint(-span, span)))
            points = set(mirrored[:count])
        sets.append(sorted(points))
    return test_text(sets)


def exhaustive_inputs():
    grid = [(x, y) for x in range(3) for y in range(3)]
    sets = []
    for i in range(len(grid)):
        for j in range(i + 1, len(grid)):
            for k in range(j + 1, len(grid)):
                sets.append([grid[i], grid[j], grid[k]])
    return [("triangles", test_text(sets))]


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=10000, max_output_bytes=2)

    assert oracle(SAMPLE) == "Y\nN\nY\n"
    rng = random.Random(31)
    for _ in range(150):
        count = rng.randint(3, 10)
        points = set()
        while len(points) < count:
            points.add((rng.randint(-4, 4), rng.randint(-4, 4)))
        points = sorted(points)
        assert has_axis(points) == has_axis_brute(points), points

    suite.sample(SAMPLE)

    suite.add("02_tiny", "equilateral", test_text([[(0, 0), (2, 0), (1, 3)]]))
    suite.add("02_tiny", "scalene", test_text([[(0, 0), (3, 0), (1, 2)]]))
    suite.add("02_tiny", "collinear", test_text([[(0, 0), (1, 1), (2, 2)]]))
    suite.add("02_tiny", "isosceles_vertical", test_text([[(0, 0), (0, 5), (4, 2)]]))

    suite.add("03_boundary", "extreme_corners",
              test_text([[(-2000, -2000), (2000, -2000), (2000, 2000), (-2000, 2000)]]))
    suite.add("03_boundary", "extreme_line",
              test_text([[(-2000, 0), (0, 0), (2000, 0)]]))
    suite.add("03_boundary", "one_off_symmetry",
              test_text([[(-2000, 0), (2000, 0), (0, 2000), (0, -1999)]]))
    suite.add("03_boundary", "max_coordinates",
              test_text([[(-2000, -2000), (2000, 2000), (-2000, 2000), (2000, -2000)]]))
    base_circle = [(3, 4), (4, 3), (-3, 4), (3, -4), (4, -3), (-4, 3),
                   (-3, -4), (-4, -3), (5, 0), (0, 5), (-5, 0), (0, -5)]
    circle_points = [(x * 400, y * 400) for x, y in base_circle]
    filler_rng = random.Random(818)
    while len(circle_points) < 999:
        candidate = (filler_rng.randint(-1500, 1500), filler_rng.randint(-1500, 1500))
        if candidate not in circle_points:
            circle_points.append(candidate)
    suite.add("05_adversarial", "many_equal_radius", test_text([circle_points]))

    suite.add("04_structured", "square", test_text([[(0, 0), (2, 0), (2, 2), (0, 2)]]))
    suite.add("04_structured", "hexagon",
              test_text([[(2, 0), (1, 1), (-1, 1), (-2, 0), (-1, -1), (1, -1)]]))
    suite.add("04_structured", "cross", test_text([[(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)]]))
    suite.add("04_structured", "regular_octagon",
              test_text([[(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1),
                          (0, -1), (1, -1)]]))
    suite.add("04_structured", "rectangle_asymmetric",
              test_text([[(0, 0), (4, 0), (4, 2), (0, 2), (4, 1)]]))

    suite.random_cases(random_block, seeds=32, per_seed=20)

    suite.exhaustive_cases(exhaustive_inputs)

    rng = random.Random(2048)
    max_points = []
    while len(max_points) < 1000:
        max_points.append((rng.randint(-2000, 2000), rng.randint(-2000, 2000)))
    max_points = list(dict.fromkeys(max_points))[:1000]
    suite.add("08_max_input", "thousand_points", test_text([max_points]))

    suite.add("09_max_output", "yes_line", test_text([[(0, 0), (1, 0), (0, 1)]]))

    suite.add("10_format", "extra_spaces", " 3 \n 0 0 \n 2 0 \n 1 3 \n -1 \n")
    suite.add("10_format", "tabs", "3\n0\t0\n2\t0\n1\t3\n-1\n")
    suite.add("10_format", "carriage_returns", "3\r\n0 0\r\n2 0\r\n1 3\r\n-1\r\n")
    suite.add("10_format", "blank_lines", "\n3\n\n0 0\n\n2 0\n1 3\n\n-1\n")

    suite.add("11_state", "same_twice",
              "3\n0 0\n2 0\n1 3\n3\n0 0\n2 0\n1 3\n-1\n")
    suite.add("11_state", "mixed_blocks",
              "3\n0 0\n2 0\n1 3\n3\n0 0\n3 0\n1 2\n-1\n")
    suite.add("11_state", "repeat_many",
              "4\n0 0\n2 0\n2 2\n0 2\n" * 5 + "-1\n")

    suite.add("12_numeric", "max_values",
              test_text([[(2000, 2000), (-2000, -2000), (2000, -2000)]]))
    suite.add("12_numeric", "min_values",
              test_text([[(-1, -1), (1, 1), (-1, 1)]]))

    suite.add("13_long_run", "repeated_maximum",
              test_text([max_points, max_points[::-1], max_points[::2] + max_points[:500]]))

    symmetric = []
    rng = random.Random(77)
    upper = set()
    while len(upper) < 500:
        upper.add((rng.randint(-2000, 2000), rng.randint(1, 2000)))
    upper = sorted(upper)
    symmetric = upper + [(x, -y) for x, y in upper]
    suite.add("14_extreme", "combined_maxima",
              test_text([symmetric, [(x, x) for x in range(-500, 500)]]))

    suite.add("15_envelope", "no_trailing_newline",
              "3\n0 0\n2 0\n1 3\n-1", raw=True)
    suite.add("15_envelope", "leading_zeros",
              "0003\n0000 0000\n0002 0000\n0001 0003\n-1\n")
    suite.add("15_envelope", "one_token_per_line",
              "3\n0\n0\n2\n0\n1\n3\n-1\n")
    suite.add("15_envelope", "crlf_trailing_spaces",
              "3  \r\n0 0  \r\n2 0  \r\n1 3  \r\n-1\r\n")

    suite.add("17_memory", "full_size",
              test_text([[(x * 4, y * 4) for x in range(-250, 250) for y in (-1, 1)]]))

    suite.skip("16_recursion",
               "the solution iterates over candidate directions; there is no recursion")
    suite.skip("18_precision",
               "the reflection is verified with exact integer arithmetic; no floating point")
    suite.skip("19_collision",
               "the solution sorts points and binary searches them; no hash container is used")
    suite.skip("20_heuristic_trap",
               "the candidate set provably contains every symmetry axis; no heuristic is used")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
