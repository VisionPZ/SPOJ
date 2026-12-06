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

MAX_STATIONS = 100
MAX_TELEPORTERS = 17
MAX_SHIFT = 100
MAX_MOVES = 50


def parse(text):
    tokens = []
    position = 0
    while position < len(text):
        while position < len(text) and text[position] != "-" and not text[position].isdigit():
            position += 1
        if position >= len(text):
            break
        sign = 1
        if text[position] == "-":
            sign = -1
            position += 1
        value = 0
        while position < len(text) and text[position].isdigit():
            value = value * 10 + int(text[position])
            position += 1
        tokens.append(sign * value)
    cursor = 0
    case_count = tokens[cursor]
    cursor += 1
    cases = []
    for _ in range(case_count):
        station_count = tokens[cursor]
        teleporter_count = tokens[cursor + 1]
        cursor += 2
        values = tokens[cursor:cursor + teleporter_count]
        cursor += teleporter_count
        destination = tokens[cursor]
        limit = tokens[cursor + 1]
        cursor += 2
        cases.append((station_count, values, destination, limit))
    return cases


def brute_case(station_count, values, destination, limit):
    teleporter_count = len(values)
    start = (0, 0)
    distance = {start: 0}
    queue = deque([start])
    best = -1
    while queue:
        station, mask = queue.popleft()
        moves = distance[(station, mask)]
        if station == destination and moves <= limit:
            best = moves
            break
        if moves >= limit:
            continue
        if station < station_count:
            neighbor = (station + 1, mask)
            if neighbor not in distance:
                distance[neighbor] = moves + 1
                queue.append(neighbor)
        for index, shift in enumerate(values):
            if (mask >> index) & 1:
                continue
            landing = station + shift
            if 0 <= landing <= station_count:
                neighbor = (landing, mask | (1 << index))
                if neighbor not in distance:
                    distance[neighbor] = moves + 1
                    queue.append(neighbor)
    return best


def nonnegative_case(station_count, values, destination, limit):
    mask_count = 1 << len(values)
    shift_sum = [0] * mask_count
    used_count = [0] * mask_count
    for mask in range(1, mask_count):
        low = mask & -mask
        index = low.bit_length() - 1
        previous = mask ^ low
        shift_sum[mask] = shift_sum[previous] + values[index]
        used_count[mask] = used_count[previous] + 1
    best = None
    for mask in range(mask_count):
        if shift_sum[mask] > destination:
            continue
        moves = used_count[mask] + destination - shift_sum[mask]
        if moves <= limit and (best is None or moves < best):
            best = moves
    return -1 if best is None else best


def oracle(text):
    lines = []
    for case_index, (station_count, values, destination, limit) in enumerate(parse(text), 1):
        if all(value >= 0 for value in values):
            answer = nonnegative_case(station_count, values, destination, limit)
        else:
            answer = brute_case(station_count, values, destination, limit)
        lines.append(f"Scenario #{case_index}: {answer}")
    return "\n".join(lines) + "\n"


