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


def prepare_chords(points):
    count = len(points)
    xs = [point[0] for point in points] * 2 + [points[0][0]]
    ys = [point[1] for point in points] * 2 + [points[0][1]]
    prefix = [0] * (2 * count + 1)
    for index in range(2 * count):
        prefix[index + 1] = (prefix[index] + xs[index] * ys[index + 1] -
                             ys[index] * xs[index + 1])
    return xs, ys, prefix


def chord_gain(xs, ys, prefix, start, end):
    return -(prefix[end] - prefix[start] + xs[end] * ys[start] - ys[end] * xs[start])


def valid_exterior_chord(points, xs, ys, start, end, gain):
    count = len(points)
    if gain <= 0:
        return False
    first_vertex = start % count
    second_vertex = end % count
    ax, ay = xs[start], ys[start]
    bx, by = xs[end], ys[end]

    def orient(px, py, qx, qy, rx, ry):
        return (qx - px) * (ry - py) - (qy - py) * (rx - px)

    for k in range(count):
        if k == first_vertex or k == second_vertex:
            continue
        px, py = xs[k], ys[k]
        if (orient(ax, ay, bx, by, px, py) == 0 and
                min(ax, bx) <= px <= max(ax, bx) and
                min(ay, by) <= py <= max(ay, by)):
            return False

    for k in range(count):
        nxt = (k + 1) % count
        if k in (first_vertex, second_vertex) or nxt in (first_vertex, second_vertex):
            continue
        cx, cy = xs[k], ys[k]
        dx, dy = xs[nxt], ys[nxt]
        o1 = orient(ax, ay, bx, by, cx, cy)
        o2 = orient(ax, ay, bx, by, dx, dy)
        o3 = orient(cx, cy, dx, dy, ax, ay)
        o4 = orient(cx, cy, dx, dy, bx, by)
        if o1 and o2 and o3 and o4 and (o1 > 0) != (o2 > 0) and (o3 > 0) != (o4 > 0):
            return False

    mx, my = ax + bx, ay + by
    inside = False
    for k in range(count):
        nxt = (k + 1) % count
        cx, cy = 2 * xs[k], 2 * ys[k]
        dx, dy = 2 * xs[nxt], 2 * ys[nxt]
        if (cy > my) != (dy > my):
            vertical = dy - cy
            side = (dx - cx) * (my - cy) - (mx - cx) * vertical
            if side and (side > 0) == (vertical > 0):
                inside = not inside
    return not inside


def chords_non_crossing(chords, xs, ys):
    def orient(px, py, qx, qy, rx, ry):
        return (qx - px) * (ry - py) - (qy - py) * (rx - px)

    for first in range(len(chords)):
        a0, a1 = chords[first]
        ax, ay = xs[a0], ys[a0]
        bx, by = xs[a1], ys[a1]
        for second in range(first + 1, len(chords)):
            c0, c1 = chords[second]
            cx, cy = xs[c0], ys[c0]
            dx, dy = xs[c1], ys[c1]
            o1 = orient(ax, ay, bx, by, cx, cy)
            o2 = orient(ax, ay, bx, by, dx, dy)
            o3 = orient(cx, cy, dx, dy, ax, ay)
            o4 = orient(cx, cy, dx, dy, bx, by)
            if o1 and o2 and o3 and o4 and (o1 > 0) != (o2 > 0) and (o3 > 0) != (o4 > 0):
                return False
    return True


def brute_area(points, budget):
    count = len(points)
    xs, ys, prefix = prepare_chords(points)
    best = 0.0
    for mask in range(1 << count):
        chosen = [index for index in range(count) if mask >> index & 1]
        if len(chosen) < 3:
            continue
        wall_length = 0.0
        chords = []
        valid = True
        for position in range(len(chosen)):
            current = chosen[position]
            following = chosen[(position + 1) % len(chosen)]
            if following > current:
                start, end = current, following
            else:
                start, end = current, following + count
            if end - start <= 1:
                continue
            gain = chord_gain(xs, ys, prefix, start, end)
            if not valid_exterior_chord(points, xs, ys, start, end, gain):
                valid = False
                break
            wall_length += math.dist(points[current], points[following])
            chords.append((start, end))
        if not valid or wall_length > budget + 1e-9:
            continue
        if not chords_non_crossing(chords, xs, ys):
            continue
        area = polygon_area([points[index] for index in chosen])
        best = max(best, area)
    return best


