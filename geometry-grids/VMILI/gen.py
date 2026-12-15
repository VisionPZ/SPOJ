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

SAMPLE = "4\n100 100\n200 100\n100 200\n300 300\n"


def cross(origin, a, b):
    return (a[0] - origin[0]) * (b[1] - origin[1]) - (a[1] - origin[1]) * (b[0] - origin[0])


def squared(a, b):
    return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2


def layers_monotone(points):
    remaining = sorted(points)
    count = 0
    while len(remaining) >= 3:
        hull = []
        for point in remaining:
            while len(hull) >= 2 and cross(hull[-2], hull[-1], point) <= 0:
                hull.pop()
            hull.append(point)
        lower = len(hull)
        for point in reversed(remaining[:-1]):
            while len(hull) > lower and cross(hull[-2], hull[-1], point) <= 0:
                hull.pop()
            hull.append(point)
        hull.pop()
        if len(hull) < 3:
            break
        count += 1
        taken = set(hull)
        remaining = [point for point in remaining if point not in taken]
    return count


def layers_jarvis(points):
    remaining = list(points)
    count = 0
    while len(remaining) >= 3:
        start = min(range(len(remaining)),
                    key=lambda index: (remaining[index][0], remaining[index][1]))
        hull = [start]
        current = start
        while True:
            best = None
            for index in range(len(remaining)):
                if index == current:
                    continue
                if best is None:
                    best = index
                    continue
                turn = cross(remaining[current], remaining[best], remaining[index])
                if turn < 0 or (turn == 0 and
                                squared(remaining[current], remaining[index]) >
                                squared(remaining[current], remaining[best])):
                    best = index
            if best is None or best == start:
                break
            hull.append(best)
            current = best
        if len(hull) < 3:
            break
        count += 1
        for index in sorted(hull, reverse=True):
            del remaining[index]
    return count


def random_points(generator, count, limit=10000):
    chosen = set()
    points = []
    while len(points) < count:
        point = (generator.randint(0, limit), generator.randint(0, limit))
        if point in chosen:
            continue
        chosen.add(point)
        points.append(point)
    return points


def fill_random(points, count, generator, limit=10000):
    seen = set(points)
    result = list(points)
    while len(result) < count:
        point = (generator.randint(0, limit), generator.randint(0, limit))
        if point in seen:
            continue
        seen.add(point)
        result.append(point)
    return result[:count]


def document(points):
    return f"{len(points)}\n" + "".join(f"{x} {y}\n" for x, y in points)


def nested_triangles(layers, center=5000, step=1):
    points = []
    for layer in range(1, layers + 1):
        radius = layer * step
        points.append((center - radius, center - radius))
        points.append((center + radius, center - radius))
        points.append((center, center + radius))
    return points


def square_boundary(per_side, size=10000):
    points = []
    for index in range(per_side):
        offset = index * size // per_side
        points.append((offset, 0))
        points.append((size, offset))
        points.append((size - offset, size))
        points.append((0, size - offset))
    return points


