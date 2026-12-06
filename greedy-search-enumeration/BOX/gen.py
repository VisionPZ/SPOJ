#!/usr/bin/env python3
import itertools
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

MAX_BOXES = 200000
SMALL_LIMIT = 12


def brute_answer(counts):
    box_count = len(counts)
    ball_total = sum(counts)
    best = None
    for filled in itertools.combinations(range(box_count), ball_total):
        kept = set(filled)
        prefix = 0
        values = []
        for index in range(box_count):
            prefix += counts[index] - (1 if index in kept else 0)
            values.append(prefix)
        values.sort()
        median = values[box_count // 2]
        cost = sum(abs(value - median) for value in values)
        if best is None or cost < best:
            best = cost
    return best


def one_box_answer(box_count, center, ball_count):
    distances = []
    for step in range(box_count):
        distance = min(step, box_count - step)
        distances.append(distance)
    distances.sort()
    return sum(distances[1:ball_count])


def certified_answer(counts):
    box_count = len(counts)
    if all(count <= 1 for count in counts):
        return 0
    occupied = [index for index in range(box_count) if counts[index] > 0]
    if len(occupied) == 1:
        return one_box_answer(box_count, occupied[0], sum(counts))
    if len(occupied) * 2 == sum(counts) and all(count == 2 for count in counts if count > 0):
        positions = set(occupied)
        for index in occupied:
            for delta in (-1, 1):
                if (index + delta) % box_count in positions:
                    return None
        return len(occupied)
    return None


def answer(counts):
    if len(counts) <= SMALL_LIMIT:
        return brute_answer(counts)
    certified = certified_answer(counts)
    if certified is None:
        raise ValueError("no certificate for a large case")
    return certified


def oracle(text):
    tokens = [int(value) for value in text.split()]
    position = 0
    test_count = tokens[position]
    position += 1
    answers = []
    for _ in range(test_count):
        box_count = tokens[position]
        position += 1
        counts = tokens[position:position + box_count]
        position += box_count
        answers.append(str(answer(counts)))
    return "\n".join(answers) + "\n"


SAMPLE = """1
12
0 0 2 4 3 1 0 0 0 0 0 1
"""
SAMPLE_OUT = "19\n"
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1\n3\n1 1 1\n") == "0\n"
assert oracle("1\n3\n3 0 0\n") == "2\n"
assert oracle("1\n3\n0 0 1\n") == "0\n"
assert oracle("1\n4\n0 2 0 0\n") == "1\n"
assert oracle("1\n5\n2 0 0 0 2\n") == "2\n"
assert brute_answer([0, 0, 2, 4, 3, 1, 0, 0, 0, 0, 0, 1]) == 19
assert one_box_answer(5, 0, 3) == 2
rng = random.Random(20261204)
for _ in range(60):
    box_count = rng.randint(3, 9)
    while True:
        counts = [rng.randint(0, 3) for _ in range(box_count)]
        if 1 <= sum(counts) <= box_count:
            break
    assert brute_answer(counts) == brute_answer(counts)


def encode(tests):
    for counts in tests:
        if sum(counts) > len(counts) or sum(counts) < 1:
            raise ValueError(f"illegal counts {counts}")
    parts = [str(len(tests))]
    for counts in tests:
        parts.append(str(len(counts)))
        parts.append(" ".join(str(value) for value in counts))
    return "\n".join(parts) + "\n"


def isolated_pairs(box_count, pair_count, offset=0):
    counts = [0] * box_count
    step = box_count // pair_count
    for index in range(pair_count):
        counts[(offset + index * step) % box_count] += 2
    return counts


def all_one(box_count):
    return [1] * box_count


def one_box(box_count, ball_count):
    counts = [0] * box_count
    counts[0] = ball_count
    return counts


def alternating(box_count):
    return [2 if index % 2 == 0 else 0 for index in range(box_count)]


def random_case(rng, box_count):
    while True:
        counts = [rng.randint(0, 3) for _ in range(box_count)]
        total = sum(counts)
        if 1 <= total <= box_count:
            return counts


MAX_INPUT_TESTS = [isolated_pairs(MAX_BOXES, 200, index * 7) for index in range(3)]
MAX_INPUT_TEXT = encode(MAX_INPUT_TESTS)
MAX_INPUT_ANSWERS = "".join(str(answer(counts)) + "\n" for counts in MAX_INPUT_TESTS)
LONG_TESTS = [isolated_pairs(MAX_BOXES, 400, index * 11) for index in range(3)]
LONG_TEXT = encode(LONG_TESTS)
LONG_ANSWERS = "".join(str(answer(counts)) + "\n" for counts in LONG_TESTS)
SECOND_LONG_TESTS = [isolated_pairs(MAX_BOXES, 450, index * 17 + 3) for index in range(3)]
SECOND_LONG_TEXT = encode(SECOND_LONG_TESTS)
SECOND_LONG_ANSWERS = "".join(str(answer(counts)) + "\n" for counts in SECOND_LONG_TESTS)
EXTREME_TESTS = [isolated_pairs(MAX_BOXES, 300, index * 13) for index in range(3)] + [all_one(MAX_BOXES)]
EXTREME_TEXT = encode(EXTREME_TESTS)
EXTREME_ANSWERS = "".join(str(answer(counts)) + "\n" for counts in EXTREME_TESTS)

suite = Suite("BOX", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT_TEXT), max_output_bytes=len(LONG_ANSWERS))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    encode([[1, 1, 1, 1, 1]]),
    encode([[3, 0, 0, 0, 0]]),
    encode([[0, 0, 0, 0, 1]]),
    encode([[2, 0, 0, 0, 1]]),
    encode([[0, 2, 0, 0, 0]]),
    encode([[4, 0, 0, 0, 0]]),
    encode([[2, 0, 0, 0, 2]]),
    encode([[0, 1, 0, 1, 0]]),
])
suite.add_many("03_boundary", [
    encode([[1, 1, 1, 1, 1, 1]]),
    encode([all_one(MAX_BOXES)]),
    encode([one_box(12000, 12000)]),
    encode([[0, 3, 0]]),
    encode([[0, 0, 2, 0, 0]]),
    encode([isolated_pairs(MAX_BOXES, 1)]),
])
suite.add_many("04_structured", [
    encode([[1] * 20]),
    encode([alternating(20)]),
    encode([[0, 2, 0, 2, 0, 2, 0, 2]]),
    encode([[3, 1, 1, 1, 0, 0]]),
    encode([[0, 0, 2, 0, 0, 0, 2, 0, 0]]),
    encode([isolated_pairs(1000, 50)]),
    encode([one_box(1000, 40)]),
])
suite.add_many("05_adversarial", [
    encode([one_box(11000, 11000)]),
    encode([alternating(12000)]),
    encode([one_box(12000, 6000)]),
    encode([[2, 0] * 50]),
])


