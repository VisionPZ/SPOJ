#!/usr/bin/env python3
import heapq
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

SAMPLE = """2
10 10 5
0 5
0 8
1 1
1 9
1 5
10 10 5
0 5
1 4
1 6
1 8
0 5
"""

SAMPLE_EXPECTED = "50\n50\n45\n40\n20\n50\n30\n20\n20\n20\n"


def max_gap_sequence(limit, coordinates):
    points = sorted({0, limit} | {c for c in coordinates if 0 < c < limit})
    index = {c: i for i, c in enumerate(points)}
    count = len(points)
    previous = [i - 1 for i in range(count)]
    following = [i + 1 for i in range(count)]
    following[count - 1] = -1
    active = [True] * count
    heap = [(-(points[i + 1] - points[i]), i) for i in range(count - 1)]
    heapq.heapify(heap)
    inserted = []
    seen = set()
    for coordinate in coordinates:
        fresh = 0 < coordinate < limit and coordinate not in seen
        if fresh:
            seen.add(coordinate)
        inserted.append(fresh)

    def largest():
        while heap:
            negative, left = heap[0]
            right = following[left]
            if active[left] and right != -1 and points[right] - points[left] == -negative:
                return -negative
            heapq.heappop(heap)
        return 0

    result = [0] * len(coordinates)
    for position in range(len(coordinates) - 1, -1, -1):
        result[position] = largest()
        if not inserted[position]:
            continue
        node = index[coordinates[position]]
        left = previous[node]
        right = following[node]
        if left != -1:
            following[left] = right
        if right != -1:
            previous[right] = left
        active[node] = False
        if left != -1 and right != -1:
            heapq.heappush(heap, (-(points[right] - points[left]), left))
    return result


def oracle(text):
    tokens = text.split()
    position = 0
    test_count = int(tokens[position])
    position += 1
    lines = []
    for _ in range(test_count):
        width = int(tokens[position])
        height = int(tokens[position + 1])
        query_count = int(tokens[position + 2])
        position += 3
        types = []
        vertical = []
        horizontal = []
        for _ in range(query_count):
            kind = int(tokens[position])
            coordinate = int(tokens[position + 1])
            position += 2
            types.append(kind)
            if kind == 0:
                vertical.append(coordinate)
            else:
                horizontal.append(coordinate)
        vertical_gaps = max_gap_sequence(width, vertical)
        horizontal_gaps = max_gap_sequence(height, horizontal)
        vertical_position = 0
        horizontal_position = 0
        current_vertical = width
        current_horizontal = height
        for kind in types:
            if kind == 0:
                current_vertical = vertical_gaps[vertical_position]
                vertical_position += 1
            else:
                current_horizontal = horizontal_gaps[horizontal_position]
                horizontal_position += 1
            lines.append(str(current_vertical * current_horizontal))
    return "\n".join(lines) + "\n"


def brute(text):
    tokens = text.split()
    position = 0
    test_count = int(tokens[position])
    position += 1
    lines = []
    for _ in range(test_count):
        width = int(tokens[position])
        height = int(tokens[position + 1])
        query_count = int(tokens[position + 2])
        position += 3
        vertical = [0, width]
        horizontal = [0, height]
        for _ in range(query_count):
            kind = int(tokens[position])
            coordinate = int(tokens[position + 1])
            position += 2
            (vertical if kind == 0 else horizontal).append(coordinate)
            vertical_sorted = sorted(set(vertical))
            horizontal_sorted = sorted(set(horizontal))
            widest = max(b - a for a, b in zip(vertical_sorted, vertical_sorted[1:]))
            tallest = max(b - a for a, b in zip(horizontal_sorted, horizontal_sorted[1:]))
            lines.append(str(widest * tallest))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == SAMPLE_EXPECTED, oracle(SAMPLE)

