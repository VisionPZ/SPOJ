#!/usr/bin/env python3
import bisect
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

TWO_PI = 2.0 * math.pi


class CoverageTree:
    def __init__(self, length):
        self.size = 1
        while self.size < length:
            self.size *= 2
        self.minimum = [0] * (2 * self.size)
        self.lazy = [0] * (2 * self.size)

    def add(self, left, right, delta):
        if left > right:
            return
        self._add(1, 0, self.size - 1, left, right, delta)

    def _add(self, node, node_left, node_right, left, right, delta):
        if left <= node_left and node_right <= right:
            self.minimum[node] += delta
            self.lazy[node] += delta
            return
        middle = (node_left + node_right) // 2
        if left <= middle:
            self._add(node * 2, node_left, middle, left, right, delta)
        if right > middle:
            self._add(node * 2 + 1, middle + 1, node_right, left, right, delta)
        self.minimum[node] = min(self.minimum[node * 2], self.minimum[node * 2 + 1]) + self.lazy[node]

    def query(self, left, right):
        if left > right:
            return 1
        return self._query(1, 0, self.size - 1, left, right)

    def _query(self, node, node_left, node_right, left, right):
        if left <= node_left and node_right <= right:
            return self.minimum[node]
        middle = (node_left + node_right) // 2
        result = 1 << 30
        if left <= middle:
            result = min(result, self._query(node * 2, node_left, middle, left, right))
        if right > middle:
            result = min(result, self._query(node * 2 + 1, middle + 1, node_right, left, right))
        return result + self.lazy[node]


def arc_pieces(angle, half):
    first = angle - half
    last = angle + half
    if first < 0.0:
        return [(first + TWO_PI, TWO_PI), (0.0, last)]
    if last > TWO_PI:
        return [(first, TWO_PI), (0.0, last - TWO_PI)]
    return [(first, last)]


def solve_case(trees):
    info = []
    for center_x, center_y, radius in trees:
        distance_squared = float(center_x) * float(center_x) + float(center_y) * float(center_y)
        distance = math.sqrt(distance_squared)
        angle = math.atan2(float(center_y), float(center_x))
        if angle < 0.0:
            angle += TWO_PI
        half = math.atan2(float(radius), math.sqrt(distance_squared - float(radius) * float(radius)))
        tangent_sq = center_x * center_x + center_y * center_y - radius * radius
        info.append((tangent_sq, angle, half, distance - float(radius)))
    coordinates = [0.0, TWO_PI]
    pieces = []
    for _, angle, half, _ in info:
        tree_pieces = arc_pieces(angle, half)
        pieces.append(tree_pieces)
        for first, last in tree_pieces:
            coordinates.append(first)
            coordinates.append(last)
    coordinates = sorted(set(coordinates))
    segment_count = len(coordinates) - 1
    coverage = CoverageTree(segment_count)

    def index(value):
        return bisect.bisect_left(coordinates, value)

    order = sorted(range(len(info)), key=lambda index_value: info[index_value][0])
    best = 0.0
    for tree_index in order:
        visible = False
        for first, last in pieces[tree_index]:
            left_index = index(first)
            right_index = index(last) - 1
            if right_index < left_index or coverage.query(left_index, right_index) == 0:
                visible = True
                break
        if visible:
            near = info[tree_index][3]
            if near > best:
                best = near
        for first, last in pieces[tree_index]:
            left_index = index(first)
            right_index = index(last) - 1
            if right_index >= left_index:
                coverage.add(left_index, right_index, 1)
    scaled = int(best * 1000.0 + 0.5)
    return f"{scaled // 1000}.{scaled % 1000:03d}"


def oracle(text):
    tokens = [int(value) for value in text.split()]
    cursor = 0
    answers = []
    while cursor < len(tokens):
        tree_count = tokens[cursor]
        cursor += 1
        if tree_count == 0:
            break
        trees = []
        for _ in range(tree_count):
            trees.append((tokens[cursor], tokens[cursor + 1], tokens[cursor + 2]))
            cursor += 3
        answers.append(solve_case(trees))
    return "\n".join(answers) + "\n" if answers else ""


