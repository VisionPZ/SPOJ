#!/usr/bin/env python3
import random
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

CODE = "JARA"
COORD_LIMIT = 10000
MAX_FENCES = 100000
MAX_INPUT_TARGET = 2000000
MAX_OUTPUT_TARGET = 12000
SAMPLE = (
    "9\n"
    "-50 0 0 0\n"
    "0 0 50 0\n"
    "-50 0 0 50\n"
    "0 50 50 0\n"
    "-50 0 0 -50\n"
    "0 -50 50 0\n"
    "0 0 0 -50\n"
    "0 -50 50 -50\n"
    "50 -50 50 0\n"
    "2\n"
    "0 1 2 3\n"
    "0 0 2 2\n"
    "-1\n"
)


def oracle(text):
    tokens = text.split()
    position = 0
    answers = []
    while position < len(tokens):
        fence_count = int(tokens[position])
        position += 1
        if fence_count < 0:
            break
        adjacency = {}
        edge_count = 0
        for _ in range(fence_count):
            x0 = int(tokens[position])
            y0 = int(tokens[position + 1])
            x1 = int(tokens[position + 2])
            y1 = int(tokens[position + 3])
            position += 4
            first = (x0, y0)
            second = (x1, y1)
            adjacency.setdefault(first, []).append(second)
            adjacency.setdefault(second, []).append(first)
            edge_count += 1
        seen = set()
        component_count = 0
        for start in adjacency:
            if start in seen:
                continue
            component_count += 1
            seen.add(start)
            queue = deque([start])
            while queue:
                current = queue.popleft()
                for neighbor in adjacency[current]:
                    if neighbor not in seen:
                        seen.add(neighbor)
                        queue.append(neighbor)
        answers.append(str(edge_count - len(adjacency) + component_count))
    return "\n".join(answers) + "\n"


def render_case(segments):
    lines = [str(len(segments))]
    for (x0, y0), (x1, y1) in segments:
        lines.append(f"{x0} {y0} {x1} {y1}")
    return "\n".join(lines) + "\n"


def render_input(cases):
    return "".join(render_case(case) for case in cases) + "-1\n"


def one_case(segments):
    return render_input([segments])


def orient(p, q, r):
    return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])


def on_segment(p, q, r):
    return (min(p[0], r[0]) <= q[0] <= max(p[0], r[0]) and
            min(p[1], r[1]) <= q[1] <= max(p[1], r[1]))


def segments_intersect(a, b, c, d):
    o1 = orient(a, b, c)
    o2 = orient(a, b, d)
    o3 = orient(c, d, a)
    o4 = orient(c, d, b)
    if o1 != 0 and o2 != 0 and o3 != 0 and o4 != 0:
        if (o1 > 0) != (o2 > 0) and (o3 > 0) != (o4 > 0):
            return True
    if o1 == 0 and on_segment(a, c, b):
        return True
    if o2 == 0 and on_segment(a, d, b):
        return True
    if o3 == 0 and on_segment(c, a, d):
        return True
    if o4 == 0 and on_segment(c, b, d):
        return True
    return False


def segments_conflict(a, b, c, d):
    if not segments_intersect(a, b, c, d):
        return False
    shared = None
    if a == c or a == d:
        shared = a
    elif b == c or b == d:
        shared = b
    if shared is None:
        return True
    for point in (c, d):
        if point != shared and on_segment(a, point, b):
            return True
    for point in (a, b):
        if point != shared and on_segment(c, point, d):
            return True
    return False


def random_planar_case(rng, wanted, coord_limit=COORD_LIMIT):
    points = []
    segments = []
    attempts = 0
    attempt_limit = wanted * 80 + 200
    while len(segments) < wanted and attempts < attempt_limit:
        attempts += 1
        if points and rng.random() < 0.5:
            first = rng.choice(points)
        else:
            first = (rng.randint(-coord_limit, coord_limit),
                     rng.randint(-coord_limit, coord_limit))
        if points and rng.random() < 0.5:
            second = rng.choice(points)
        else:
            second = (rng.randint(-coord_limit, coord_limit),
                      rng.randint(-coord_limit, coord_limit))
        if first == second:
            continue
        if any(segments_conflict(first, second, c, d) for c, d in segments):
            continue
        segments.append((first, second))
        if first not in points:
            points.append(first)
        if second not in points:
            points.append(second)
    return segments