for trial in range(300):
    generator = random.Random(3100 + trial)
    cases = []
    for _ in range(generator.randint(1, 3)):
        width = generator.randint(1, 6)
        height = generator.randint(1, 6)
        ops = [(generator.randint(0, 1), 0) for _ in range(generator.randint(1, 7))]
        ops = [(kind, generator.randint(0, width if kind == 0 else height))
               for kind, _ in ops]
        cases.append((width, height, ops))
    text = f"{len(cases)}\n" + "".join(
        f"{width} {height} {len(ops)}\n" + "".join(f"{kind} {coordinate}\n" for kind, coordinate in ops)
        for width, height, ops in cases)
    assert oracle(text) == brute(text), text


def document(cases):
    text = f"{len(cases)}\n"
    for width, height, ops in cases:
        text += f"{width} {height} {len(ops)}\n"
        for kind, coordinate in ops:
            text += f"{kind} {coordinate}\n"
    return text


def random_document(rng, count):
    cases = []
    for _ in range(count):
        width = rng.choice([1, 2, 3, rng.randint(1, 10), rng.randint(1, 1000),
                            rng.randint(1, 2000000000)])
        height = rng.choice([1, 2, rng.randint(1, 10), rng.randint(1, 1000),
                             rng.randint(1, 2000000000)])
        ops = []
        for _ in range(rng.randint(1, 40)):
            kind = rng.randint(0, 1)
            limit = width if kind == 0 else height
            coordinate = rng.choice([0, limit, rng.randint(0, limit)])
            ops.append((kind, coordinate))
        cases.append((width, height, ops))
    return document(cases)


MAX_CASES = []
for case_index in range(200):
    ops = []
    for query_index in range(5000):
        kind = (case_index + query_index) & 1
        coordinate = 1999999999 - ((case_index * 5000 + query_index) % 1000000) * 1000
        ops.append((kind, coordinate))
    MAX_CASES.append((2000000000, 2000000000, ops))
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

OUTPUT_CASES = []
for _ in range(10):
    ops = [(0, 1000000000)] * 100000
    OUTPUT_CASES.append((2000000000, 2000000000, ops))
MAX_OUTPUT = document(OUTPUT_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ADAFIELD", oracle, ROOT, level=2,
              max_input_bytes=max(len(MAX_INPUT.encode("ascii")),
                                  len(MAX_OUTPUT.encode("ascii"))),
              max_output_bytes=max(len(MAX_INPUT_EXPECTED.encode("ascii")),
                                   len(MAX_OUTPUT_EXPECTED.encode("ascii"))),
              max_total_bytes=96 * 1024 * 1024)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "1\n1 1 1\n0 0\n",
    "1\n1 1 1\n0 1\n",
    "1\n1 1 1\n1 0\n",
    "1\n1 1 1\n1 1\n",
    "1\n1 1 2\n0 0\n1 0\n",
    "1\n2 2 1\n0 1\n",
])
suite.add_many("03_boundary", [
    "1\n2000000000 2000000000 3\n0 0\n1 2000000000\n0 1999999999\n",
    "1\n1 1 2\n0 0\n1 1\n",
    "1\n2000000000 1 1\n0 1999999999\n",
    "1\n1 2000000000 1\n1 1\n",
    "1\n2000000000 2000000000 1\n0 1\n",
])
suite.add_many("04_structured", [
    document([(10, 10, [(0, c) for c in range(1, 10)])]),
    document([(10, 10, [(1, c) for c in range(9, 0, -1)])]),
    document([(10, 10, [(0, 5)] * 8)]),
    document([(10, 10, [(0, 2), (1, 2), (0, 8), (1, 8), (0, 5), (1, 5)])]),
    document([(10, 10, [(0, 5), (0, 1), (0, 9), (1, 5), (1, 1), (1, 9)])]),
    document([(100, 3, [(0, c) for c in (50, 25, 75, 10, 90)])]),
])
suite.add_many("05_adversarial", [
    document([(2000000000, 2000000000, [(0, 1000000000)] + [(0, 1000000001)] * 20)]),
    document([(2000000000, 2000000000, [(0, c) for c in (1000000000, 1, 1999999999, 2, 1999999998)])]),
    document([(100000, 100000, [(0, 1), (1, 1), (0, 99999), (1, 99999), (0, 50000), (1, 50000)])]),
    document([(10, 10, [(0, 5), (0, 5), (1, 5), (1, 5), (0, 5), (1, 5)])]),
])

