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

MAX_COORD = 1000000
MAX_RECTS = 25000
BRUTE_LIMIT = 300

SAMPLE_RECTS = [
    (0, 2, 2, 7),
    (3, 5, 5, 8),
    (4, 2, 6, 4),
    (6, 1, 8, 6),
    (0, 0, 8, 1),
]


def block(cases):
    parts = [str(len(cases))]
    for rects in cases:
        parts.append(str(len(rects)))
        for rect in rects:
            parts.append("%d %d %d %d" % rect)
    return "\n".join(parts) + "\n"


def parse_cases(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    cases = []
    for _ in range(case_count):
        rect_count = int(tokens[position])
        position += 1
        rects = []
        for _ in range(rect_count):
            rects.append(tuple(int(tokens[position + k]) for k in range(4)))
            position += 4
        cases.append(rects)
    return cases


def brute_count(rects):
    total = len(rects)
    isolated = [True] * total
    for i in range(total):
        ax1, ay1, ax2, ay2 = rects[i]
        for j in range(i + 1, total):
            bx1, by1, bx2, by2 = rects[j]
            if ax1 <= bx2 and ax2 >= bx1 and ay1 <= by2 and ay2 >= by1:
                isolated[i] = False
                isolated[j] = False
    return sum(isolated)


def sweep_count(rects):
    total = len(rects)
    isolated = [True] * total
    for use_x in (True, False):
        groups = {}
        for index, (x1, y1, x2, y2) in enumerate(rects):
            if use_x:
                groups.setdefault(x1, []).append((y1, y2, index))
                groups.setdefault(x2, []).append((y1, y2, index))
            else:
                groups.setdefault(y1, []).append((x1, x2, index))
                groups.setdefault(y2, []).append((x1, x2, index))
        for spans in groups.values():
            spans.sort()
            highest_end = -1
            highest_index = -1
            for lo, hi, index in spans:
                if highest_index >= 0 and lo <= highest_end:
                    isolated[index] = False
                    isolated[highest_index] = False
                if hi > highest_end:
                    highest_end = hi
                    highest_index = index
    return sum(isolated)


def count_isolated(rects):
    if len(rects) <= BRUTE_LIMIT:
        return brute_count(rects)
    return sweep_count(rects)


def oracle(text):
    cases = parse_cases(text)
    answers = [str(count_isolated(rects)) for rects in cases]
    if not answers:
        return ""
    return "\n".join(answers) + "\n"


def overlaps_inside(first, second):
    return (first[0] < second[2] and second[0] < first[2]
            and first[1] < second[3] and second[1] < first[3])


def random_disjoint(rng, count, span, max_size):
    rects = []
    attempts = 0
    limit = count * 200 + 200
    while len(rects) < count and attempts < limit:
        attempts += 1
        width = rng.randint(1, max_size)
        height = rng.randint(1, max_size)
        x1 = rng.randint(0, span - width)
        y1 = rng.randint(0, span - height)
        candidate = (x1, y1, x1 + width, y1 + height)
        keep = True
        for other in rects:
            if overlaps_inside(candidate, other):
                keep = False
                break
        if keep:
            rects.append(candidate)
    return rects


def partition(rng, cuts, width, height):
    rects = [(0, 0, width, height)]
    for _ in range(cuts):
        index = rng.randrange(len(rects))
        x1, y1, x2, y2 = rects.pop(index)
        split_x = rng.random() < 0.5
        if split_x and x2 - x1 >= 2:
            middle = rng.randint(x1 + 1, x2 - 1)
            rects.append((x1, y1, middle, y2))
            rects.append((middle, y1, x2, y2))
        elif y2 - y1 >= 2:
            middle = rng.randint(y1 + 1, y2 - 1)
            rects.append((x1, y1, x2, middle))
            rects.append((x1, middle, x2, y2))
        elif x2 - x1 >= 2:
            middle = rng.randint(x1 + 1, x2 - 1)
            rects.append((x1, y1, middle, y2))
            rects.append((middle, y1, x2, y2))
        else:
            rects.append((x1, y1, x2, y2))
    return rects


def random_case(rng):
    kind = rng.randrange(6)
    if kind == 0:
        return random_disjoint(rng, rng.randint(1, 40), 20, 5)
    if kind == 1:
        return random_disjoint(rng, rng.randint(1, 80), 60, 9)
    if kind == 2:
        return random_disjoint(rng, rng.randint(1, 30), MAX_COORD, 100000)
    if kind == 3:
        rects = partition(rng, rng.randint(1, 60), rng.randint(2, 100), rng.randint(2, 100))
        if len(rects) > 2 and rng.random() < 0.5:
            rects = rng.sample(rects, rng.randint(1, len(rects)))
        return rects
    if kind == 4:
        rects = partition(rng, rng.randint(1, 40), rng.randint(2, 60), rng.randint(2, 60))
        rng.shuffle(rects)
        return rects
    width = rng.randint(2, 40)
    height = rng.randint(2, 40)
    rects = partition(rng, rng.randint(1, 30), width, height)
    keep = rng.randint(1, len(rects))
    return rng.sample(rects, keep)


def random_block(rng, per_seed):
    return block([random_case(rng) for _ in range(per_seed)])


def grid_rectangles(size):
    rects = []
    for x1 in range(size):
        for x2 in range(x1 + 1, size + 1):
            for y1 in range(size):
                for y2 in range(y1 + 1, size + 1):
                    rects.append((x1, y1, x2, y2))
    return rects


def row_chain(count, cell_width):
    return [(i * cell_width, 0, (i + 1) * cell_width, 1) for i in range(count)]


def column_chain(count, cell_height):
    return [(0, i * cell_height, 1, (i + 1) * cell_height) for i in range(count)]


def corner_chain(count):
    return [(2 * i, 2 * i, 2 * i + 2, 2 * i + 2) for i in range(count)]


def grid_cells(columns, rows, cell_width, cell_height):
    return [(c * cell_width, r * cell_height,
             (c + 1) * cell_width, (r + 1) * cell_height)
            for r in range(rows) for c in range(columns)]


def spaced_row(count, cell_width):
    return [(i * cell_width, 0, i * cell_width + 1, 1) for i in range(count)]


def spaced_column(count, cell_height):
    return [(0, i * cell_height, 1, i * cell_height + 1) for i in range(count)]


assert oracle(block([[(0, 0, 1, 1)]])) == "1\n"
assert oracle(block([[(0, 0, 1, 1), (1, 0, 2, 1)]])) == "0\n"
assert oracle(block([[(0, 0, 1, 1), (2, 0, 3, 1)]])) == "2\n"
assert oracle(block([[(0, 0, 1, 1), (1, 1, 2, 2)]])) == "0\n"
assert oracle(block([SAMPLE_RECTS])) == "2\n"
assert oracle(block([[(0, 0, 1, 1)], [(0, 0, 1, 1), (5, 5, 6, 6)]])) == "1\n2\n"

checker = random.Random(20261203)
for _ in range(400):
    span = checker.choice([8, 20, 60])
    placed = random_disjoint(checker, checker.randint(1, 50), span, checker.choice([2, 3, 7]))
    assert brute_count(placed) == sweep_count(placed)
for _ in range(120):
    pieces = partition(checker, checker.randint(1, 40), checker.randint(2, 20), checker.randint(2, 20))
    if checker.random() < 0.5:
        pieces = checker.sample(pieces, checker.randint(1, len(pieces)))
    assert brute_count(pieces) == sweep_count(pieces)
for _ in range(40):
    placed = random_disjoint(checker, checker.randint(301, 500), 400, 30)
    assert brute_count(placed) == sweep_count(placed)

suite = Suite("EXPAND", oracle, ROOT)
suite.sample(block([SAMPLE_RECTS]))

suite.add_many("02_tiny", [
    block([[(0, 0, 1, 1)]]),
    block([[(0, 0, 1, 1), (1, 0, 2, 1)]]),
    block([[(0, 0, 1, 1), (2, 0, 3, 1)]]),
    block([[(0, 0, 1, 1), (1, 1, 2, 2)]]),
    block([[(0, 0, 1, 1), (0, 1, 1, 2)]]),
    block([[(0, 0, 2, 2), (0, 2, 2, 4), (2, 0, 4, 2)]]),
    block([[(0, 0, 1, 1), (5, 0, 6, 1), (5, 1, 6, 2)]]),
    block([
        [(0, 0, 1, 1)],
        [(0, 0, 1, 1), (1, 0, 2, 1)],
        [(3, 3, 4, 4), (5, 3, 6, 4)],
        [(2, 2, 3, 3)],
    ]),
])

suite.add_many("03_boundary", [
    block([[(0, 0, MAX_COORD, MAX_COORD)]]),
    block([[(0, 0, 500000, MAX_COORD), (500000, 0, MAX_COORD, MAX_COORD)]]),
    block([[(0, 0, MAX_COORD, 1), (0, 1, MAX_COORD, 2)]]),
    block([[(0, 0, 1, MAX_COORD), (1, 0, 2, MAX_COORD)]]),
    block([[(0, 0, 1, 1), (999999, 999999, MAX_COORD, MAX_COORD)]]),
    block([[
        (0, 0, 999999, MAX_COORD),
        (999999, 0, MAX_COORD, 500000),
        (999999, 500000, MAX_COORD, MAX_COORD),
    ]]),
    block([[(0, 0, 500000, 500000), (500000, 500000, MAX_COORD, MAX_COORD)]]),
    block([row_chain(4, MAX_COORD // 4)]),
    block([column_chain(4, MAX_COORD // 4)]),
    block([[(i * (MAX_COORD // 5), 0, (i + 1) * (MAX_COORD // 5), 1) for i in range(5)]]),
    block([[(0, i * (MAX_COORD // 5), 1, (i + 1) * (MAX_COORD // 5)) for i in range(5)]]),
])

suite.add_many("04_structured", [
    block([grid_cells(50, 50, 20000, 20000)]),
    block([[(c * 20000, r * 20000, c * 20000 + 1, r * 20000 + 1)
            for r in range(50) for c in range(50)]]),
    block([row_chain(200, 5000)]),
    block([list(reversed(row_chain(200, 5000)))]),
    block([corner_chain(100)]),
    block([
        grid_cells(3, 3, 1, 1),
        [(100 + c, 100 + r, 101 + c, 101 + r) for r in range(3) for c in range(3)],
        [(200 + c, 200 + r, 201 + c, 201 + r) for r in range(3) for c in range(3)],
        [(300 + c, 300 + r, 301 + c, 301 + r) for r in range(3) for c in range(3)],
    ]),
    block([[(c * 3, r * 3, c * 3 + 1, r * 3 + 1) for r in range(10) for c in range(10)]]),
    block([random_disjoint(random.Random(777), 200, MAX_COORD, 300000)]),
    block([[(0, 0, 2, 1), (2, 0, 4, 1), (4, 0, 6, 1), (0, 1, 3, 2), (3, 1, 6, 2)]]),
])

adversarial_cases = [
    block([[(0, 0, 1, 1)], [(0, 0, 1, 1), (5, 5, 6, 6)]]),
    block([[(0, 0, 1, 1), (5, 5, 6, 6)], [(0, 0, 1, 1)]]),
    block([row_chain(MAX_RECTS, 40)]),
    block([corner_chain(MAX_RECTS)]),
    block([grid_cells(500, 50, 2000, 20000)]),
    block([spaced_row(MAX_RECTS, 40)]),
    block([
        row_chain(MAX_RECTS, 40),
        grid_cells(500, 50, 2000, 20000),
        corner_chain(MAX_RECTS),
        spaced_row(MAX_RECTS, 40),
    ]),
    block([[(0, 0, MAX_COORD, 1)]
           + [(i * 40, 1, i * 40 + 20, 2) for i in range(MAX_RECTS - 1)]]),
]
suite.add_many("05_adversarial", adversarial_cases)

suite.random_cases(random_block, seeds=16, per_seed=60)

suite.add("07_exhaustive", "singles3", block([[rect] for rect in grid_rectangles(3)]))
small_rects = grid_rectangles(3)
disjoint_pairs = []
for first in range(len(small_rects)):
    for second in range(first + 1, len(small_rects)):
        if not overlaps_inside(small_rects[first], small_rects[second]):
            disjoint_pairs.append([small_rects[first], small_rects[second]])
for start in range(0, len(disjoint_pairs), 40):
    suite.add("07_exhaustive", "pairs%02d" % (start // 40),
              block(disjoint_pairs[start:start + 40]))

tiny_rects = grid_rectangles(2)
disjoint_triples = []
for first in range(len(tiny_rects)):
    for second in range(first + 1, len(tiny_rects)):
        for third in range(second + 1, len(tiny_rects)):
            chosen = [tiny_rects[first], tiny_rects[second], tiny_rects[third]]
            if all(not overlaps_inside(chosen[i], chosen[j])
                   for i in range(3) for j in range(i + 1, 3)):
                disjoint_triples.append(chosen)
for start in range(0, len(disjoint_triples), 40):
    suite.add("07_exhaustive", "triples%02d" % (start // 40),
              block(disjoint_triples[start:start + 40]))

max_input_cases = [
    row_chain(MAX_RECTS, 40),
    column_chain(MAX_RECTS, 40),
    list(reversed(row_chain(MAX_RECTS, 40))),
    grid_cells(500, 50, 2000, 20000),
    corner_chain(MAX_RECTS),
    spaced_row(MAX_RECTS, 40),
    spaced_column(MAX_RECTS, 40),
    [(0, 0, MAX_COORD, 1)]
    + [(i * 40, 1, i * 40 + 20, 2) for i in range(MAX_RECTS - 1)],
]
suite.add("08_max_input", "eight_max_cases", block(max_input_cases))

suite.add("09_max_output", "many_single_barns",
          block([[(0, 0, 1, 1)] for _ in range(100000)]))

sample_lines = ["1", "5", "0 2 2 7", "3 5 5 8", "4 2 6 4", "6 1 8 6", "0 0 8 1"]
sample_text = "\n".join(sample_lines) + "\n"
suite.add_many("10_format", [
    sample_text.replace("\n", "\r\n"),
    "1\n\n5\n\n0 2 2 7\n\n3 5 5 8\n\n4 2 6 4\n\n6 1 8 6\n\n0 0 8 1\n",
    "  1 \n\t5\t\n 0   2 2 7\n3\t5  5 8\n4 2\t6 4\n6 1\t8 6\n0 0 8\t1  \n",
    "\n\n1\n5\n0 2 2 7\n3 5 5 8\n4 2 6 4\n6 1 8 6\n0 0 8 1\n\n\n",
    "2\n5\n0 2 2 7\n3 5 5 8\n4 2 6 4\n6 1 8 6\n0 0 8 1\n"
    "5\n0 2 2 7\n3 5 5 8\n4 2 6 4\n6 1 8 6\n0 0 8 1\n",
])

state_single = [(0, 0, 1, 1)]
state_pair = [(0, 0, 1, 1), (1, 0, 2, 1)]
suite.add_many("11_state", [
    block([state_single, state_pair, state_single]),
    block([state_pair] * 20),
    block([state_single] * 20),
    block([row_chain(MAX_RECTS, 40), state_single]),
    block([state_single, state_pair, [(0, 0, 1, 1), (3, 0, 4, 1), (7, 0, 8, 1)],
           row_chain(1000, 1000), [(2, 2, 3, 3), (3, 3, 4, 4)]] * 4),
    block([grid_cells(100, 100, 3, 3), row_chain(1000, 1000), state_pair, state_single]),
])

suite.add_many("12_numeric", [
    block([[(0, 0, 1, MAX_COORD), (1, 0, 2, MAX_COORD),
            (999998, 0, 999999, MAX_COORD), (999999, 0, MAX_COORD, MAX_COORD)]]),
    block([[(2 * i, 2 * i, 2 * i + 1, 2 * i + 1) for i in range(MAX_RECTS)]]),
    block([[(i * 1000, 999999, (i + 1) * 1000, MAX_COORD) for i in range(1000)]]),
    block([[(999998, 999998, 999999, 999999), (999999, 999999, MAX_COORD, MAX_COORD),
            (0, 0, 1, 1)]]),
])

report = suite.write()
print("%d cases across %d classes" % (
    report["case_count"], len(set(case["class"] for case in report["cases"]))))
