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

INF = 10 ** 12
MAX_TOWNS = 50
MAX_FEE = 1000
MAX_ALT = 999
MAX_ROAD = 1000


def parse(text):
    tokens = iter(text.split())
    datasets = []
    while True:
        town_count = int(next(tokens))
        road_count = int(next(tokens))
        if town_count == 0 and road_count == 0:
            break
        fees = [0] * town_count
        altitudes = [0] * town_count
        altitudes[-1] = 1000
        for town_index in range(1, town_count - 1):
            fees[town_index] = int(next(tokens))
            altitudes[town_index] = int(next(tokens))
        roads = []
        for _ in range(road_count):
            first = int(next(tokens)) - 1
            second = int(next(tokens)) - 1
            cost = int(next(tokens))
            roads.append((first, second, cost))
        datasets.append((town_count, fees, altitudes, roads))
    return datasets


def oracle(text):
    answers = []
    for town_count, fees, altitudes, roads in parse(text):
        go_graph = [[] for _ in range(town_count)]
        return_graph = [[] for _ in range(town_count)]
        for first, second, cost in roads:
            if altitudes[first] <= altitudes[second]:
                go_graph[first].append((second, cost))
            if altitudes[first] >= altitudes[second]:
                return_graph[second].append((first, cost))

        def enumerate_paths(graph):
            found = []

            def walk(town, cost, visited):
                if town == town_count - 1:
                    found.append((cost, frozenset(visited)))
                    return
                for next_town, road_cost in graph[town]:
                    if next_town not in visited:
                        walk(next_town, cost + road_cost, visited + [next_town])

            walk(0, 0, [0])
            return found

        go_paths = enumerate_paths(go_graph)
        return_paths = enumerate_paths(return_graph)
        if not go_paths or not return_paths:
            answers.append("-1")
            continue
        best = INF
        for go_cost, go_visited in go_paths:
            for return_cost, return_visited in return_paths:
                fee_total = sum(fees[town] for town in go_visited | return_visited)
                best = min(best, go_cost + return_cost + fee_total)
        answers.append(str(best))
    return "\n".join(answers) + "\n"


def validate_dataset(town_count, fees, altitudes, roads):
    assert 2 <= town_count <= MAX_TOWNS
    assert 0 <= len(roads) <= town_count * (town_count - 1)
    assert altitudes[0] == 0 and altitudes[-1] == 1000
    counts = {}
    for town_index in range(1, town_count - 1):
        assert 1 <= fees[town_index] <= MAX_FEE
        assert 1 <= altitudes[town_index] <= MAX_ALT
        counts[altitudes[town_index]] = counts.get(altitudes[town_index], 0) + 1
    for count_value in counts.values():
        assert count_value <= 10
    seen = set()
    for first, second, cost in roads:
        assert 0 <= first < town_count and 0 <= second < town_count
        assert first != second
        assert 1 <= cost <= MAX_ROAD
        assert (first, second) not in seen
        seen.add((first, second))


def render(datasets, separator="\n"):
    lines = []
    for town_count, fees, altitudes, roads in datasets:
        validate_dataset(town_count, fees, altitudes, roads)
        lines.append(f"{town_count} {len(roads)}")
        for town_index in range(1, town_count - 1):
            lines.append(f"{fees[town_index]} {altitudes[town_index]}")
        for first, second, cost in roads:
            lines.append(f"{first + 1} {second + 1} {cost}")
    lines.append("0 0")
    return separator.join(lines) + "\n"


def complete_roads(town_count, altitude_of, cost_of):
    roads = []
    for first in range(town_count):
        for second in range(town_count):
            if first != second:
                roads.append((first, second, cost_of(first, second)))
    return roads


def levels_dataset(town_count, group_sizes, fee_of, altitude_of, cost_of, roads):
    fees = [0] * town_count
    altitudes = [0] * town_count
    altitudes[-1] = 1000
    town_index = 1
    for level, size in enumerate(group_sizes, start=1):
        for _ in range(size):
            fees[town_index] = fee_of(level, town_index)
            altitudes[town_index] = altitude_of(level, town_index)
            town_index += 1
    return town_count, fees, altitudes, roads


def cheap_dense(town_count=50, group_sizes=(10, 10, 10, 10, 8), fee_value=1):
    def fee_of(level, town):
        return fee_value

    def altitude_of(level, town):
        return level

    def cost_of(first, second):
        return 1000 if second == town_count - 1 else 1

    roads = complete_roads(town_count, altitude_of, cost_of)
    return levels_dataset(town_count, group_sizes, fee_of, altitude_of, cost_of, roads)