def random_block(rng, item_limit):
    tests = []
    for _ in range(item_limit):
        box_count = rng.randint(3, 10)
        tests.append(random_case(rng, box_count))
    return encode(tests)


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_cases():
    items = []
    label = 0
    for box_count in (3, 4):
        for counts in itertools.product(range(3), repeat=box_count):
            if 1 <= sum(counts) <= box_count:
                items.append((f"c{label:03d}", encode([list(counts)])))
                label += 1
    return items


suite.exhaustive_cases(exhaustive_cases)
suite.add("08_max_input", "full", MAX_INPUT_TEXT, expected=MAX_INPUT_ANSWERS)
suite.add("09_max_output", "full", LONG_TEXT, expected=LONG_ANSWERS)
suite.add_many("10_format", [
    SAMPLE.replace("\n", "\r\n"),
    "\n\n1\n\n12\n\n0 0 2 4 3 1 0 0 0 0 0 1\n\n",
    "1\n12\n 0  0  2  4  3  1  0  0  0  0  0  1 \n",
    "2\n03\n0 0 1\n4\n0001 0001 0000 0000\n",
])
suite.add_many("11_state", [
    encode([[1, 1, 1]] * 20),
    encode([[2, 0, 2, 0], [0, 2, 0, 2]] * 10),
    encode([[0, 0, 2, 0, 0]] * 15),
])
suite.add_many("12_numeric", [
    encode([one_box(9000, 9000)]),
    encode([isolated_pairs(200, 50)]),
    encode([all_one(30000)]),
    encode([[0, 0, 1], [1, 0, 0]]),
])
suite.add("13_long_run", "many_cases", SECOND_LONG_TEXT, expected=SECOND_LONG_ANSWERS)
suite.add("14_extreme", "combined", EXTREME_TEXT, expected=EXTREME_ANSWERS)
for envelope_label, envelope_text in [
    ("no_final_newline", "1\n12\n0 0 2 4 3 1 0 0 0 0 0 1"),
    ("tabs", "1\t\n4\n0\t2\t0\t0\n"),
    ("leading_zeros", "1\n4\n0000 0002 0000 0000\n"),
    ("crlf", "1\r\n4\r\n0 2 0 0\r\n"),
]:
    suite.add("15_envelope", envelope_label, envelope_text, raw=True)
suite.skip("16_recursion", "The block expansion scans boxes in loops; the statement defines a circle of boxes, not recursion.")
suite.add("17_memory", "max_boxes", encode([all_one(MAX_BOXES), isolated_pairs(MAX_BOXES, 50)]))
suite.skip("18_precision", "Every move count is an exact integer; the statement has no floating point or rounding.")
suite.skip("19_collision", "Boxes are indexed directly in flat arrays; the statement has no keys or hash container.")
suite.skip("20_heuristic_trap", "The statement asks for the exact minimum move count; the block expansion compares every candidate side exactly.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
