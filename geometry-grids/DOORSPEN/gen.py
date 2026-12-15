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

CODE = "DOORSPEN"
HALL = 15000
WALL_LIMIT = 14999
MAX_BOOTHS = 500
MAX_CASES = 20
CELL = 300
SPAN = 50
MAX_SIZE = 280


def cross(first, second):
    return first[0] * second[1] - first[1] * second[0]


def dot(first, second):
    return first[0] * second[0] + first[1] * second[1]


def sub(first, second):
    return (first[0] - second[0], first[1] - second[1])


def add(first, second):
    return (first[0] + second[0], first[1] + second[1])


def hull(points):
    points = sorted(set(points))
    if len(points) <= 2:
        return points
    lower = []
    for point in points:
        while len(lower) >= 2 and cross(sub(lower[-1], lower[-2]), sub(point, lower[-2])) <= 0:
            lower.pop()
        lower.append(point)
    upper = []
    for point in reversed(points):
        while len(upper) >= 2 and cross(sub(upper[-1], upper[-2]), sub(point, upper[-2])) <= 0:
            upper.pop()
        upper.append(point)
    return lower[:-1] + upper[:-1]


def rotate_lowest(polygon):
    best = min(range(len(polygon)), key=lambda index: (polygon[index][1], polygon[index][0]))
    return polygon[best:] + polygon[:best]


def minkowski_minus(first, second):
    second = [(-x, -y) for x, y in second]
    first = rotate_lowest(first)
    second = rotate_lowest(second)
    result = [add(first[0], second[0])]
    count_first = len(first)
    count_second = len(second)
    first_index = 0
    second_index = 0
    while first_index < count_first or second_index < count_second:
        if second_index >= count_second:
            edge = sub(first[(first_index + 1) % count_first], first[first_index])
            first_index += 1
        elif first_index >= count_first:
            edge = sub(second[(second_index + 1) % count_second], second[second_index])
            second_index += 1
        else:
            first_edge = sub(first[(first_index + 1) % count_first], first[first_index])
            second_edge = sub(second[(second_index + 1) % count_second], second[second_index])
            area = cross(first_edge, second_edge)
            if area > 0 or (area == 0 and dot(first_edge, second_edge) < 0):
                edge = first_edge
                first_index += 1
            elif area < 0:
                edge = second_edge
                second_index += 1
            else:
                edge = add(first_edge, second_edge)
                first_index += 1
                second_index += 1
        result.append(add(result[-1], edge))
    return result[:-1]


def contains_origin(polygon):
    return all(cross(polygon[index], polygon[(index + 1) % len(polygon)]) >= 0
               for index in range(len(polygon)))


def corners(rectangles):
    points = []
    for x1, y1, x2, y2 in rectangles:
        points.extend(((x1, y1), (x1, y2), (x2, y1), (x2, y2)))
    return points


def hulls_intersect(doors, penguins):
    return contains_origin(minkowski_minus(hull(corners(doors)), hull(corners(penguins))))


def point_in_convex(point, polygon):
    for index in range(len(polygon)):
        if cross(sub(polygon[(index + 1) % len(polygon)], polygon[index]),
                 sub(point, polygon[index])) < 0:
            return False
    return True


def orientation(first, second, third):
    value = cross(sub(second, first), sub(third, first))
    return (value > 0) - (value < 0)


def on_segment(first, second, point):
    return (min(first[0], second[0]) <= point[0] <= max(first[0], second[0]) and
            min(first[1], second[1]) <= point[1] <= max(first[1], second[1]))


def segments_intersect(first, second, third, fourth):
    d1 = orientation(third, fourth, first)
    d2 = orientation(third, fourth, second)
    d3 = orientation(first, second, third)
    d4 = orientation(first, second, fourth)
    if ((d1 > 0 > d2) or (d1 < 0 < d2)) and ((d3 > 0 > d4) or (d3 < 0 < d4)):
        return True
    if d1 == 0 and on_segment(third, fourth, first):
        return True
    if d2 == 0 and on_segment(third, fourth, second):
        return True
    if d3 == 0 and on_segment(first, second, third):
        return True
    if d4 == 0 and on_segment(first, second, fourth):
        return True
    return False


