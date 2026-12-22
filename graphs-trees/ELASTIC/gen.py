#!/usr/bin/env python3
import itertools
import math
import random
import sys
from pathlib import Path

import numpy as np
from scipy.sparse.csgraph import minimum_spanning_tree

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

CODE = "ELASTIC"
MAX_COORD = 10 ** 6
MAX_CIRCLES = 3000
BOUNDARY_MARGIN = 0.01
SAMPLE = (
    "3\n2 2 2\n1 6 1\n6 1 1\n"
    "2\n1 1 1\n1 4 1\n"
    "-1\n"
)
SAMPLE_ANSWER = "35.829\n12.283\n"


def band_length(first, second):
    radius_gap = first[2] - second[2]
    distance = math.hypot(first[0] - second[0], first[1] - second[1])
    return (2.0 * math.pi * second[2]
            + 2.0 * math.sqrt(distance * distance - radius_gap * radius_gap)
            + 2.0 * math.acos(-radius_gap / distance) * radius_gap)


def weight_matrix(circles):
    count = len(circles)
    xs = np.array([circle[0] for circle in circles], dtype=np.float64)
    ys = np.array([circle[1] for circle in circles], dtype=np.float64)
    rs = np.array([circle[2] for circle in circles], dtype=np.float64)
    weights = np.zeros((count, count))
    block = 512
    for start in range(0, count, block):
        stop = min(count, start + block)
        offset_x = xs[start:stop, None] - xs[None, :]
        offset_y = ys[start:stop, None] - ys[None, :]
        radius_gap = rs[start:stop, None] - rs[None, :]
        distance = np.sqrt(offset_x * offset_x + offset_y * offset_y)
        safe_distance = np.where(distance > 0.0, distance, 1.0)
        angle = np.arccos(np.clip(-radius_gap / safe_distance, -1.0, 1.0))
        tangent = np.sqrt(np.maximum(distance * distance - radius_gap * radius_gap, 0.0))
        weights[start:stop, :] = (2.0 * np.pi * rs[None, :] + 2.0 * tangent
                                 + 2.0 * angle * radius_gap)
    np.fill_diagonal(weights, 0.0)
    return weights


def brute_mst_value(circles):
    count = len(circles)
    edges = sorted((band_length(circles[i], circles[j]), i, j)
                   for i in range(count) for j in range(i + 1, count))
    parent = list(range(count))

    def find(node):
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    picked = []
    for weight, first, second in edges:
        root_first, root_second = find(first), find(second)
        if root_first != root_second:
            parent[root_first] = root_second
            picked.append(weight)
            if len(picked) == count - 1:
                break
    return math.fsum(picked)


def mst_value(circles):
    count = len(circles)
    if count <= 1:
        return 0.0
    weights = weight_matrix(circles)
    if count == 2:
        return float(weights[0, 1])
    tree = minimum_spanning_tree(weights)
    return math.fsum(float(edge) for edge in tree.data)


def boundary_gap(value):
    scaled = value * 1000.0
    return abs((scaled - math.floor(scaled)) - 0.5)


def render_thousandths(value):
    thousandths = math.floor(value * 1000.0 + 0.5)
    return f"{thousandths // 1000}.{thousandths % 1000:03d}"


def split_cases(text):
    tokens = text.split()
    pos = 0
    while pos < len(tokens):
        count = int(tokens[pos])
        pos += 1
        if count == -1:
            break
        circles = []
        for _ in range(count):
            circles.append((int(tokens[pos]), int(tokens[pos + 1]),
                            int(tokens[pos + 2])))
            pos += 3
        yield circles


def answer_values(text):
    return [mst_value(circles) for circles in split_cases(text)]


def oracle(text):
    return "".join(render_thousandths(value) + "\n" for value in answer_values(text))


def case_text(case_list):
    parts = []
    for circles in case_list:
        parts.append(f"{len(circles)}\n")
        parts.extend(f"{x} {y} {r}\n" for x, y, r in circles)
    parts.append("-1\n")
    return "".join(parts)


