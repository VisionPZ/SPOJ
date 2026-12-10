#!/usr/bin/env python3
import random
import sys
from itertools import permutations
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

INF = 10 ** 18


def min_cost_flow(worker_supply, task_demand, unit_cost):
    worker_count = len(worker_supply)
    task_count = len(task_demand)
    total_supply = sum(worker_supply)
    node_total = worker_count + task_count + 2
    source = worker_count + task_count
    sink = source + 1
    graph = [[] for _ in range(node_total)]

    def add_edge(fr, to, cap, cost):
        graph[fr].append([to, cap, cost, len(graph[to])])
        graph[to].append([fr, 0, -cost, len(graph[fr]) - 1])

    for i in range(worker_count):
        add_edge(source, i, worker_supply[i], 0)
    for i in range(worker_count):
        for j in range(task_count):
            add_edge(i, worker_count + j, total_supply, unit_cost[i][j])
    for j in range(task_count):
        add_edge(worker_count + j, sink, task_demand[j], 0)

    potential = [0] * node_total
    flow = 0
    cost = 0
    while flow < total_supply:
        dist = [INF] * node_total
        prev_node = [-1] * node_total
        prev_edge = [-1] * node_total
        in_queue = [False] * node_total
        dist[source] = 0
        queue = [source]
        in_queue[source] = True
        head = 0
        while head < len(queue):
            u = queue[head]
            head += 1
            in_queue[u] = False
            for edge_index, (v, cap, edge_cost, _) in enumerate(graph[u]):
                if cap > 0:
                    candidate = dist[u] + edge_cost + potential[u] - potential[v]
                    if candidate < dist[v]:
                        dist[v] = candidate
                        prev_node[v] = u
                        prev_edge[v] = edge_index
                        if not in_queue[v]:
                            queue.append(v)
                            in_queue[v] = True
        if dist[sink] == INF:
            break
        for v in range(node_total):
            if dist[v] < INF:
                potential[v] += dist[v]
        push = INF
        current = sink
        while current != source:
            u = prev_node[current]
            edge_index = prev_edge[current]
            push = min(push, graph[u][edge_index][1])
            current = u
        current = sink
        while current != source:
            u = prev_node[current]
            edge_index = prev_edge[current]
            graph[u][edge_index][1] -= push
            reverse_index = graph[u][edge_index][3]
            graph[current][reverse_index][1] += push
            current = u
        flow += push
        cost += push * potential[sink]
    return cost


def parse(text):
    tokens = [int(value) for value in text.split()]
    position = 0
    case_count = tokens[position]
    position += 1
    cases = []
    for _ in range(case_count):
        worker_count = tokens[position]
        position += 1
        task_count = tokens[position]
        position += 1
        supply = tokens[position:position + worker_count]
        position += worker_count
        demand = tokens[position:position + task_count]
        position += task_count
        cost = []
        for _ in range(worker_count):
            cost.append(tokens[position:position + task_count])
            position += task_count
        cases.append((worker_count, task_count, supply, demand, cost))
    return cases


def solve(text):
    answers = []
    for worker_count, task_count, supply, demand, cost in parse(text):
        answers.append(str(min_cost_flow(supply, demand, cost)))
    return "\n".join(answers) + "\n"


def brute_small(cases):
    answers = []
    for worker_count, task_count, supply, demand, cost in cases:
        total = sum(supply)
        expanded_cost = []
        for i in range(worker_count):
            for _ in range(supply[i]):
                expanded_cost.append([cost[i][j] for j in range(task_count)])
        if total > 10 or sum(demand) > 10:
            return None
        demand_list = []
        for j in range(task_count):
            for _ in range(demand[j]):
                demand_list.append(j)
        best = INF
        for ordering in set(permutations(demand_list)):
            total_cost = 0
            for worker_index, task_index in enumerate(ordering):
                total_cost += expanded_cost[worker_index][task_index]
            if total_cost < best:
                best = total_cost
        answers.append(str(best))
    return "\n".join(answers) + "\n"


