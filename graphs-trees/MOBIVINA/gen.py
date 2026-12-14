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

SAMPLE = "3\n1 1 10\n10 10 1\n0 0 1\n0 0 1\n1 1 0\n"


def min_cut(people, mobi, vina, matrix):
    source = people
    sink = people + 1
    graph = [[] for _ in range(people + 2)]

    def add_edge(first, second, capacity):
        graph[first].append([second, capacity, len(graph[second])])
        graph[second].append([first, 0, len(graph[first]) - 1])

    def add_pair(first, second, capacity):
        graph[first].append([second, capacity, len(graph[second])])
        graph[second].append([first, capacity, len(graph[first]) - 1])

    for index in range(people):
        add_edge(source, index, mobi[index])
        add_edge(index, sink, vina[index])
    for first in range(people):
        for second in range(first + 1, people):
            if matrix[first][second] > 0:
                add_pair(first, second, matrix[first][second])
    total = 0
    while True:
        level = [-1] * (people + 2)
        level[source] = 0
        pending = deque([source])
        while pending:
            node = pending.popleft()
            for to, capacity, _ in graph[node]:
                if capacity > 0 and level[to] < 0:
                    level[to] = level[node] + 1
                    pending.append(to)
        if level[sink] < 0:
            return total
        position = [0] * (people + 2)

        def push(node, limit):
            if node == sink:
                return limit
            while position[node] < len(graph[node]):
                arc = graph[node][position[node]]
                to, capacity, reverse = arc
                if capacity > 0 and level[to] == level[node] + 1:
                    pushed = push(to, min(limit, capacity))
                    if pushed:
                        arc[1] -= pushed
                        graph[to][reverse][1] += pushed
                        return pushed
                position[node] += 1
            return 0

        while True:
            pushed = push(source, 10 ** 18)
            if not pushed:
                break
            total += pushed


def brute(people, mobi, vina, matrix):
    best = None
    for mask in range(1 << people):
        cost = 0
        for index in range(people):
            cost += mobi[index] if (mask >> index) & 1 else vina[index]
        for first in range(people):
            for second in range(first + 1, people):
                if ((mask >> first) & 1) != ((mask >> second) & 1):
                    cost += matrix[first][second]
        if best is None or cost < best:
            best = cost
    return best


def greedy_cost(people, mobi, vina, matrix):
    choice = [0 if mobi[index] <= vina[index] else 1 for index in range(people)]
    cost = sum(vina[index] if choice[index] == 0 else mobi[index]
               for index in range(people))
    for first in range(people):
        for second in range(first + 1, people):
            if choice[first] != choice[second]:
                cost += matrix[first][second]
    return cost


for trial in range(300):
    generator = random.Random(9100 + trial)
    people = generator.randint(1, 6)
    mobi = [generator.randint(0, 5) for _ in range(people)]
    vina = [generator.randint(0, 5) for _ in range(people)]
    matrix = [[0] * people for _ in range(people)]
    for first in range(people):
        for second in range(first + 1, people):
            value = generator.randint(0, 5)
            matrix[first][second] = value
            matrix[second][first] = value
    assert min_cut(people, mobi, vina, matrix) == brute(people, mobi, vina, matrix)


def oracle(text):
    tokens = list(map(int, text.split()))
    position = 0
    people = tokens[position]
    position += 1
    mobi = tokens[position:position + people]
    position += people
    vina = tokens[position:position + people]
    position += people
    matrix = []
    for _ in range(people):
        matrix.append(tokens[position:position + people])
        position += people
    return f"{min_cut(people, mobi, vina, matrix)}\n"


assert oracle(SAMPLE) == "5\n"


def document(people, mobi, vina, matrix):
    text = f"{people}\n"
    text += " ".join(map(str, mobi)) + "\n"
    text += " ".join(map(str, vina)) + "\n"
    for row in matrix:
        text += " ".join(map(str, row)) + "\n"
    return text


