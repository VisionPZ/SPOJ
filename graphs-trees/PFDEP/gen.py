#!/usr/bin/env python3
import itertools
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

SAMPLE = "5 4\n3 2 1 5\n2 2 5 3\n4 1 3\n5 1 1\n"


def parse(text):
    tokens = text.split()
    task_count, rule_count = int(tokens[0]), int(tokens[1])
    position = 2
    edges = []
    for _ in range(rule_count):
        target = int(tokens[position])
        count = int(tokens[position + 1])
        position += 2
        for _ in range(count):
            edges.append((int(tokens[position]), target))
            position += 1
    return task_count, edges


def kahn(task_count, edges):
    dependents = [[] for _ in range(task_count + 1)]
    indegree = [0] * (task_count + 1)
    for source, target in edges:
        dependents[source].append(target)
        indegree[target] += 1
    available = sorted(task for task in range(1, task_count + 1) if indegree[task] == 0)
    order = []
    while available:
        task = available.pop(0)
        order.append(task)
        for next_task in dependents[task]:
            indegree[next_task] -= 1
            if indegree[next_task] == 0:
                available.append(next_task)
                available.sort()
    return order


def exhaustive_order(task_count, edges):
    required = set()
    for source, target in edges:
        required.add((source, target))
    for permutation in itertools.permutations(range(1, task_count + 1)):
        position = {task: index for index, task in enumerate(permutation)}
        if all(position[source] < position[target] for source, target in required):
            return list(permutation)
    return None


def oracle(text):
    task_count, edges = parse(text)
    return " ".join(map(str, kahn(task_count, edges))) + "\n"


assert oracle(SAMPLE) == "1 5 3 2 4\n"

for trial in range(150):
    generator = random.Random(4200 + trial)
    task_count = generator.randint(1, 7)
    edges = []
    for target in range(1, task_count + 1):
        for source in range(1, target):
            if generator.random() < 0.3:
                edges.append((source, target))
    generator.shuffle(edges)
    assert kahn(task_count, edges) == exhaustive_order(task_count, edges), (task_count, edges)


def document(task_count, edges):
    by_target = {}
    for source, target in edges:
        by_target.setdefault(target, []).append(source)
    text = f"{task_count} {len(by_target)}\n"
    for target in sorted(by_target):
        sources = by_target[target]
        text += f"{target} {len(sources)} " + " ".join(map(str, sources)) + "\n"
    return text


generator = random.Random(20261210)
MAX_TASKS = 100
MAX_EDGES = []
for target in range(2, MAX_TASKS + 1):
    for source in range(1, target):
        if generator.random() < 0.05:
            MAX_EDGES.append((source, target))
MAX_INPUT = document(MAX_TASKS, MAX_EDGES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
CHAIN_EDGES = [(index - 1, index) for index in range(2, MAX_TASKS + 1)]
MAX_OUTPUT = document(MAX_TASKS, [(index, index + 2) for index in range(1, 99)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("PFDEP", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(1, []),
    document(2, [(1, 2)]),
    document(2, [(2, 1)]),
    document(3, [(1, 3), (2, 3)]),
])
suite.add_many("03_boundary", [
    document(100, [(index - 1, index) for index in range(2, 101)]),
    document(100, []),
    document(100, [(index, 100) for index in range(1, 100)]),
])
suite.add_many("04_structured", [
    document(10, [(index, index + 1) for index in range(1, 10)]),
    document(10, [(index + 1, index) for index in range(1, 10)]),
    document(10, [(1, index) for index in range(2, 11)]),
])
suite.add_many("05_adversarial", [
    document(4, [(1, 3), (2, 4)]),
    document(4, [(2, 3), (1, 4)]),
    document(5, [(1, 2), (1, 3), (2, 4), (3, 4)]),
])


def random_block(rng, count):
    task_count = rng.randint(5, 15)
    edges = []
    for target in range(1, task_count + 1):
        for source in range(1, target):
            if rng.random() < 0.3:
                edges.append((source, target))
    rng.shuffle(edges)
    return document(task_count, edges)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for task_count in (2, 3, 4):
        possible = [(source, target) for target in range(1, task_count + 1)
                    for source in range(1, target)]
        for chosen in range(0, 1 << len(possible), 2):
            edges = [edge for index, edge in enumerate(possible) if (chosen >> index) & 1]
            cases.append((task_count, edges))
            if len(cases) >= 40:
                break
    for index in range(0, len(cases), 5):
        yield f"g{index:03d}", "".join(document(*case) for case in cases[index:index + 1])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_tasks", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "chain", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3  1 \n 2  1  1 \n",
    "3 1\r\n2 1 1\r\n",
])
suite.add_many("11_state", [
    document(3, [(1, 2)]),
    document(3, [(1, 2), (2, 3)]),
])
suite.add("12_numeric", "maximum_tasks", document(100, [(index, index + 1) for index in range(2, 100)]))
suite.add("13_long_run", "complete_dag", document(100, [(source, target) for target in range(2, 101) for source in range(1, target)]))
suite.add("14_extreme", "combined_maxima", document(100, [(index, 99) for index in range(1, 99)] + [(99, 100)]))
suite.add("15_envelope", "no_final_newline", "2 1\n2 1 1", raw=True)
suite.add("15_envelope", "tabs", "2\t1\n2\t1\t1\n")
suite.skip("16_recursion", "Kahn processing is iterative")
suite.skip("17_memory", "adjacency of a hundred tasks")
suite.skip("18_precision", "task numbers are exact integers")
suite.skip("19_collision", "tasks index arrays directly")
suite.skip("20_heuristic_trap", "the smallest-available rule is the required tie-break")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
