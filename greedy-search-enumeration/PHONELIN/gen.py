#!/usr/bin/env python3
import math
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


def brute_case(range_limit, cities, towers):
    ordered = sorted(towers)
    locations = [location for location, _ in ordered]
    costs = [cost for _, cost in ordered]
    tower_count = len(ordered)
    best = 0
    for mask in range(1 << tower_count):
        profit = -sum(costs[index] for index in range(tower_count) if mask >> index & 1)
        for city_x in cities:
            nearest = -1
            for index in range(tower_count):
                if locations[index] < city_x:
                    nearest = index
                else:
                    break
            chain_index = nearest
            while chain_index >= 0:
                distance = city_x - locations[chain_index]
                if distance > range_limit or not (mask >> chain_index & 1):
                    break
                profit += range_limit - distance
                chain_index -= 4
        best = max(best, profit)
    return best


class Dinic:
    def __init__(self, count):
        self.graph = [[] for _ in range(count)]

    def add_edge(self, source, target, capacity):
        self.graph[source].append([target, capacity, len(self.graph[target])])
        self.graph[target].append([source, 0, len(self.graph[source]) - 1])

    def max_flow(self, source, sink):
        total = 0
        count = len(self.graph)
        while True:
            level = [-1] * count
            level[source] = 0
            queue = [source]
            for node in queue:
                for target, capacity, _ in self.graph[node]:
                    if capacity > 0 and level[target] == -1:
                        level[target] = level[node] + 1
                        queue.append(target)
            if level[sink] == -1:
                return total
            iterator = [0] * count

            def push(node, flow):
                if node == sink:
                    return flow
                while iterator[node] < len(self.graph[node]):
                    edge = self.graph[node][iterator[node]]
                    target, capacity, reverse = edge
                    if capacity > 0 and level[target] == level[node] + 1:
                        sent = push(target, min(flow, capacity))
                        if sent > 0:
                            edge[1] -= sent
                            self.graph[target][reverse][1] += sent
                            return sent
                    iterator[node] += 1
                return 0

            while True:
                sent = push(source, 1 << 60)
                if sent == 0:
                    break
                total += sent


def closure_case(range_limit, cities, towers):
    ordered = sorted(towers)
    locations = [location for location, _ in ordered]
    costs = [cost for _, cost in ordered]
    tower_count = len(ordered)
    payment_tower = []
    payment_previous = []
    payment_weight = []
    for city_x in cities:
        nearest = -1
        for index in range(tower_count):
            if locations[index] < city_x:
                nearest = index
            else:
                break
        chain_index = nearest
        previous = -1
        while chain_index >= 0:
            distance = city_x - locations[chain_index]
            if distance > range_limit:
                break
            payment_tower.append(chain_index)
            payment_previous.append(previous)
            payment_weight.append(range_limit - distance)
            previous = len(payment_tower) - 1
            chain_index -= 4
    payment_count = len(payment_tower)
    source = tower_count + payment_count
    sink = source + 1
    flow = Dinic(sink + 1)
    positive_total = 0
    for index, cost in enumerate(costs):
        if cost > 0:
            flow.add_edge(index, sink, cost)
    for index in range(payment_count):
        node = tower_count + index
        flow.add_edge(node, payment_tower[index], 1 << 60)
        if payment_previous[index] >= 0:
            flow.add_edge(node, tower_count + payment_previous[index], 1 << 60)
        if payment_weight[index] > 0:
            positive_total += payment_weight[index]
            flow.add_edge(source, node, payment_weight[index])
    return positive_total - flow.max_flow(source, sink)


def costless_case(range_limit, cities, towers):
    ordered = sorted(towers)
    locations = [location for location, _ in ordered]
    total = 0
    for city_x in cities:
        nearest = -1
        for index, location in enumerate(locations):
            if location < city_x:
                nearest = index
            else:
                break
        chain_index = nearest
        while chain_index >= 0:
            distance = city_x - locations[chain_index]
            if distance > range_limit:
                break
            total += range_limit - distance
            chain_index -= 4
    return total


def oracle(text):
    tokens = [int(value) for value in text.split()]
    cursor = 0
    answers = []
    while True:
        range_limit = tokens[cursor]
        city_count = tokens[cursor + 1]
        tower_count = tokens[cursor + 2]
        cursor += 3
        if range_limit == -1 and city_count == -1 and tower_count == -1:
            break
        cities = tokens[cursor:cursor + city_count]
        cursor += city_count
        towers = []
        for _ in range(tower_count):
            towers.append((tokens[cursor], tokens[cursor + 1]))
            cursor += 2
        answers.append(str(closure_case(range_limit, cities, towers)))
    return "\n".join(answers) + ("\n" if answers else "")