def grid_segments(width, height, spacing, origin_x, origin_y, cap=None):
    segments = []

    def full():
        return cap is not None and len(segments) >= cap

    for row in range(height):
        for col in range(width - 1):
            if full():
                return segments
            segments.append(((origin_x + col * spacing, origin_y + row * spacing),
                             (origin_x + (col + 1) * spacing, origin_y + row * spacing)))
    for row in range(height - 1):
        for col in range(width):
            if full():
                return segments
            segments.append(((origin_x + col * spacing, origin_y + row * spacing),
                             (origin_x + col * spacing, origin_y + (row + 1) * spacing)))
    return segments


def grid_case(width, height, spacing, origin_x, origin_y, cap=None):
    segments = grid_segments(width, height, spacing, origin_x, origin_y, cap)
    if cap is not None:
        assert len(segments) == cap, len(segments)
    for (x0, y0), (x1, y1) in segments:
        for value in (x0, y0, x1, y1):
            assert -COORD_LIMIT <= value <= COORD_LIMIT, value
    return render_input([segments])


def snake_segments(row_length, row_count):
    segments = []
    for row in range(row_count):
        if row % 2 == 0:
            columns = range(row_length)
        else:
            columns = range(row_length - 1, -1, -1)
        previous = (columns[0], row)
        for column in columns:
            current = (column, row)
            if current != previous:
                segments.append((previous, current))
            previous = current
        if row + 1 < row_count:
            segments.append(((previous[0], row), (previous[0], row + 1)))
    return segments


