#!/usr/bin/env python3
import itertools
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

CODE = "BOI7ESC"
VIEW = 100
PAIR_SQUARED = (2 * VIEW) ** 2
WALL_SQUARED = VIEW ** 2
SAMPLE = "130 340 5\n10 50\n130 130\n70 170\n0 180\n60 260\n"


def close(first, second):
    return (first[0] - second[0]) ** 2 + (first[1] - second[1]) ** 2 <= PAIR_SQUARED


def touches_bottom(point, width):
    return point[1] ** 2 <= WALL_SQUARED


def touches_top(point, width):
    return (width - point[1]) ** 2 <= WALL_SQUARED


def blocked(points, width, removed):
    active = [index for index in range(len(points)) if index not in removed]
    seen = set()
    pending = deque()
    for index in active:
        if touches_bottom(points[index], width):
            seen.add(index)
            pending.append(index)
    while pending:
        index = pending.popleft()
        if touches_top(points[index], width):
            return True
        for other in active:
            if other not in seen and close(points[index], points[other]):
                seen.add(other)
                pending.append(other)
    return False


def brute_min_cut(points, width):
    if not blocked(points, width, set()):
        return 0
    for size in range(1, len(points) + 1):
        for removed in itertools.combinations(range(len(points)), size):
            if not blocked(points, width, set(removed)):
                return size
    return len(points)


def flow_min_cut(points, width):
    count = len(points)
    source = 2 * count
    sink = 2 * count + 1
    node_total = 2 * count + 2
    capacity = [[0] * node_total for _ in range(node_total)]

    def add_edge(start, end, amount):
        capacity[start][end] += amount

    infinite = count + 1
    for index in range(count):
        add_edge(2 * index, 2 * index + 1, 1)
        if touches_bottom(points[index], width):
            add_edge(source, 2 * index, infinite)
        if touches_top(points[index], width):
            add_edge(2 * index + 1, sink, infinite)
    for first in range(count):
        for second in range(first + 1, count):
            if close(points[first], points[second]):
                add_edge(2 * first + 1, 2 * second, infinite)
                add_edge(2 * second + 1, 2 * first, infinite)

    total = 0
    while True:
        parent = [-1] * node_total
        parent[source] = source
        pending = deque([source])
        while pending and parent[sink] == -1:
            current = pending.popleft()
            for target in range(node_total):
                if parent[target] == -1 and capacity[current][target] > 0:
                    parent[target] = current
                    pending.append(target)
        if parent[sink] == -1:
            break
        push = 10 ** 9
        node = sink
        while node != source:
            previous = parent[node]
            push = min(push, capacity[previous][node])
            node = previous
        node = sink
        while node != source:
            previous = parent[node]
            capacity[previous][node] -= push
            capacity[node][previous] += push
            node = previous
        total += push
    return total


def parse(text):
    tokens = text.split()
    cursor = 0
    length = int(tokens[cursor]); cursor += 1
    width = int(tokens[cursor]); cursor += 1
    count = int(tokens[cursor]); cursor += 1
    points = []
    for _ in range(count):
        points.append((int(tokens[cursor]), int(tokens[cursor + 1])))
        cursor += 2
    return length, width, points


def oracle(text):
    _, width, points = parse(text)
    if len(points) <= 12:
        answer = brute_min_cut(points, width)
    else:
        answer = flow_min_cut(points, width)
    return f"{answer}\n"


def case_text(length, width, points):
    body = f"{length} {width} {len(points)}\n"
    for x, y in points:
        body += f"{x} {y}\n"
    return body


def random_block(rng, count):
    length = rng.randint(1, 50000)
    width = rng.choice([rng.randint(1, 200), rng.randint(150, 1200), rng.randint(1, 50000)])
    points = [(rng.randint(0, length), rng.randint(0, width)) for _ in range(count)]
    return case_text(length, width, points)


def exhaustive_inputs():
    positions = [(0, 0), (0, 100), (0, 220), (60, 120), (60, 0)]
    for width in (120, 220):
        for size in range(1, 4):
            for combo in itertools.combinations(positions, size):
                label = "w%d_n%d_%s" % (width, size, "_".join(f"{x}x{y}" for x, y in combo))
                yield label, case_text(50000, width, list(combo))


assert oracle(SAMPLE) == "1\n"
assert oracle("50000 1000 1\n5 500\n") == "0\n"
assert oracle("50000 100 1\n0 50\n") == "1\n"
assert oracle("50000 400 2\n0 100\n0 300\n") == "1\n"
assert oracle("50000 401 2\n0 100\n0 301\n") == "0\n"