def hulls_intersect_brute(doors, penguins):
    first = hull(corners(doors))
    second = hull(corners(penguins))
    for index in range(len(first)):
        for other in range(len(second)):
            if segments_intersect(first[index], first[(index + 1) % len(first)],
                                  second[other], second[(other + 1) % len(second)]):
                return True
    return point_in_convex(first[0], second) or point_in_convex(second[0], first)


checker = random.Random(20260101)
for trial in range(300):
    doors = []
    penguins = []
    for _ in range(checker.randint(1, 4)):
        x1 = checker.randrange(0, 40)
        y1 = checker.randrange(0, 40)
        doors.append((x1, y1, x1 + checker.randint(1, 8), y1 + checker.randint(1, 8)))
    for _ in range(checker.randint(1, 4)):
        x1 = checker.randrange(0, 40)
        y1 = checker.randrange(0, 40)
        penguins.append((x1, y1, x1 + checker.randint(1, 8), y1 + checker.randint(1, 8)))
    assert hulls_intersect(doors, penguins) == hulls_intersect_brute(doors, penguins), trial

touch_doors = [(10, 10, 20, 20), (10, 40, 20, 50)]
touch_penguins = [(20, 25, 30, 35)]
assert hulls_intersect(touch_doors, touch_penguins)
assert not hulls_intersect(touch_doors, [(21, 25, 31, 35)])
assert not hulls_intersect([(10, 10, 20, 20)], [(30, 30, 40, 40)])
assert hulls_intersect([(10, 10, 50, 50)], [(20, 20, 30, 30)])


def oracle(text):
    tokens = text.split()
    position = 0
    output = []
    index = 0
    while position + 1 < len(tokens):
        doors = int(tokens[position])
        penguins = int(tokens[position + 1])
        position += 2
        if doors == 0 and penguins == 0:
            break
        door_rectangles = []
        penguin_rectangles = []
        for booth in range(doors + penguins):
            x1, y1, x2, y2 = (int(tokens[position + offset]) for offset in range(4))
            position += 4
            (door_rectangles if booth < doors else penguin_rectangles).append((x1, y1, x2, y2))
        index += 1
        possible = not hulls_intersect(door_rectangles, penguin_rectangles)
        sentence = "possible" if possible else "not possible"
        output.append(f"Case {index}: It is {sentence} to separate the two groups of vendors.\n\n")
    return "".join(output)


SAMPLE = """3 3
10 40 20 50
50 80 60 90
30 60 40 70
30 30 40 40
50 50 60 60
10 10 20 20
2 1
10 10 20 20
40 10 50 20
25 12 35 40
0 0
"""
SAMPLE_OUT = ("Case 1: It is possible to separate the two groups of vendors.\n\n"
              "Case 2: It is not possible to separate the two groups of vendors.\n\n")
assert oracle(SAMPLE) == SAMPLE_OUT


def document(cases, terminator=True):
    parts = []
    for doors, penguins in cases:
        parts.append(f"{len(doors)} {len(penguins)}\n")
        for x1, y1, x2, y2 in list(doors) + list(penguins):
            parts.append(f"{x1} {y1} {x2} {y2}\n")
    if terminator:
        parts.append("0 0\n")
    return "".join(parts)


def place(rng, cells, count):
    cells = list(cells)
    rng.shuffle(cells)
    rectangles = []
    for column, row in cells[:count]:
        x1 = column * CELL + rng.randint(1, CELL - MAX_SIZE - 2)
        y1 = row * CELL + rng.randint(1, CELL - MAX_SIZE - 2)
        width = rng.randint(1, MAX_SIZE)
        height = rng.randint(1, MAX_SIZE)
        rectangles.append((x1, y1, x1 + width, y1 + height))
    return rectangles


