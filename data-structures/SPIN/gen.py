#!/usr/bin/env python3
from collections import deque
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parent
BFS_LIMIT = 12


def to_bits(text):
    return tuple(1 if character == "v" else 0 for character in text)


def distance_table(disk_count):
    goal_states = [(position, bits) for position in (-1,) for bits in
                   __import__("itertools").product((0, 1), repeat=disk_count)]
    distances = {state: 0 for state in goal_states}
    queue = deque(goal_states)
    while queue:
        position, bits = queue.popleft()
        next_distance = distances[(position, bits)] + 1
        neighbours = []
        if position - 1 >= -1:
            neighbours.append((position - 1, bits))
        beyond = position + 1
        if beyond <= disk_count and (beyond >= disk_count or bits[beyond] == 0):
            neighbours.append((beyond, bits))
        disk_index = position - 1
        if 0 <= disk_index < disk_count and (disk_index == disk_count - 1 or bits[disk_index + 1] == 1):
            flipped = list(bits)
            flipped[disk_index] ^= 1
            neighbours.append((position, tuple(flipped)))
        for state in neighbours:
            if state not in distances:
                distances[state] = next_distance
                queue.append(state)
    return distances


TABLES = {}


def solve_puzzle(disk_count, orientations, position):
    bits = to_bits(orientations)
    if disk_count <= BFS_LIMIT:
        if disk_count not in TABLES:
            TABLES[disk_count] = distance_table(disk_count)
        return TABLES[disk_count][(position, bits)]
    if all(value == 0 for value in bits):
        return position + 1
    if all(value == 1 for value in bits):
        return (1 << (disk_count + 1)) - 1 if position == disk_count else (1 << (disk_count + 1)) - 2
    raise ValueError("no independent oracle for this large puzzle")


def oracle(input_text):
    values = input_text.split()
    cursor = 0
    puzzle_count = int(values[cursor])
    cursor += 1
    answers = []
    for _ in range(puzzle_count):
        disk_count = int(values[cursor])
        orientations = values[cursor + 1]
        position = int(values[cursor + 2])
        cursor += 3
        answers.append(str(solve_puzzle(disk_count, orientations, position)))
    return "\n".join(answers) + "\n"


SAMPLE_INPUT = """3
2 vv 2
7 vhhhvhh 4
29 vvvvvvvvvvvvvvvvvvvvvvvvvvvvv 29
"""
SAMPLE_OUTPUT = "7\n357\n1073741823\n"

assert oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT
assert solve_puzzle(3, "vvv", 3) == 15
assert solve_puzzle(4, "vhvh", 2) == 35
assert solve_puzzle(1, "h", 0) == 1
assert solve_puzzle(2, "hh", 2) == 3


def write(name, puzzles):
    input_text = str(len(puzzles)) + "\n" + "".join(
        "%d %s %d\n" % (disk_count, orientations, position)
        for disk_count, orientations, position in puzzles)
    (ROOT / "in" / (name + ".txt")).write_text(input_text)
    (ROOT / "out" / (name + ".out")).write_text(oracle(input_text))


def build():
    write("2_edges", [
        (1, "h", 0), (1, "h", 1), (1, "v", 1), (2, "hh", 2), (2, "vv", 2),
        (3, "hhh", 0), (3, "vvv", 3), (4, "vhhh", 2), (5, "vvhhh", 3),
    ])
    write("3_wide", [
        (12, "v" * 12, 12), (12, "h" * 12, 12), (12, "vhvhvh" + "h" * 6, 6),
        (11, "hv" * 5 + "h", 11), (10, "v" * 10, 10), (10, "h" * 10, 0),
    ])

    rng = random.Random(20261129)
    random_puzzles = []
    for _ in range(120):
        disk_count = rng.randint(1, 12)
        position = rng.randint(0, disk_count)
        orientations = "".join(rng.choice("hv") if index <= position else "h"
                               for index in range(disk_count))
        random_puzzles.append((disk_count, orientations, position))
    write("4_random", random_puzzles)

    io_puzzles = []
    for index in range(20000):
        disk_count = 29
        if index % 2 == 0:
            io_puzzles.append((disk_count, "v" * disk_count, disk_count))
        else:
            io_puzzles.append((disk_count, "h" * disk_count, disk_count))
    write("5_io", io_puzzles)
    print("generated %d random puzzles and %d IO puzzles" % (len(random_puzzles), len(io_puzzles)))


(ROOT / "in").mkdir(exist_ok=True)
(ROOT / "out").mkdir(exist_ok=True)
(ROOT / "in" / "1_sample.txt").write_text(SAMPLE_INPUT)
(ROOT / "out" / "1_sample.out").write_text(SAMPLE_OUTPUT)
build()
