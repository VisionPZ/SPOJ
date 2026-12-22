#!/usr/bin/env python3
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

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_flow

CODE = "BOI7FEN"
SAMPLE = "4\n8 4 13 8\n2 1 6 7\n4 7 9 11\n14 7 19 11\n"
COORDINATE_CEILING = 10000
MARGIN = 1
INFINITE = 10 ** 9
MAX_INPUT_BYTES = 2204
MAX_OUTPUT_BYTES = 6


def parse_rectangles(text):
    values = list(map(int, text.split()))
    count = values[0]
    return [tuple(values[1 + 4 * building:5 + 4 * building])
            for building in range(count)]


def make_text(rectangles):
    return str(len(rectangles)) + "\n" + "".join(
        f"{top_x} {top_y} {bottom_x} {bottom_y}\n"
        for top_x, top_y, bottom_x, bottom_y in rectangles)


class DisjointSet:
    def __init__(self, size):
        self.parent = list(range(size))

    def find(self, item):
        parent = self.parent
        while parent[item] != item:
            parent[item] = parent[parent[item]]
            item = parent[item]
        return item

    def union(self, first, second):
        first_root = self.find(first)
        second_root = self.find(second)
        if first_root != second_root:
            self.parent[second_root] = first_root


def cut_answer(rectangles):
    xs = sorted({-MARGIN, COORDINATE_CEILING + MARGIN} |
                {rect[0] for rect in rectangles} | {rect[2] for rect in rectangles})
    ys = sorted({-MARGIN, COORDINATE_CEILING + MARGIN} |
                {rect[1] for rect in rectangles} | {rect[3] for rect in rectangles})
    columns = len(xs) - 1
    rows = len(ys) - 1
    x_index = {value: index for index, value in enumerate(xs)}
    y_index = {value: index for index, value in enumerate(ys)}
    dsu = DisjointSet(columns * rows)

    def cell(column, row):
        return row * columns + column

    mansion = 0
    for building, (top_x, top_y, bottom_x, bottom_y) in enumerate(rectangles):
        left = x_index[top_x]
        right = x_index[bottom_x]
        top = y_index[top_y]
        bottom = y_index[bottom_y]
        base = cell(left, top)
        if building == 0:
            mansion = base
        for column in range(left, right):
            for row in range(top, bottom):
                dsu.union(base, cell(column, row))

    identifier = {}
    component = [0] * (columns * rows)
    for index in range(columns * rows):
        root = dsu.find(index)
        if root not in identifier:
            identifier[root] = len(identifier)
        component[index] = identifier[root]
    count = len(identifier)
    source = count
    sink = count + 1
    arc_from, arc_to, arc_capacity = [], [], []

    def add(first, second, capacity):
        arc_from.extend((first, second))
        arc_to.extend((second, first))
        arc_capacity.extend((capacity, capacity))

    for column in range(columns):
        for row in range(rows):
            here = component[cell(column, row)]
            if column + 1 < columns and component[cell(column + 1, row)] != here:
                add(here, component[cell(column + 1, row)], ys[row + 1] - ys[row])
            if row + 1 < rows and component[cell(column, row + 1)] != here:
                add(here, component[cell(column, row + 1)], xs[column + 1] - xs[column])
    add(source, component[mansion], INFINITE)
    for column in range(columns):
        for row in range(rows):
            if column == 0 or column == columns - 1 or row == 0 or row == rows - 1:
                add(component[cell(column, row)], sink, INFINITE)
    graph = csr_matrix((np.array(arc_capacity, dtype=np.int64),
                        (np.array(arc_from), np.array(arc_to))),
                       shape=(count + 2, count + 2))
    return int(maximum_flow(graph, source, sink).flow_value)