SAMPLE = """4
12 6
1 3 4 1 2 -2
10 10
12 6
1 3 2 1 2 -2
10 10
10 2
6 -2
5 10
10 2
1 1
10 5
"""
SAMPLE_OUT = """Scenario #1: 4
Scenario #2: 6
Scenario #3: 3
Scenario #4: -1
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1\n10 1\n3\n10 10\n") == "Scenario #1: 8\n"
assert oracle("1\n10 1\n-3\n0 10\n") == "Scenario #1: 0\n"
assert oracle("1\n10 2\n1 1\n10 3\n") == "Scenario #1: -1\n"
assert oracle("1\n5 1\n5\n5 1\n") == "Scenario #1: 1\n"

rng_check = random.Random(20261203)
for _ in range(600):
    station_count = rng_check.randint(1, 12)
    teleporter_count = rng_check.randint(1, 6)
    values = [rng_check.randint(-12, 12) for _ in range(teleporter_count)]
    destination = rng_check.randint(0, station_count)
    limit = rng_check.randint(1, 20)
    expected = brute_case(station_count, values, destination, limit)
    if all(value >= 0 for value in values):
        assert nonnegative_case(station_count, values, destination, limit) == expected


def case_text(cases):
    parts = [str(len(cases))]
    for station_count, values, destination, limit in cases:
        parts.append(f"{station_count} {len(values)}")
        parts.append(" ".join(str(value) for value in values))
        parts.append(f"{destination} {limit}")
    return "\n".join(parts) + "\n"


def one(station_count, values, destination, limit):
    return case_text([(station_count, values, destination, limit)])


suite = Suite("ALIEN3", oracle, ROOT, level=2,
              max_input_bytes=4100, max_output_bytes=850)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    one(1, [0], 0, 1),
    one(1, [1], 1, 1),
    one(1, [-1], 0, 1),
    one(1, [100], 1, 1),
    one(1, [-100], 1, 1),
    one(2, [1], 0, 1),
    one(2, [1], 2, 1),
    one(2, [1, 1], 2, 2),
    one(2, [-1, 2], 2, 2),
    one(3, [0, 0, 0], 3, 3),
])

suite.add_many("03_boundary", [
    one(100, [100], 100, 1),
    one(100, [-100], 0, 1),
    one(100, [100] * 17, 100, 17),
    one(100, [-100] * 17, 100, 50),
    one(100, [100, -100], 0, 2),
    one(1, [1] * 17, 1, 17),
    one(100, [99, 100], 100, 2),
    one(100, [-99, -100], 1, 50),
])

suite.add_many("04_structured", [
    one(20, [1, 2, 3, 4, 5], 20, 10),
    one(20, [5, 4, 3, 2, 1], 20, 10),
    one(20, [5, 5, 5, 5, 5], 20, 5),
    one(20, [-5, -5, -5, -5], 0, 4),
    one(20, [-5, 5, -5, 5], 10, 8),
    one(20, [2, -1, 2, -1, 2], 20, 12),
    one(20, [10, 10, -10, -10], 0, 4),
    one(20, [1, 1, -1, -1, 5], 20, 9),
])

suite.add_many("05_adversarial", [
    one(100, [50, 50, 50, 50, 50, 50, 50], 100, 50),
    one(100, [-1, -1, -1, -1, -1, -1, -1], 100, 50),
    one(100, [-50, -50, 100, 100, 1, 1, 1], 100, 50),
    one(100, [-99, 100, -99, 100, -99, 100, -99], 100, 50),
    one(100, [100, -100, 100, -100, 100, -100, 100], 0, 50),
    one(100, [-100, 1, 1, 1, 1, 1, 1], 7, 50),
])


def random_block(rng, per_seed):
    cases = []
    for _ in range(per_seed):
        station_count = rng.randint(1, 40)
        teleporter_count = rng.randint(1, 6)
        values = [rng.randint(-MAX_SHIFT, MAX_SHIFT) for _ in range(teleporter_count)]
        if rng.random() < 0.4:
            values = [rng.randint(0, MAX_SHIFT) for _ in range(teleporter_count)]
        destination = rng.randint(0, station_count)
        limit = rng.randint(1, MAX_MOVES)
        cases.append((station_count, values, destination, limit))
    return case_text(cases)


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_cases():
    for shift in range(-3, 4):
        for destination in range(0, 4):
            for limit in range(1, 4):
                label = f"v{shift}_{destination}_{limit}"
                yield label, one(3, [shift], destination, limit)
    for first in range(-2, 3):
        for second in range(-2, 3):
            for destination in range(0, 4):
                label = f"p{first}_{second}_{destination}"
                yield label, one(3, [first, second], destination, 4)


suite.exhaustive_cases(exhaustive_cases)


def max_block(seed, count=50):
    rng = random.Random(seed)
    cases = []
    for _ in range(count):
        values = [rng.randint(0, MAX_SHIFT) for _ in range(MAX_TELEPORTERS)]
        cases.append((MAX_STATIONS, values, MAX_STATIONS, MAX_MOVES))
    return cases


suite.add("08_max_input", "fifty_max_cases", case_text(max_block(801)))
suite.add("09_max_output", "fifty_answers", case_text(max_block(802)))
suite.add_many("10_format", [
    case_text([(3, [1, -1], 3, 5)]).replace("\n", "\r\n"),
    " 1 \n 3\t2\n  1   -1 \n 3   5 \n",
    "\n\n1\n\n3 1\n\n1\n\n3 3\n\n",
])
suite.add("10_format", "no_trailing_newline", "1\n3 1\n1\n3 3", raw=True)
suite.add_many("11_state", [
    case_text([(10, [1, 2, -1], 10, 10)] * 50),
    case_text([(10, [1, 2, -1], 10, 10), (10, [-1, -2, 1], 0, 10)] * 25),
    case_text([(100, [100] * 17, 100, 50)] * 50),
])
suite.add_many("12_numeric", [
    one(100, [100] * 7, 100, 50),
    one(100, [-100] * 7, 0, 50),
    one(100, [100, 100, 100, -100, -100, -100, -100], 100, 50),
    one(100, [99, 99, 99, -99, -99, -99, 1], 100, 50),
])
suite.add("13_long_run", "fifty_wide", case_text(max_block(803, 50)))
suite.add("14_extreme", "combined_max", case_text(max_block(804, 50)))

suite.add_many("15_envelope", [
    "1\n4 1\n2\n4 4",
    "1\r\n3\r\n2\r\n1 -1\r\n3 5\r\n",
    "1\n03 01\n007\n003 003\n",
    "\n\n1\n\n3 1\n\n2\n\n3 3\n\n",
])
suite.add("15_envelope", "tabs", "1\t3\t1\t1\t3\t3\n", raw=True)

suite.add("17_memory", "mask_table", case_text(max_block(805, 50)))

greedy_trap = one(6, [-4, 2, 2, 1, 1, 1], 6, 8)
assert brute_case(6, [-4, 2, 2, 1, 1, 1], 6, 8) == 4
suite.add("20_heuristic_trap", "backward_first", greedy_trap)

suite.skip("16_recursion", "The search is an iterative mask loop; the statement has no recursive structure.")
suite.skip("18_precision", "Every station, shift and move count is an integer; the statement has no floating point.")
suite.skip("19_collision", "The statement supplies fixed integer shifts and no attacker-chosen hash family, so there is no hash container to collide.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
