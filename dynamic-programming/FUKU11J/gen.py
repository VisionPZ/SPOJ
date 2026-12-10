#!/usr/bin/env python3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
for candidate in ROOT.parents:
    tool_path = candidate / "skills" / "spoj" / "tools"
    if (tool_path / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(tool_path))
        break
from spoj_hardcases import Suite

INFINITY = 10 ** 12
MAX_TOWNS = 50
MAX_FEE = 1000
MAX_ALT = 999
MAX_ROAD = 1000
MAX_PER_ALTITUDE = 10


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
        for town in range(1, town_count - 1):
            fees[town] = int(next(tokens))
            altitudes[town] = int(next(tokens))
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
        back_graph = [[] for _ in range(town_count)]
        for first, second, cost in roads:
            if altitudes[first] <= altitudes[second]:
                go_graph[first].append((second, cost))
            if altitudes[first] >= altitudes[second]:
                back_graph[second].append((first, cost))

        def enumerate_paths(graph):
            found = []

            def walk(town, cost, visited_mask):
                if town == town_count - 1:
                    found.append((cost, visited_mask))
                    return
                for next_town, road_cost in graph[town]:
                    if not (visited_mask >> next_town) & 1:
                        walk(next_town, cost + road_cost, visited_mask | (1 << next_town))

            walk(0, 0, 1)
            return found

        go_paths = enumerate_paths(go_graph)
        back_paths = enumerate_paths(back_graph)
        if not go_paths or not back_paths:
            answers.append("-1")
            continue
        best = INFINITY
        for go_cost, go_mask in go_paths:
            for back_cost, back_mask in back_paths:
                union_mask = go_mask | back_mask
                fee_total = 0
                for town in range(town_count):
                    if (union_mask >> town) & 1:
                        fee_total += fees[town]
                total = go_cost + back_cost + fee_total
                if total < best:
                    best = total
        answers.append(str(best))
    return "\n".join(answers) + "\n"


def validate_dataset(town_count, fees, altitudes, roads):
    assert 2 <= town_count <= MAX_TOWNS
    assert 0 <= len(roads) <= town_count * (town_count - 1)
    assert altitudes[0] == 0 and altitudes[-1] == 1000
    level_counts = {}
    for town in range(1, town_count - 1):
        assert 1 <= fees[town] <= MAX_FEE
        assert 1 <= altitudes[town] <= MAX_ALT
        level_counts[altitudes[town]] = level_counts.get(altitudes[town], 0) + 1
    for count in level_counts.values():
        assert count <= MAX_PER_ALTITUDE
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
        for town in range(1, town_count - 1):
            lines.append(f"{fees[town]} {altitudes[town]}")
        for first, second, cost in roads:
            lines.append(f"{first + 1} {second + 1} {cost}")
    lines.append("0 0")
    return separator.join(lines) + "\n"


def chain(town_count, fee_value, cost_value, altitude_start):
    fees = [0] * town_count
    altitudes = [0] * town_count
    altitudes[-1] = 1000
    for town in range(1, town_count - 1):
        fees[town] = fee_value
        altitudes[town] = min(MAX_ALT, altitude_start + town - 1)
    roads = []
    for town in range(town_count - 1):
        roads.append((town, town + 1, cost_value))
        roads.append((town + 1, town, cost_value))
    return town_count, fees, altitudes, roads