def grid_case(rng, door_count, penguin_count, separated):
    if separated:
        door_cells = [(column, row) for column in range(SPAN // 2) for row in range(SPAN)]
        penguin_cells = [(column, row) for column in range(SPAN // 2, SPAN) for row in range(SPAN)]
    else:
        door_cells = [(column, row) for column in range(SPAN) for row in range(SPAN)
                      if (column + row) % 2 == 0]
        penguin_cells = [(column, row) for column in range(SPAN) for row in range(SPAN)
                         if (column + row) % 2 == 1]
    return (place(rng, door_cells, door_count), place(rng, penguin_cells, penguin_count))


MAX_INPUT_CASES = []
max_rng = random.Random(20261215)
for index in range(MAX_CASES):
    MAX_INPUT_CASES.append(grid_case(max_rng, MAX_BOOTHS, MAX_BOOTHS, index % 2 == 0))
MAX_INPUT = document(MAX_INPUT_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

def forced_overlap_case(rng, count=4):
    door_cells = [(10, 10), (40, 40), (10, 40), (40, 10)]
    penguin_cells = [(25, 5), (25, 45), (5, 25), (45, 25)]
    return (place(rng, door_cells, count), place(rng, penguin_cells, count))


MAX_OUTPUT_CASES = []
output_rng = random.Random(20261216)
for index in range(MAX_CASES):
    MAX_OUTPUT_CASES.append(forced_overlap_case(output_rng))
MAX_OUTPUT = document(MAX_OUTPUT_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED.count("not possible") == MAX_CASES

suite = Suite(CODE, oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    document([([(1, 1, 2, 2)], [(10, 10, 11, 11)])]),
    document([([(1, 1, 2, 2)], [(3, 1, 4, 2)])]),
    document([([(10, 10, 30, 30)], [(12, 12, 14, 14)])]),
    document([([(1, 1, 2, 2)], [(1, 3, 2, 4)])]),
    document([([(5, 5, 6, 6)] * 1, [(5, 10, 6, 11)])]),
])

suite.add_many("03_boundary", [
    document([([(1, 1, 2, 2)], [(14998, 14998, 14999, 14999)])]),
    document([([(1, 14998, 2, 14999)], [(14998, 1, 14999, 2)])]),
    document([([(1, 1, 14999, 14999)], [(7500, 7500, 7501, 7501)])]),
    document([([(1, 1, 2, 2)], [(3, 2, 4, 3)])]),
    document([([(1, 1, 50, 50)], [(51, 1, 100, 50)])]),
    document([([(1, 1, 50, 50)], [(50, 60, 100, 100)])]),
])

row_doors = [(100 + 200 * index, 1000, 200 + 200 * index, 1100) for index in range(20)]
row_penguins = [(100 + 200 * index, 5000, 200 + 200 * index, 5100) for index in range(20)]
stairs_doors = [(100 + 300 * index, 100 + 300 * index, 200 + 300 * index, 200 + 300 * index)
                for index in range(15)]
stairs_penguins = [(100 + 300 * index, 4600 - 300 * index, 200 + 300 * index, 4700 - 300 * index)
                   for index in range(15)]
suite.add_many("04_structured", [
    document([(row_doors, row_penguins)]),
    document([(row_doors[::-1], row_penguins)]),
    document([(stairs_doors, stairs_penguins)]),
    document([(stairs_penguins, stairs_doors)]),
    document([(row_doors, [(x, 7000, x + 100, 7100) for x in range(100, 4100, 200)])]),
    document([(row_doors[:5] + row_penguins[:5], row_doors[5:10] + row_penguins[5:10])]),
])

closure_doors = [(7000, 7000, 7100, 7100)]
closure_penguins = [(100, 100, 200, 200), (14800, 100, 14900, 200),
                    (100, 14800, 200, 14900), (14800, 14800, 14900, 14900)]
shift_doors = [(30, 30, 40, 40), (30, 60, 40, 70)]
shift_penguins = [(40, 45, 50, 55)]
wide_doors = [(100, 100, 110, 110), (100, 300, 110, 310)]
wide_penguins = [(110, 150, 120, 250)]
suite.add_many("05_adversarial", [    document([grid_case(random.Random(500), MAX_BOOTHS, MAX_BOOTHS, False)]),
    document([(closure_doors, closure_penguins)]),
    document([(touch_doors, touch_penguins)]),
    document([(touch_doors, [(20, 25, 21, 35)])]),
    document([([(100, 100, 200, 200), (14800, 14800, 14900, 14900)],
               [(14800, 100, 14900, 200), (100, 14800, 200, 14900)])]),
])


def random_document(rng, count):
    cases = []
    for _ in range(count):
        door_count = rng.randint(1, 6)
        penguin_count = rng.randint(1, 6)
        style = rng.randrange(3)
        if style == 0:
            doors = place(rng, [(column, row) for column in range(SPAN // 2)
                                for row in range(SPAN)], door_count)
            penguins = place(rng, [(column, row) for column in range(SPAN // 2, SPAN)
                                   for row in range(SPAN)], penguin_count)
        elif style == 1:
            doors = place(rng, [(column, row) for column in range(SPAN) for row in range(SPAN)
                                if (column + row) % 2 == 0], door_count)
            penguins = place(rng, [(column, row) for column in range(SPAN) for row in range(SPAN)
                                   if (column + row) % 2 == 1], penguin_count)
        else:
            chosen = rng.sample([(column, row) for column in range(SPAN)
                                 for row in range(SPAN)], door_count + penguin_count)
            doors = place(rng, chosen[:door_count], door_count)
            penguins = place(rng, chosen[door_count:], penguin_count)
        cases.append((doors, penguins))
    return document(cases)


suite.random_cases(random_document, seeds=32, per_seed=3)


def exhaustive_blocks():
    grid = [(column * 500 + 10, row * 500 + 10) for column in range(3) for row in range(3)]
    entries = []
    for first in range(len(grid)):
        for second in range(len(grid)):
            if first == second:
                continue
            x1, y1 = grid[first]
            x2, y2 = grid[second]
            entries.append(([(x1, y1, x1 + 100, y1 + 100)],
                            [(x2, y2, x2 + 100, y2 + 100)]))
    for index in range(0, len(entries), 6):
        yield f"g{index:03d}", document(entries[index:index + 6])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "twenty_impossible_cases", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)

suite.add_many("10_format", [
    "\n\n1 1\n10 10 20 20\n30 30 40 40\n\n0 0\n\n",
    "  1   1  \n 10 10 20 20 \n 30 30 40 40 \n 0 0 \n",
    "1\t1\n10\t10\t20\t20\n30\t30\t40\t40\n0\t0\n",
    "1 1\r\n10 10 20 20\r\n30 30 40 40\r\n0 0\r\n",
    "0001 0001\n0010 0010 0020 0020\n0030 0030 0040 0040\n0000 0000\n",
    "1 1\n10 10 20 20\n30 30 40 40\n\n\n",
])

suite.add_many("11_state", [
    document([([(10, 10, 20, 20)], [(30, 30, 40, 40)]),
              ([(10, 10, 20, 20)], [(30, 30, 40, 40)])]),
    document([([(10, 10, 20, 20)], [(30, 30, 40, 40)]),
              ([(10, 10, 30, 30)], [(12, 12, 14, 14)]),
              ([(10, 10, 20, 20)], [(30, 30, 40, 40)])]),
    document([grid_case(random.Random(1100), 50, 50, True),
              grid_case(random.Random(1100), 50, 50, False)]),
])

suite.add_many("12_numeric", [
    document([([(1, 1, 14999, 14999)], [(2, 2, 3, 3)])]),
    document([([(1, 1, 3, 3)], [(14997, 14997, 14999, 14999)])]),
    document([([(1, 1, 2, 14999)], [(14998, 1, 14999, 14999)])]),
    document([([(1, 1, 2, 2), (14998, 14998, 14999, 14999)],
               [(7000, 7010, 7010, 7020)])]),
    document([([(1, 1, 2, 2), (14998, 14998, 14999, 14999)],
               [(6900, 6900, 7100, 7100)])]),
])

long_rng = random.Random(20261217)
LONG_CASES = []
for index in range(10):
    LONG_CASES.append(grid_case(long_rng, MAX_BOOTHS, MAX_BOOTHS, index % 3 != 0))
suite.add("13_long_run", "ten_max_cases", document(LONG_CASES))

ring_cells = [(column, row) for column in range(SPAN) for row in range(SPAN)
              if min(column, row, SPAN - 1 - column, SPAN - 1 - row) <= 2]
inner_cells = [(column, row) for column in range(SPAN) for row in range(SPAN)
               if min(column, row, SPAN - 1 - column, SPAN - 1 - row) > 2]
extreme_rng = random.Random(20261218)
suite.add("14_extreme", "ring_against_center",
          document([(place(extreme_rng, ring_cells, MAX_BOOTHS),
                     place(extreme_rng, inner_cells, MAX_BOOTHS))]))


def circle_booths(rng, count, radius=7000, center=7500):
    rectangles = []
    for index in range(count):
        angle = 2.0 * math.pi * index / count
        x = int(center + radius * math.cos(angle))
        y = int(center + radius * math.sin(angle))
        x = min(max(x, 1), WALL_LIMIT - 10)
        y = min(max(y, 1), WALL_LIMIT - 10)
        size = rng.randint(1, 3)
        rectangles.append((x, y, x + size, y + size))
    return rectangles


def center_booths(rng, count):
    rectangles = []
    index = 0
    while len(rectangles) < count:
        column = index % 40
        row = index // 40
        x = 7400 + column * 5
        y = 7400 + row * 5
        size = rng.randint(1, 4)
        rectangles.append((x, y, x + size, y + size))
        index += 1
    return rectangles


memory_rng = random.Random(20261219)
suite.add("17_memory", "circle_hull",
          document([(circle_booths(memory_rng, MAX_BOOTHS), center_booths(memory_rng, MAX_BOOTHS))]))

suite.add_many("18_precision", [
    document([(shift_doors, shift_penguins)]),
    document([(shift_doors, [(41, 45, 51, 55)])]),
    document([([(1, 1, 2, 2), (14998, 14998, 14999, 14999)], [(7000, 7001, 7001, 7002)])]),
    document([([(1, 1, 2, 2), (14998, 14998, 14999, 14999)], [(7000, 7002, 7001, 7003)])]),
    document([([(1, 1, 2, 2), (14998, 14998, 14999, 14999)], [(6999, 6999, 7001, 7001)])]),
])

for label, text in [
    ("no_final_newline", "1 1\n10 10 20 20\n30 30 40 40"),
    ("terminator_no_newline", "1 1\n10 10 20 20\n30 30 40 40\n0 0"),
    ("eof_without_terminator", "1 1\n10 10 20 20\n30 30 40 40\n"),
    ("tabs", "2\t1\n10\t10\t20\t20\n30\t30\t40\t40\n5\t5\t6\t6\n0\t0\n"),
    ("crlf", "2 2\r\n1 1 2 2\r\n3 3 4 4\r\n10 10 20 20\r\n30 30 40 40\r\n0 0\r\n"),
    ("trailing_spaces", "1 1   \n10 10 20 20   \n30 30 40 40   \n0 0   \n"),
]:
    suite.add("15_envelope", label, text, raw=True)

suite.skip("16_recursion", "the solution walks hull and edge lists iteratively, with no recursion")
suite.skip("19_collision", "the solution uses no hashing or lookup tables, so keys cannot collide")

suite.add_many("20_heuristic_trap", [
    document([([(100, 100, 200, 200), (14800, 14800, 14900, 14900)],
               [(14800, 100, 14900, 200)])]),
    document([(wide_doors, wide_penguins)]),
    document([(wide_doors, [(111, 155, 121, 255)])]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