def min_separation(circles):
    count = len(circles)
    xs = np.array([circle[0] for circle in circles], dtype=np.float64)
    ys = np.array([circle[1] for circle in circles], dtype=np.float64)
    rs = np.array([circle[2] for circle in circles], dtype=np.float64)
    smallest = float("inf")
    block = 512
    for start in range(0, count, block):
        stop = min(count, start + block)
        offset_x = xs[start:stop, None] - xs[None, :]
        offset_y = ys[start:stop, None] - ys[None, :]
        distance = np.sqrt(offset_x * offset_x + offset_y * offset_y)
        separation = distance - rs[start:stop, None] - rs[None, :]
        for local in range(stop - start):
            separation[local, start + local] = float("inf")
        smallest = min(smallest, float(separation.min()))
    return smallest


def assert_legal(circles):
    for x, y, r in circles:
        assert 1 <= x <= MAX_COORD and 1 <= y <= MAX_COORD and 1 <= r <= MAX_COORD
    if len(circles) >= 2:
        assert min_separation(circles) > 0.0


def add_case(suite, cls, label, text, raw=False, guard=True):
    for circles in split_cases(text):
        assert_legal(circles)
    values = answer_values(text)
    if guard:
        assert all(boundary_gap(value) > BOUNDARY_MARGIN for value in values), label
    expected = "".join(render_thousandths(value) + "\n" for value in values)
    suite.add(cls, label, text, expected=expected, raw=raw)