SAMPLE = """3
10 10 11
1 1 1
-20 -10 20
5
1 2 2
-2 1 1
2 -1 1
-1 -2 2
10000 -10000 1000
0
"""
SAMPLE_OUT = "3.142\n1.236\n"
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1\n3 4 1\n0\n") == "4.000\n"
assert oracle("1\n1 1 1\n0\n") == "0.414\n"
assert oracle("2\n10 0 2\n3 4 2\n0\n") == "8.000\n"
assert oracle("2\n10 0 1\n20 0 1\n0\n") == "9.000\n"


def case_text(cases):
    blocks = []
    for trees in cases:
        blocks.append(str(len(trees)) + "\n" + "".join(
            f"{center_x} {center_y} {radius}\n" for center_x, center_y, radius in trees))
    return "".join(blocks) + "0\n"


def grid_trees(columns, rows, spacing, radius, offset_x=0, offset_y=0):
    trees = []
    for row in range(rows):
        for column in range(columns):
            center_x = offset_x + column * spacing
            center_y = offset_y + row * spacing
            if center_x * center_x + center_y * center_y <= radius * radius:
                continue
            trees.append((center_x, center_y, radius))
    return trees


def random_trees(rng, count, radius_limit=400, area=8000):
    trees = []
    attempts = 0
    while len(trees) < count and attempts < 200000:
        attempts += 1
        center_x = rng.randint(-area, area)
        center_y = rng.randint(-area, area)
        radius = rng.randint(1, radius_limit)
        distance = math.hypot(center_x, center_y)
        if distance <= radius + 5:
            continue
        if any(math.hypot(center_x - other_x, center_y - other_y) <= radius + other_radius + 3
               for other_x, other_y, other_radius in trees):
            continue
        trees.append((center_x, center_y, radius))
    return trees