def toll_dense(town_count=50, group_sizes=(10, 10, 10, 10, 8), top_fee=1000):
    top_level = len(group_sizes)

    def fee_of(level, town):
        return top_fee if level == top_level else 1

    def altitude_of(level, town):
        return level

    def cost_of(first, second):
        return 1

    altitudes = [0] * town_count
    altitudes[-1] = 1000
    town_index = 1
    for level, size in enumerate(group_sizes, start=1):
        for _ in range(size):
            altitudes[town_index] = level
            town_index += 1

    roads = []
    destination = town_count - 1
    for first in range(town_count):
        for second in range(town_count):
            if first == second:
                continue
            if first == 0 and second == destination:
                continue
            if first == destination and second == 0:
                continue
            if second == destination and altitudes[first] != top_level:
                continue
            if first == destination and altitudes[second] != top_level:
                continue
            roads.append((first, second, 1))
    return levels_dataset(town_count, group_sizes, fee_of, altitude_of, cost_of, roads)


def chain_dataset(town_count, fee_value, cost_value, altitude_value):
    fees = [0] * town_count
    altitudes = [0] * town_count
    altitudes[-1] = 1000
    for town_index in range(1, town_count - 1):
        fees[town_index] = fee_value
        altitudes[town_index] = altitude_value if town_index == 1 else min(MAX_ALT, altitude_value + town_index - 1)
    roads = []
    for town_index in range(town_count - 1):
        roads.append((town_index, town_index + 1, cost_value))
        roads.append((town_index + 1, town_index, cost_value))
    return town_count, fees, altitudes, roads


def random_dataset(rng, town_count, density, wide):
    fees = [0] * town_count
    altitudes = [0] * town_count
    altitudes[-1] = 1000
    for town_index in range(1, town_count - 1):
        fees[town_index] = rng.randint(1, MAX_FEE if wide else 12)
        altitudes[town_index] = rng.randint(1, MAX_ALT if wide else 4)
    roads = []
    for first in range(town_count):
        for second in range(town_count):
            if first != second and rng.random() < density:
                roads.append((first, second, rng.randint(1, MAX_ROAD if wide else 12)))
    return town_count, fees, altitudes, roads


def random_block(rng, count):
    datasets = []
    for _ in range(count):
        datasets.append(random_dataset(rng, rng.randint(2, 7), rng.uniform(0.2, 0.8), False))
    return render(datasets)


def exhaustive_blocks():
    edge_list = [(0, 1), (0, 2), (1, 0), (1, 2), (2, 0), (2, 1)]
    for variant in range(2):
        fee = 1 + variant
        altitude = 1 + 2 * variant
        for mask in range(64):
            roads = []
            for index, (first, second) in enumerate(edge_list):
                if mask & (1 << index):
                    roads.append((first, second, 1 + (index + mask) % 5))
            fees = [0, fee, 0]
            altitudes = [0, altitude, 1000]
            yield f"v{variant}_m{mask:02d}", render([(3, fees, altitudes, roads)])


SAMPLE = """3 6
3 1
1 2 1
2 3 1
3 2 1
2 1 1
1 3 4
3 1 4
3 6
5 1
1 2 1
2 3 1
3 2 1
2 1 1
1 3 4
3 1 4
4 5
3 1
3 1
1 2 5
2 3 5
3 4 5
4 2 5
3 1 5
2 1
2 1 1
0 0
"""
SAMPLE_OUT = """7
8
36
-1
"""

assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("2 2\n1 2 1\n2 1 1\n0 0\n") == "2\n"
assert oracle("2 1\n1 2 1\n0 0\n") == "-1\n"
assert oracle("3 3\n1 1\n1 2 5\n2 3 5\n3 2 5\n0 0\n") == "-1\n"

small_cheap = cheap_dense(6, (1, 1, 1, 1), 1)
small_toll = toll_dense(8, (2, 2, 2), 1000)
assert oracle(render([small_cheap])) == "1001\n"
assert oracle(render([small_toll])) == "1004\n"

suite = Suite("FUKU11J", oracle, ROOT)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    render([(2, [0, 0], [0, 1000], [])]),
    render([(2, [0, 0], [0, 1000], [(0, 1, 1)])]),
    render([(2, [0, 0], [0, 1000], [(0, 1, 1), (1, 0, 1)])]),
    render([(2, [0, 0], [0, 1000], [(0, 1, 1000), (1, 0, 1000)])]),
    render([(3, [0, 1, 0], [0, 1, 1000], [(0, 1, 1), (1, 2, 1), (2, 1, 1), (1, 0, 1)])]),
    render([(3, [0, 1000, 0], [0, 999, 1000], [(0, 1, 1000), (1, 2, 1000), (2, 1, 1000), (1, 0, 1000)])]),
    render([(4, [0, 1, 1, 0], [0, 1, 2, 1000], [(0, 1, 1), (1, 2, 1), (2, 3, 1)])]),
])