def jittered_circles(rng, count, cell, radius_max, left=1, bottom=1,
                     size=MAX_COORD - 1):
    assert 4 * radius_max < cell
    side = size // cell
    assert side * side >= count, (side, count)
    cells = [(i, j) for i in range(side) for j in range(side)]
    rng.shuffle(cells)
    circles = []
    for i, j in cells[:count]:
        x = left + i * cell + rng.randint(cell // 4, 3 * cell // 4)
        y = bottom + j * cell + rng.randint(cell // 4, 3 * cell // 4)
        r = rng.randint(1, radius_max)
        circles.append((x, y, r))
    return circles


def line_chain(count, step, radius, fixed=500000):
    return [(1 + k * step, fixed, radius) for k in range(count)]


def diagonal_chain(count, radius):
    return [(1 + (MAX_COORD - 1) * k // (count - 1),
             1 + (MAX_COORD - 1) * k // (count - 1), radius)
            for k in range(count)]


def grid_circles(rows, columns, step, radius, left=1, bottom=1):
    return [(left + i * step, bottom + j * step, radius)
            for i in range(rows) for j in range(columns)]


def ring_circles(count, ring_radius, radius, center=500000):
    circles = []
    for k in range(count):
        angle = 2.0 * math.pi * k / count
        circles.append((center + int(ring_radius * math.cos(angle)),
                        center + int(ring_radius * math.sin(angle)), radius))
    return circles


def star_circles(count, hub_radius, ring_radius, radius, center=500000):
    circles = [(center, center, hub_radius)]
    circles.extend(ring_circles(count - 1, ring_radius, radius, center))
    return circles


def spiral_circles(count, radius, step=30, angle_step=0.35):
    circles = []
    for k in range(count):
        angle = angle_step * k
        reach = 300 + step * k
        circles.append((500000 + int(reach * math.cos(angle)),
                        500000 + int(reach * math.sin(angle)), radius))
    return circles


def clustered_circles(rng, groups, per_group):
    circles = []
    for group in range(groups):
        left = 1 + group * 100000
        bottom = 1 + group * 100000
        circles.extend(jittered_circles(rng, per_group, cell=400, radius_max=50,
                                        left=left, bottom=bottom, size=5000))
    return circles


def random_block(rng, per_seed):
    for _ in range(20):
        circles = jittered_circles(rng, per_seed, cell=40000, radius_max=1000)
        text = case_text([circles])
        if all(boundary_gap(value) > BOUNDARY_MARGIN for value in answer_values(text)):
            return text
    raise AssertionError("random_block found no case away from a rounding boundary")


def exhaustive_inputs():
    circle_types = [(x, y, r) for x in (1, 5, 9) for y in (1, 5, 9) for r in (1, 2)]
    pairs = []
    for first, second in itertools.combinations(circle_types, 2):
        distance = math.hypot(first[0] - second[0], first[1] - second[1])
        if distance > first[2] + second[2]:
            pairs.append((first, second))
    for start in range(0, len(pairs), 20):
        yield f"pairs_{start:03d}", case_text(pairs[start:start + 20])
    points = [(x, y) for x in (1, 5, 9) for y in (1, 5, 9)]
    triples = [([(x, y, 1) for x, y in triple])
               for triple in itertools.combinations(points, 3)]
    for start in range(0, len(triples), 25):
        yield f"triples_{start:03d}", case_text(triples[start:start + 25])


def output_pair(rng):
    while True:
        circles = [(rng.randint(1, 400000), rng.randint(1, 400000),
                    rng.randint(1, 100000)),
                   (rng.randint(600001, 1000000), rng.randint(600001, 1000000),
                    rng.randint(1, 1000))]
        if boundary_gap(band_length(circles[0], circles[1])) > BOUNDARY_MARGIN:
            return circles


def near_boundary_cases(rng, wanted):
    up = []
    down = []
    for _ in range(200000):
        first = (rng.randint(1, 60), rng.randint(1, 60), rng.randint(1, 9))
        second = (rng.randint(1, 60), rng.randint(1, 60), rng.randint(1, 9))
        distance = math.hypot(first[0] - second[0], first[1] - second[1])
        if distance <= first[2] + second[2]:
            continue
        value = band_length(first, second)
        gap = boundary_gap(value)
        if not 0.001 < gap < 0.05:
            continue
        scaled = value * 1000.0
        if scaled - math.floor(scaled) > 0.5:
            if len(up) < wanted:
                up.append([first, second])
        else:
            if len(down) < wanted:
                down.append([first, second])
        if len(up) >= wanted and len(down) >= wanted:
            break
    assert len(up) == wanted and len(down) == wanted
    return up, down


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=200000, max_output_bytes=60000)

    assert oracle(SAMPLE) == SAMPLE_ANSWER
    assert abs(band_length((1, 1, 1), (1, 4, 1)) - (6.0 + 2.0 * math.pi)) < 1e-12
    assert band_length((2, 2, 2), (1, 6, 1)) == band_length((1, 6, 1), (2, 2, 2))
    for seed in range(6):
        rng = random.Random(seed)
        circles = jittered_circles(rng, 25, cell=1000, radius_max=100)
        assert abs(mst_value(circles) - brute_mst_value(circles)) < 1e-6

    suite.sample(SAMPLE)

    add_case(suite, "02_tiny", "closest_pair", case_text([[(1, 1, 1), (4, 1, 1)]]))
    add_case(suite, "02_tiny", "far_pair",
             case_text([[(1, 1, 1), (1000000, 1000000, 2)]]))
    add_case(suite, "02_tiny", "equal_radii", case_text([[(1, 1, 5), (13, 1, 5)]]))
    add_case(suite, "02_tiny", "big_and_small",
             case_text([[(1, 1, 1000000), (1000000, 1000000, 1)]]))
    add_case(suite, "02_tiny", "triangle",
             case_text([[(1, 1, 1), (10, 1, 2), (1, 10, 3)]]))

    add_case(suite, "03_boundary", "min_coordinates",
             case_text([[(1, 1, 1), (4, 4, 1)]]))
    add_case(suite, "03_boundary", "max_coordinates",
             case_text([[(1000000, 1000000, 1), (1000000, 1, 1)]]))
    add_case(suite, "03_boundary", "max_radius_pair",
             case_text([[(1, 1000000, 1000000), (1000000, 1, 1)]]))
    add_case(suite, "03_boundary", "max_radius_near_touch",
             case_text([[(1, 1, 500000), (1000000, 1, 499998)]]))
    add_case(suite, "03_boundary", "one_unit_apart",
             case_text([[(1, 1, 1000), (2003, 1, 1000)]]))
    add_case(suite, "03_boundary", "max_count_boundary",
             case_text([diagonal_chain(MAX_CIRCLES, 100)]))

    add_case(suite, "04_structured", "sorted_chain",
             case_text([line_chain(200, 300, 100)]))
    add_case(suite, "04_structured", "reverse_chain",
             case_text([line_chain(200, 300, 100)[::-1]]))
    add_case(suite, "04_structured", "equal_radii_grid",
             case_text([grid_circles(20, 20, 1000, 100)]))
    add_case(suite, "04_structured", "alternating_radii",
             case_text([[(1 + 900 * k, 500, 50 if k % 2 else 400)
                         for k in range(200)]]))
    rng = random.Random(2004)
    add_case(suite, "04_structured", "clustered_groups",
             case_text([clustered_circles(rng, 10, 100)]))
    add_case(suite, "04_structured", "all_distinct_spread",
             case_text([jittered_circles(rng, 500, 10000, 1000)]))

    add_case(suite, "05_adversarial", "line_chain_max",
             case_text([line_chain(MAX_CIRCLES, 300, 100)]))
    add_case(suite, "05_adversarial", "star_max",
             case_text([star_circles(MAX_CIRCLES, 500, 300000, 100)]))
    add_case(suite, "05_adversarial", "ring_max",
             case_text([ring_circles(MAX_CIRCLES, 400000, 100)]))
    add_case(suite, "05_adversarial", "spiral",
             case_text([spiral_circles(MAX_CIRCLES, 20)]))

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_inputs)

    rng = random.Random(1008)
    max_cases = [jittered_circles(rng, MAX_CIRCLES, 10000, 1000) for _ in range(4)]
    add_case(suite, "08_max_input", "four_max_cases", case_text(max_cases))

    rng = random.Random(1009)
    output_cases = [output_pair(rng) for _ in range(5000)]
    add_case(suite, "09_max_output", "five_thousand_answers", case_text(output_cases))

    format_circles = [(1, 1, 1), (1000000, 1000000, 1), (500000, 500000, 3)]
    format_body = "3\n1 1 1\n1000000 1000000 1\n500000 500000 3\n-1\n"
    add_case(suite, "10_format", "blank_lines",
             "\n\n" + format_body.replace("\n", "\n\n"))
    add_case(suite, "10_format", "tabs", format_body.replace(" ", "\t"))
    add_case(suite, "10_format", "carriage_returns",
             format_body.replace("\n", "\r\n"))
    add_case(suite, "10_format", "leading_spaces",
             " 3 \n 1 1 1 \n 1000000 1000000 1 \n 500000 500000 3 \n -1 \n")
    add_case(suite, "10_format", "extra_spaces",
             "3\n1    1   1\n1000000  1000000 1\n500000 500000    3\n-1\n")
    add_case(suite, "10_format", "repeated_cases",
             case_text([format_circles, format_circles]))

    state_block = [(1, 1, 1), (1000, 1, 2), (1, 1000, 3), (1000, 1000, 4), (500, 500, 5)]
    other_block = [(2, 2, 2), (900, 2, 3), (2, 900, 4), (900, 900, 5)]
    add_case(suite, "11_state", "same_three_times",
             case_text([state_block, state_block, state_block]))
    add_case(suite, "11_state", "alternating_blocks",
             case_text([state_block, other_block, state_block, other_block]))
    add_case(suite, "11_state", "permuted_order",
             case_text([state_block, state_block[::-1]]))
    add_case(suite, "11_state", "many_repeats",
             case_text([[(1, 1, 1), (100, 100, 2)]] * 50))

    add_case(suite, "12_numeric", "max_single_edge",
             case_text([[(1000000, 1, 1000000), (1, 1000000, 1)]]))
    add_case(suite, "12_numeric", "near_touch_large",
             case_text([[(1, 1, 499999), (1000000, 1, 499998)]]))
    add_case(suite, "12_numeric", "tiny_pair",
             case_text([[(1, 1, 1), (4, 2, 1)]]))
    add_case(suite, "12_numeric", "mixed_magnitudes",
             case_text([[(1, 1, 1), (1000000, 1000000, 1000000)]]))
    add_case(suite, "12_numeric", "ring_large_radii",
             case_text([ring_circles(300, 300000, 1000)]))

    add_case(suite, "13_long_run", "max_repeated",
             case_text([line_chain(MAX_CIRCLES, 333, 111),
                        ring_circles(MAX_CIRCLES, 400000, 100),
                        jittered_circles(random.Random(13), MAX_CIRCLES, 10000, 1000),
                        diagonal_chain(MAX_CIRCLES, 150),
                        star_circles(MAX_CIRCLES, 400, 250000, 90)]))

    rng = random.Random(1400)
    add_case(suite, "14_extreme", "combined_maxima",
             case_text([jittered_circles(rng, MAX_CIRCLES, 9000, 900),
                        jittered_circles(rng, MAX_CIRCLES, 9000, 900),
                        ring_circles(MAX_CIRCLES, 450000, 120),
                        grid_circles(50, 60, 2000, 150)]
                       + [output_pair(rng) for _ in range(200)]))

    add_case(suite, "15_envelope", "no_trailing_newline",
             case_text([[(1, 1, 1), (10, 10, 2)]]).rstrip("\n"), raw=True)
    add_case(suite, "15_envelope", "leading_zeros",
             "0002\n000001 000001 000001\n000010 000010 000002\n-0001\n", raw=True)
    add_case(suite, "15_envelope", "tabs_and_crlf",
             "2\r\n1\t1\t1\r\n10\t10\t2\r\n-1\r\n", raw=True)
    add_case(suite, "15_envelope", "trailing_spaces",
             "2\n1 1 1   \n10 10 2\t\n-1   ", raw=True)
    add_case(suite, "15_envelope", "blank_only_separators",
             "\n\n2\n\n1 1 1\n\n\n10 10 2\n\n-1\n\n", raw=True)
    add_case(suite, "15_envelope", "padded_terminator",
             "2\n1 1 1\n10 10 2\n  -1  \n", raw=True)

    add_case(suite, "17_memory", "max_allocation",
             case_text([diagonal_chain(MAX_CIRCLES, 100),
                        jittered_circles(random.Random(17), MAX_CIRCLES, 10000, 1000),
                        line_chain(MAX_CIRCLES, 300, 100),
                        ring_circles(MAX_CIRCLES, 400000, 100)]))

    up_cases, down_cases = near_boundary_cases(random.Random(1800), 2)
    for index, circles in enumerate(up_cases):
        add_case(suite, "18_precision", f"round_up_{index}", case_text([circles]),
                 guard=False)
    for index, circles in enumerate(down_cases):
        add_case(suite, "18_precision", f"round_down_{index}", case_text([circles]),
                 guard=False)
    add_case(suite, "18_precision", "long_chain",
             case_text([diagonal_chain(MAX_CIRCLES, 120)]))

    add_case(suite, "20_heuristic_trap", "center_distance_trap",
             case_text([[(1, 1, 400000), (800004, 1, 400000), (1, 400003, 1)]]))
    add_case(suite, "20_heuristic_trap", "nearest_center_trap",
             case_text([[(1, 1, 500), (1000000, 1, 500), (500000, 2, 1),
                         (500000, 300000, 1)]]))

    suite.skip("16_recursion",
               "the solution runs Prim in flat loops over arrays; there is no recursive call")
    suite.skip("19_collision",
               "the solution stores circles in seqs indexed by position; no hash container is used")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
