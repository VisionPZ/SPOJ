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

BRUTE_LIMIT = 60

SAMPLE = """\
2
3 1
0 1
1 2
4 1
0 1
1 2
2 3
"""


def build_adjacency(town_count, edges):
    adjacency = [[] for _ in range(town_count)]
    for first, second in edges:
        adjacency[first].append(second)
        adjacency[second].append(first)
    return adjacency


def brute_answer(town_count, limit, adjacency):
    best_cost = None
    for start in range(town_count):
        stack = [(start, (start,))]
        while stack:
            current, path = stack.pop()
            distance = [-1] * town_count
            queue = deque(path)
            for node in path:
                distance[node] = 0
            while queue:
                node = queue.popleft()
                for neighbor in adjacency[node]:
                    if distance[neighbor] < 0:
                        distance[neighbor] = distance[node] + 1
                        queue.append(neighbor)
            cost = sum(distance)
            if best_cost is None or cost < best_cost:
                best_cost = cost
            if len(path) - 1 < limit:
                for neighbor in adjacency[current]:
                    if neighbor not in path:
                        stack.append((neighbor, path + (neighbor,)))
    return best_cost


def path_answer(town_count, limit):
    length = min(limit, town_count - 1)
    middle = (town_count - 1 - length) // 2
    low = max(0, middle - 2)
    high = min(town_count - 1 - length, middle + 2)
    best_cost = None
    for left in range(low, high + 1):
        right = left + length
        cost = left * (left + 1) // 2
        cost += (town_count - 1 - right) * (town_count - right) // 2
        if best_cost is None or cost < best_cost:
            best_cost = cost
    return best_cost


def star_answer(town_count, limit):
    if town_count == 1:
        return 0
    leaves = town_count - 1
    if limit == 1:
        return max(0, leaves - 1)
    return max(0, leaves - 2)


def is_path_tree(town_count, adjacency):
    return all(len(neighbors) <= 2 for neighbors in adjacency)


def is_star_tree(town_count, adjacency):
    return any(len(neighbors) == town_count - 1 for neighbors in adjacency)


def case_answer(town_count, limit, edges):
    adjacency = build_adjacency(town_count, edges)
    if is_path_tree(town_count, adjacency):
        return path_answer(town_count, limit)
    if is_star_tree(town_count, adjacency):
        return star_answer(town_count, limit)
    if town_count > BRUTE_LIMIT:
        raise ValueError(f"no independent oracle for a {town_count}-town tree")
    return brute_answer(town_count, limit, adjacency)


def oracle(text):
    tokens = [int(token) for token in text.split()]
    cursor = 0
    case_count = tokens[cursor]
    cursor += 1
    answers = []
    for _ in range(case_count):
        town_count = tokens[cursor]
        limit = tokens[cursor + 1]
        cursor += 2
        edges = []
        for _ in range(town_count - 1):
            edges.append((tokens[cursor], tokens[cursor + 1]))
            cursor += 2
        answers.append(str(case_answer(town_count, limit, edges)))
    return "\n".join(answers) + "\n"


def path_edges(town_count):
    return [(index - 1, index) for index in range(1, town_count)]


def star_edges(town_count):
    return [(0, index) for index in range(1, town_count)]


def random_tree(town_count, rng):
    return [(rng.randrange(index), index) for index in range(1, town_count)]


