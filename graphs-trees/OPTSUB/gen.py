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

SAMPLE = "1\n5\n0 0 -2\n0 1 1\n1 0 1\n0 -1 1\n-1 0 1\n"
NEGATIVE = -10 ** 9
DIRECTIONS = ((0, 1), (0, -1), (1, 0), (-1, 0))


def neighbors_of(points):
    index = {point: position for position, point in enumerate(points)}
    result = []
    for x, y in points:
        result.append([index[(x + dx, y + dy)] for dx, dy in DIRECTIONS
                       if (x + dx, y + dy) in index])
    return result


def brute(points, scores):
    count = len(points)
    neighbors = neighbors_of(points)
    best = NEGATIVE
    for mask in range(1, 1 << count):
        start = (mask & -mask).bit_length() - 1
        seen = 1 << start
        stack = [start]
        while stack:
            node = stack.pop()
            for other in neighbors[node]:
                if (mask >> other) & 1 and not (seen >> other) & 1:
                    seen |= 1 << other
                    stack.append(other)
        if seen != mask:
            continue
        total = sum(scores[position] for position in range(count) if (mask >> position) & 1)
        best = max(best, total)
    return best


def tree_best(points, scores):
    count = len(points)
    neighbors = neighbors_of(points)
    parent = [-1] * count
    order = []
    visited = [False] * count
    for root in range(count):
        if visited[root]:
            continue
        visited[root] = True
        order.append(root)
        position = len(order) - 1
        while position < len(order):
            node = order[position]
            position += 1
            for other in neighbors[node]:
                if visited[other]:
                    continue
                visited[other] = True
                parent[other] = node
                order.append(other)
    best = [0] * count
    answer = NEGATIVE
    for node in reversed(order):
        value = scores[node]
        for other in neighbors[node]:
            if parent[other] == node and best[other] > 0:
                value += best[other]
        best[node] = value
        answer = max(answer, value)
    return answer