def grouped_altitudes(count, base):
    return [base + index // MAX_PER_ALTITUDE for index in range(count)]


def block_dataset(level_values, level_sizes, fee_value, cost_value, include_direct):
    town_count = sum(level_sizes) + 2
    fees = [0] * town_count
    altitudes = [0] * town_count
    altitudes[-1] = 1000
    position = 1
    for level_index, size in enumerate(level_sizes):
        for _ in range(size):
            fees[position] = fee_value
            altitudes[position] = level_values[level_index]
            position += 1
    destination = town_count - 1
    roads = []
    for first in range(town_count):
        for second in range(town_count):
            if first == second:
                continue
            direct = (first == 0 and second == destination) or (first == destination and second == 0)
            if direct and not include_direct:
                continue
            roads.append((first, second, cost_value))
    return town_count, fees, altitudes, roads


def random_dataset(rng, town_count, density, wide):
    fees = [0] * town_count
    altitudes = [0] * town_count
    altitudes[-1] = 1000
    for town in range(1, town_count - 1):
        fees[town] = rng.randint(1, MAX_FEE if wide else 9)
        altitudes[town] = rng.randint(1, MAX_ALT if wide else 4)
    roads = []
    for first in range(town_count):
        for second in range(town_count):
            if first != second and rng.random() < density:
                roads.append((first, second, rng.randint(1, MAX_ROAD if wide else 9)))
    return town_count, fees, altitudes, roads


def random_block(rng, count):
    datasets = []
    for _ in range(count):
        town_count = rng.randint(2, 6)
        datasets.append(random_dataset(rng, town_count, rng.uniform(0.15, 0.75), rng.random() < 0.25))
    return render(datasets)


def exhaustive_blocks():
    edge_list = [(0, 1), (0, 2), (1, 0), (1, 2), (2, 0), (2, 1)]
    for variant in range(2):
        fee = 1 + variant * 999
        altitude = 1 + variant * 998
        for mask in range(64):
            roads = []
            for index, (first, second) in enumerate(edge_list):
                if mask & (1 << index):
                    roads.append((first, second, 1 + (index + mask) % 7))
            fees = [0, fee, 0]
            altitudes = [0, altitude, 1000]
            yield f"v{variant}_m{mask:02d}", render([(3, fees, altitudes, roads)])


def hub_dataset(hub_fee, direct_cost):
    fees = [0, hub_fee, 0]
    altitudes = [0, 1, 1000]
    roads = [
        (0, 2, direct_cost),
        (2, 0, direct_cost),
        (0, 1, 1),
        (1, 2, 1),
        (2, 1, 1),
        (1, 0, 1),
    ]
    return 3, fees, altitudes, roads


def split_dataset():
    fees = [0, 5, 5, 0]
    altitudes = [0, 1, 1, 1000]
    roads = [
        (0, 1, 1),
        (1, 3, 1),
        (0, 2, 2),
        (2, 3, 1),
        (1, 0, 1),
        (3, 1, 2),
        (2, 0, 1),
        (3, 2, 1),
    ]
    return 4, fees, altitudes, roads


def bypass_dataset():
    fees = [0, 900, 10, 0]
    altitudes = [0, 1, 1, 1000]
    roads = [
        (0, 1, 1),
        (1, 3, 1),
        (0, 2, 2),
        (2, 3, 2),
        (3, 1, 1),
        (1, 0, 1),
        (3, 2, 2),
        (2, 0, 2),
    ]
    return 4, fees, altitudes, roads


def detour_dataset():
    fees = [0, 50, 0]
    altitudes = [0, 1, 1000]
    roads = [
        (0, 2, 100),
        (2, 0, 100),
        (0, 1, 10),
        (1, 2, 10),
        (2, 1, 10),
        (1, 0, 10),
    ]
    return 3, fees, altitudes, roads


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
assert oracle(render([(2, [0, 0], [0, 1000], [])])) == "-1\n"
assert oracle(render([(2, [0, 0], [0, 1000], [(0, 1, 1), (1, 0, 1)])])) == "2\n"
assert oracle(render([chain(50, 1000, 1000, 1)])) == "146000\n"
assert oracle(render([hub_dataset(500, 400)])) == "504\n"
assert oracle(render([hub_dataset(100, 400)])) == "104\n"
assert oracle(render([split_dataset()])) == "10\n"
assert oracle(render([bypass_dataset()])) == "18\n"

max_input_datasets = [
    block_dataset([1, 2, 3, 4, 5], [10, 10, 10, 10, 8], 777, 1000, True),
]
max_input_text = render(max_input_datasets)
assert len(max_input_text) >= 25000

max_output_datasets = []
for _ in range(420):
    max_output_datasets.append((2, [0, 0], [0, 1000], [(0, 1, 1000), (1, 0, 1000)]))
max_output_text = render(max_output_datasets)
assert len("2000\n" * 420) == 2100

suite = Suite("FUKU11J", oracle, ROOT, level=2,
              max_input_bytes=28000, max_output_bytes=2100)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    render([(2, [0, 0], [0, 1000], [])]),
    render([(2, [0, 0], [0, 1000], [(0, 1, 1)])]),
    render([(2, [0, 0], [0, 1000], [(1, 0, 1)])]),
    render([(2, [0, 0], [0, 1000], [(0, 1, 1), (1, 0, 1)])]),
    render([(2, [0, 0], [0, 1000], [(0, 1, 1000), (1, 0, 1000)])]),
    render([chain(3, 1, 1, 1)]),
    render([chain(3, 1000, 1000, 998)]),
    render([(4, [0, 1, 1, 0], [0, 1, 2, 1000], [(0, 1, 1), (1, 2, 1), (2, 3, 1)])]),
    render([(4, [0, 1, 1, 0], [0, 1, 2, 1000], [(0, 1, 1), (1, 2, 1), (2, 3, 1), (3, 2, 1), (2, 1, 1), (1, 0, 1)])]),
])