def block(cases):
    lines = [str(len(cases))]
    for worker_count, task_count, supply, demand, cost in cases:
        lines.append(f"{worker_count} {task_count}")
        lines.append(" ".join(str(value) for value in supply))
        lines.append(" ".join(str(value) for value in demand))
        for row in cost:
            lines.append(" ".join(str(value) for value in row))
    return "\n".join(lines) + "\n"


def balanced_case(rng, worker_count, task_count, total, low_cost, high_cost):
    cuts = sorted(rng.sample(range(1, total), worker_count - 1)) if worker_count > 1 else []
    supply = [b - a for a, b in zip([0] + cuts, cuts + [total])]
    cuts = sorted(rng.sample(range(1, total), task_count - 1)) if task_count > 1 else []
    demand = [b - a for a, b in zip([0] + cuts, cuts + [total])]
    cost = [[rng.randint(low_cost, high_cost) for _ in range(task_count)] for _ in range(worker_count)]
    return (worker_count, task_count, supply, demand, cost)


def random_block(rng, count):
    cases = []
    for _ in range(max(1, count // 10)):
        worker_count = rng.randint(1, 6)
        task_count = rng.randint(1, 6)
        total = rng.randint(max(worker_count, task_count), 12)
        cases.append(balanced_case(rng, worker_count, task_count, total, 1, 100))
    return block(cases)


def exhaustive_blocks():
    cases = []
    for worker_count in range(1, 4):
        for task_count in range(1, 4):
            for supply in permutations(range(1, 4), worker_count):
                total = sum(supply)
                for demand in permutations(range(1, 4), task_count):
                    if sum(demand) != total:
                        continue
                    cost = [[(i + 1) * (j + 2) for j in range(task_count)] for i in range(worker_count)]
                    cases.append((worker_count, task_count, list(supply), list(demand), cost))
    for start in range(0, len(cases), 12):
        yield f"g{start:03d}", block(cases[start:start + 12])


SAMPLE_IN = "2\n3 4\n3 6 7\n2 5 1 8\n1 2 3 4\n8 7 6 5\n9 12 10 11\n4 4\n1 3 5 7\n2 4 2 8\n1 4 7 3\n4 7 5 3\n5 7 8 3\n5 3 6 8\n"
SAMPLE_OUT = "110\n54\n"
assert solve(SAMPLE_IN) == SAMPLE_OUT, f"got {solve(SAMPLE_IN)!r} expected {SAMPLE_OUT!r}"
assert solve("1\n1 1\n5\n5\n10\n") == "50\n"
assert solve("1\n2 2\n3 4\n2 5\n10 20\n30 40\n") == "200\n"
for _ in range(100):
    rng = random.Random(1000 + _)
    worker_count = rng.randint(1, 3)
    task_count = rng.randint(1, 3)
    total = rng.randint(max(worker_count, task_count), 8)
    case = balanced_case(rng, worker_count, task_count, total, 1, 100)
    fast = solve(block([case]))
    brute = brute_small([case])
    assert fast == brute, f"oracle mismatch {fast!r} {brute!r}"

MAX_INPUT = block([balanced_case(random.Random(500 + seed), 200, 200, 200, 1, 10000) for seed in range(10)])
MAX_OUTPUT = block([(1, 1, [1], [1], [[10000]])] * 10)
MAX_OUTPUT_EXPECTED = solve(MAX_OUTPUT)

suite = Suite("ASSIGN4", solve, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE_IN)
suite.add_many("02_tiny", [
    block([(1, 1, [1], [1], [[7]])]),
    block([(1, 2, [2], [1, 1], [[3, 4]])]),
    block([(2, 1, [1, 1], [2], [[5], [6]])]),
    block([(2, 2, [3, 4], [2, 5], [[10, 20], [30, 40]])]),
])
suite.add_many("03_boundary", [
    block([(1, 1, [30000], [30000], [[10000]])]),
    block([(1, 200, [200], [1] * 200, [[10000] * 200])]),
    block([(200, 1, [1] * 200, [200], [[10000]] * 200)]),
    block([(200, 200, [1] * 200, [1] * 200, [[rng.randint(1, 10000) for _ in range(200)] for _ in range(200)])]),
])
structured = [
    (3, 3, [1, 2, 3], [3, 2, 1], [[1, 1, 1], [1, 1, 1], [1, 1, 1]]),
    (3, 3, [1, 2, 3], [3, 2, 1], [[1, 2, 3], [2, 4, 6], [3, 6, 9]]),
    (3, 3, [2, 2, 2], [3, 2, 1], [[9, 8, 7], [6, 5, 4], [3, 2, 1]]),
    (4, 4, [1, 1, 1, 1], [1, 1, 1, 1], [[5, 9, 2, 7], [8, 3, 6, 1], [4, 7, 5, 2], [9, 9, 9, 9]]),
]
suite.add_many("04_structured", [block(structured), block(structured * 3), block(structured[::-1])])
big = [balanced_case(random.Random(seed), 200, 200, 200, 1, 10000) for seed in range(10)]
suite.add("05_adversarial", "truncation", block(big))
suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_cases", MAX_INPUT)
suite.add("09_max_output", "ten_cases", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    SAMPLE_IN.replace("\n", "\r\n"),
    "2\n\n3 4\n3 6 7\n2 5 1 8\n1 2 3 4\n8 7 6 5\n9 12 10 11\n\n4 4\n1 3 5 7\n2 4 2 8\n1 4 7 3\n4 7 5 3\n5 7 8 3\n5 3 6 8\n",
    "1\n  2   2\n 3 4\n2 5\n 10 20\n30 40 \n",
])
suite.add_many("11_state", [
    block([(2, 2, [1, 1], [1, 1], [[1, 2], [3, 4]])] * 10),
    block([(1, 1, [1], [1], [[index + 1]]) for index in range(10)]),
    block([(2, 2, [3, 4], [2, 5], [[10, 20], [30, 40]]), (1, 1, [1], [1], [[9]])] * 5),
])
suite.add_many("12_numeric", [
    block([(200, 200, [30000] * 200, [30000] * 200, [[10000] * 200 for _ in range(200)])]),
    block([(200, 200, [1] * 200, [1] * 200, [[9999 + (i + j) % 2 for j in range(200)] for i in range(200)])]),
    block([(2, 1, [15000, 15000], [30000], [[10000], [9999]])]),
])

long_run = [balanced_case(random.Random(900 + index), 120, 120, 120, 1, 10000) for index in range(5)]
suite.add("13_long_run", "five_cases", block(long_run))
extreme = [balanced_case(random.Random(700 + index), 200, 200, 200, 1, 10000) for index in range(2)]
suite.add("14_extreme", "combined_maximum", block(extreme))
suite.add("15_envelope", "no_final_newline", SAMPLE_IN.rstrip("\n"), raw=True)
suite.add("15_envelope", "tabs_crlf", SAMPLE_IN.replace("\n", "\r\n").replace(" ", "\t"), raw=True)
suite.add("15_envelope", "leading_spaces", " 1\n 1 1\n 30000\n 30000\n 10000\n")
suite.skip("16_recursion",
           "the flow solver is an iterative Dijkstra loop with no recursive structure")
suite.add("17_memory", "dense_costs", block([
    (200, 200, [15000] * 200, [15000] * 200,
     [[10000 - (i + j) % 100 for j in range(200)] for i in range(200)])]))
suite.add("18_precision", "maximum_total", block([
    (200, 200, [29999] * 200, [29999] * 200, [[9999] * 200 for _ in range(200)])]))
suite.skip("19_collision",
           "the flow graph is an adjacency list of vectors, not a hash container")
suite.add("20_heuristic_trap", "greedy_is_wrong", block([
    (2, 2, [1, 1], [1, 1], [[1, 2], [1, 100]])]))

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
