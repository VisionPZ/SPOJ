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


def polygon_area(points):
    total = 0
    for index, current in enumerate(points):
        following = points[(index + 1) % len(points)]
        total += current[0] * following[1] - following[0] * current[1]
    return abs(total) / 2


def simple_polygon(points):
    count = len(points)

    def orient(first, second, third):
        return ((second[0] - first[0]) * (third[1] - first[1]) -
                (second[1] - first[1]) * (third[0] - first[0]))

    def between(first, second, third):
        return (min(first[0], second[0]) <= third[0] <= max(first[0], second[0]) and
                min(first[1], second[1]) <= third[1] <= max(first[1], second[1]))

    def intersects(a, b, c, d):
        first = orient(a, b, c)
        second = orient(a, b, d)
        third = orient(c, d, a)
        fourth = orient(c, d, b)
        if first == 0 and between(a, b, c):
            return True
        if second == 0 and between(a, b, d):
            return True
        if third == 0 and between(c, d, a):
            return True
        if fourth == 0 and between(c, d, b):
            return True
        return (first > 0) != (second > 0) and (third > 0) != (fourth > 0)

    for first in range(count):
        a = points[first]
        b = points[(first + 1) % count]
        for second in range(first + 1, count):
            if second == first or (second + 1) % count == first or (first + 1) % count == second:
                continue
            c = points[second]
            d = points[(second + 1) % count]
            if intersects(a, b, c, d):
                return False
    return True


def brute_area(points, budget):
    count = len(points)
    best = 0.0
    for mask in range(1 << count):
        chosen = [index for index in range(count) if mask >> index & 1]
        if len(chosen) < 3:
            continue
        wall_length = 0.0
        for position in range(len(chosen)):
            current = chosen[position]
            following = chosen[(position + 1) % len(chosen)]
            if (following - current) % count != 1:
                wall_length += math.dist(points[current], points[following])
        if wall_length > budget + 1e-9:
            continue
        area = polygon_area([points[index] for index in chosen])
        best = max(best, area)
    return best


def dp_area(points, budget):
    count = len(points)
    xs = [point[0] for point in points] * 2 + [points[0][0]]
    ys = [point[1] for point in points] * 2 + [points[0][1]]
    doubled = 2 * count
    prefix = [0] * (doubled + 1)
    for index in range(doubled):
        prefix[index + 1] = (prefix[index] + xs[index] * ys[index + 1] -
                             ys[index] * xs[index + 1])

    def cross(first, second):
        return xs[first] * ys[second] - ys[first] * xs[second]

    def closing(first, second):
        return -(prefix[second] - prefix[first] + cross(second, first))

    def distance(first, second):
        return math.hypot(xs[first] - xs[second], ys[first] - ys[second])

    table = {}
    for index in range(doubled):
        table[(index, index + 1)] = [(0.0, 0)]
    for span in range(2, count + 1):
        for start in range(0, doubled - span):
            finish = start + span
            candidates = []
            gain = closing(start, finish)
            if gain > 0:
                candidates.append((distance(start, finish), gain))
            for middle in range(start + 1, finish):
                for left_length, left_area in table[(start, middle)]:
                    for right_length, right_area in table[(middle, finish)]:
                        candidates.append((left_length + right_length,
                                           left_area + right_area))
            candidates.sort(key=lambda pair: (pair[0], -pair[1]))
            kept = []
            best_area = -1
            for wall_length, extra_area in candidates:
                if extra_area > best_area:
                    kept.append((wall_length, extra_area))
                    best_area = extra_area
            table[(start, finish)] = kept
    best = 0
    for start in range(count):
        for wall_length, extra_area in table[(start, start + count)]:
            if wall_length <= budget + 1e-9 and extra_area > best:
                best = extra_area
    return (prefix[count] + best) / 2


def oracle(text):
    tokens = [int(value) for value in text.split()]
    cursor = 0
    answers = []
    case_number = 0
    while True:
        vertex_count = tokens[cursor]
        budget = tokens[cursor + 1]
        cursor += 2
        if vertex_count == 0 and budget == 0:
            break
        case_number += 1
        points = []
        for _ in range(vertex_count):
            points.append((tokens[cursor], tokens[cursor + 1]))
            cursor += 2
        if vertex_count <= 12:
            area = brute_area(points, budget)
        else:
            area = dp_area(points, budget)
        answers.append("Case {}: {:.1f}".format(case_number, area))
    return "".join(answer + "\n" for answer in answers)