suite.add_many("03_boundary", [
    render([(50, [0] + [MAX_FEE] * 48 + [0], [0] + grouped_altitudes(48, 900) + [1000], [])]),
    render([chain(50, MAX_FEE, MAX_ROAD, 1)]),
    render([chain(50, 1, 1, 950)]),
    render([chain(2, 0, MAX_ROAD - 1, 0)]),
    render([(3, [0, MAX_FEE, 0], [0, 1, 1000], [(0, 1, MAX_ROAD), (1, 2, MAX_ROAD), (2, 1, MAX_ROAD), (1, 0, MAX_ROAD)])]),
    render([(12, [0] + [1] * 10 + [0], [0] + [5] * 10 + [1000], [(town, town + 1, 1) for town in range(11)] + [(town + 1, town, 1) for town in range(11)])]),
    render([(50, [0] + [1] * 48 + [0], [0] + grouped_altitudes(48, 1) + [1000], [(0, 49, MAX_ROAD), (49, 0, MAX_ROAD)])]),
])

suite.add_many("04_structured", [
    render([(7, [0] + [1] * 5 + [0], [0] + [1] * 5 + [1000], [(first, second, 1) for first in range(7) for second in range(7) if first != second])]),
    render([(7, [0] + [index + 1 for index in range(5)] + [0], [0, 2, 1, 3, 1, 2, 1000], [(first, second, (first + second) % 3 + 1) for first in range(7) for second in range(7) if first != second])]),
    render([(8, [0] + [9, 1, 9, 1, 9, 1] + [0], [0] + [4] * 6 + [1000], [(town, town + 1, 2) for town in range(7)] + [(town + 1, town, 2) for town in range(7)] + [(0, 7, 9), (7, 0, 9)])]),
    render([(8, [0] + [index % 3 + 1 for index in range(6)] + [0], [0] + [index % 2 + 1 for index in range(6)] + [1000], [(town, town + 1, 1) for town in range(7)] + [(town + 1, town, 1) for town in range(7)] + [(0, 3, 1), (3, 0, 1), (4, 7, 1), (7, 4, 1)])]),
    render([(9, [0] + [1000, 1, 1000, 1, 1000, 1, 1000] + [0], [0] + [1, 2, 3, 4, 5, 6, 7] + [1000], [(town, town + 1, 1) for town in range(8)] + [(town + 1, town, 1) for town in range(8)])]),
])

suite.add("05_adversarial", "dense_cheap_direct", render([block_dataset([7, 17, 27, 37, 47], [10, 10, 10, 10, 8], 3, 1, True)]), expected="2\n")
suite.add("05_adversarial", "dense_no_direct", render([block_dataset([1, 2, 3, 4, 5], [10, 10, 10, 10, 8], 1, 1000, False)]), expected="4001\n")
suite.add("05_adversarial", "high_fee_hub", render([hub_dataset(500, 400)]))
suite.add("05_adversarial", "bypass_hub", render([bypass_dataset()]))