def heap_tree(town_count):
    return [((index - 1) // 2, index) for index in range(1, town_count)]


def caterpillar_tree(town_count):
    spine = town_count // 2
    edges = [(index - 1, index) for index in range(1, spine)]
    for index in range(spine, town_count):
        edges.append(((index - spine) % spine, index))
    return edges


def double_star_tree(town_count):
    edges = [(0, 1)]
    for index in range(2, town_count):
        edges.append((index % 2, index))
    return edges


def broom_tree(town_count):
    arm = town_count // 2
    edges = [(index - 1, index) for index in range(1, arm)]
    for index in range(arm, town_count):
        edges.append((0, index))
    return edges


def make_block(cases):
    lines = [str(len(cases))]
    for town_count, limit, edges in cases:
        lines.append(f"{town_count} {limit}")
        lines.extend(f"{first} {second}" for first, second in edges)
    return "\n".join(lines) + "\n"


def prufer_edges(sequence, town_count):
    degree = [1] * town_count
    for value in sequence:
        degree[value] += 1
    leaves = [node for node in range(town_count) if degree[node] == 1]
    leaves.sort()
    edges = []
    for value in sequence:
        leaf = leaves.pop(0)
        edges.append((leaf, value))
        degree[leaf] -= 1
        degree[value] -= 1
        if degree[value] == 1:
            leaves.append(value)
            leaves.sort()
    edges.append((leaves[0], leaves[1]))
    return edges


def exhaustive_blocks():
    groups = []
    for town_count in (4, 5):
        for sequence in itertools.product(range(town_count), repeat=town_count - 2):
            edges = prufer_edges(sequence, town_count)
            for limit in (1, 2, 3):
                groups.append((town_count, limit, edges))
    for start in range(0, len(groups), 30):
        chunk = groups[start:start + 30]
        label = f"t{start // 30:02d}"
        yield label, make_block(chunk)


def random_block(rng, case_count):
    cases = []
    for _ in range(case_count):
        town_count = rng.randint(2, 12)
        limit = rng.randint(1, 14)
        cases.append((town_count, limit, random_tree(town_count, rng)))
    return make_block(cases)


assert oracle(SAMPLE) == "1\n2\n"
assert path_answer(4, 1) == 2
assert star_answer(6, 1) == 4
assert brute_answer(3, 1, build_adjacency(3, [(0, 1), (1, 2)])) == 1

suite = Suite("HHAND", oracle, ROOT, level=2,
              max_input_bytes=3000000, max_output_bytes=270)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    make_block([(1, 1, [])]),
    make_block([(1, 100, [])]),
    make_block([(2, 1, [(0, 1)]), (2, 100, [(0, 1)])]),
    make_block([(3, 1, [(0, 1), (1, 2)]), (3, 2, [(0, 1), (1, 2)])]),
    make_block([(3, 1, [(0, 1), (0, 2)]), (3, 100, [(0, 1), (0, 2)])]),
    make_block([(4, 1, [(0, 1), (0, 2), (0, 3)]), (4, 3, [(0, 1), (0, 2), (0, 3)])]),
    make_block([(4, 100, [(0, 1), (1, 2), (2, 3)]), (5, 1, [(0, 1), (1, 2), (2, 3), (3, 4)])]),
])

suite.add_many("03_boundary", [
    make_block([(10000, 4, path_edges(10000))]),
    make_block([(10000, 100, path_edges(10000))]),
    make_block([(10000, 99, path_edges(10000))]),
    make_block([(10000, 1, star_edges(10000)), (10000, 100, star_edges(10000))]),
    make_block([(2, 100, [(0, 1)]), (1, 100, []), (2, 1, [(1, 0)])]),
])

suite.add_many("04_structured", [
    make_block([(45, 6, path_edges(45))]),
    make_block([(45, 6, list(reversed(path_edges(45))))]),
    make_block([(45, 2, star_edges(45)), (45, 100, star_edges(45))]),
    make_block([(45, 3, double_star_tree(45))]),
    make_block([(45, 4, caterpillar_tree(45))]),
    make_block([(45, 3, heap_tree(45))]),
    make_block([(45, 5, broom_tree(45))]),
    make_block([(44, 2, heap_tree(44)), (44, 7, caterpillar_tree(44))]),
])