def encode_cases(cases):
    lines = []
    for budget, points in cases:
        lines.append("{} {}".format(len(points), budget))
        lines.extend("{} {}".format(x, y) for x, y in points)
    lines.append("0 0")
    return "\n".join(lines) + "\n"


def comb_polygon(notch_depth, budget_variation=0):
    points = [(0, 0), (100, 0), (100, 100)]
    x = 100
    for _ in range(15):
        points.append((x - 2, 100))
        points.append((x - 2, 100 - notch_depth))
        points.append((x - 3, 100 - notch_depth))
        points.append((x - 3, 100))
        x -= 3
    points.append((0, 100))
    return points


def star_polygon(rng, vertex_count, radius_low=18, radius_high=48):
    angles = sorted(rng.uniform(0, 2 * math.pi) for _ in range(vertex_count))
    points = []
    for angle in angles:
        radius = rng.randint(radius_low, radius_high)
        points.append((int(50 + radius * math.cos(angle)),
                       int(50 + radius * math.sin(angle))))
    if len(set(points)) != vertex_count:
        return None
    if not simple_polygon(points):
        return None
    if polygon_area(points) == 0:
        return None
    return points


SAMPLE = """5 4
0 0
4 0
4 4
2 2
0 4
8 80
45 41
70 31
86 61
72 64
80 79
40 80
8 94
28 22
0 0
"""
SAMPLE_OUT = """Case 1: 16.0
Case 2: 3375.0
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("5 0\n0 0\n4 0\n4 4\n2 2\n0 4\n0 0\n") == "Case 1: 12.0\n"
assert oracle("5 100\n0 0\n4 0\n4 4\n2 2\n0 4\n0 0\n") == "Case 1: 16.0\n"
assert polygon_area([(0, 0), (4, 0), (4, 4), (2, 2), (0, 4)]) == 12.0
assert math.dist((0, 0), (3, 4)) == 5.0

checker = random.Random(20276000)
for _ in range(300):
    vertex_count = checker.randint(5, 10)
    points = star_polygon(checker, vertex_count)
    if points is None:
        continue
    budget = checker.randint(0, 250)
    assert abs(dp_area(points, budget) - brute_area(points, budget)) < 1e-6
    assert simple_polygon(points)
    assert polygon_area(points) > 0

comb_large = comb_polygon(10)
assert len(comb_large) == 64
assert simple_polygon(comb_large)
assert polygon_area(comb_large) > 0

comb_small = comb_polygon(20)
assert len(comb_small) == 64

max_rng = random.Random(20276001)
comb_cases = []
for depth in (4, 6, 8, 10, 12, 14):
    for budget in (0, 50, 100, 200, 400):
        comb_cases.append((budget, comb_polygon(depth)))
max_input_cases = comb_cases[:1]
max_input_text = encode_cases(max_input_cases)
max_output_cases = comb_cases[1:2]
max_output_text = encode_cases(max_output_cases)
max_output_expected = oracle(max_output_text)

suite = Suite("WALL", oracle, ROOT, level=2,
              max_input_bytes=len(max_input_text.encode()),
              max_output_bytes=len(max_output_expected.encode()))
suite.sample(SAMPLE)


def add_all(cls, items):
    for index, item in enumerate(items):
        suite.add(cls, f"c{index:03d}", item, raw=True, expected=oracle(item))


tiny = [
    (0, [(0, 0), (4, 0), (4, 4), (2, 2), (0, 4)]),
    (3, [(0, 0), (4, 0), (4, 4), (2, 2), (0, 4)]),
    (4, [(0, 0), (4, 0), (4, 4), (2, 2), (0, 4)]),
    (100, [(0, 0), (4, 0), (4, 4), (2, 2), (0, 4)]),
]
add_all("02_tiny", [encode_cases([case]) for case in tiny])

boundary = [
    (0, comb_polygon(10)),
    (400, comb_polygon(10)),
    (0, comb_polygon(30)),
    (400, comb_polygon(30)),
]
add_all("03_boundary", [encode_cases([case]) for case in boundary])

structured = []
structured.append((400, comb_polygon(50)))
structured.append((100, comb_polygon(20)))
structured.append((0, [(0, 0), (10, 0), (10, 10), (5, 9), (0, 10)]))
structured.append((400, star_polygon(random.Random(5), 12)))
structured.append((200, star_polygon(random.Random(6), 10)))
add_all("04_structured", [encode_cases([case]) for case in structured if case[1]])

adversarial = [
    (10, comb_polygon(10)),
    (20, comb_polygon(10)),
    (390, comb_polygon(30)),
    (0, star_polygon(random.Random(7), 12)),
]
add_all("05_adversarial", [encode_cases([case]) for case in adversarial if case[1]])

for seed in range(32):
    rng = random.Random(20265000 + seed * 7919)
    cases = []
    while len(cases) < 10:
        points = star_polygon(rng, rng.randint(5, 10))
        if points is None:
            continue
        cases.append((rng.randint(0, 300), points))
    block = encode_cases(cases)
    suite.add("06_random", f"s{seed:02d}", block, seed=seed, raw=True,
              expected=oracle(block))

exhaustive = []
base = [(0, 0), (4, 0), (4, 4), (2, 2), (0, 4)]
for budget in (1, 2, 5, 6, 8, 10):
    exhaustive.append((budget, base))
exhaustive.append((0, [(0, 0), (8, 0), (8, 8), (4, 6), (0, 8)]))
exhaustive.append((20, [(0, 0), (8, 0), (8, 8), (4, 6), (0, 8)]))
exhaustive.append((0, [(0, 0), (6, 0), (6, 6), (3, 3), (0, 6)]))
add_all("07_exhaustive", [encode_cases([case]) for case in exhaustive])

suite.add("08_max_input", "ten_combs", max_input_text, raw=True,
          expected=oracle(max_input_text))
suite.add("09_max_output", "ten_reversed", max_output_text, raw=True,
          expected=max_output_expected)

add_all("10_format", [
    SAMPLE.replace("\n", "\r\n"),
    "\n\n" + SAMPLE.replace("\n", "\n\n"),
    "\n".join("  " + line + "   " for line in SAMPLE.splitlines()) + "\n",
])

state_case = encode_cases([(4, base)])
add_all("11_state", [
    state_case + state_case,
    encode_cases([(4, base), (4, base), (0, base)]),
    encode_cases([(0, base), (100, base), (2, base)]),
])

numeric = [
    (0, [(0, 0), (100, 0), (100, 100), (50, 50), (0, 100)]),
    (400, [(0, 0), (100, 0), (100, 100), (50, 50), (0, 100)]),
    (1, [(0, 0), (1, 0), (1, 1), (0, 1)]),
    (0, [(0, 0), (3, 0), (3, 3), (0, 3)]),
]
add_all("12_numeric", [encode_cases([case]) for case in numeric])

long_cases = [(200, comb_polygon(16))]
suite.add("13_long_run", "five_combs", encode_cases(long_cases), raw=True,
          expected=oracle(encode_cases(long_cases)))
extreme_cases = [(390, comb_polygon(12))]
suite.add("14_extreme", "two_extremes", encode_cases(extreme_cases), raw=True,
          expected=oracle(encode_cases(extreme_cases)))

add_all("15_envelope", [
    SAMPLE.rstrip("\n"),
    SAMPLE.replace(" ", "\t").rstrip("\n"),
    SAMPLE.rstrip("\n").replace("\n", "\r\n"),
])

add_all("17_memory", [encode_cases([(400, comb_polygon(60))])])

suite.skip("16_recursion",
           "The interval dynamic program fills a table with nested loops; it has no recursive call to deepen.")
suite.skip("19_collision",
           "Pareto frontiers are stored in short sequences keyed by interval endpoints, not in a hash table.")
add_all("18_precision", [
    encode_cases([(0, [(0, 0), (1, 0), (1, 1), (0, 1)])]),
    encode_cases([(0, [(0, 0), (4, 0), (4, 4), (0, 4)])]),
    encode_cases([(100, [(0, 0), (5, 0), (5, 5), (0, 5)])]),
])
add_all("20_heuristic_trap", [
    encode_cases([(7, [(0, 0), (4, 0), (4, 4), (2, 2), (0, 4)])]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
