#!/usr/bin/env python3
import bisect
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent

SAMPLE_IN = """1
6
1 2
2 3
1 2
5 2
1 10
2 3
"""

SAMPLE_OUT = "41\n"


def brute_cost(demands, distances):
    count = len(demands)
    positions = [0]
    for distance in distances[:-1]:
        positions.append(positions[-1] + distance)
    circuit = positions[-1] + distances[-1]
    best = None
    for brewery in range(count):
        total = 0
        for city in range(count):
            forward = (positions[city] - positions[brewery]) % circuit
            total += demands[city] * min(forward, circuit - forward)
        if best is None or total < best:
            best = total
    return best


def cost_by_search(demands, distances):
    count = len(demands)
    positions = [0]
    for distance in distances[:-1]:
        positions.append(positions[-1] + distance)
    circuit = positions[-1] + distances[-1]
    doubled_positions = [positions[i % count] + (i // count) * circuit for i in range(2 * count)]
    prefix_weights = [0]
    prefix_weighted = [0]
    for slot in range(2 * count):
        weight = demands[slot % count]
        prefix_weights.append(prefix_weights[-1] + weight)
        prefix_weighted.append(prefix_weighted[-1] + weight * doubled_positions[slot])
    best = None
    for brewery in range(count):
        limit = positions[brewery] + circuit // 2
        right = bisect.bisect_right(doubled_positions, limit, brewery + 1, brewery + count) - 1
        last = brewery + count - 1
        clockwise_weight = prefix_weights[right + 1] - prefix_weights[brewery + 1]
        clockwise_total = prefix_weighted[right + 1] - prefix_weighted[brewery + 1]
        clockwise_cost = clockwise_total - positions[brewery] * clockwise_weight
        counter_weight = prefix_weights[last + 1] - prefix_weights[right + 1]
        counter_total = prefix_weighted[last + 1] - prefix_weighted[right + 1]
        counter_cost = circuit * counter_weight - counter_total + positions[brewery] * counter_weight
        total = clockwise_cost + counter_cost
        if best is None or total < best:
            best = total
    return best


def oracle(text):
    tokens = text.split()
    cursor = 0
    case_count = int(tokens[cursor]); cursor += 1
    answers = []
    for _ in range(case_count):
        city_count = int(tokens[cursor]); cursor += 1
        demands = []
        distances = []
        for _ in range(city_count):
            demands.append(int(tokens[cursor])); cursor += 1
            distances.append(int(tokens[cursor])); cursor += 1
        if city_count <= 500:
            answers.append(str(brute_cost(demands, distances)))
        else:
            answers.append(str(cost_by_search(demands, distances)))
    return "\n".join(answers) + "\n"


assert oracle(SAMPLE_IN) == SAMPLE_OUT
assert brute_cost([1, 1, 1, 1, 1], [1, 1, 1, 1, 1]) == 6
assert brute_cost([1000, 0, 0, 0, 0], [10, 10, 10, 10, 10]) == 0
assert brute_cost([5, 0, 0, 0, 0], [1, 2, 3, 4, 5]) == 0

rng = random.Random(20261129)
for _ in range(500):
    count = rng.randint(5, 12)
    demands = [rng.randint(0, 1000) for _ in range(count)]
    distances = [rng.randint(0, 30) for _ in range(count)]
    if sum(distances) == 0:
        continue
    assert cost_by_search(demands, distances) == brute_cost(demands, distances)


def write(name, cases):
    chunks = [str(len(cases))]
    for demands, distances in cases:
        chunks.append(str(len(demands)))
        chunks.extend(f"{z} {d}" for z, d in zip(demands, distances))
    input_text = "\n".join(chunks) + "\n"
    (ROOT / "in" / f"{name}.txt").write_text(input_text)
    (ROOT / "out" / f"{name}.out").write_text(oracle(input_text))


def random_case(count, demand_max, distance_max):
    demands = [rng.randint(0, demand_max) for _ in range(count)]
    distances = [rng.randint(1, distance_max) for _ in range(count)]
    while sum(distances) > 1000000:
        distances = [rng.randint(1, distance_max) for _ in range(count)]
    return demands, distances


write("1_sample", [([1, 2, 1, 5, 1, 2], [2, 3, 2, 2, 10, 3])])

write("2_edges", [
    ([1, 1, 1, 1, 1], [1, 1, 1, 1, 1]),
    ([1000, 0, 0, 0, 0], [10, 10, 10, 10, 10]),
    ([0, 0, 0, 0, 0], [200000, 200000, 200000, 200000, 200000]),
    ([5, 4, 3, 2, 1], [1, 0, 0, 0, 0]),
    ([1000, 1000, 1000, 1000, 1000], [1, 1, 1, 1, 999996]),
])

write("3_wide", [
    ([1000] * 10000, [100] * 10000),
    ([1000] * 10000, [1] * 9999 + [999989]),
    ([(i % 1000) + 1 for i in range(10000)], [rng.randint(1, 100) for _ in range(10000)]),
])

write("4_random", [random_case(rng.randint(5, 300), 1000, 200) for _ in range(60)])

io_cases = []
for _ in range(10):
    demands = [1000] * 10000
    distances = [rng.randint(1, 40) for _ in range(10000)]
    while sum(distances) > 1000000:
        distances = [rng.randint(1, 20) for _ in range(10000)]
    io_cases.append((demands, distances))
write("5_io", io_cases)