counterexample = [
    (0, 1), (0, 2), (0, 3), (3, 4), (2, 5), (0, 6), (2, 7), (7, 8),
    (1, 9), (2, 10), (5, 11), (9, 12), (0, 13), (5, 14), (4, 15),
    (0, 16), (3, 17), (1, 18), (6, 19), (18, 20), (15, 21), (18, 22),
    (18, 23), (6, 24), (8, 25), (24, 26), (8, 27), (13, 28),
]
suite.add_many("05_adversarial", [
    make_block([(10000, 99, path_edges(10000))] * 30),
    make_block([(10000, 99, star_edges(10000))]),
    make_block([(29, 8, counterexample)]),
    make_block([(29, 100, counterexample)]),
    make_block([(10000, 50, path_edges(10000))]),
    make_block([(9999, 100, path_edges(9999))]),
])

suite.random_cases(random_block, seeds=32, per_seed=25)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "path", make_block([(10000, 100, path_edges(10000))] * 30))
suite.add("09_max_output", "path", make_block([(10000, 1, path_edges(10000))] * 30))

suite.add_many("10_format", [
    SAMPLE.replace("\n", "\r\n"),
    make_block([(4, 2, path_edges(4)), (3, 1, star_edges(3))]).replace("\n", "\r\n"),
    "2\n3    1\n0  1\n1\t2\n4 1\n0   1\n1 2\n2    3\n",
    make_block([(5, 2, path_edges(5)), (6, 3, star_edges(6))]).rstrip("\n"),
    "\n2\n\n3 1\n0 1\n1 2\n\n4 1\n0 1\n1 2\n2 3\n",
])

suite.add_many("11_state", [
    make_block([(8, 3, heap_tree(8))] * 30),
    make_block([(9, 2, path_edges(9)), (9, 2, star_edges(9))] * 15),
    make_block([(9999, 100, path_edges(9999)), (8, 3, heap_tree(8)), (9999, 100, path_edges(9999))]),
    make_block([(10, 1, heap_tree(10))] * 10 + [(10, 5, heap_tree(10))] * 10 + [(10, 9, heap_tree(10))] * 10),
])

suite.add_many("12_numeric", [
    make_block([(10000, 1, path_edges(10000))]),
    make_block([(10000, 2, path_edges(10000))]),
    make_block([(10000, 3, path_edges(10000))]),
    make_block([(10000, 1, star_edges(10000)), (10000, 2, star_edges(10000))]),
    make_block([(10000, 100, path_edges(10000)), (9998, 100, path_edges(9998))]),
])

suite.add("13_long_run", "path_budget_97",
          make_block([(10000, 97, path_edges(10000))] * 30))
suite.add("14_extreme", "path_budget_98",
          make_block([(10000, 98, path_edges(10000))] * 30))
suite.add("15_envelope", "no_newline", make_block([(4, 2, path_edges(4))]).rstrip("\n"), raw=True)
suite.add("15_envelope", "leading_zeros", "1\n0004 0002\n0 1\n1 2\n2 3\n", raw=True)
suite.add("15_envelope", "crlf", "1\r\n4 2\r\n0 1\r\n1 2\r\n2 3\r\n", raw=True)
suite.add("15_envelope", "tabs", "1\n4\t2\n0\t1\n1\t2\n2\t3\n", raw=True)
suite.add("17_memory", "star_budget_100",
          make_block([(10000, 100, star_edges(10000))]))
trap_permutation = [17, 3, 11, 0, 25, 8, 20, 1, 14, 6, 23, 9, 2, 28, 16, 4,
                    12, 27, 5, 19, 7, 24, 10, 21, 13, 26, 15, 22, 18]
trap_edges = [(trap_permutation[first], trap_permutation[second])
              for first, second in counterexample]
suite.add("20_heuristic_trap", "relabelled_counterexample",
          make_block([(29, 8, trap_edges)]))
suite.skip("16_recursion", "The tree is processed through explicit breadth-first and reverse order arrays, never recursively.")
suite.skip("18_precision", "Every distance and answer is an integer count of roads; the statement has no floating-point values.")
suite.skip("19_collision", "The solution stores trees in flat edge arrays and never builds a hash table.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
