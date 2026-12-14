#!/usr/bin/env python3
import random
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

INF = 10 ** 9
ALL_HOUSES = list(range(1, 1001))

SAMPLE_ONE = "3 3\n3 1 10\n2 1 2 2\n2 1 3 3\n1 2 6\n"
SAMPLE_TWO = "6 6\n6 3 2 0 1 3\n2 1 2 0\n1 3 3\n1 1 1\n2 2 3 8\n2 4 5 2\n2 4 6 6\n"
SAMPLE_THREE = ("11 5\n1 2 2 1 0 2 4 1 1 1 2\n5 1 2 3 4 5 3\n"
                "4 1 2 6 7 5\n2 3 8 1\n3 3 6 11 5\n3 8 9 10 3\n")


class Dinic:
    def __init__(self, size):
        self.size = size
        self.graph = [[] for _ in range(size)]

    def add_edge(self, source, target, capacity):
        self.graph[source].append([target, capacity, len(self.graph[target])])
        self.graph[target].append([source, 0, len(self.graph[source]) - 1])

    def max_flow(self, source, sink):
        total = 0
        while True:
            level = [-1] * self.size
            level[source] = 0
            queue = [source]
            for node in queue:
                for target, capacity, _ in self.graph[node]:
                    if capacity > 0 and level[target] < 0:
                        level[target] = level[node] + 1
                        queue.append(target)
            if level[sink] < 0:
                return total
            next_edge = [0] * self.size

            def push(node, limit):
                if node == sink:
                    return limit
                while next_edge[node] < len(self.graph[node]):
                    edge = self.graph[node][next_edge[node]]
                    target, capacity, reverse = edge
                    if capacity > 0 and level[target] == level[node] + 1:
                        pushed = push(target, min(limit, capacity))
                        if pushed > 0:
                            edge[1] -= pushed
                            self.graph[target][reverse][1] += pushed
                            return pushed
                    next_edge[node] += 1
                return 0

            while True:
                pushed = push(source, INF)
                if pushed == 0:
                    break
                total += pushed


def parse(text):
    tokens = [int(token) for token in text.split()]
    position = 0
    houses = tokens[position]
    position += 1
    customers = tokens[position]
    position += 1
    pigs = tokens[position:position + houses]
    position += houses
    records = []
    for _ in range(customers):
        count = tokens[position]
        position += 1
        keys = tokens[position:position + count]
        position += count
        wants = tokens[position]
        position += 1
        records.append((keys, wants))
    return houses, pigs, records


def flow_answer(houses, pigs, records):
    source = 0
    sink = len(records) + 1
    network = Dinic(len(records) + 2)
    last = [0] * (houses + 1)
    for index, (keys, wants) in enumerate(records, start=1):
        for house in keys:
            if last[house] == 0:
                network.add_edge(source, index, pigs[house - 1])
            else:
                network.add_edge(last[house], index, INF)
            last[house] = index
        network.add_edge(index, sink, wants)
    return network.max_flow(source, sink)


def oracle(text):
    houses, pigs, records = parse(text)
    return f"{flow_answer(houses, pigs, records)}\n"


def compositions(total, parts):
    if parts == 0:
        if total == 0:
            yield ()
        return
    if parts == 1:
        yield (total,)
        return
    for first in range(total + 1):
        for rest in compositions(total - first, parts - 1):
            yield (first,) + rest


def brute(houses, pigs, records):
    @lru_cache(maxsize=None)
    def solve(index, counts):
        if index == len(records):
            return 0
        keys, wants = records[index]
        unlocked = sorted(set(keys))
        pool = sum(counts[house - 1] for house in unlocked)
        best = 0
        for sold in range(min(wants, pool) + 1):
            for spread in compositions(pool - sold, len(unlocked)):
                following = list(counts)
                for house, value in zip(unlocked, spread):
                    following[house - 1] = value
                best = max(best, sold + solve(index + 1, tuple(following)))
        return best

    return solve(0, tuple(pigs))


def document(houses, pigs, records):
    lines = [f"{houses} {len(records)}", " ".join(map(str, pigs))]
    for keys, wants in records:
        lines.append(" ".join(map(str, [len(keys)] + list(keys) + [wants])))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE_ONE) == "7\n"
assert oracle(SAMPLE_TWO) == "15\n"
assert oracle(SAMPLE_THREE) == "17\n"