def brute_answer(rectangles, span):
    margin = 1
    width = span + 2 * margin
    height = span + 2 * margin
    cells = width * height

    def cell(column, row):
        return row * width + column

    neighbor = [0] * cells
    for column in range(width):
        for row in range(height):
            current = cell(column, row)
            for dc, dr in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nc, nr = column + dc, row + dr
                if 0 <= nc < width and 0 <= nr < height:
                    neighbor[current] |= 1 << cell(nc, nr)
    rect_masks = []
    for top_x, top_y, bottom_x, bottom_y in rectangles:
        mask = 0
        for column in range(top_x + margin, bottom_x + margin):
            for row in range(top_y + margin, bottom_y + margin):
                mask |= 1 << cell(column, row)
        rect_masks.append(mask)
    main_mask = rect_masks[0]

    def flood(mask, start):
        seen = start
        frontier = start
        while frontier:
            reached = 0
            remaining = frontier
            while remaining:
                low = remaining & -remaining
                reached |= neighbor[low.bit_length() - 1]
                remaining ^= low
            frontier = reached & mask & ~seen
            seen |= frontier
        return seen

    best = None
    for mask in range(1 << cells):
        if mask & main_mask != main_mask:
            continue
        valid = True
        for rect_mask in rect_masks:
            covered = mask & rect_mask
            if covered != 0 and covered != rect_mask:
                valid = False
                break
        if not valid:
            continue
        inside_count = bin(mask).count("1")
        if bin(flood(mask, main_mask & -main_mask)).count("1") != inside_count:
            continue
        outside_mask = ((1 << cells) - 1) ^ mask
        if bin(flood(outside_mask, 1 << cell(0, 0))).count("1") != cells - inside_count:
            continue
        perimeter = 0
        for current in range(cells):
            if mask >> current & 1:
                perimeter += 4 - bin(neighbor[current] & mask).count("1")
        if best is None or perimeter < best:
            best = perimeter
    return best


def oracle(text):
    rectangles = parse_rectangles(text)
    span = max(max(bottom_x, bottom_y) for _, _, bottom_x, bottom_y in rectangles)
    if span <= 2:
        answer = brute_answer(rectangles, span)
    else:
        answer = cut_answer(rectangles)
    return f"{answer}\n"


def random_block(rng, per_seed):
    count = rng.randint(1, 100)
    rectangles = []
    for _ in range(count):
        top_x = rng.randint(0, COORDINATE_CEILING - 1)
        bottom_x = rng.randint(top_x + 1, COORDINATE_CEILING)
        top_y = rng.randint(0, COORDINATE_CEILING - 1)
        bottom_y = rng.randint(top_y + 1, COORDINATE_CEILING)
        rectangles.append((top_x, top_y, bottom_x, bottom_y))
    return make_text(rectangles)


def small_pool():
    return [(left, top, right, bottom)
            for left in range(3) for top in range(3)
            for right in range(left + 1, 3) for bottom in range(top + 1, 3)]


def exhaustive_inputs():
    import itertools
    pool = small_pool()
    for count in (1, 2):
        for index, combo in enumerate(itertools.combinations(pool, count)):
            yield f"m{count}_{index:03d}", make_text(list(combo))