suite.random_cases(random_document, seeds=32, per_seed=20)

EXHAUSTIVE_OPS = [(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2)]


def exhaustive_blocks():
    sequences = [(first, second) for first in EXHAUSTIVE_OPS for second in EXHAUSTIVE_OPS]
    for start in range(0, len(sequences), 6):
        chunk = sequences[start:start + 6]
        yield f"g{start:03d}", document([(2, 2, list(sequence)) for sequence in chunk])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_hundred_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "nineteen_digit_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n\n 10 10 1 \n 0  5 \n\n1 2 1\n1 1\n",
    "2\r\n10 10 1\r\n0 5\r\n1 2 1\r\n1 1\r\n",
    "1\n10\t10\t2\n0\t5\n1\t5\n",
    "\n\n1\n10 10 2\n\n0 5\n\n1 5\n\n",
])
suite.add_many("11_state", [
    document([(10, 10, [(0, 5)])] * 2),
    document([(10, 10, [(0, 5), (1, 5)]), (3, 7, [(0, 1), (1, 1)])]),
    document([(5, 5, [(0, 2)]), (5, 5, [(0, 2)]), (5, 5, [(1, 2)])]),
])
suite.add_many("12_numeric", [
    "1\n2000000000 2000000000 1\n0 1000000000\n",
    "1\n2000000000 1 1\n0 1000000000\n",
    "1\n1 2000000000 1\n1 1000000000\n",
    "1\n2000000000 2000000000 2\n0 1\n1 1999999999\n",
    "1\n2000000000 2000000000 1\n0 2\n",
])
LONG_DUPLICATE = "1\n2000000000 2000000000 100000\n" + "0 1000000000\n" * 100000
LONG_INCREASING = "1\n2000000000 2000000000 100000\n" + "".join(
    f"{index & 1} {index + 1}\n" for index in range(100000))
suite.add_many("13_long_run", [LONG_DUPLICATE, LONG_INCREASING])
suite.add("14_extreme", "two_full_cases", document([
    (2000000000, 2000000000, [((index & 1), (index // 2 + 1) * 20000) for index in range(100000)]),
    (2000000000, 2000000000, [((index & 1), 2000000000 - (index // 2 + 1) * 20000) for index in range(100000)]),
]))
suite.add("15_envelope", "no_final_newline", "1\n10 10 1\n0 5", raw=True)
suite.add("15_envelope", "leading_zeros", "1\n10 10 2\n0 005\n1 0007\n")
suite.add("15_envelope", "trailing_spaces", "1\n10 10 1\n0 5   \n")
suite.add("15_envelope", "tabs", "1\n10 10 1\n0\t5\n")
suite.add("15_envelope", "carriage_returns", "1\r\n10 10 1\r\n0 5\r\n")
suite.skip("16_recursion", "the ordered sets are searched iteratively with no recursion")
suite.add("17_memory", "hundred_thousand_distinct_cuts", "1\n2000000000 2000000000 100000\n" + "".join(
    f"{index & 1} {(index // 2 + 1) * 10000}\n" for index in range(100000)))
suite.skip("18_precision", "areas are integers below 2^63 so 64-bit arithmetic is exact")
suite.add_many("19_collision", [
    document([(2000000000, 2000000000, [(index & 1, 1000000000 + index % 997) for index in range(1000)])]),
    document([(2000000000, 2000000000, [(0, 1 << (index % 31)) for index in range(1000)])]),
])
suite.add_many("20_heuristic_trap", [
    document([(10, 10, [(0, 5), (0, 1), (1, 5), (1, 1)])]),
    document([(100, 100, [(0, 50), (0, 49), (0, 51), (1, 50), (1, 49), (1, 51)])]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