SAMPLE = """4 9 6
23
43
18
15
29
50
41
31
40
32 2
26 0
46 7
48 0
50 3
38 1
-1 -1 -1
"""
SAMPLE_OUT = "5\n"
assert oracle(SAMPLE) == SAMPLE_OUT
assert brute_case(4, [29], [(26, 0), (32, 2)]) == 1
assert closure_case(4, [29], [(26, 0), (32, 2)]) == 1
assert brute_case(2, [5], [(3, 0)]) == 0
assert brute_case(1, [5], [(3, 0), (1, 5)]) == 0
assert brute_case(100, [10], [(value, 0) for value in range(1, 10)]) == 285
check_rng = random.Random(5150)
for _ in range(300):
    city_count = check_rng.randint(0, 5)
    tower_count = check_rng.randint(0, 8)
    points = check_rng.sample(range(0, 30), city_count + tower_count)
    check_cities = points[:city_count]
    check_towers = [(points[city_count + index], check_rng.randint(0, 20))
                    for index in range(tower_count)]
    check_limit = check_rng.randint(0, 20)
    assert closure_case(check_limit, check_cities, check_towers) == \
        brute_case(check_limit, check_cities, check_towers)


def render(cases):
    lines = []
    for range_limit, cities, towers in cases:
        lines.append(f"{range_limit} {len(cities)} {len(towers)}")
        lines.extend(str(value) for value in cities)
        lines.extend(f"{location} {cost}" for location, cost in towers)
    lines.append("-1 -1 -1")
    return "\n".join(lines) + "\n"


def add_named(cls, items):
    for label, text in items:
        suite.add(cls, label, text)


suite = Suite("PHONELIN", oracle, ROOT, level=2,
              max_input_bytes=1, max_output_bytes=1,
              max_total_bytes=96 * 1024 * 1024)
suite.sample(SAMPLE)

add_named("02_tiny", [
    ("empty_case", render([(0, [], [])])),
    ("one_city", render([(2, [5], [(3, 0)])])),
    ("one_tower", render([(2, [5], [(3, 0)]), (2, [5], [(3, 7)])])),
    ("out_of_range", render([(1, [5], [(0, 0)]), (2, [5], [(4, 0)])])),
    ("zero_range", render([(0, [5], [(4, 0)]), (0, [5], [(5, 0)])])),
])

add_named("03_boundary", [
    ("max_cost", render([(10 ** 9, [10 ** 9], [(0, 10 ** 9)]),
                         (10 ** 9, [10 ** 9], [(0, 0)])])),
    ("max_coordinates", render([(10 ** 9, [10 ** 9], [(1, 10 ** 9), (10 ** 9 - 1, 0)])])),
    ("full_towers", render([(10 ** 9, [value for value in range(10, 100, 10)],
                             [(value, 0) for value in range(1, 100, 10)])])),
    ("cost_edges", render([(100, [50], [(1, 0), (2, 0), (3, 100)]),
                           (100, [50], [(1, 100), (2, 0)])])),
])

add_named("04_structured", [
    ("sorted_cities", render([(50, list(range(10, 60, 5)),
                               [(value, 0) for value in range(1, 60, 5)])])),
    ("reverse_cities", render([(50, list(range(60, 10, -5)),
                                [(value, 0) for value in range(1, 60, 5)])])),
    ("all_zero_cost", render([(100, list(range(1, 21)),
                               [(value, 0) for value in range(0, 20)])])),
    ("all_equal_cost", render([(100, list(range(0, 40, 2)),
                                [(value, 7) for value in range(0, 40, 2)])])),
    ("chain_lengths", render([(100, [99], [(value, 0) for value in range(100)])])),
])