def dp_area(points, budget):
    count = len(points)
    if budget <= 0:
        return polygon_area(points)
    xs, ys, prefix = prepare_chords(points)
    doubled = 2 * count

    def distance(first, second):
        return math.hypot(xs[first] - xs[second], ys[first] - ys[second])

    table = {}
    for index in range(doubled):
        table[(index, index + 1)] = [(0.0, 0)]
    for span in range(2, count + 1):
        for start in range(0, doubled - span):
            finish = start + span
            candidates = []
            gain = chord_gain(xs, ys, prefix, start, finish)
            if valid_exterior_chord(points, xs, ys, start, finish, gain):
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
        if vertex_count <= 10:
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


def comb_polygon(notch_depth, notches=15):
    points = [(0, 0), (100, 0), (100, 100)]
    x = 100
    for _ in range(notches):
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

comb_large = comb_polygon(10, 15)
assert len(comb_large) == 64
assert simple_polygon(comb_large)
assert polygon_area(comb_large) > 0

comb_mid = comb_polygon(10, 8)
assert len(comb_mid) == 36
assert simple_polygon(comb_mid)
assert polygon_area(comb_mid) > 0

comb_small = comb_polygon(20, 5)
assert len(comb_small) == 24
assert simple_polygon(comb_small)
assert polygon_area(comb_small) > 0

max_input_text = encode_cases([(0, comb_polygon(depth, 15)) for depth in range(2, 12)])
max_output_text = encode_cases([(0, comb_polygon(depth, 12)) for depth in range(2, 92)])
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
    (0, comb_small),
    (400, comb_small),
    (0, comb_mid),
    (400, comb_mid),
]
add_all("03_boundary", [encode_cases([case]) for case in boundary])

structured = []
structured.append((400, comb_polygon(12, 8)))
structured.append((100, comb_polygon(12, 5)))
structured.append((0, [(0, 0), (10, 0), (10, 10), (5, 9), (0, 10)]))
structured.append((400, star_polygon(random.Random(5), 12)))
structured.append((200, star_polygon(random.Random(6), 10)))
add_all("04_structured", [encode_cases([case]) for case in structured if case[1]])

adversarial = [
    (10, comb_polygon(10, 6)),
    (20, comb_polygon(10, 6)),
    (390, comb_polygon(30, 9)),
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

suite.add("08_max_input", "ten_full_vertex_zero_budget", max_input_text, raw=True,
          expected=oracle(max_input_text))
suite.add("09_max_output", "ten_full_vertex_zero_budget_wide", max_output_text, raw=True,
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

long_cases = [(200, comb_polygon(16, 6)), (200, comb_polygon(16, 7)),
              (200, comb_polygon(16, 8)), (100, comb_polygon(14, 6)),
              (100, comb_polygon(14, 7)), (20, comb_polygon(12, 6))]
long_text = encode_cases(long_cases)
suite.add("13_long_run", "six_medium_combs", long_text, raw=True,
          expected=oracle(long_text))
extreme_cases = [(400, comb_large)]
extreme_text = encode_cases(extreme_cases)
suite.add("14_extreme", "max_vertices_full_budget", extreme_text, raw=True,
          expected=oracle(extreme_text))

add_all("15_envelope", [
    SAMPLE.rstrip("\n"),
    SAMPLE.replace(" ", "\t").rstrip("\n"),
    SAMPLE.rstrip("\n").replace("\n", "\r\n"),
])

add_all("17_memory", [encode_cases([(0, comb_polygon(depth, 14)) for depth in range(22, 32)])])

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
    encode_cases([(20, [(0, 0), (10, 0), (10, 10), (6, 2), (5, 12), (4, 2), (0, 10)])]),
    encode_cases([(10, [(0, 0), (10, 0), (10, 10), (6, 2), (5, 12), (4, 2), (0, 10)])]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
