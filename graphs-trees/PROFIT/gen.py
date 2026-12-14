#!/usr/bin/env python3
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

INF = 10 ** 9
SAMPLE = "1\n5 5\n1 2 3 4 5\n1 2 3\n2 3 4\n1 3 3\n1 4 2\n4 5 3\n"


class Flow:
    def __init__(self, size):
        self.size = size
        self.graph = [[] for _ in range(size)]

    def add(self, start, end, capacity):
        self.graph[start].append([end, len(self.graph[end]), capacity])
        self.graph[end].append([start, len(self.graph[start]) - 1, 0])

    def max_flow(self, source, sink):
        total = 0
        while True:
            level = [-1] * self.size
            level[source] = 0
            pending = deque([source])
            while pending:
                vertex = pending.popleft()
                for edge in self.graph[vertex]:
                    if edge[2] > 0 and level[edge[0]] < 0:
                        level[edge[0]] = level[vertex] + 1
                        pending.append(edge[0])
            if level[sink] < 0:
                return total
            current = [0] * self.size
            while True:
                stack = [source]
                path = []
                while stack:
                    vertex = stack[-1]
                    if vertex == sink:
                        break
                    advanced = False
                    while current[vertex] < len(self.graph[vertex]):
                        edge = self.graph[vertex][current[vertex]]
                        if edge[2] > 0 and level[edge[0]] == level[vertex] + 1:
                            path.append((vertex, current[vertex]))
                            stack.append(edge[0])
                            advanced = True
                            break
                        current[vertex] += 1
                    if not advanced:
                        stack.pop()
                        if path:
                            parent, index = path.pop()
                            current[parent] += 1
                if not stack:
                    break
                pushed = min(self.graph[v][i][2] for v, i in path)
                for v, i in path:
                    edge = self.graph[v][i]
                    edge[2] -= pushed
                    self.graph[edge[0]][edge[1]][2] += pushed
                total += pushed


def closure(costs, groups):
    station_count = len(costs)
    source = station_count + len(groups)
    sink = source + 1
    flow = Flow(sink + 1)
    for station, cost in enumerate(costs):
        flow.add(station, sink, cost)
    total = 0
    for index, (first, second, profit) in enumerate(groups):
        node = station_count + index
        flow.add(source, node, profit)
        flow.add(node, first - 1, INF)
        flow.add(node, second - 1, INF)
        total += profit
    return total - flow.max_flow(source, sink)


def brute(costs, groups):
    best = 0
    for mask in range(1 << len(costs)):
        profit = 0
        for station, cost in enumerate(costs):
            if mask >> station & 1:
                profit -= cost
        for first, second, value in groups:
            if mask >> (first - 1) & 1 and mask >> (second - 1) & 1:
                profit += value
        best = max(best, profit)
    return best


for trial in range(300):
    generator = random.Random(9100 + trial)
    station_count = generator.randint(1, 8)
    costs = [generator.randint(0, 10) for _ in range(station_count)]
    groups = [(generator.randint(1, station_count), generator.randint(1, station_count),
               generator.randint(0, 10)) for _ in range(generator.randint(0, 10))]
    assert closure(costs, groups) == brute(costs, groups), (costs, groups)


def document(tests):
    lines = [str(len(tests))]
    for costs, groups in tests:
        lines.append(f"{len(costs)} {len(groups)}")
        lines.append(" ".join(map(str, costs)))
        for first, second, profit in groups:
            lines.append(f"{first} {second} {profit}")
    return "\n".join(lines) + "\n"


def oracle(text):
    tokens = text.split()
    position = 0
    test_count = int(tokens[position])
    position += 1
    answers = []
    for _ in range(test_count):
        station_count = int(tokens[position])
        group_count = int(tokens[position + 1])
        position += 2
        costs = [int(tokens[position + offset]) for offset in range(station_count)]
        position += station_count
        groups = []
        for _ in range(group_count):
            groups.append((int(tokens[position]), int(tokens[position + 1]),
                           int(tokens[position + 2])))
            position += 3
        answers.append(str(closure(costs, groups)))
    return "\n".join(answers) + "\n"


assert oracle(SAMPLE) == "4\n"


def chain(station_count, cost, profit):
    costs = [cost] * station_count
    groups = [(index + 1, index + 2, profit) for index in range(station_count - 1)]
    return costs, groups


def random_document(generator, count):
    tests = []
    for _ in range(generator.randint(1, 4)):
        station_count = generator.randint(1, 40)
        costs = [generator.randint(0, 100) for _ in range(station_count)]
        groups = [(generator.randint(1, station_count), generator.randint(1, station_count),
                   generator.randint(0, 100)) for _ in range(generator.randint(0, 100))]
        tests.append((costs, groups))
    return document(tests)


MAX_GENERATOR = random.Random(20261214)
MAX_COSTS = [MAX_GENERATOR.randint(0, 100) for _ in range(5000)]
MAX_GROUPS = [(MAX_GENERATOR.randint(1, 5000), MAX_GENERATOR.randint(1, 5000),
              MAX_GENERATOR.randint(0, 100)) for _ in range(50000)]