def main():
    assert oracle(SAMPLE) == "32\n"
    rng = random.Random(424242)
    pool = small_pool()
    for _ in range(60):
        count = rng.randint(1, 3)
        rectangles = [rng.choice(pool) for _ in range(count)]
        span = max(max(bottom_x, bottom_y) for _, _, bottom_x, bottom_y in rectangles)
        assert brute_answer(rectangles, span) == cut_answer(rectangles), rectangles

    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES)

    suite.sample(SAMPLE)

    suite.add_many("02_tiny", [
        make_text([(0, 0, 1, 3)]),
        make_text([(0, 0, 5, 1)]),
        make_text([(0, 0, 5, 5), (0, 0, 5, 5)]),
        make_text([(0, 0, 5, 5), (5, 0, 10, 5)]),
        make_text([(0, 0, 5, 5), (5, 5, 10, 10)]),
        make_text([(0, 0, 10, 10), (2, 2, 8, 8)]),
    ])

    suite.add_many("03_boundary", [
        make_text([(0, 0, 2, 3)]),
        make_text([(9999, 9999, 10000, 10000)]),
        make_text([(0, 5000, 10000, 5001)]),
        make_text([(5000, 0, 5001, 10000)]),
        make_text([(0, 0, 5000, 10000), (5000, 0, 10000, 10000)]),
        make_text([(0, 0, 9999, 9999), (1, 1, 10000, 10000)]),
    ])

    suite.add_many("04_structured", [
        make_text([(index * 1000, index2 * 1000, index * 1000 + 1, index2 * 1000 + 1)
                   for index in range(10) for index2 in range(10)]),
        make_text([(level * 100, level * 100, 10000 - level * 100, 10000 - level * 100)
                   for level in range(50)]),
        make_text([(1234, 2345, 6789, 7890)] * 100),
        make_text([(index * 100, index * 100, index * 100 + 50, index * 100 + 50)
                   for index in range(100)]),
        make_text([(index * 100, 0, index * 100 + 60, 4000 if index % 2 == 0 else 6000)
                   for index in range(100)]),
        make_text([(4900, 4900, 5100, 5100)] * 50 +
                  [(4950, 4950, 5050, 5050)] * 50),
    ])

    suite.add_many("05_adversarial", [
        make_text([(0, 0, 10000, 10)] +
                  [(100 * index, 10, 100 * index + 50, 9000) for index in range(99)]),
        make_text([(0, 0, 10000, 1)] +
                  [(9800 - 100 * index, 1, 9900 - 100 * index,
                    9999 if index % 2 == 0 else 9998) for index in range(99)]),
        make_text([(4000, 4000, 6000, 6000)] +
                  [(4000 - 20 * (index + 1), 4000 - 20 * (index + 1),
                    4000 - 20 * index, 4000 - 20 * index) for index in range(99)]),
        make_text([(index * 100, 0, (index + 1) * 100, 100) for index in range(100)]),
        make_text([(index * 90, 0, index * 90 + 200, 100) for index in range(100)]),
        make_text([(0, 0, 10, 10)] +
                  [(100 * index + 5, 5, 100 * index + 15, 9999) for index in range(99)]),
    ])

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_inputs)

    max_input_rectangles = []
    for index in range(100):
        top_x = 9000 + index
        top_y = 9000 + index
        max_input_rectangles.append((top_x, top_y, 10000, 10000))
    suite.add("08_max_input", "hundred_large_rectangles", make_text(max_input_rectangles))

    suite.add("09_max_output", "full_extent", make_text([(0, 0, 10000, 10000)]))

    suite.add_many("10_format", [
        " 4 \n 8 4 13 8 \n 2 1 6 7 \n 4 7 9 11 \n 14 7 19 11 \n",
        "4\n8\t4\t13\t8\n2\t1\t6\t7\n4\t7\t9\t11\n14\t7\t19\t11\n",
        "4\r\n8 4 13 8\r\n2 1 6 7\r\n4 7 9 11\r\n14 7 19 11\r\n",
        "\n\n4\n\n8 4 13 8\n\n2 1 6 7\n4 7 9 11\n\n14 7 19 11\n\n",
        "4\n0008 0004 0013 0008\n0002 0001 0006 0007\n0004 0007 0009 0011\n0014 0007 0019 0011\n",
    ])

    suite.add_many("11_state", [
        make_text([(100, 100, 900, 900)] * 50),
        make_text([(100, 100, 900, 900), (200, 200, 800, 800)] * 50),
        make_text([(index % 97 * 100, index % 89 * 100,
                    index % 97 * 100 + 50, index % 89 * 100 + 50) for index in range(100)]),
    ])

    suite.add_many("12_numeric", [
        make_text([(0, 0, 9998, 9998), (2, 2, 10000, 10000)]),
        make_text([(9999, 0, 10000, 10000)]),
        make_text([(0, 9999, 10000, 10000)]),
        make_text([(9998, 9998, 10000, 10000), (9999, 9999, 10000, 10000)]),
    ])

    suite.add("13_long_run", "max_repeated", make_text([(0, 0, 10000, 10000)] * 99 +
                                                      [(1, 1, 9999, 9999)]))

    extreme = [(0, 0, 10000, 10000)]
    for index in range(99):
        extreme.append((index * 100, index * 100, 10000 - index * 100, 9999))
    suite.add("14_extreme", "combined_maxima", make_text(extreme))

    suite.add("15_envelope", "no_trailing_newline", "1\n5 5 6 6", raw=True)
    suite.add("15_envelope", "tabs", "1\n5\t5\t6\t6\n", raw=True)
    suite.add("15_envelope", "carriage_returns", "1\r\n5 5 6 6\r\n", raw=True)
    suite.add("15_envelope", "leading_zeros", "1\n000005 000005 000006 000006\n", raw=True)
    suite.add("15_envelope", "trailing_spaces", "1 \n5 5 6 6 \n", raw=True)
    suite.add("15_envelope", "blank_separators", "\n\n1\n\n5 5 6 6\n\n", raw=True)

    suite.add("17_memory", "max_distinct_grid", make_text(
        [(index * 100, (99 - index) * 100, index * 100 + 50, (99 - index) * 100 + 50)
         for index in range(100)]))

    suite.add("20_heuristic_trap", "wide_box_beats_union",
              make_text([(0, 0, 5, 1), (0, 0, 1, 4), (4, 0, 5, 4)]))
    suite.add("20_heuristic_trap", "box_crossed_by_other_building",
              make_text([(0, 0, 5, 1), (0, 0, 1, 10), (3, 4, 7, 6)]))

    suite.skip("16_recursion",
               "The fence is found by an iterative level graph and blocking flow; the statement has no recursive shape.")
    suite.skip("18_precision",
               "Every fence length is an integer coordinate difference; the statement has no floating point.")
    suite.skip("19_collision",
               "The solution indexes flat arrays and a disjoint-set forest; it uses no hash container.")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