def grid(rows, cols, size=10000):
    return [(x * size // max(cols - 1, 1), y * size // max(rows - 1, 1))
            for y in range(rows) for x in range(cols)]


def circle_points(count, radius=4999, center=5000):
    seen = set()
    points = []
    step = 0
    while len(points) < count:
        angle = 2.0 * math.pi * step / 100000.0
        step += 1
        point = (round(center + radius * math.cos(angle)),
                 round(center + radius * math.sin(angle)))
        if point in seen:
            continue
        seen.add(point)
        points.append(point)
    return points


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    points = [(int(tokens[1 + 2 * index]), int(tokens[2 + 2 * index]))
              for index in range(count)]
    return f"{layers_monotone(points)}\n"


for trial in range(300):
    generator = random.Random(9100 + trial)
    count = generator.randint(3, 12)
    points = random_points(generator, count, limit=6)
    assert layers_monotone(points) == layers_jarvis(points), points


assert oracle(SAMPLE) == "1\n"
assert oracle(document([(0, 0), (1, 1), (2, 2)])) == "0\n"
assert oracle(document([(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1), (0, 2), (1, 2), (2, 2)])) == "2\n"

MAX_INPUT = document(random_points(random.Random(20261214), 4000))
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(nested_triangles(1333) + [(5000, 5000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "1333\n"

suite = Suite("VMILI", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    document([(0, 0), (1, 1), (2, 2)]),
    document([(0, 0), (2, 0), (0, 2)]),
    document([(0, 0), (0, 1), (1, 0), (1, 1)]),
    document(nested_triangles(2, center=5)),
    document([(0, 0), (0, 5), (5, 0), (5, 5), (2, 2)]),
    document([(0, 0), (10, 0), (5, 9)]),
])

suite.add_many("03_boundary", [
    document([(0, 0), (10000, 0), (0, 10000)]),
    document([(0, 0), (10000, 0), (10000, 10000), (0, 10000)]),
    document([(0, 0), (10000, 0), (0, 10000), (10000, 10000), (5000, 5000), (0, 5000), (5000, 0)]),
    document([(0, 0), (1, 0), (0, 1)]),
    document([(10000, 10000), (9999, 10000), (10000, 9999)]),
])

suite.add_many("04_structured", [
    document([(index, index) for index in range(100)]),
    document([(index, 100 - index) for index in range(100)]),
    document(grid(10, 10)),
    document(circle_points(200, radius=4999)),
    document([(index, 0 if index % 2 == 0 else 100) for index in range(100)]),
    document([(5000, index) for index in range(50)]),
])

suite.add_many("05_adversarial", [
    document(nested_triangles(100)),
    document([(index, index * index // 100) for index in range(100)]),
    document([(0, 0), (10000, 0), (0, 10000)] + [(9900, 50), (50, 9900), (100, 100)]),
    document([(index, 0) for index in range(500)] + [(250, 1), (250, 2)]),
    document([(0, 0), (10000, 10000), (0, 10000), (10000, 0), (5000, 5000)]),
])

suite.random_cases(lambda generator, count: document(
    random_points(generator, generator.randint(3, 4000))), seeds=32, per_seed=1)


def exhaustive_blocks():
    cells = [(x, y) for x in range(3) for y in range(2)]
    block = []
    for first in range(len(cells)):
        for second in range(first + 1, len(cells)):
            for third in range(second + 1, len(cells)):
                block.append(document([cells[first], cells[second], cells[third]]))
    for index in range(0, len(block), 10):
        for offset, text in enumerate(block[index:index + 10]):
            yield f"g{index + offset:03d}", text


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "random_full", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "nested_1333", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)

suite.add("10_format", "spaces_blank_lines",
          " 4 \n\n100 100\n 200 100 \n\n100 200\n300 300\n\n")
suite.add("10_format", "crlf",
          "5\r\n0 0\r\n0 5\r\n5 0\r\n5 5\r\n2 2\r\n")
suite.add("10_format", "tabs", "5\n0\t0\n0\t5\n5\t0\n5\t5\n2\t2\n")
suite.add("10_format", "leading_zeros",
          "0004\n000100 000100\n000200 000100\n000100 000200\n000300 000300\n")

state_points = random_points(random.Random(777), 400)
state_shuffled = list(state_points)
random.Random(778).shuffle(state_shuffled)
suite.add("11_state", "sorted_order", document(sorted(state_points)))
suite.add("11_state", "shuffled_order", document(state_shuffled))

suite.add_many("12_numeric", [
    document([(0, 0), (2500, 2500), (5000, 5000), (7500, 7500), (10000, 10000), (0, 10000), (10000, 0)]),
    document([(10000, index) for index in range(0, 10000, 3)]),
    document([(0, 0), (10000, 9999), (9999, 10000)]),
    document([(0, 0), (0, 10000), (10000, 0), (10000, 10000)]),
    document([(index % 2 * 10000, index * 10000 // 3999) for index in range(4000)]),
])

suite.add_many("13_long_run", [
    document(circle_points(4000)),
    document(square_boundary(1000)),
    document(fill_random(grid(63, 63), 4000, random.Random(4242))),
])

EXTREME = fill_random(nested_triangles(900, step=3), 4000, random.Random(555))
suite.add("14_extreme", "nested_plus_random", document(EXTREME))

suite.add("15_envelope", "no_final_newline",
          "4\n100 100\n200 100\n100 200\n300 300", raw=True)
suite.add("15_envelope", "tabs", "4\n100\t100\n200\t100\n100\t200\n300\t300\n")
suite.add("15_envelope", "crlf", "4\r\n100 100\r\n200 100\r\n100 200\r\n300 300\r\n", raw=True)
suite.add("15_envelope", "trailing_spaces", "4  \n100 100  \n200 100 \n100 200\t\n300 300\n")
suite.add("15_envelope", "leading_blank_lines", "\n\n  4\n100 100\n200 100\n100 200\n300 300\n")

suite.add("16_recursion", "nested_1333_center_4000",
          document(nested_triangles(1333, center=4000) + [(4000, 4000)]))

suite.add("17_memory", "narrow_band",
          document([(index, 4000 + index % 7) for index in range(4000)]))

suite.add_many("18_precision", [
    document([(index * 2, index) for index in range(4001)] + [(0, 5000)]),
    document([(0, 0), (5000, 4999), (10000, 9999), (0, 10000)]),
    document([(index * 10000 // 3999, index * 9999 // 3999) for index in range(4000)]),
])

suite.add_many("19_collision", [
    document([(5000, index) for index in range(4000)]),
    document([(index, 5000) for index in range(4000)]),
    document([(index % 64, index // 64) for index in range(4000)]),
])

suite.add_many("20_heuristic_trap", [
    document([(x, y) for x in range(3) for y in range(3)]),
    document([(5, 5), (4, 0), (9, 1), (5, 2), (7, 3), (6, 1)]),
    document([(0, 0), (2, 0), (4, 0), (4, 2), (4, 4), (2, 4), (0, 4), (0, 2), (2, 2)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