chain_cities = [500]
chain_towers = [(value, 0) for value in range(0, 500, 5)]
add_named("05_adversarial", [
    ("long_chain", render([(500, chain_cities, chain_towers)])),
    ("long_chain_costs", render([(500, chain_cities,
                                  [(value, (value // 5) % 3) for value in range(0, 500, 5)])])),
    ("unlock_chain", render([(100, [99], [(value, 100 - value) for value in range(0, 100, 5)])])),
    ("almost_out", render([(100, [100], [(value, 0) for value in range(1, 100, 5)])])),
])

random_rng = random.Random(20261204)
for seed in range(32):
    block_rng = random.Random(750000 + seed * 7919)
    cases = []
    for _ in range(6):
        city_count = block_rng.randint(1, 10)
        tower_count = block_rng.randint(1, 12)
        points = block_rng.sample(range(0, 200), city_count + tower_count)
        cities = points[:city_count]
        towers = [(points[city_count + index], block_rng.randint(0, 50))
                  for index in range(tower_count)]
        cases.append((block_rng.randint(0, 150), cities, towers))
    suite.add("06_random", f"s{seed:02d}", render(cases), seed=seed)


def exhaustive_blocks():
    cases = []
    for tower_count in range(0, 4):
        for city_count in range(0, 3):
            for limit in (0, 1, 2):
                points = list(range(0, city_count + tower_count))
                cities = points[:city_count]
                towers = [(points[city_count + index], (index + tower_count) % 3)
                          for index in range(tower_count)]
                cases.append((limit, cities, towers))
    for start in range(0, len(cases), 20):
        yield f"chunk{start // 20:02d}", render(cases[start:start + 20])


suite.exhaustive_cases(exhaustive_blocks)

max_cases = []
max_rng = random.Random(760001)
for case_index in range(1000):
    cities = list(range(0, 100))
    towers = [(1000 + max_rng.randrange(0, 10 ** 9 - 2000), 0) for _ in range(100)]
    max_cases.append((10 ** 9, cities, towers))
max_input_text = render(max_cases)
suite.add("08_max_input", "thousand_unserved", max_input_text,
          expected=oracle(max_input_text))

output_cases = []
output_rng = random.Random(760002)
for case_index in range(1000):
    cities = output_rng.sample(range(1, 10 ** 9 - 1), 100)
    towers = [(0, 0), (10 ** 9 - 1, 0)]
    output_cases.append((10 ** 9 - case_index, cities, towers))
max_output_text = render(output_cases)
max_output_expected = oracle(max_output_text)
suite.add("09_max_output", "thousand_answers", max_output_text,
          expected=max_output_expected)

format_base = "2 1 1\n5\n3 0\n100 1 1\n50\n1 0\n-1 -1 -1\n"
suite.add("10_format", "crlf", format_base.replace("\n", "\r\n"), raw=True)
suite.add("10_format", "tabs", format_base.replace(" ", "\t"), raw=True)
suite.add("10_format", "no_final_newline", format_base.rstrip("\n"), raw=True)
suite.add("10_format", "blank_runs", "\n\n" + format_base.replace("\n", "\n\n"), raw=True)
suite.add("10_format", "leading_zeros",
          "0002 0001 0001\n0005\n0003 0000\n-01 -01 -01\n", raw=True)

suite.add("11_state", "repeat_case", render([(10, [50], [(value, 0) for value in range(1, 50, 5)])] * 20))
suite.add("11_state", "mixed", render([(10, [50], [(1, 0)]),
                                       (100, [50], [(1, 0)]),
                                       (10, [5], [(1, 0)]),
                                       (100, [5], [(1, 0)])] * 5))
suite.add("11_state", "same_family", render([(100 - index, [50], [(value, index % 3)
                                                                  for value in range(1, 100, 7)])
                                             for index in range(20)]))

add_named("12_numeric", [
    ("huge_values", render([(10 ** 9, [10 ** 9 - 1], [(1, 10 ** 9 - 1)]),
                            (10 ** 9, [10 ** 9 - 1], [(0, 10 ** 9)])])),
    ("zero_costs", render([(10 ** 9, [10 ** 9], [(value, 0) for value in range(1, 100, 4)])])),
    ("big_payments", render([(10 ** 9, [10 ** 9 - value for value in range(1, 101)],
                              [(value, 0) for value in range(0, 100)])])),
])

hard_rng = random.Random(770001)
long_cases = []
for _ in range(150):
    points = hard_rng.sample(range(0, 10 ** 9), 200)
    long_cases.append((10 ** 9, points[:100],
                       [(points[100 + index], hard_rng.randint(0, 10 ** 9))
                        for index in range(100)]))
long_text = render(long_cases)
suite.add("13_long_run", "two_hundred_hard", long_text, expected=oracle(long_text))
extreme_cases = []
for _ in range(150):
    points = hard_rng.sample(range(0, 10 ** 9), 200)
    extreme_cases.append((10 ** 9 - 1, points[:100],
                          [(points[100 + index], hard_rng.randint(0, 10 ** 9))
                           for index in range(100)]))
extreme_text = render(extreme_cases)
suite.add("14_extreme", "two_hundred_combined", extreme_text, expected=oracle(extreme_text))

suite.add("15_envelope", "crlf_no_newline",
          "2 1 1\r\n5\r\n3 0\r\n-1 -1 -1", raw=True)
suite.add("15_envelope", "leading_zeros",
          "0002 0001 0001\n0000000005\n0000000003 0000000000\n-1 -1 -1\n",
          raw=True)
suite.add("15_envelope", "tabs_and_blank_lines",
          "\n\n\t2 1 1\n\t\t5\n\t3 0\n\n\n-1 -1 -1\n", raw=True)

suite.skip("16_recursion", "The tower chain skips four indices at a time over at most 100 towers; no input-sized recursion or deep graph exists.")
suite.skip("17_memory", "At most 100 towers and 100 cities create about 2500 payment nodes; no allocation scales with a coordinate value.")
suite.skip("18_precision", "All coordinates, costs and payments are integers bounded by the statement magnitudes; no floating point is used.")
suite.skip("19_collision", "The solution uses dense arrays and a flow graph with integer node ids; there is no hash container to collide.")
suite.skip("20_heuristic_trap", "The min-cut solves the exact maximum closure rather than a local greedy choice, so no greedy trap applies.")

suite.max_input_bytes = len(max_input_text.encode("utf-8"))
suite.max_output_bytes = len(max_output_expected.encode("utf-8"))
report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
