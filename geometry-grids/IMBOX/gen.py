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

SAMPLE = "3\n0 0 2 2\n-1 -1 4 4\n5 5 8 8\n"
NONE = -10**18
LIMIT = 100000
EXTREME = 100000000


def solve(rectangles):
    if not rectangles:
        return 0
    ys = sorted({r[1] for r in rectangles})
    index = {value: position for position, value in enumerate(ys)}
    size = 1
    while size < len(ys):
        size <<= 1
    tree = [NONE] * (2 * size)
    stacks = [[] for _ in ys]
    events = []
    for key, (x1, y1, x2, y2) in enumerate(rectangles):
        events.append((x1, 1, key))
        events.append((x2, 0, key))
    events.sort()
    total = 0
    for _, kind, key in events:
        x1, y1, x2, y2 = rectangles[key]
        position = index[y1]
        if kind == 1:
            left = size
            right = size + position + 1
            best = NONE
            while left < right:
                if left & 1:
                    best = max(best, tree[left])
                    left += 1
                if right & 1:
                    right -= 1
                    best = max(best, tree[right])
                left >>= 1
                right >>= 1
            if best < y2:
                total += (x2 - x1) * (y2 - y1)
            stacks[position].append(y2)
            node = size + position
            tree[node] = max(stacks[position])
            node >>= 1
            while node:
                tree[node] = max(tree[2 * node], tree[2 * node + 1])
                node >>= 1
        else:
            stacks[position].pop()
            node = size + position
            tree[node] = max(stacks[position]) if stacks[position] else NONE
            node >>= 1
            while node:
                tree[node] = max(tree[2 * node], tree[2 * node + 1])
                node >>= 1
    return total


def brute(rectangles):
    total = 0
    for i, (x1, y1, x2, y2) in enumerate(rectangles):
        contained = False
        for j, (a1, b1, a2, b2) in enumerate(rectangles):
            if i == j:
                continue
            if a1 < x1 and b1 < y1 and a2 > x2 and b2 > y2:
                contained = True
                break
        if not contained:
            total += (x2 - x1) * (y2 - y1)
    return total


def parse(text):
    tokens = text.split()
    count = int(tokens[0])
    rectangles = []
    position = 1
    for _ in range(count):
        values = [int(tokens[position + offset]) for offset in range(4)]
        position += 4
        x1, y1, x2, y2 = values
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        rectangles.append((x1, y1, x2, y2))
    return rectangles


def oracle(text):
    return f"{solve(parse(text))}\n"


assert oracle(SAMPLE) == "34\n"


def document(rectangles):
    lines = [str(len(rectangles))]
    for x1, y1, x2, y2 in rectangles:
        lines.append(f"{x1} {y1} {x2} {y2}")
    return "\n".join(lines) + "\n"


