#!/usr/bin/env python3
import heapq
import itertools
import os
import random

ROOT = os.path.dirname(os.path.abspath(__file__))


def oracle(text):
    tokens = text.split()
    cursor = 0
    table_count = int(tokens[cursor]); cursor += 1
    answers = []
    for _ in range(table_count):
        plank_count = int(tokens[cursor]); cursor += 1
        intervals = []
        for _ in range(plank_count):
            left = int(tokens[cursor]); cursor += 1
            right = int(tokens[cursor]); cursor += 1
            intervals.append((left, right))
        intervals.sort()
        ends = []
        nails = 0
        for left, right in intervals:
            if ends and ends[0] < left:
                nails += 1
                ends.clear()
            heapq.heappush(ends, right)
        if ends:
            nails += 1
        answers.append(str(nails))
    return "\n".join(answers) + "\n"


def brute_force(intervals):
    points = sorted({left for left, _ in intervals} | {right for _, right in intervals})
    for chosen_count in range(len(points) + 1):
        for chosen in itertools.combinations(points, chosen_count):
            if all(any(left <= point <= right for point in chosen)
                   for left, right in intervals):
                return chosen_count
    return len(points)


def render(tables):
    body = [str(len(tables)), ""]
    for intervals in tables:
        body.append(str(len(intervals)))
        body.append("")
        for left, right in intervals:
            body.append(f"{left} {right}")
            body.append("")
    return "\n".join(body) + "\n"


def write(name, tables):
    text = render(tables)
    with open(os.path.join(ROOT, "in", name + ".txt"), "w") as handle:
        handle.write(text)
    with open(os.path.join(ROOT, "out", name + ".out"), "w") as handle:
        handle.write(oracle(text))


SAMPLE = [
    [(1, 5), (3, 5), (2, 4)],
    [(1, 4), (4, 5)],
]
SAMPLE_TEXT = "2\n\n3\n\n1 5\n\n3 5\n\n2 4\n\n2\n\n1 4\n\n4 5\n"

assert oracle(SAMPLE_TEXT) == "1\n1\n"
assert oracle(render([[(7, 9)]])) == "1\n"
assert oracle(render([[(1, 2), (4, 5), (7, 8)]])) == "3\n"

checker = random.Random(991)
for _ in range(300):
    small = []
    for _ in range(checker.randint(1, 7)):
        left = checker.randint(0, 20)
        right = checker.randint(left, 24)
        small.append((left, right))
    assert oracle(render([small])) == str(brute_force(small)) + "\n"


def build():
    write("1_sample", SAMPLE)
    write("2_edges", [
        [(0, 0)],
        [(0, 10000010)],
        [(1, 4), (4, 5)],
        [(1, 2), (3, 4), (5, 6)],
        [(2, 9), (2, 9), (2, 9)],
        [(0, 1), (2, 3), (10000009, 10000010)],
        [(1, 10000010), (5000000, 5000001)],
    ])

    chain = [(10000 * idx, 10000 * idx + 6000) for idx in range(10010)]
    cluster = [(4000000 + checker.randint(0, 1000), 4000000 + checker.randint(1000, 2000))
               for checker in [random.Random(17)] for _ in range(10010)]
    write("3_wide", [chain, cluster])

    rng = random.Random(20261129)
    random_tables = []
    for _ in range(20):
        count = rng.randint(1, 2000)
        base = rng.randint(0, 9000000)
        intervals = []
        for _ in range(count):
            left = base + rng.randint(0, 900000)
            right = left + rng.randint(0, 200000)
            intervals.append((left, min(10000010, right)))
        random_tables.append(intervals)
    write("4_random", random_tables)

    io_tables = []
    io_rng = random.Random(4242)
    for _ in range(20):
        intervals = []
        for _ in range(6000):
            left = io_rng.randint(0, 10000000)
            right = min(10000010, left + io_rng.randint(0, 30000))
            intervals.append((left, right))
        io_tables.append(intervals)
    write("5_io", io_tables)


os.makedirs(os.path.join(ROOT, "in"), exist_ok=True)
os.makedirs(os.path.join(ROOT, "out"), exist_ok=True)
with open(os.path.join(ROOT, "in", "1_sample.txt"), "w") as handle:
    handle.write(SAMPLE_TEXT)
with open(os.path.join(ROOT, "out", "1_sample.out"), "w") as handle:
    handle.write(oracle(SAMPLE_TEXT))
build()
