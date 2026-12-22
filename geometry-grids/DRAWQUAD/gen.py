#!/usr/bin/env python3
import itertools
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

CODE = "DRAWQUAD"
MAX_COORD = 10 ** 7
SAMPLE = ("6\n-100 0\n100 0\n-100 50\n0 55\n0 -65\n1 1\n"
          "4\n-1 0\n10000 0\n0 0\n0 1\n-1\n")
SAMPLE_ANSWERS = ["12000.0", "5000.5"]
BRUTE_LIMIT = 12


def orientation(first, second, third):
    return ((second[0] - first[0]) * (third[1] - first[1])
            - (second[1] - first[1]) * (third[0] - first[0]))


def on_segment(first, second, third):
    return (min(first[0], second[0]) <= third[0] <= max(first[0], second[0])
            and min(first[1], second[1]) <= third[1] <= max(first[1], second[1]))


def segments_intersect(a1, a2, b1, b2):
    o1 = orientation(a1, a2, b1)
    o2 = orientation(a1, a2, b2)
    o3 = orientation(b1, b2, a1)
    o4 = orientation(b1, b2, a2)
    if (((o1 > 0 and o2 < 0) or (o1 < 0 and o2 > 0))
            and ((o3 > 0 and o4 < 0) or (o3 < 0 and o4 > 0))):
        return True
    if o1 == 0 and on_segment(a1, a2, b1):
        return True
    if o2 == 0 and on_segment(a1, a2, b2):
        return True
    if o3 == 0 and on_segment(b1, b2, a1):
        return True
    if o4 == 0 and on_segment(b1, b2, a2):
        return True
    return False


def is_simple(polygon):
    count = len(polygon)
    for first in range(count):
        for second in range(first + 1, count):
            gap = (second - first) % count
            if gap in (0, 1, count - 1):
                continue
            if segments_intersect(polygon[first], polygon[(first + 1) % count],
                                  polygon[second], polygon[(second + 1) % count]):
                return False
    return True


def twice_area(polygon):
    total = 0
    count = len(polygon)
    for index in range(count):
        x1, y1 = polygon[index]
        x2, y2 = polygon[(index + 1) % count]
        total += x1 * y2 - x2 * y1
    return abs(total)


def brute_case(points):
    best = 0
    for subset in itertools.combinations(points, 4):
        anchor = subset[0]
        for order in itertools.permutations(subset[1:]):
            polygon = (anchor,) + order
            if not is_simple(polygon):
                continue
            area = twice_area(polygon)
            if area > best:
                best = area
    return best


def convex_hull(points):
    ordered = sorted(set(points))
    if len(ordered) <= 2:
        return ordered

    def turn(origin, first, second):
        return ((first[0] - origin[0]) * (second[1] - origin[1])
                - (first[1] - origin[1]) * (second[0] - origin[0]))

    lower = []
    for point in ordered:
        while len(lower) >= 2 and turn(lower[-2], lower[-1], point) <= 0:
            lower.pop()
        lower.append(point)
    upper = []
    for point in reversed(ordered):
        while len(upper) >= 2 and turn(upper[-2], upper[-1], point) <= 0:
            upper.pop()
        upper.append(point)
    return lower[:-1] + upper[:-1]


def wide_case(points):
    hull = convex_hull(points)
    hull_x = [point[0] for point in hull]
    hull_y = [point[1] for point in hull]
    hull_count = len(hull)
    best = 0
    for first in range(len(points)):
        x1, y1 = points[first]
        for second in range(first + 1, len(points)):
            vx = points[second][0] - x1
            vy = points[second][1] - y1
            max_cross = None
            min_cross = None
            for index in range(hull_count):
                value = vx * (hull_y[index] - y1) - vy * (hull_x[index] - x1)
                if max_cross is None or value > max_cross:
                    max_cross = value
                if min_cross is None or value < min_cross:
                    min_cross = value
            if max_cross > 0 and min_cross < 0:
                candidate = max_cross - min_cross
                if candidate > best:
                    best = candidate
    return best


def format_area(twice):
    return f"{twice // 2}.{5 if twice % 2 else 0}"


def solve_points(points):
    if len(points) <= BRUTE_LIMIT:
        return brute_case(points)
    return wide_case(points)


def oracle(text):
    tokens = text.split()
    cursor = 0
    lines = []
    while cursor < len(tokens):
        count = int(tokens[cursor])
        cursor += 1
        if count == -1:
            break
        points = []
        for _ in range(count):
            points.append((int(tokens[cursor]), int(tokens[cursor + 1])))
            cursor += 2
        lines.append(format_area(solve_points(points)))
    return "\n".join(lines) + "\n"


def all_collinear(points):
    for index in range(2, len(points)):
        if orientation(points[0], points[1], points[index]) != 0:
            return False
    return True


def random_points(rng, count, low, high):
    chosen = set()
    while len(chosen) < count:
        chosen.add((rng.randint(low, high), rng.randint(low, high)))
    points = list(chosen)
    rng.shuffle(points)
    return points