def exhaustive_inputs():
    base_points = [(0, 0), (2, 0), (3, 2), (2, 4), (0, 4), (-1, 2)]
    edges = [(base_points[index], base_points[(index + 1) % 6]) for index in range(6)]
    edges += [(base_points[0], base_points[2]), (base_points[0], base_points[3])]
    cases = []
    for mask in range(1, 1 << len(edges)):
        cases.append([edges[index] for index in range(len(edges)) if (mask >> index) & 1])
    yield "all_subsets", render_input(cases)


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=MAX_INPUT_TARGET,
                  max_output_bytes=MAX_OUTPUT_TARGET)

    assert oracle(SAMPLE) == "4\n0\n"
    assert oracle("1\n0 0 1 0\n-1\n") == "0\n"
    assert oracle("4\n0 0 1 0\n0 0 1 0\n0 0 1 0\n0 0 1 0\n-1\n") == "3\n"
    assert oracle("3\n0 0 1 0\n1 0 2 0\n2 0 0 0\n-1\n") == "1\n"

    suite.sample(SAMPLE)

    suite.add_many("02_tiny", [
        one_case([((0, 0), (1, 1))]),
        one_case([((0, 0), (1, 1)), ((0, 0), (2, 0))]),
        one_case([((0, 0), (1, 1)), ((5, 5), (6, 7))]),
        one_case([((-10000, -10000), (-9999, -10000))]),
    ])

    suite.add_many("03_boundary", [
        one_case([((-10000, -10000), (10000, 10000))]),
        one_case([((-10000, 10000), (10000, -10000))]),
        one_case([((-10000, 0), (10000, 0))]),
        one_case([((0, -10000), (0, 10000))]),
        one_case([((-10000, -10000), (-10000, 10000)), ((-10000, 10000), (10000, 10000))]),
    ])

    chain = [((index, 0), (index + 1, 0)) for index in range(64)]
    zigzag = [((index, index % 2), (index + 1, (index + 1) % 2)) for index in range(64)]
    fan = [((0, 0), (index, 100)) for index in range(1, 65)]
    duplicates = [((3, 5), (9, 11))] * 6
    suite.add_many("04_structured", [
        one_case(chain),
        one_case(zigzag),
        one_case(fan),
        one_case(duplicates),
        one_case(chain[:10] + zigzag[:10] + duplicates),
    ])

    disjoint_pairs = [(((index % 200) * 2, (index // 200) * 2),
                       ((index % 200) * 2 + 1, (index // 200) * 2)) for index in range(50000)]
    suite.add("05_adversarial", "max_parallel",
              render_input([[((0, 0), (1, 0))] * MAX_FENCES]))
    suite.add("05_adversarial", "dense_grid", grid_case(100, 100, 1, 0, 0))
    suite.add("05_adversarial", "many_components", one_case(disjoint_pairs))
    suite.add("05_adversarial", "snake_path", one_case(snake_segments(200, 100)))

    suite.random_cases(
        lambda rng, per_seed: render_input([random_planar_case(rng, per_seed)]),
        seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_inputs)

    suite.add("08_max_input", "grid_full",
              grid_case(225, 224, 89, -9999, -9999, cap=MAX_FENCES))

    many_small_cases = []
    for index in range(6000):
        shift = index - 3000
        many_small_cases.append([((shift, index % 97), (shift + 1, index % 89))])
    suite.add("09_max_output", "many_cases", render_input(many_small_cases))

    suite.add_many("10_format", [
        "1\n  0   0   1   1  \n-1\n",
        "1\n\n0 0 1 1\n\n-1\n",
        "1\r\n0 0 1 1\r\n-1\r\n",
        "1\n0\t0\t1\t1\n-1\n",
        render_input([[((0, 0), (1, 1))]] * 2),
    ])

    triangle = [((0, 0), (4, 0)), ((4, 0), (0, 3)), ((0, 3), (0, 0))]
    square = [((10, 10), (20, 10)), ((20, 10), (20, 20)),
              ((20, 20), (10, 20)), ((10, 20), (10, 10))]
    suite.add_many("11_state", [
        render_input([triangle] * 40),
        render_input([triangle, square] * 20),
        render_input([square, triangle, triangle, square] * 10),
    ])

    suite.add_many("12_numeric", [
        one_case([((-10000, -10000), (10000, 10000))] * 20000),
        one_case([((-10000, 10000), (10000, -10000))] * 15000),
        grid_case(225, 224, 87, -9999, -9999, cap=MAX_FENCES),
        one_case([((-10000, 0), (10000, 0))] * 50000),
    ])

    long_cases = [grid_segments(225, 224, 1, 0, 0, MAX_FENCES) for _ in range(3)]
    suite.add("13_long_run", "max_fences_thrice", render_input(long_cases))

    extreme_cases = [
        grid_segments(225, 224, 88, -9999, -9999, MAX_FENCES),
        [((-10000, 10000), (10000, -10000))] * 30000,
    ] + [[((index, 0), (index + 1, 1))] for index in range(200)]
    suite.add("14_extreme", "combined_maxima", render_input(extreme_cases))

    suite.add("15_envelope", "no_trailing_newline", "1\n0 0 1 1\n-1", raw=True)
    suite.add("15_envelope", "leading_zeros",
              "1\n00000000000000000000 0000000000000001 "
              "0000000000000002 0000000000000003\n-1\n", raw=True)
    suite.add("15_envelope", "tabs_crlf", "1\r\n0\t0\t1\t1\r\n-1\r\n", raw=True)
    suite.add("15_envelope", "blank_only_separators",
              "\n\n1\n\n0 0 1 1\n\n\n-1\n\n", raw=True)
    suite.add("15_envelope", "trailing_spaces", "1\n0 0 1 1   \n-1   \n", raw=True)

    suite.add("17_memory", "grid_spacing_two",
              grid_case(225, 224, 2, 0, 0, cap=MAX_FENCES))

    suite.skip("16_recursion",
               "The statement describes flat segments with no nested structure, and the solution is an iterative union-find.")
    suite.skip("18_precision",
               "All coordinates and answers are integers, so the statement has no rounding or precision boundary.")
    suite.skip("19_collision",
               "Coordinates are compressed by sorting, so the solution uses no hash container that keys could collide in.")
    suite.skip("20_heuristic_trap",
               "Counting independent cycles is exact, so there is no greedy or heuristic choice to trap.")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds "
          f"({report['total_input_bytes']} in / {report['total_output_bytes']} out bytes)")


if __name__ == "__main__":
    main()