suite.add_many("03_boundary", [
    render([(50, [0] + [MAX_FEE] * 48 + [0], [0] + list(range(950, 998)) + [1000], [])]),
    render([chain_dataset(50, MAX_FEE, MAX_ROAD, 1)]),
    render([chain_dataset(50, 1, 1, 950)]),
    render([chain_dataset(50, MAX_FEE, 1, 1)]),
    render([chain_dataset(2, 0, MAX_ROAD - 1, 0)]),
    render([(3, [0, MAX_FEE, 0], [0, 1, 1000], [(0, 1, MAX_ROAD), (1, 2, MAX_ROAD), (2, 1, MAX_ROAD), (1, 0, MAX_ROAD)])]),
    render([(5, [0, 1, 2, 3, 0], [0, 1, 2, 3, 1000], complete_roads(5, None, lambda first, second: MAX_ROAD))]),
    render([(50, [0] + [1] * 48 + [0], [0] + [900 + (town - 1) // 10 * 10 for town in range(1, 49)] + [1000], [(0, 49, 1000), (49, 0, 1000)])]),
])

suite.add_many("04_structured", [
    render([random_dataset(random.Random(1), 8, 1.0, False)]),
    render([random_dataset(random.Random(2), 8, 0.0, False)]),
    render([(8, [0] + [5] * 6 + [0], [0] + [3] * 6 + [1000], complete_roads(8, None, lambda first, second: 1))]),
    render([(8, [0] + [i + 1 for i in range(6)] + [0], [0] + [i + 1 for i in range(6)] + [1000], complete_roads(8, None, lambda first, second: 2))]),
    render([(9, [0] + [i % 3 + 1 for i in range(7)] + [0], [0] + [(i % 3) + 1 for i in range(7)] + [1000], complete_roads(9, None, lambda first, second: 1))]),
    render([(8, [0, 9, 1, 9, 1, 9, 1, 0], [0, 4, 1, 4, 1, 4, 1, 1000], complete_roads(8, None, lambda first, second: 3))]),
])

suite.add("05_adversarial", "dense_cheap", render([cheap_dense()]), expected="1001\n")
suite.add("05_adversarial", "dense_toll", render([toll_dense()]), expected="1004\n")
suite.add("05_adversarial", "dense_repeat", render([cheap_dense(), cheap_dense()]), expected="1001\n" * 2)

suite.random_cases(random_block, seeds=16, per_seed=60)
suite.exhaustive_cases(exhaustive_blocks)

max_input_datasets = []
for seed in range(300):
    rng = random.Random(1000 + seed)
    fees = [0] * 50
    altitudes = [0] + rng.sample(range(1, MAX_ALT + 1), 48) + [1000]
    for town_index in range(1, 49):
        fees[town_index] = rng.randint(1, MAX_FEE)
    max_input_datasets.append((50, fees, altitudes, []))
suite.add("08_max_input", "lines", render(max_input_datasets))

max_output_datasets = []
for _ in range(400):
    max_output_datasets.append((2, [0, 0], [0, 1000], [(0, 1, 1000), (1, 0, 1000)]))
suite.add("09_max_output", "answers", render(max_output_datasets))

formatted_one_line = "3 2 1 1 1 2 1 2 3 1 0 0"
formatted_crlf = render([(3, [0, 1, 0], [0, 1, 1000], [(0, 1, 1), (1, 2, 1), (2, 1, 1), (1, 0, 1)])], separator="\r\n")
formatted_spaces = "3   4\n1    1\n1  2  5\n2  3  5\n3  2  5\n2  1  5\n  0   0  "
suite.add_many("10_format", [
    formatted_one_line,
    formatted_crlf,
    formatted_spaces,
    "\n\n" + render([(2, [0, 0], [0, 1000], [(0, 1, 1), (1, 0, 1)])]),
    render([(4, [0, 2, 2, 0], [0, 1, 1, 1000], [(0, 1, 1), (1, 2, 1), (2, 3, 1), (3, 2, 1), (2, 1, 1), (1, 0, 1)])]),
])

state_small = (4, [0, 2, 3, 0], [0, 1, 2, 1000], [(0, 1, 1), (1, 2, 1), (2, 3, 1), (3, 2, 1), (2, 1, 1), (1, 0, 1)])
state_chain = chain_dataset(10, 4, 2, 1)
suite.add_many("11_state", [
    render([state_small] * 30),
    render([state_small, state_chain, state_small, state_chain] * 10),
    render([(2, [0, 0], [0, 1000], [(0, 1, 1), (1, 0, 1)])] + [state_chain] * 20),
])

suite.add_many("12_numeric", [
    render([chain_dataset(50, MAX_FEE, MAX_ROAD, 2)]),
    render([(8, [0] + [MAX_FEE] * 6 + [0], [0] + [MAX_ALT] * 6 + [1000], complete_roads(8, None, lambda first, second: MAX_ROAD))]),
    render([(2, [0, 0], [0, 1000], [(0, 1, MAX_ROAD - 1), (1, 0, MAX_ROAD)])]),
    render([(50, [0] + [1] * 48 + [0], [0] + [1 + (town - 1) // 10 * 10 for town in range(1, 49)] + [1000], [(0, 49, 1000), (49, 0, 1000)])]),
])

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