for trial in range(200):
    generator = random.Random(9100 + trial)
    houses = generator.randint(1, 3)
    pigs = [generator.randint(0, 2) for _ in range(houses)]
    records = []
    for _ in range(generator.randint(1, 3)):
        size = generator.randint(0, houses)
        keys = sorted(generator.sample(range(1, houses + 1), size))
        records.append((keys, generator.randint(0, 2)))
    text = document(houses, pigs, records)
    assert oracle(text) == f"{brute(houses, pigs, records)}\n", text

MAX_INPUT = document(1000, [1000] * 1000, [(ALL_HOUSES, 1000000)] * 100)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(1000, [1000] * 1000, [(ALL_HOUSES, 1000000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "1000000\n"

suite = Suite("MPIGS", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE_ONE)
suite.add("01_sample", "sample2", SAMPLE_TWO)
suite.add("01_sample", "sample3", SAMPLE_THREE)
suite.add_many("02_tiny", [
    document(1, [0], [([], 0)]),
    document(1, [5], [([], 5)]),
    document(1, [5], [([1], 5)]),
    document(2, [0, 0], [([1], 2)]),
])
suite.add_many("03_boundary", [
    document(1, [1000], [([1], 1000)]),
    document(1000, [0] * 1000, [(ALL_HOUSES, 1000000)]),
    document(1, [1000], [([1], 0)]),
])
suite.add_many("04_structured", [
    document(10, [7] * 10, [(list(range(1, 11)), 70)]),
    document(1000, [index % 1001 for index in range(1000)], [(ALL_HOUSES, 1000000)]),
    document(6, [3, 3, 1, 1, 2, 2],
             [([1, 2, 3], 5), ([2, 3, 4], 5), ([3, 4, 5], 5), ([4, 5, 6], 5), ([1, 6], 5)]),
])
suite.add_many("05_adversarial", [
    document(1, [1000], [([1], 1)] * 100),
    document(100, [1000] * 100, [(list(range(1, index + 1)), 1000) for index in range(1, 101)]),
    document(101, [1] * 101, [([index, index + 1], 1000000) for index in range(1, 101)]),
])


def random_block(rng, count):
    houses = rng.randint(1, 30)
    pigs = [rng.randint(0, 1000) for _ in range(houses)]
    records = []
    for _ in range(rng.randint(1, 12)):
        size = rng.randint(0, houses)
        keys = sorted(rng.sample(range(1, houses + 1), size))
        records.append((keys, rng.choice([0, rng.randint(0, 1000), rng.randint(0, 1000000)])))
    return document(houses, pigs, records)


suite.random_cases(random_block, seeds=32, per_seed=1)


def exhaustive_blocks():
    index = 0
    for pigs in range(1, 3):
        for count in range(2):
            for wants in range(3):
                keys = [1] if count else []
                yield f"g{index:03d}", document(1, [pigs], [(keys, wants)])
                index += 1
    for first in range(2):
        for second in range(2):
            for mask in range(4):
                keys = [house + 1 for house in range(2) if mask >> house & 1]
                for wants in range(2):
                    yield f"g{index:03d}", document(2, [first, second], [(keys, wants)])
                    index += 1


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_case", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "full_house", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1  1 \n 5 \n 1  1  3 \n",
    "1 1\r\n5\r\n1 1 3\r\n",
])
suite.add_many("11_state", [
    document(2, [5, 5], [([1, 2], 3), ([1, 2], 3), ([1, 2], 3)]),
    document(3, [10, 10, 10], [([1, 2], 10), ([2, 3], 10), ([1, 3], 10)]),
])
suite.add("12_numeric", "int_max_wish",
          document(1000, [1000] * 1000, [(ALL_HOUSES, 2147483647)]))
suite.add("13_long_run", "hundred_customers",
          document(1000, [1] * 1000, [(ALL_HOUSES, 1)] * 100))
suite.add("14_extreme", "combined_maxima",
          document(1000, [1000] * 999 + [999], [(ALL_HOUSES, 1000000)] * 100))
suite.add("15_envelope", "no_final_newline", "1 1\n5\n1 1 3", raw=True)
suite.add("15_envelope", "tabs", "1\t1\n5\n1\t1\t3\n")
suite.add("15_envelope", "trailing_spaces", "1 1 \n5 \n1 1 3 \n")
suite.add_many("20_heuristic_trap", [
    document(2, [0, 10], [([1, 2], 0), ([1], 10)]),
])
suite.skip("16_recursion", "the flow network has at most 102 vertices, so the DFS depth is bounded")
suite.skip("17_memory", "the graph holds at most two thousand arcs, far below the 1536 MB memory limit")
suite.skip("18_precision", "all capacities and the total flow are at most 10^6, exact in 32-bit integers")
suite.skip("19_collision", "no hashing is used; vertices are plain integer indices")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