MAX_INPUT = document([(MAX_COSTS, MAX_GROUPS)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

EXTREME_GENERATOR = random.Random(77)
EXTREME_TESTS = []
for _ in range(2):
    costs = [100] * 2500
    groups = [(EXTREME_GENERATOR.randint(1, 2500), EXTREME_GENERATOR.randint(1, 2500), 100)
              for _ in range(25000)]
    EXTREME_TESTS.append((costs, groups))
EXTREME_INPUT = document(EXTREME_TESTS)
EXTREME_EXPECTED = oracle(EXTREME_INPUT)

MEMORY_COSTS = [1] * 5000
MEMORY_GROUPS = [(1, index % 5000 + 1, 100) for index in range(50000)]
MEMORY_INPUT = document([(MEMORY_COSTS, MEMORY_GROUPS)])
MEMORY_EXPECTED = oracle(MEMORY_INPUT)

MAX_OUTPUT = document([([1, 1], [(1, 2, 100)])] * 5000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("PROFIT", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([([5], [])]),
    document([([0], [(1, 1, 7)])]),
    document([([3, 4], [(1, 2, 10)])]),
    document([([100], [(1, 1, 1)])]),
    document([([0, 0], [(1, 2, 100)])]),
])
suite.add_many("03_boundary", [
    document([([100], [])]),
    document([([100], [(1, 1, 100)])]),
    document([([100, 100], [(1, 2, 100)])]),
    document([([99, 99], [(1, 2, 100)])]),
    document([([1, 2, 3, 4, 5], [(1, 5, 100)])]),
])
chain_costs, chain_groups = chain(100, 60, 50)
reverse_costs = list(range(100, 0, -1))
suite.add_many("04_structured", [
    document([(chain_costs, chain_groups)]),
    document([(reverse_costs, [(1, 100, 100), (1, 50, 100), (50, 100, 100)])]),
    document([([7] * 50, [(index % 50 + 1, (index * 3) % 50 + 1, 9) for index in range(60)])]),
    document([([5, 5, 5], [(1, 2, 10), (1, 2, 10), (2, 3, 10), (1, 3, 10)])]),
    document([([10 if index % 2 else 1 for index in range(40)],
               [(index + 1, index + 2, 10) for index in range(39)])]),
])
suite.add_many("05_adversarial", [
    document([([10, 10], [(1, 2, 6), (1, 2, 6)])]),
    document([([50, 1, 1], [(1, 2, 40), (1, 3, 40)])]),
    document([([1, 15, 1], [(1, 2, 10), (2, 3, 10)])]),
    document([([40, 40, 40], [(1, 2, 30), (2, 3, 30), (1, 3, 30)])]),
    document([([100] * 10, [(index + 1, index + 2, 11) for index in range(9)])]),
])
suite.random_cases(lambda rng, count: random_document(rng, count), seeds=32, per_seed=10)


def exhaustive_documents():
    blocks = []
    current = []
    for first_cost in range(0, 4):
        for second_cost in range(0, 4):
            for profit in range(0, 4):
                current.append(([first_cost, second_cost], [(1, 2, profit)]))
                if len(current) == 8:
                    blocks.append(("g%03d" % len(blocks), document(current)))
                    current = []
    for first in range(1, 4):
        for second in range(1, 4):
            current.append(([2, 3, 1], [(first, second, 4)]))
            if len(current) == 8:
                blocks.append(("g%03d" % len(blocks), document(current)))
                current = []
    if current:
        blocks.append(("g%03d" % len(blocks), document(current)))
    return blocks


suite.exhaustive_cases(exhaustive_documents)
suite.add("08_max_input", "one_maximal_test", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "many_tests", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 1 \n 1  2  3 \n 1 2 3 \n",
    "1\r\n3 1\r\n1 2 3\r\n1 2 3\r\n",
    "1\n\n3 1\n\n1 2 3\n\n1 2 3\n\n",
    "\t1\t\n\t3\t1\t\n\t1\t2\t3\t\n\t1\t2\t3\t\n",
])
suite.add_many("11_state", [
    document([([3, 4], [(1, 2, 10)]), ([3, 4], [(1, 2, 10)])]),
    document([([3, 4], [(1, 2, 10)]), ([4, 3], [(1, 2, 10)])]),
    document([([1, 2, 3], [(1, 2, 5)]), ([1, 2, 3], [(2, 3, 5)]), ([1, 2, 3], [(1, 3, 5)])]),
])
suite.add_many("12_numeric", [
    document([([100] * 20, [(index % 20 + 1, (index + 7) % 20 + 1, 100) for index in range(40)])]),
    document([([0] * 10, [(index % 10 + 1, (index * 3) % 10 + 1, 100) for index in range(20)])]),
])
long_costs, long_groups = chain(5000, 60, 100)
suite.add("13_long_run", "chain_5000", document([(long_costs, long_groups)]))
suite.add("14_extreme", "two_maximal_tests", EXTREME_INPUT, expected=EXTREME_EXPECTED)
suite.add("15_envelope", "no_final_newline", "1\n3 1\n1 2 3\n1 2 3", raw=True)
suite.add_many("15_envelope", [
    "02\n02 01\n001 002\n01 02 003\n01 01\n001\n01 01 004\n",
    "1\n3 1\n1\t2\t3\n1\t2\t3\n",
    "1\n3 1\n1 2 3   \n1 2 3   \n",
])
suite.add("16_recursion", "alternating_chain", document([chain(300, 60, 100)]))
suite.add("17_memory", "star_5000", MEMORY_INPUT, expected=MEMORY_EXPECTED)
suite.skip("18_precision", "the maximum total profit is 5000000, exact in 32-bit integers")
suite.skip("19_collision", "no hashing is used, only integer flow capacities")
suite.add("20_heuristic_trap", "greedy_shared_station",
          document([([30, 30, 5], [(1, 3, 20), (2, 3, 20), (1, 2, 25)])]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
