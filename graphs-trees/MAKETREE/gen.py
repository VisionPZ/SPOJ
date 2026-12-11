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

SAMPLE = "4 2\n1 3\n2 3 4\n"


def build(n, wishes):
    k = len(wishes) - 1
    adjacency = [[] for _ in range(n + 1)]
    indegree = [0] * (n + 1)
    for a in range(1, k + 1):
        for b in wishes[a]:
            adjacency[a].append(b)
            indegree[b] += 1
    ready = deque(v for v in range(1, n + 1) if indegree[v] == 0)
    order = []
    while ready:
        v = ready.popleft()
        order.append(v)
        for following in adjacency[v]:
            indegree[following] -= 1
            if indegree[following] == 0:
                ready.append(following)
    parent = [0] * (n + 1)
    for index in range(1, len(order)):
        parent[order[index]] = order[index - 1]
    position = {node: index for index, node in enumerate(order)}
    for a in range(1, k + 1):
        for b in wishes[a]:
            assert position[a] < position[b], (n, a, b)
    return parent


def oracle(text):
    tokens = text.split()
    position = 0
    n = int(tokens[position])
    k = int(tokens[position + 1])
    position += 2
    wishes = [[] for _ in range(k + 1)]
    for a in range(1, k + 1):
        w = int(tokens[position])
        position += 1
        wishes[a] = [int(tokens[position + offset]) for offset in range(w)]
        position += w
    parent = build(n, wishes)
    return "\n".join(str(parent[v]) for v in range(1, n + 1)) + "\n"


assert oracle(SAMPLE) == "0\n1\n2\n3\n"


def document(n, wishes):
    lines = [f"{n} {len(wishes) - 1}"]
    for a in range(1, len(wishes)):
        lines.append(f"{len(wishes[a])} " + " ".join(map(str, wishes[a])))
    return "\n".join(lines) + "\n"


def acyclic(n, wishes):
    k = len(wishes) - 1
    adjacency = [[] for _ in range(n + 1)]
    indegree = [0] * (n + 1)
    for a in range(1, k + 1):
        for b in wishes[a]:
            adjacency[a].append(b)
            indegree[b] += 1
    ready = deque(v for v in range(1, n + 1) if indegree[v] == 0)
    seen = 0
    while ready:
        v = ready.popleft()
        seen += 1
        for following in adjacency[v]:
            indegree[following] -= 1
            if indegree[following] == 0:
                ready.append(following)
    return seen == n


MAX_N = 100000
MAX_WISHES = [[]]
for a in range(1, MAX_N):
    MAX_WISHES.append([min(a + step, MAX_N) for step in range(1, 11)])
MAX_INPUT = document(MAX_N, MAX_WISHES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_WISHES = [[]]
for a in range(1, MAX_N):
    MAX_OUTPUT_WISHES.append([a + 1])
MAX_OUTPUT = document(MAX_N, MAX_OUTPUT_WISHES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("MAKETREE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(2, [[], [2]]),
    document(3, [[], [2, 3]]),
    document(2, [[], [2, 2]]),
    document(4, [[], [2, 2], [3], [4]]),
])
suite.add_many("03_boundary", [
    document(2, [[], [2, 2, 2]]),
    document(3, [[], [3], [3, 3]]),
    document(MAX_N, [[]] + [[min(index + 2, MAX_N)] for index in range(2, MAX_N + 1)]),
    document(MAX_N, [[], [MAX_N]]),
])
suite.add_many("04_structured", [
    document(5, [[], [2], [3], [4], [5]]),
    document(5, [[], [5], [4], [2], [1]]),
    document(6, [[], [3, 4], [4, 5], [5, 6]]),
])
suite.add_many("05_adversarial", [
    document(4, [[], [2, 3, 4], [3, 4], [4]]),
    document(4, [[], [3, 3], [3, 3], [4]]),
    document(5, [[], [5, 5, 5], [5]]),
])


def random_block(rng, count):
    n = rng.randint(5, 30)
    k = rng.randint(1, n - 1)
    hidden = list(range(1, n + 1))
    rng.shuffle(hidden)
    rank = {node: index for index, node in enumerate(hidden)}
    wishes = [[]]
    for a in range(1, k + 1):
        pool = [v for v in range(1, n + 1) if rank[v] > rank[a]]
        w = min(len(pool), rng.randint(1, 10))
        wishes.append(rng.sample(pool, w))
    return document(n, wishes)


suite.random_cases(random_block, seeds=32, per_seed=5)


def exhaustive_blocks():
    for first in range(1, 4):
        for second in range(1, 4):
            wishes = [[], [first], [second]]
            if acyclic(3, wishes):
                yield f"n3_{first}_{second}", document(3, wishes)
    for a in range(1, 5):
        for b in range(1, 5):
            for c in range(1, 5):
                wishes = [[], [a], [b], [c]]
                if acyclic(4, wishes):
                    yield f"n4_{a}_{b}_{c}", document(4, wishes)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_wishes", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "widest_parents", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 4 2 \n 1 3 \n 2 3 4 \n",
    "4 2\r\n1 3\r\n2 3 4\r\n",
    "\n4 2\n\n1 3\n\n2 3 4\n\n",
])
suite.add_many("11_state", [
    document(4, [[], [3], [3]]),
    document(4, [[], [3, 3], [4], [4]]),
])
suite.add("12_numeric", "max_identifier",
         document(MAX_N, [[], [MAX_N], [MAX_N - 1], [MAX_N]]))
suite.add("13_long_run", "long_chain",
         document(1000, [[]] + [[index + 1] for index in range(1, 1000)]))
suite.add("14_extreme", "combined_maxima",
         document(MAX_N, [[]] + [[min(2 * a, MAX_N)] for a in range(1, MAX_N)]))
suite.add("15_envelope", "no_final_newline", "4 2\n1 3\n2 3 4", raw=True)
suite.add("15_envelope", "tabs", "4 2\n1\t3\n2\t3\t4\n")
suite.skip("16_recursion", "Kahn's algorithm runs from an explicit queue, no recursion")
suite.skip("17_memory", "adjacency lists hold at most ten edges per successful student")
suite.skip("18_precision", "the answer is integer node labels, with no arithmetic")
suite.skip("19_collision", "no hashing or keyed container is used in the ordering")
suite.add("20_heuristic_trap", "shared_subordinate",
         document(3, [[], [2, 3], [3]]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