def symmetric(people, weight):
    matrix = [[0] * people for _ in range(people)]
    for first in range(people):
        for second in range(first + 1, people):
            value = weight(first, second)
            matrix[first][second] = value
            matrix[second][first] = value
    return matrix


MAX_PEOPLE = 250
MAX_VALUES = [1000] * MAX_PEOPLE
MAX_MATRIX = symmetric(MAX_PEOPLE, lambda first, second: 1000)
MAX_INPUT = document(MAX_PEOPLE, MAX_VALUES, MAX_VALUES, MAX_MATRIX)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(MAX_PEOPLE, MAX_VALUES, MAX_VALUES,
                      [[0] * MAX_PEOPLE for _ in range(MAX_PEOPLE)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "250000\n"

suite = Suite("MOBIVINA", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(1, [7], [3], [[0]]),
    document(1, [5], [7], [[0]]),
    document(2, [0, 0], [0, 0], [[0, 1], [1, 0]]),
    document(2, [3, 3], [4, 4], [[0, 10], [10, 0]]),
])
suite.add_many("03_boundary", [
    document(MAX_PEOPLE, [0] * MAX_PEOPLE, [0] * MAX_PEOPLE,
             [[0] * MAX_PEOPLE for _ in range(MAX_PEOPLE)]),
    document(1, [1000], [1000], [[1000]]),
    document(MAX_PEOPLE, [1000] * MAX_PEOPLE, [0] * MAX_PEOPLE,
             [[0] * MAX_PEOPLE for _ in range(MAX_PEOPLE)]),
    document(MAX_PEOPLE, [0] * MAX_PEOPLE, [1000] * MAX_PEOPLE,
             symmetric(MAX_PEOPLE, lambda first, second: 1000)),
    document(2, [1000, 0], [0, 1000], [[0, 1000], [1000, 0]]),
])
suite.add_many("04_structured", [
    document(6, [1, 2, 3, 4, 5, 6], [6, 5, 4, 3, 2, 1],
             symmetric(6, lambda first, second: 7)),
    document(6, [5, 4, 3, 2, 1, 0], [0, 1, 2, 3, 4, 5],
             symmetric(6, lambda first, second: (first * second) % 5)),
    document(6, [0, 1000] * 3, [1000, 0] * 3,
             symmetric(6, lambda first, second: (first + second) % 3)),
    document(4, [9, 9, 9, 9], [9, 9, 9, 9],
             [[0, 9, 9, 9], [9, 0, 9, 9], [9, 9, 0, 9], [9, 9, 9, 0]]),
])
TRAP_TWO = document(2, [0, 5], [5, 0], [[0, 100], [100, 0]])
TRAP_THREE = document(3, [0, 10, 10], [10, 0, 0],
                      symmetric(3, lambda first, second: 6))
assert greedy_cost(2, [0, 5], [5, 0], [[0, 100], [100, 0]]) > \
    min_cut(2, [0, 5], [5, 0], [[0, 100], [100, 0]])
assert greedy_cost(3, [0, 10, 10], [10, 0, 0], symmetric(3, lambda first, second: 6)) > \
    min_cut(3, [0, 10, 10], [10, 0, 0], symmetric(3, lambda first, second: 6))
STAR_MOBI = [0, 1000, 1000, 1000, 1000]
STAR_VINA = [1000, 0, 0, 0, 0]
STAR_MATRIX = symmetric(5, lambda first, second: 1000 if first == 0 else 0)
suite.add_many("05_adversarial", [
    document(MAX_PEOPLE, [500] * MAX_PEOPLE, [500] * MAX_PEOPLE,
             symmetric(MAX_PEOPLE, lambda first, second: 1000)),
    document(5, STAR_MOBI, STAR_VINA, STAR_MATRIX),
    document(MAX_PEOPLE, [1000] * MAX_PEOPLE, [0] * MAX_PEOPLE,
             symmetric(MAX_PEOPLE, lambda first, second: 1000)),
])


def random_document(rng):
    people = rng.randint(1, 40)
    mobi = [rng.choice([0, rng.randint(0, 1000), 1000]) for _ in range(people)]
    vina = [rng.choice([0, rng.randint(0, 1000), 1000]) for _ in range(people)]
    matrix = symmetric(people, lambda first, second: rng.choice(
        [0, 0, rng.randint(0, 1000), 1000]))
    return document(people, mobi, vina, matrix)


suite.random_cases(lambda rng, count: random_document(rng), seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for mobi in range(3):
        for vina in range(3):
            cases.append(document(1, [mobi], [vina], [[0]]))
    for mobi in range(2):
        for vina in range(2):
            for cost in (0, 2):
                cases.append(document(2, [mobi, mobi], [vina, vina],
                                      [[0, cost], [cost, 0]]))
    for index, text in enumerate(cases):
        yield f"g{index:03d}", text


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "dense_1000", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "six_digits", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 1 1 10 \n 10 10 1 \n 0 0 1 \n 0 0 1 \n 1 1 0 \n",
    "3\n1\t1\t10\n10 10 1\n0 0 1\n0 0 1\n1 1 0\n",
    "3\r\n1 1 10\r\n10 10 1\r\n0 0 1\r\n0 0 1\r\n1 1 0\r\n",
    "\n\n3\n\n1 1 10\n10 10 1\n\n0 0 1\n0 0 1\n1 1 0\n\n",
])
suite.add_many("11_state", [
    document(3, [1, 1, 1], [1, 1, 1], symmetric(3, lambda first, second: 4)),
    document(4, [2, 2, 2, 2], [2, 2, 2, 2],
             [[0, 1, 1, 1], [1, 0, 1, 1], [1, 1, 0, 1], [1, 1, 1, 0]]),
    document(3, [10, 10, 1], [1, 1, 10], [[0, 0, 1], [0, 0, 1], [1, 1, 0]]),
])
suite.add_many("12_numeric", [
    document(MAX_PEOPLE, MAX_VALUES, MAX_VALUES,
             symmetric(MAX_PEOPLE, lambda first, second: (first + second) % 2)),
    document(MAX_PEOPLE, [1000] * MAX_PEOPLE, [0] * MAX_PEOPLE,
             symmetric(MAX_PEOPLE, lambda first, second: (first + second) % 2)),
    document(2, [1000, 1000], [1000, 1000], [[0, 1000], [1000, 0]]),
])
suite.add("13_long_run", "alternating_rows",
           document(MAX_PEOPLE, [1000] * MAX_PEOPLE, [1000] * MAX_PEOPLE,
                    symmetric(MAX_PEOPLE, lambda first, second: (first * 31 + second) % 1001)))
suite.add("14_extreme", "all_maxima",
           document(MAX_PEOPLE, [999] * MAX_PEOPLE, [999] * MAX_PEOPLE, MAX_MATRIX))
suite.add("15_envelope", "no_final_newline", "2\n1 2\n3 4\n0 5\n5 0", raw=True)
suite.add_many("15_envelope", [
    "2\n1\t2\n3\t4\n0\t5\n5\t0\n",
    "002\n001 002\n003 004\n000 005\n005 000\n",
    "2 \n1 2 \n3 4 \n0 5 \n5 0 \n",
])
suite.skip("16_recursion", "the flow network's longest path has three edges, so the search depth is at most four")
suite.add("17_memory", "dense_arc_list",
           document(MAX_PEOPLE, [1000] * MAX_PEOPLE, [1000] * MAX_PEOPLE,
                    symmetric(MAX_PEOPLE, lambda first, second: 1 + (first * 7 + second) % 1000)))
suite.skip("18_precision", "every cost is an integer and the total stays below 250001, exact in 32 bits")
suite.skip("19_collision", "the algorithm indexes nodes densely and never hashes a key")
suite.add_many("20_heuristic_trap", [TRAP_TWO, TRAP_THREE])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