def parse(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    cases = []
    for _ in range(case_count):
        count = int(tokens[position])
        position += 1
        points = []
        scores = []
        for _ in range(count):
            points.append((int(tokens[position]), int(tokens[position + 1])))
            scores.append(int(tokens[position + 2]))
            position += 3
        cases.append((points, scores))
    return cases


def oracle(text):
    return "\n".join(str(tree_best(points, scores)) for points, scores in parse(text)) + "\n"


assert oracle(SAMPLE) == "2\n"

def grow(generator, count, spread=6):
    points = {(0, 0)}
    while len(points) < count:
        base = generator.choice(sorted(points))
        dx, dy = generator.choice(DIRECTIONS)
        candidate = (base[0] + dx, base[1] + dy)
        if candidate in points:
            continue
        touching = sum((candidate[0] + ddx, candidate[1] + ddy) in points
                       for ddx, ddy in DIRECTIONS)
        if touching != 1:
            continue
        points.add(candidate)
    ordered = sorted(points)
    scores = [generator.randint(-5, 5) for _ in ordered]
    return ordered, scores


for trial in range(80):
    generator = random.Random(900 + trial)
    points, scores = grow(generator, generator.randint(1, 9))
    assert tree_best(points, scores) == brute(points, scores), (points, scores)


def document(cases):
    text = f"{len(cases)}\n"
    for points, scores in cases:
        text += f"{len(points)}\n"
        text += "".join(f"{x} {y} {score}\n" for (x, y), score in zip(points, scores))
    return text


def random_case(generator):
    points, scores = grow(generator, generator.randint(1, 40))
    return points, scores


def random_block(generator, count):
    return document([random_case(generator) for _ in range(2)])


generator = random.Random(20261210)
MAX_POINTS, MAX_SCORES = grow(generator, 1000)
MAX_INPUT = document([(MAX_POINTS, MAX_SCORES)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MANY_CASES = [grow(generator, 10) for _ in range(80)]
MAX_OUTPUT = document(MANY_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

LINE = [(index, 0) for index in range(1000)]

suite = Suite("OPTSUB", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([([(0, 0)], [5])]),
    document([([(0, 0)], [-5])]),
    document([([(0, 0), (1, 0)], [3, 4])]),
    document([([(0, 0), (1, 0)], [-3, -4])]),
    document([([(0, 0), (1, 0), (2, 0)], [5, -1, 5])]),
])
suite.add_many("03_boundary", [
    document([([(1000000 - index, 1000000) for index in range(1000)],
               [index - 500 for index in range(1000)])]),
    document([([(-1000000 + index, -1000000) for index in range(1000)], [-100] * 1000)]),
    document([([(1000000, -1000000)], [100])]),
    document([([(0, 0), (0, 1)], [-100, 100])]),
])
suite.add_many("04_structured", [
    document([([(index, 0) for index in range(50)], [1] * 50)]),
    document([([(index, 0) for index in range(50)], [-1] * 50)]),
    document([([(index, 0) for index in range(50)], [1 if index % 2 else -1 for index in range(50)])]),
    document([([(0, 0)] + [(length, 0) for length in range(1, 11)]
               + [(-length, 0) for length in range(1, 11)]
               + [(0, length) for length in range(1, 11)]
               + [(0, -length) for length in range(1, 11)],
               [10] + [-1] * 40)]),
])
suite.add_many("05_adversarial", [
    document([([(index, 0) for index in range(100)], [-100] * 100)]),
    document([([(index, 0) for index in range(100)],
               [100 if index == 50 else -100 for index in range(100)])]),
    document([([(index, 0) for index in range(100)],
               [100 if index % 10 == 0 else -1 for index in range(100)])]),
])

suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    shapes = [
        ([(0, 0), (1, 0)], [[-1, -1], [-1, 1], [1, -1], [1, 1], [0, 1], [1, 0]]),
        ([(0, 0), (1, 0), (0, 1)], [[-1, -1, -1], [1, -1, 1], [-1, 1, 1], [1, 1, 1]]),
    ]
    cases = []
    for points, score_lists in shapes:
        for scores in score_lists:
            cases.append((points, scores))
    for start in range(0, len(cases), 5):
        yield f"g{start:03d}", document(cases[start:start + 5])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thousand_points", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "eighty_cases", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "1\n\n5\n 0 0 -2 \n0 1 1\n1 0 1\n0 -1 1\n-1 0 1\n",
    " 1 \n 5 \n 0 0 -2 \n 0 1 1 \n 1 0 1 \n 0 -1 1 \n -1 0 1 \n",
    "1\r\n5\r\n0 0 -2\r\n0 1 1\r\n1 0 1\r\n0 -1 1\r\n-1 0 1\r\n",
])
suite.add_many("11_state", [
    document([([(0, 0), (1, 0)], [5, -3])] * 2),
    document([([(0, 0), (1, 0)], [5, -3]), ([(0, 0)], [-7]), ([(0, 0), (1, 0)], [5, -3])]),
    document([([(10, 10), (11, 10)], [2, 2]), ([(0, 0), (0, 1)], [-2, -2])]),
])
suite.add("12_numeric", "score_extremes",
          document([([(index, 0) for index in range(1000)],
                     [100 if index % 3 == 0 else -100 for index in range(1000)])]))
suite.add("13_long_run", "ten_max_cases", document([(MAX_POINTS, MAX_SCORES)] * 10))
suite.add("14_extreme", "combined_maxima",
          document([([(1000000, 1000000 - index) for index in range(1000)],
                     [100 if index % 2 else -100 for index in range(1000)]),
                    ([(index, 0) for index in range(1000)], [100] * 1000)]))
suite.add("15_envelope", "no_final_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add("15_envelope", "tabs", "1\n5\n0\t0\t-2\n0\t1\t1\n1\t0\t1\n0\t-1\t1\n-1\t0\t1\n")
suite.add("16_recursion", "thousand_point_chain",
          document([(LINE, [1 if index % 7 else -1 for index in range(1000)])]))
suite.skip("17_memory", "the adjacency lists and arrays are linear in the thousand points")
suite.skip("18_precision", "all scores are small integers and the answer is an exact sum")
suite.skip("19_collision", "the coordinate key is injective within the legal coordinate range")
suite.add("20_heuristic_trap", "greedy_leaf_fails",
          document([([(0, 0), (1, 0), (2, 0)], [7, -2, 7])]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