def family(rng, bound, depth):
    rectangles = []

    def fill(x1, y1, x2, y2, level):
        if level <= 0 or x2 - x1 < 3 or y2 - y1 < 3:
            return
        width = x2 - x1
        height = y2 - y1
        if rng.random() < 0.8 and width >= 5 and height >= 5:
            left = rng.randint(1, max(1, width // 4))
            right = rng.randint(1, max(1, width // 4))
            bottom = rng.randint(1, max(1, height // 4))
            top = rng.randint(1, max(1, height // 4))
            if width - left - right >= 2 and height - bottom - top >= 2:
                box = (x1 + left, y1 + bottom, x2 - right, y2 - top)
                rectangles.append(box)
                fill(box[0], box[1], box[2], box[3], level - 1)
                return
        if width >= height:
            if width < 4:
                return
            cut = rng.randint(2, width - 2)
            fill(x1, y1, x1 + cut, y2, level - 1)
            fill(x1 + cut + 1, y1, x2, y2, level - 1)
        else:
            if height < 4:
                return
            cut = rng.randint(2, height - 2)
            fill(x1, y1, x2, y1 + cut, level - 1)
            fill(x1, y1 + cut + 1, x2, y2, level - 1)

    fill(-bound, -bound, bound, bound, depth)
    return rectangles


def random_family(rng):
    while True:
        rectangles = family(rng, rng.choice([8, 20, 50, 120]),
                             rng.randint(2, 6))
        if rectangles:
            return rectangles


for trial in range(300):
    checker = random.Random(9100 + trial)
    rectangles = random_family(checker)
    assert solve(rectangles) == brute(rectangles), rectangles


def nested_chain(count, step=1):
    return [(-EXTREME + step * k, -EXTREME + step * k,
             EXTREME - step * k, EXTREME - step * k) for k in range(count)]


MAX_INPUT = document(nested_chain(LIMIT))
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(-EXTREME, -EXTREME, EXTREME, EXTREME)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("IMBOX", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(0, 0, 1, 5)]),
    document([(0, 0, 1, 1), (5, 5, 6, 6)]),
    document([(0, 0, 10, 10), (2, 2, 3, 3)]),
    document([(0, 0, 10, 10), (1, 1, 9, 9), (2, 2, 8, 8)]),
    document([(-5, -4, -1, -2)]),
])
suite.add_many("03_boundary", [
    document([(-EXTREME, -EXTREME, -EXTREME + 1, -EXTREME + 1)]),
    document([(EXTREME - 1, EXTREME - 1, EXTREME, EXTREME)]),
    document([(-EXTREME, -5, EXTREME, 5)]),
    document([(-EXTREME, EXTREME - 1, EXTREME, EXTREME)]),
])
suite.add_many("04_structured", [
    document(nested_chain(40)),
    document(nested_chain(40)[::-1]),
    document([(k * 10, k * 10, k * 10 + 4, k * 10 + 4) for k in range(100)]),
    document([(-k * 7 - 5, -k * 7 - 5, k * 7 + 5, k * 7 + 5)
              for k in range(60)]),
])
suite.add_many("05_adversarial", [
    document(nested_chain(1000)),
    document(nested_chain(1000)[::-1]),
    document([(0, 0, 1000, 1000)] +
             [(k, k, 1000 - k, 1000 - k) for k in range(1, 500)] +
             [(2000 + 10 * k, 2000 + 10 * k, 2004 + 10 * k, 2004 + 10 * k)
              for k in range(500)]),
])
suite.random_cases(lambda rng, count: document(random_family(rng)),
                   seeds=32, per_seed=20)


def exhaustive_documents():
    for x1 in range(4):
        for x2 in range(x1 + 1, 4):
            for y1 in range(4):
                for y2 in range(y1 + 1, 4):
                    yield f"b{x1}{x2}{y1}{y2}", document([(x1, y1, x2, y2)])


suite.exhaustive_cases(exhaustive_documents)
suite.add("08_max_input", "full_chain", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "full_square", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 0  0  2  2 \n",
    "1\r\n0 0 2 2\r\n",
    "1\n\t0\t0\t2\t2\n",
])
suite.add_many("11_state", [
    document([(0, 0, 100, 100), (10, 10, 20, 20), (200, 200, 300, 300)]),
    document([(200, 200, 300, 300), (10, 10, 20, 20), (0, 0, 100, 100)]),
])
suite.add_many("12_numeric", [
    document([(-EXTREME, -EXTREME, -1, -1)]),
    document([(-EXTREME, -EXTREME, -1, -1),
              (-EXTREME + 1, -EXTREME + 1, -2, -2)]),
    document([(1, 1, EXTREME, EXTREME)]),
])
suite.add("13_long_run", "step_chain", document(nested_chain(LIMIT, 2)))
extreme_rectangles = nested_chain(50000)
extreme_rectangles += [(1000 + k * 100, 1000 + k * 100,
                        1050 + k * 100, 1050 + k * 100) for k in range(50000)]
suite.add("14_extreme", "mixed_maxima", document(extreme_rectangles))
suite.add("15_envelope", "no_final_newline",
          "2\n0 0 30 30\n5 5 6 6", raw=True)
suite.add_many("15_envelope", [
    "2\n0 0 20 20\n2 2 3 3\n",
    "2\n0\t0\t30\t30\n2\t2\t3\t3\n",
    "1\n-0005 0005 0 0009\n",
])
suite.skip("16_recursion", "the sweep over sorted events is iterative, so a "
                           "100000-deep nesting chain is already covered")
suite.skip("17_memory", "the largest legal allocation is two 100000-entry "
                        "arrays, exercised by the maximum input cases")
suite.skip("18_precision", "coordinates are integers and every area sum fits "
                           "in signed 64 bits, so no rounding exists")
suite.skip("19_collision", "no hashing is used; the sweep orders coordinates "
                           "with exact comparisons")
suite.add_many("20_heuristic_trap", [
    document([(0, 0, 100, 100), (10, 10, 60, 20), (30, 30, 90, 40)]),
    document([(0, 0, 100, 100), (10, 10, 60, 20), (30, 30, 90, 40),
              (70, 50, 80, 60), (61, 45, 99, 99)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