def circle_points(count, radius=MAX_COORD):
    points = []
    for index in range(count):
        angle = 2 * math.pi * index / count
        points.append((round(radius * math.cos(angle)), round(radius * math.sin(angle))))
    return list(dict.fromkeys(points))


def case_text(cases):
    chunks = []
    for points in cases:
        chunks.append(str(len(points)) + "\n")
        chunks.append("".join(f"{x} {y}\n" for x, y in points))
    chunks.append("-1\n")
    return "".join(chunks)


def main():
    square_points = [(0, 0), (4, 0), (4, 4), (0, 4)]
    concave_points = [(0, 0), (6, 0), (0, 6), (1, 1)]
    flat_points = [(-5, 0), (0, 0), (5, 0), (0, 3)]

    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=18000, max_output_bytes=1200)

    assert oracle(SAMPLE) == "\n".join(SAMPLE_ANSWERS) + "\n"
    check_rng = random.Random(97)
    for _ in range(60):
        size = check_rng.randint(4, 9)
        points = random_points(check_rng, size, -6, 6)
        if all_collinear(points):
            continue
        assert brute_case(points) == wide_case(points), points

    suite.sample(SAMPLE)

    suite.add("02_tiny", "mixed_four", case_text([
        [(0, 0), (2, 0), (2, 2), (0, 2)],
        [(0, 0), (4, 0), (0, 4), (1, 1)],
        [(0, 0), (1, 0), (2, 0), (0, 1)],
        [(-1, -1), (1, -1), (0, 1), (0, 0)],
    ]))
    suite.add("02_tiny", "minimal_pair", case_text([
        [(0, 0), (1, 0), (0, 1), (1, 1)],
        [(0, 0), (1, 0), (2, 0), (0, 1)],
    ]))

    boundary_rng = random.Random(303)
    ring = [(-MAX_COORD, -MAX_COORD), (MAX_COORD, -MAX_COORD),
            (MAX_COORD, MAX_COORD), (-MAX_COORD, MAX_COORD)]
    inside = random_points(boundary_rng, 996, -MAX_COORD + 1, MAX_COORD - 1)
    suite.add("03_boundary", "coordinate_extremes", case_text([
        ring,
        [(-MAX_COORD, 0), (MAX_COORD, 0), (0, 1), (0, -1)],
        [(MAX_COORD, MAX_COORD), (-MAX_COORD, MAX_COORD), (0, MAX_COORD - 1), (0, 0)],
    ]))
    suite.add("03_boundary", "n_max_square", case_text([ring + inside]))

    grid = [(x, y) for x in range(31) for y in range(31)]
    suite.add("04_structured", "grid", case_text([grid]))
    suite.add("04_structured", "line_and_peak",
              case_text([[(x, 0) for x in range(-499, 500)] + [(0, 1)]]))
    suite.add("04_structured", "circle", case_text([circle_points(200)]))
    cluster_rng = random.Random(404)
    suite.add("04_structured", "clusters", case_text([
        [(index, index % 3) for index in range(300)]
        + [(MAX_COORD - cluster_rng.randint(0, 200), -cluster_rng.randint(0, 200))
           for index in range(300)]
    ]))
    suite.add("04_structured", "alternating", case_text([
        [((-MAX_COORD if index % 2 else MAX_COORD), index * 10000 - 5000000)
         for index in range(1000)]
    ]))

    adversarial_rng = random.Random(505)
    suite.add("05_adversarial", "twenty_medium_cases", case_text(
        [random_points(adversarial_rng, 100, -MAX_COORD, MAX_COORD) for _ in range(20)]))
    suite.add("05_adversarial", "circle_all_hull", case_text([circle_points(250)]))
    suite.add("05_adversarial", "thin_sliver", case_text([
        [(index * 20000 - 2000000, index % 2) for index in range(200)]
    ]))
    suite.add("05_adversarial", "many_small_cases", case_text(
        [random_points(adversarial_rng, 5, -MAX_COORD, MAX_COORD) for _ in range(300)]))

    def random_block(rng, per_seed):
        cases = []
        for _ in range(per_seed):
            size = rng.randint(4, 9)
            span = rng.choice([3, 10, 1000, MAX_COORD])
            points = random_points(rng, size, -span, span)
            while all_collinear(points):
                points = random_points(rng, size, -span, span)
            cases.append(points)
        return case_text(cases)

    suite.random_cases(random_block, seeds=32, per_seed=200)

    def exhaustive_inputs():
        grid_points = [(x, y) for x in range(3) for y in range(3)]
        cases = []
        for subset in itertools.combinations(grid_points, 4):
            if all_collinear(list(subset)):
                continue
            cases.append(list(subset))
        yield "four_from_three_by_three", case_text(cases)

    suite.exhaustive_cases(exhaustive_inputs)

    max_rng = random.Random(808)
    suite.add("08_max_input", "n_max_random",
              case_text([random_points(max_rng, 1000, -MAX_COORD, MAX_COORD)]))

    output_rng = random.Random(909)
    suite.add("09_max_output", "hundred_lines", case_text(
        [random_points(output_rng, 10, -MAX_COORD, MAX_COORD) for _ in range(100)]))

    suite.add("10_format", "spaces",
              "  6 \n -100  0 \n100 0\n-100 50\n0 55\n0 -65\n1 1\n 4\n-1 0\n10000 0\n0 0\n0 1\n -1 \n",
              raw=True)
    suite.add("10_format", "tabs",
              "6\n-100\t0\n100\t0\n-100\t50\n0\t55\n0\t-65\n1\t1\n4\n-1\t0\n10000\t0\n0\t0\n0\t1\n-1\n")
    suite.add("10_format", "carriage_returns",
              "6\r\n-100 0\r\n100 0\r\n-100 50\r\n0 55\r\n0 -65\r\n1 1\r\n"
              "4\r\n-1 0\r\n10000 0\r\n0 0\r\n0 1\r\n-1\r\n")
    suite.add("10_format", "blank_lines",
              "\n6\n\n-100 0\n100 0\n-100 50\n0 55\n0 -65\n1 1\n\n4\n-1 0\n10000 0\n0 0\n0 1\n\n-1\n")

    state_block = [square_points, concave_points, flat_points]
    suite.add("11_state", "same_twice", case_text([square_points, square_points]))
    suite.add("11_state", "mixed", case_text(state_block + state_block))
    suite.add("11_state", "block_repeated", case_text(state_block * 5))

    suite.add("12_numeric", "max_square", case_text([ring]))
    suite.add("12_numeric", "max_thin", case_text([
        [(-MAX_COORD, -MAX_COORD), (MAX_COORD, MAX_COORD),
         (-MAX_COORD, MAX_COORD - 1), (MAX_COORD, -MAX_COORD + 1)]]))
    suite.add("12_numeric", "half_units", case_text([
        [(0, 0), (3, 0), (0, 1), (1, 0)],
        [(-1, 0), (9999, 0), (0, 0), (0, 1)],
        [(-MAX_COORD, -1), (MAX_COORD, 0), (0, 1), (0, 0)],
    ]))

    long_rng = random.Random(1313)
    long_cases = [random_points(long_rng, 1000, -MAX_COORD, MAX_COORD)]
    long_cases.extend(random_points(long_rng, 100, -MAX_COORD, MAX_COORD) for _ in range(40))
    suite.add("13_long_run", "max_then_many", case_text(long_cases))

    extreme_rng = random.Random(1414)
    extreme_cases = [random_points(extreme_rng, 1000, -MAX_COORD, MAX_COORD)]
    extreme_cases.extend(random_points(extreme_rng, 200, -MAX_COORD, MAX_COORD) for _ in range(20))
    suite.add("14_extreme", "combined", case_text(extreme_cases))

    suite.add("15_envelope", "no_trailing_newline",
              "4\n0 0\n4 0\n0 4\n1 1\n-1", raw=True)
    suite.add("15_envelope", "leading_zeros",
              "0004\n0000000 0000000\n0004 0\n0 0004\n0001 0001\n-01\n")
    suite.add("15_envelope", "tabs_crlf",
              "4\r\n0\t0\r\n4\t0\r\n0\t4\r\n1\t1\r\n-1\r\n")
    suite.add("15_envelope", "blank_separators",
              "\n\n4\n\n0 0\n\n4 0\n0 4\n\n1 1\n\n-1\n\n")
    suite.add("15_envelope", "trailing_spaces",
              "4 \n0 0 \n4 0 \n0 4 \n1 1 \n-1 \n", raw=True)

    memory_rng = random.Random(1717)
    memory_cases = [random_points(memory_rng, 1000, -MAX_COORD, MAX_COORD)]
    memory_cases.extend(random_points(memory_rng, 100, -MAX_COORD, MAX_COORD) for _ in range(50))
    suite.add("17_memory", "largest_buffers", case_text(memory_cases))

    suite.add("18_precision", "half_ties", case_text([
        [(0, 0), (3, 0), (0, 1), (1, 0)],
        [(-1, 0), (10000, 0), (0, 0), (0, 1)],
        [(-MAX_COORD, -1), (MAX_COORD, 0), (0, 1), (0, 0)],
        [(MAX_COORD, MAX_COORD), (-MAX_COORD, -MAX_COORD + 1), (0, 0), (1, -1)],
    ]))

    suite.add("20_heuristic_trap", "concave_beats_hull", case_text([
        [(0, 2), (2, -2), (-2, -2), (-1, -1)],
        [(0, 0), (10, 0), (0, 10), (1, 1)],
    ]))

    suite.skip("16_recursion",
               "The statement asks for a maximum over point quadruples; the solution uses flat nested loops with no recursion.")
    suite.skip("19_collision",
               "The statement gives integer point coordinates only, and the solution stores them in plain sequences, so no hash container can collide.")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