suite.random_cases(random_block, seeds=32, per_seed=60)
suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "dense_block", max_input_text, expected="2000\n")
suite.add("09_max_output", "answers", max_output_text, expected="2000\n" * 420)

suite.add_many("10_format", [
    "3 2 1 1 1 2 1 2 3 1 0 0",
    render([(3, [0, 1, 0], [0, 1, 1000], [(0, 1, 1), (1, 2, 1), (2, 1, 1), (1, 0, 1)])], separator="\r\n"),
    "\n \n" + "3   4\n1    1\n1  2  5\n2  3  5\n3  2  5\n2  1  5\n  0   0  ",
    "03 04\n01 01\n1 2 0001\n2 3 0001\n3 2 0001\n2 1 0001\n0 0\n",
    "\t4\t4\n\t2\t2\n\t2\t2\n\t1\t2\t3\n\t2\t3\t3\n\t3\t2\t3\n\t2\t1\t3\n\t0\t0\t",
])

state_small = (4, [0, 2, 3, 0], [0, 1, 2, 1000], [(0, 1, 1), (1, 2, 1), (2, 3, 1), (3, 2, 1), (2, 1, 1), (1, 0, 1)])
state_chain = chain(10, 4, 2, 1)
suite.add_many("11_state", [
    render([state_small] * 30),
    render([state_small, state_chain, state_small, state_chain] * 10),
    render([(2, [0, 0], [0, 1000], [(0, 1, 1), (1, 0, 1)])] + [state_chain] * 20),
])

suite.add_many("12_numeric", [
    render([chain(50, MAX_FEE, MAX_ROAD, 2)]),
    render([(50, [0] + [MAX_FEE] * 48 + [0], [0] + grouped_altitudes(48, 900) + [1000], [(0, 49, 1), (49, 0, 1)])]),
    render([(3, [0, MAX_FEE, 0], [0, MAX_ALT, 1000], [(0, 1, MAX_ROAD), (1, 2, MAX_ROAD), (2, 1, MAX_ROAD), (1, 0, MAX_ROAD)])]),
    render([chain(50, 1000, 1, 1)]),
])

suite.add("13_long_run", "chain_repeat", render([chain(50, 1, 1, 1) for _ in range(25)]))

suite.add("14_extreme", "combined_maxima", render([block_dataset([1, 2, 3, 4, 5], [10, 10, 10, 10, 8], 1000, 1000, False)]), expected="5000\n")

envelope_no_newline = render([(4, [0, 5, 5, 0], [0, 1, 2, 1000], [(0, 1, 2), (1, 2, 2), (2, 3, 2), (3, 2, 2), (2, 1, 2), (1, 0, 2)])]).rstrip("\n")
suite.add_many("15_envelope", [
    envelope_no_newline,
    render([(4, [0, 7, 7, 0], [0, 1, 2, 1000], [(0, 1, 1), (1, 2, 1), (2, 3, 1), (3, 2, 1), (2, 1, 1), (1, 0, 1)])], separator="\r\n").rstrip("\r\n") + "   \r\n",
    "  \t3 \t4 \t1 \t1 \t1 \t2 \t4 \t2 \t3 \t4 \t3 \t2 \t4 \t2 \t1 \t4 \t0 \t0 \t ",
])

suite.skip("16_recursion", "the statement defines two bounded town paths with at most fifty towns, so no recursive definition or call stack depth exists")
suite.add("17_memory", "dense_small_cost", render([block_dataset([10, 20, 30, 40, 50], [10, 10, 10, 10, 8], 1, 1, True)]), expected="2\n")
suite.skip("18_precision", "all statement values are integers, so no floating point rounding boundary or precision loss exists")
suite.skip("19_collision", "the solution uses fixed integer tables and never hashes keys, so crafted key collisions cannot arise")

suite.add_many("20_heuristic_trap", [
    render([hub_dataset(100, 400)]),
    render([split_dataset()]),
    render([detour_dataset()]),
])

report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
print(f"max input {report['max_input_bytes']} bytes, max output {report['max_output_bytes']} bytes, seeds {report['random_seed_count']}")
