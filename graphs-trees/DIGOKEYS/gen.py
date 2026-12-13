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

SAMPLE = "2\n3\n1 2\n1 3\n4\n2 2 3\n1 1\n2 2 4\n"


def solve(n, adjacency):
    reverse = [[] for _ in range(n + 1)]
    for box in range(1, n):
        for target in adjacency[box]:
            reverse[target].append(box)
    distance = [-1] * (n + 1)
    distance[n] = 0
    pending = deque([n])
    while pending:
        current = pending.popleft()
        for source in reverse[current]:
            if distance[source] < 0:
                distance[source] = distance[current] + 1
                pending.append(source)
    if distance[1] < 0:
        return None
    path = [1]
    current = 1
    while distance[current] > 0:
        step = [target for target in sorted(adjacency[current])
                if distance[target] == distance[current] - 1]
        assert step, (n, adjacency, current)
        current = step[0]
        path.append(current)
    return path


def brute(n, adjacency):
    best = None
    stack = [(1, [1])]
    while stack:
        current, path = stack.pop()
        if current == n:
            candidate = tuple(path)
            if best is None or (len(candidate), candidate) < (len(best), best):
                best = candidate
            continue
        for target in adjacency[current]:
            if target not in path:
                stack.append((target, path + [target]))
    return None if best is None else list(best)


for trial in range(400):
    generator = random.Random(4100 + trial)
    count = generator.randint(2, 6)
    graph = [[] for _ in range(count + 1)]
    for box in range(1, count):
        size = generator.randint(1, min(3, count))
        graph[box] = [generator.randint(1, count) for _ in range(size)]
    assert solve(count, graph) == brute(count, graph), (count, graph)


def oracle(text):
    tokens = text.split()
    position = 0
    test_count = int(tokens[position])
    position += 1
    lines = []
    for _ in range(test_count):
        n = int(tokens[position])
        position += 1
        adjacency = [[] for _ in range(n + 1)]
        for box in range(1, n):
            size = int(tokens[position])
            position += 1
            adjacency[box] = [int(tokens[position + offset]) for offset in range(size)]
            position += size
        path = solve(n, adjacency)
        if path is None:
            lines.append("-1")
            lines.append("")
        else:
            lines.append(str(len(path) - 1))
            lines.append(" ".join(map(str, path[:-1])))
            lines.append("")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "2\n1 2\n\n2\n1 3\n\n"


def document(cases):
    parts = [f"{len(cases)}\n"]
    for n, adjacency in cases:
        parts.append(f"{n}\n")
        for box in range(1, n):
            parts.append(f"{len(adjacency[box])} " +
                         " ".join(map(str, adjacency[box])) + "\n")
    return "".join(parts)


def make_case(n, lists):
    adjacency = [[] for _ in range(n + 1)]
    for box, targets in enumerate(lists, start=1):
        adjacency[box] = list(targets)
    return (n, adjacency)


def chain(n):
    return make_case(n, [[box + 1] for box in range(1, n)])


def cheap_max_document(test_count, n, shift):
    parts = [f"{test_count}\n"]
    for test in range(test_count):
        parts.append(f"{n}\n")
        for box in range(1, n):
            targets = [((shift + test + box + offset) % 10) + 1 for offset in range(10)]
            parts.append("10 " + " ".join(map(str, targets)) + "\n")
    return "".join(parts)


MAX_INPUT = cheap_max_document(10, 100000, 0)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([chain(100000)] * 10)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
LONG_RUN = document([chain(n) for n in range(100000, 99995, -1)])
EXTREME = cheap_max_document(5, 100000, 3)

suite = Suite("DIGOKEYS", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([make_case(2, [[2]])]),
    document([make_case(2, [[1]])]),
    document([make_case(3, [[2], [3]])]),
    document([make_case(3, [[3], [1]])]),
    document([make_case(2, [[1, 2]])]),
    document([make_case(2, [[2]]), make_case(2, [[1]])]),
])
suite.add_many("03_boundary", [
    document([chain(100000)]),
    document([make_case(2, [[2] * 10])]),
    document([make_case(3, [[3], [3]])]),
    document([make_case(4, [[1, 2, 3, 4], [1], [1]])]),
])
suite.add_many("04_structured", [
    document([chain(100)]),
    document([make_case(100, [[min(100, box + 2), box + 1] for box in range(1, 100)])]),
    document([make_case(50, [[1] for _ in range(1, 50)])]),
    document([make_case(30, [[box + 1, box + 1] for box in range(1, 30)])]),
    document([make_case(40, [[box + 1, 1] for box in range(1, 40)])]),
])
suite.add_many("05_adversarial", [
    document([make_case(8, [[2, 3], [5], [4], [8], [5], [1], [1]])]),
    document([make_case(8, [[2, 5], [3], [4], [8], [8], [7], [8]])]),
    document([make_case(7, [[3], [1], [2, 6], [2], [3], [6]])]),
    document([make_case(20, [[box + 1, 1] for box in range(1, 20)])]),
    document([make_case(10, [[10, 9, 8, 7, 6, 5, 4, 3, 2, 1]] +
                        [[10] for _ in range(2, 10)])]),
])

suite.random_cases(lambda rng, count: document([
    make_case(size, [[rng.randint(1, size) for _ in range(rng.randint(1, 10))]
                     for _ in range(1, size)])
    for size in [rng.randint(2, 40) for _ in range(rng.randint(2, 6))]
]), seeds=32, per_seed=20)


def exhaustive_blocks():
    documents = [(2, [[], targets]) for targets in ([1], [2], [1, 2])]
    triples = [list(subset) for size in (1, 2, 3)
               for subset in itertools.combinations((1, 2, 3), size)]
    documents += [(3, [[], first, second]) for first in triples for second in triples]
    quads = [[1], [2], [4], [2, 3], [3, 4], [1, 4]]
    documents += [(4, [[], first, second, third])
                  for first in quads for second in quads for third in quads]
    for index in range(0, len(documents), 12):
        yield f"g{index:04d}", document(documents[index:index + 12])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_max_tests", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "ten_long_chains", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n 1  2 \n 1  3 \n",
    "1\t\n3\t\n1\t2\n1\t3\n",
])
suite.add_many("11_state", [
    document([make_case(4, [[2, 3], [4], [4]])] * 2),
    document([make_case(4, [[2, 3], [4], [4]]), make_case(4, [[4], [1], [1]])]),
    document([make_case(5, [[5], [1], [1], [1]]), make_case(5, [[2], [3], [4], [5]])]),
])
suite.add_many("12_numeric", [
    document([make_case(100000, [[100000]] + [[1] for _ in range(2, 100000)])]),
    document([make_case(100000, [[99999]] + [[100000] if box == 99999 else [1]
                                              for box in range(2, 100000)])]),
])
suite.add("13_long_run", "five_near_max_chains", LONG_RUN)
suite.add("14_extreme", "five_max_tests", EXTREME)
suite.add("15_envelope", "no_final_newline", "1\n3\n1 2\n1 3", raw=True)
suite.add("15_envelope", "tabs", "1\n3\n1\t2\n1\t3\n")
suite.add("15_envelope", "crlf", "1\r\n3\r\n1 2\r\n1 3\r\n")
suite.skip("16_recursion", "the box walk is iterative over an explicit queue")
suite.skip("17_memory", "two flat edge arrays hold the whole graph")
suite.skip("18_precision", "all values are small exact integers, never fractions")
suite.skip("19_collision", "boxes are indexed directly, no hashing is used")
suite.skip("20_heuristic_trap", "shortest paths are exact, greed only breaks ties")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
