#!/usr/bin/env python3
import random
import sys
from array import array
from bisect import bisect_left
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MAX_ANIMALS = 100000
MAX_QUERIES = 100000
MAX_TIME = 1000000000


def parse(text):
    tokens = [int(value) for value in text.split()]
    cursor = 0
    animal_count = tokens[cursor]
    cursor += 1
    intervals = []
    for _ in range(animal_count):
        intervals.append((tokens[cursor], tokens[cursor + 1]))
        cursor += 2
    query_count = tokens[cursor]
    cursor += 1
    queries = []
    for _ in range(query_count):
        queries.append((tokens[cursor], tokens[cursor + 1]))
        cursor += 2
    return intervals, queries


def oracle(text):
    intervals, queries = parse(text)
    coordinates = set()
    for start, end in intervals:
        coordinates.add(start)
        coordinates.add(end + 1)
    for left, right in queries:
        coordinates.add(left)
        coordinates.add(right + 1)
    ordered = sorted(coordinates)
    position = {value: index for index, value in enumerate(ordered)}
    deltas = [0] * len(ordered)
    for start, end in intervals:
        deltas[position[start]] += 1
        deltas[position[end + 1]] -= 1
    levels = [0] * (len(ordered) - 1)
    running = 0
    for index in range(len(levels)):
        running += deltas[index]
        levels[index] = running
    level_count = len(levels)
    log_values = [0] * (level_count + 1)
    for value in range(2, level_count + 1):
        log_values[value] = log_values[value // 2] + 1
    table = [array('i', levels)]
    span = 1
    while span * 2 <= level_count:
        previous = table[-1]
        current = array('i', [0]) * (level_count - span * 2 + 1)
        for index in range(len(current)):
            first = previous[index]
            second = previous[index + span]
            current[index] = first if first >= second else second
        table.append(current)
        span *= 2
    answers = []
    for left, right in queries:
        first_index = position[left]
        last_index = position[right + 1] - 1
        length = last_index - first_index + 1
        level = log_values[length]
        span_length = 1 << level
        first = table[level][first_index]
        second = table[level][last_index - span_length + 1]
        answers.append(str(first if first >= second else second))
    return "\n".join(answers) + "\n"


SAMPLE = """4
1 2
2 3
4 5
6 7
4
1 5
2 3
4 7
5 7
"""
SAMPLE_OUT = """2
2
1
1
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1\n5 5\n1\n5 5\n") == "1\n"
assert oracle("2\n1 3\n2 3\n1\n3 4\n") == "2\n"
assert oracle("3\n1 2\n2 3\n3 4\n1\n1 1\n") == "1\n"


def case_text(intervals, queries):
    parts = [str(len(intervals))]
    parts.extend(f"{start} {end}" for start, end in intervals)
    parts.append(str(len(queries)))
    parts.extend(f"{left} {right}" for left, right in queries)
    return "\n".join(parts) + "\n"


def one(intervals, queries):
    return case_text(intervals, queries)


suite = Suite("BGSHOOT", oracle, ROOT, level=2,
              max_input_bytes=3900000, max_output_bytes=700000)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    one([(1, 1)], [(1, 1)]),
    one([(1, 2)], [(1, 2)]),
    one([(5, 5)], [(1, 10)]),
    one([(1, 10)], [(5, 5)]),
    one([(1, 10)], [(10, 10)]),
    one([(1, 10)], [(1, 1)]),
    one([(1, 2), (3, 4)], [(2, 3)]),
    one([(1, 2), (2, 3)], [(2, 2)]),
    one([(1, 1000000000)], [(1, 1000000000)]),
    one([(1, 5), (5, 10)], [(5, 5)]),
])

suite.add_many("03_boundary", [
    one([(2, 2)], [(2, 2)]),
    one([(1000000000, 1000000000)], [(1000000000, 1000000000)]),
    one([(1, 1000000000)] * 2, [(1, 1000000000)]),
    one([(1, 1), (1000000000, 1000000000)], [(1, 1000000000)]),
    one([(1, 2)], [(2, 1000000000)]),
    one([(999999999, 1000000000)], [(1, 1000000000)]),
])

suite.add_many("04_structured", [
    one([(1, 10), (2, 9), (3, 8), (4, 7), (5, 6)], [(1, 10), (3, 8), (5, 6)]),
    one([(1, 2), (3, 4), (5, 6), (7, 8)], [(1, 8), (2, 7), (4, 5)]),
    one([(1, 10)] * 50, [(1, 10), (5, 5), (1, 1)]),
    one([(index, index) for index in range(1, 101)], [(1, 100), (50, 50), (99, 100)]),
    one([(index, 100 - index + 1) for index in range(1, 51)], [(1, 100), (25, 75)]),
    one([(1, 100), (2, 99), (3, 98), (4, 97)], [(1, 100), (4, 97), (2, 2)]),
])

suite.add_many("05_adversarial", [
    one([(1, 1000000000)] * 1000, [(1, 1000000000)] * 1000),
    one([(index, 1000 - index) for index in range(0, 501) if index < 1000 - index],
        [(0, 1000)] * 500),
    one([(1, 1000000000), (2, 999999999), (3, 999999998), (4, 999999997)],
        [(1, 1000000000)] * 500),
    one([(index * 10, index * 10 + 5) for index in range(1, 101)],
        [(index * 10, index * 10 + 5) for index in range(1, 101)]),
])


def random_block(rng, per_seed):
    intervals = []
    queries = []
    for _ in range(per_seed // 2):
        start = rng.randint(1, 1000)
        intervals.append((start, start + rng.randint(0, 50)))
    for _ in range(per_seed // 2):
        left = rng.randint(1, 1000)
        queries.append((left, left + rng.randint(0, 100)))
    return case_text(intervals, queries)


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_cases():
    interval_pool = [(start, end) for start in range(1, 5) for end in range(start, 5)]
    query_pool = [(left, right) for left in range(1, 5) for right in range(left, 5)]
    index = 0
    for first in interval_pool:
        for second in interval_pool:
            queries = query_pool[:6]
            yield f"e{index:03d}", one([first, second], queries)
            index += 1


suite.exhaustive_cases(exhaustive_cases)


def max_case(seed, animal_count=MAX_ANIMALS, query_count=MAX_QUERIES):
    rng = random.Random(seed)
    intervals = []
    for _ in range(animal_count):
        start = rng.randint(1, MAX_TIME)
        end = min(MAX_TIME, start + rng.randint(0, 1000000))
        intervals.append((start, end))
    queries = []
    for _ in range(query_count):
        left = rng.randint(1, MAX_TIME)
        queries.append((left, min(MAX_TIME, left + rng.randint(0, 1000000))))
    return intervals, queries


suite.add("08_max_input", "max_animals", case_text(*max_case(801)))
suite.add("09_max_output", "max_overlap", case_text([(1, MAX_TIME)] * MAX_ANIMALS, [(1, MAX_TIME)] * MAX_QUERIES))
suite.add("10_format", "crlf", SAMPLE.replace("\n", "\r\n"), raw=True)
suite.add_many("10_format", [
    " " + SAMPLE.replace("\n", " \n"),
    "\n\n" + SAMPLE + "\n",
])
suite.add("10_format", "no_trailing_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add_many("11_state", [
    one([(1, 2), (2, 3), (4, 5), (6, 7)] * 3, [(1, 5), (2, 3), (4, 7), (5, 7)] * 3),
    one([(1, 100)] * 100, [(1, 100)] * 100),
    one([(index, index + 99) for index in range(1, 101)], [(1, 100)] * 100),
])
suite.add_many("12_numeric", [
    one([(1, MAX_TIME)] * 10, [(1, MAX_TIME)] * 10),
    one([(MAX_TIME - index, MAX_TIME) for index in range(20)], [(1, MAX_TIME)]),
    one([(index, MAX_TIME - index) for index in range(1, 21)], [(1, MAX_TIME)] * 5),
])
suite.add("13_long_run", "wide", case_text(*max_case(803)))
suite.add("14_extreme", "all_max", case_text(*max_case(804)))

suite.add_many("15_envelope", [
    "2\n1 2\n2 3\n1\n1 3",
    "2\r\n1 2\r\n2 3\r\n1\r\n1 3\r\n",
    "02\n01 02\n02 03\n01\n01 03\n",
    "\n\n2\n\n1 2\n\n2 3\n\n1\n\n1 3\n\n",
])
suite.add("15_envelope", "tabs", "2\t1\t2\t2\t3\t1\t1\t3\n", raw=True)

suite.add("17_memory", "max_arrays", case_text(*max_case(805)))
suite.add("20_heuristic_trap", "left_endpoint", one([(1, 10), (5, 6)], [(1, 6)]))

suite.skip("16_recursion", "The sweep and segment tree are iterative; the statement has no recursive shape.")
suite.skip("18_precision", "Every time and overlap count is an integer; the statement has no floating point.")
suite.skip("19_collision", "The statement supplies fixed integer times and no attacker-chosen hash keys.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