def main():
    cases = []

    def add(cls, label, text, expected=None, seed="", raw=False):
        cases.append((cls, label, text, expected, seed, raw))

    add("01_sample", "sample", SAMPLE, SAMPLE_OUT, raw=True)
    add("02_tiny", "one", case_text([[(3, 4, 1)]]))
    add("02_tiny", "two_far", case_text([[(10, 0, 1), (20, 0, 1)]]))
    add("02_tiny", "near", case_text([[(1, 1, 1)]]))
    add("02_tiny", "three", case_text([[(10, 0, 2), (20, 0, 3), (30, 0, 4)]]))

    add("03_boundary", "max_coordinates", case_text([[(10000, 10000, 1000), (-10000, 10000, 1000)]]))
    add("03_boundary", "near_origin", case_text([[(1001, 0, 1000)]]))
    add("03_boundary", "min_radius", case_text([[(1, 0, 1), (100, 0, 1), (200, 0, 1)]]))
    add("03_boundary", "max_radius", case_text([[(0, -9999, 1000), (0, 9999, 1000)]]))

    add("04_structured", "same_ray", case_text([[(10, 0, 1), (20, 0, 1), (30, 0, 1), (40, 0, 1)]]))
    add("04_structured", "opposite", case_text([[(10, 0, 2), (-10, 0, 2), (0, 10, 2), (0, -10, 2)]]))
    add("04_structured", "grid", case_text([grid_trees(5, 5, 50, 5)]))
    add("04_structured", "ring", case_text([[(1000, 0, 100), (0, 1000, 100),
                                            (-1000, 0, 100), (0, -1000, 100)]]))
    add("04_structured", "mixed_sizes", case_text([[(100, 0, 90), (1000, 0, 10), (2000, 0, 500)]]))

    add("05_adversarial", "deep_fan", case_text([[(index * 100, index % 3 * 10, 40)
                                                  for index in range(1, 101)]]))
    add("05_adversarial", "small_grid", case_text([grid_trees(25, 25, 30, 2)]))
    add("05_adversarial", "ring_many", case_text([[
        (int(8000 * math.cos(2 * math.pi * index / 200)),
         int(8000 * math.sin(2 * math.pi * index / 200)), 20)
        for index in range(200)]]))

    for seed in range(32):
        rng = random.Random(20260000 + seed * 7919)
        add("06_random", f"s{seed:02d}", case_text([random_trees(rng, 200)]), seed=seed)

    pool = [(100, 0, 10), (200, 0, 20), (-100, 50, 10), (0, -300, 30)]
    labels = 0
    for size in range(1, 5):
        for subset in __import__("itertools").combinations(range(4), size):
            add("07_exhaustive", f"c{labels:02d}", case_text([[pool[index] for index in subset]]))
            labels += 1

    add("08_max_input", "many_full_cases", case_text([
        grid_trees(40, 25, 25, 2, offset_x=case_index % 7, offset_y=case_index * 3)
        for case_index in range(75)]))

    add("09_max_output", "many_small_cases", case_text([
        [(100 + case_index * 10, 0, 1)] for case_index in range(400)]))

    add("10_format", "blank_lines", "\n3\n10 0 1\n\n20 0 1\n\n30 0 1\n\n0\n", raw=True)
    add("10_format", "spaces", "2\n  10   0   1  \n 20   0   1\n0\n", raw=True)
    add("10_format", "crlf", "2\r\n10 0 1\r\n20 0 1\r\n0\r\n", raw=True)
    add("11_state", "repeat_case", case_text([[(10, 0, 1), (20, 0, 1), (30, 0, 1)]] * 50))
    add("11_state", "mixed", case_text([[(10, 0, 1), (20, 0, 1)]] * 20 +
                                       [[(100, 0, 2), (200, 0, 2)]] * 20 +
                                       [[(5, 5, 1)]] * 20))
    add("12_numeric", "max_values", case_text([[(10000, 9999, 1000), (-10000, -9999, 1000)]]))
    add("12_numeric", "rounding", case_text([[(3, 4, 1)], [(1, 2, 1)], [(9999, 1, 1)]]))
    add("13_long_run", "long_repeat", case_text([grid_trees(40, 25, 25, 2, offset_x=case_index)
                                                 for case_index in range(200)]))
    add("14_extreme", "combined", case_text([grid_trees(40, 25, 500, 2, offset_x=-10000, offset_y=-10000)[:999] + [(10000, 10000, 1000)]]))
    add("15_envelope", "no_newline", "2\n10 0 1\n20 0 1\n0", raw=True)
    add("15_envelope", "tabs", "2\n10\t0\t1\n20\t0\t1\n0\n", raw=True)
    add("15_envelope", "leading_zeros", "2\n0100 000 001\n0200 000 001\n0\n", raw=True)
    add("15_envelope", "crlf", "2\r\n100 0 1\r\n200 0 1\r\n0\r\n", raw=True)
    add("17_memory", "thousand_trees", case_text([grid_trees(40, 25, 25, 10)]))
    add("18_precision", "near_tangent", case_text([[(1001, 0, 1000), (3000, 0, 1000)]]))
    add("18_precision", "tiny_sliver", case_text([[(10000, 1, 9999), (-10000, 0, 1)]]))
    add("20_heuristic_trap", "tangent_order_not_center_order",
        case_text([[(100, 0, 90), (43, 74, 1)]]), expected="10.000\n")
    add("20_heuristic_trap", "tangent_order_not_nearest_order",
        case_text([[(10, 0, 1), (25, 100, 98)]]))

    expected_outputs = []
    for cls, label, text, expected, seed, raw in cases:
        if expected is None:
            expected = oracle(text)
        expected_outputs.append(expected)
    max_input = max(len(text.encode("utf-8")) for (cls, _, text, _, _, _), value in zip(cases, expected_outputs) if cls == "08_max_input")
    max_output = max(len(value.encode("utf-8")) for (cls, _, _, _, _, _), value in zip(cases, expected_outputs) if cls == "09_max_output")

    suite = Suite("FOREST2", oracle, ROOT, level=2,
                  max_input_bytes=max_input, max_output_bytes=max_output)
    for (cls, label, text, expected, seed, raw), computed in zip(cases, expected_outputs):
        suite.add(cls, label, text, seed=seed,
                  expected=expected if expected is not None else computed, raw=raw)
    suite.skip("16_recursion", "The angular sweep is iterative; the statement defines no recursive structure.")
    suite.skip("19_collision", "The solution keeps a sorted interval list, not a hash container.")

    report = suite.write()
    print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")


if __name__ == "__main__":
    main()