for width in (60, 150, 260):
    for size in range(1, 7):
        rng = random.Random(width * 100 + size)
        points = [(rng.randint(0, 300), rng.randint(0, width)) for _ in range(size)]
        assert brute_min_cut(points, width) == flow_min_cut(points, width), (width, points)


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=3000, max_output_bytes=4)

    suite.sample(SAMPLE)

    suite.add("02_tiny", "one_far", case_text(50000, 1000, [(5, 500)]))
    suite.add("02_tiny", "one_both_walls", case_text(50000, 100, [(0, 50)]))
    suite.add("02_tiny", "one_bottom_only", case_text(50000, 50000, [(0, 0)]))
    suite.add("02_tiny", "two_apart", case_text(50000, 5000, [(0, 100), (0, 900)]))
    suite.add("02_tiny", "minimal_rectangle", case_text(1, 1, [(0, 0)]))

    suite.add("03_boundary", "width_one", case_text(50000, 1, [(0, 0)]))
    suite.add("03_boundary", "exact_bottom", case_text(50000, 5000, [(0, 100)]))
    suite.add("03_boundary", "just_off_bottom", case_text(50000, 5000, [(0, 101)]))
    suite.add("03_boundary", "exact_top", case_text(50000, 5000, [(0, 4900)]))
    suite.add("03_boundary", "max_corner", case_text(50000, 50000, [(50000, 50000)]))
    suite.add("03_boundary", "exact_pair_200", case_text(50000, 500, [(0, 100), (200, 100)]))
    suite.add("03_boundary", "pair_201", case_text(50000, 500, [(0, 100), (201, 100)]))

    suite.add("04_structured", "vertical_chain", case_text(50000, 1000, [(0, 200 * step) for step in range(6)]))
    suite.add("04_structured", "all_equal", case_text(50000, 250, [(7, 50)] * 60 + [(7, 200)] * 60))
    suite.add("04_structured", "sorted_x", case_text(50000, 250, [(index * 3, 50) for index in range(40)] + [(index * 3, 200) for index in range(40)]))
    suite.add("04_structured", "reverse_x", case_text(50000, 250, [(1000 - index * 3, 50) for index in range(40)] + [(1000 - index * 3, 200) for index in range(40)]))
    suite.add("04_structured", "alternating", case_text(50000, 250, [(index * 5, 50 if index % 2 == 0 else 200) for index in range(80)]))

    suite.add("05_adversarial", "full_vertical_wall", case_text(50000, 1000, [(0, step * 100) for step in range(11)]))
    suite.add("05_adversarial", "wide_overlap_chain", case_text(50000, 50000, [(step * 150, step * 199) for step in range(200)]))
    suite.add("05_adversarial", "many_parallel_paths", case_text(50000, 250, [(index * 7, 50) for index in range(100)] + [(index * 7, 200) for index in range(100)]))

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_inputs)

    suite.add("08_max_input", "all_corners", case_text(50000, 50000, [(50000, 50000)] * 250))
    suite.add("09_max_output", "hundred_paths", case_text(50000, 250, [(index * 10, 50) for index in range(100)] + [(index * 10, 200) for index in range(100)]))

    suite.add("10_format", "spare_spaces", " 130   340  5 \n 10 50 \n 130 130 \n 70 170 \n 0 180 \n 60 260 \n")
    suite.add("10_format", "tabs", "130\t340\t5\n10\t50\n130\t130\n70\t170\n0\t180\n60\t260\n")
    suite.add("10_format", "carriage_returns", "130 340 5\r\n10 50\r\n130 130\r\n70 170\r\n0 180\r\n60 260\r\n")
    suite.add("10_format", "blank_lines", "\n130 340 5\n\n10 50\n\n130 130\n70 170\n0 180\n60 260\n\n")

    suite.add("11_state", "repeated_pair", case_text(50000, 250, [(5, 50), (5, 200)] * 60))
    suite.add("11_state", "mixed_blocks", case_text(50000, 250, [(5, 50), (5, 200), (505, 50), (505, 200)] * 40))
    suite.add("11_state", "same_twice", case_text(50000, 300, [(index % 97, index % 299) for index in range(120)]))

    suite.add("12_numeric", "max_distance_pair", case_text(50000, 50000, [(0, 0), (50000, 50000)]))
    suite.add("12_numeric", "huge_square_sum", case_text(50000, 50000, [(0, 25000), (50000, 25000)]))
    suite.add("12_numeric", "exact_wall_equality", case_text(50000, 400, [(0, 100), (0, 300), (150, 200)]))
    suite.add("12_numeric", "one_past_wall", case_text(50000, 402, [(0, 101), (0, 301), (150, 201)]))

    suite.add("13_long_run", "half_parallel", case_text(50000, 250, [(index * 2, 50) for index in range(124)] + [(index * 2, 200) for index in range(124)]))
    suite.add("13_long_run", "long_chain", case_text(50000, 50000, [(0, min(50000, step * 200)) for step in range(250)]))

    suite.add("14_extreme", "combined", case_text(50000, 250, [(50000 - index, 50) for index in range(125)] + [(50000 - index, 200) for index in range(125)]))

    suite.add("15_envelope", "no_trailing_newline", "130 340 5\n10 50\n130 130\n70 170\n0 180\n60 260", raw=True)
    suite.add("15_envelope", "leading_zeros", "00130 00340 0005\n0010 0050\n0130 0130\n0070 0170\n0000 0180\n0060 0260\n")
    suite.add("15_envelope", "trailing_spaces", "130 340 5   \n10 50   \n130 130  \n70 170 \n0 180\t\n60 260\n")
    suite.add("15_envelope", "crlf_tabs", "130\t340\t5\r\n10\t50\r\n130\t130\r\n70\t170\r\n0\t180\r\n60\t260\r\n", raw=True)
    suite.add("15_envelope", "many_blank_separators", "\n\n130\n\n340\n\n5\n\n10 50\n130 130\n70 170\n0 180\n60 260\n\n\n")

    suite.add("17_memory", "max_distinct", case_text(50000, 50000, [(index * 197 % 50001, index * 211 % 50001) for index in range(250)]))

    suite.skip("16_recursion", "the statement describes independent points in a rectangle; there is no recursive structure to deepen")
    suite.skip("18_precision", "all coordinates and distances are integers compared exactly by squared distance; the statement has no floating point")
    suite.skip("19_collision", "soldiers live in flat arrays indexed by position; the statement involves no hash-based lookup")
    suite.skip("20_heuristic_trap", "the statement asks for an exact minimum number of eliminated soldiers; no heuristic is part of the answer")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
