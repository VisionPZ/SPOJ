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

SAMPLE = "3\n3 2\n1 2\n3 1\n3 1\n1 2\n3 2\n1 2\n2 1\n"


def parse(text):
    tokens = text.split()
    position = 0
    test_count = int(tokens[position])
    position += 1
    cases = []
    for _ in range(test_count):
        switch_count = int(tokens[position])
        hint_count = int(tokens[position + 1])
        position += 2
        edges = []
        for _ in range(hint_count):
            edges.append((int(tokens[position]), int(tokens[position + 1])))
            position += 2
        cases.append((switch_count, edges))
    return cases


def solve(switch_count, edges):
    dependents = [[] for _ in range(switch_count + 1)]
    indegree = [0] * (switch_count + 1)
    for before, after in edges:
        dependents[before].append(after)
        indegree[after] += 1
    available = [node for node in range(1, switch_count + 1) if indegree[node] == 0]
    order = []
    multiple = False
    while available:
        if len(available) > 1:
            multiple = True
        node = available.pop()
        order.append(node)
        for nxt in dependents[node]:
            indegree[nxt] -= 1
            if indegree[nxt] == 0:
                available.append(nxt)
    if len(order) < switch_count:
        return "recheck hints"
    if multiple:
        return "missing hints"
    return " ".join(map(str, order))


def brute(switch_count, edges):
    valid = []
    for permutation in itertools.permutations(range(1, switch_count + 1)):
        position = {node: index for index, node in enumerate(permutation)}
        if all(position[before] < position[after] for before, after in edges):
            valid.append(permutation)
            if len(valid) > 1:
                return "missing hints"
    if not valid:
        return "recheck hints"
    return " ".join(map(str, valid[0]))


def oracle(text):
    lines = [solve(switch_count, edges) for switch_count, edges in parse(text)]
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "3 1 2\nmissing hints\nrecheck hints\n"

for trial in range(300):
    generator = random.Random(9100 + trial)
    switch_count = generator.randint(1, 6)
    hint_count = generator.randint(0, 9) if switch_count > 1 else 0
    edges = []
    for _ in range(hint_count):
        before = generator.randint(1, switch_count)
        after = generator.randint(1, switch_count)
        while after == before:
            after = generator.randint(1, switch_count)
        edges.append((before, after))
    assert solve(switch_count, edges) == brute(switch_count, edges), (switch_count, edges)


def document(cases):
    text = f"{len(cases)}\n"
    for switch_count, edges in cases:
        text += f"{switch_count} {len(edges)}\n"
        text += "".join(f"{before} {after}\n" for before, after in edges)
    return text


def expected_of(cases):
    return "\n".join(solve(switch_count, edges) for switch_count, edges in cases) + "\n"


CHAIN = [(index, index + 1) for index in range(1, 10000)]
REVERSE_CHAIN = [(index + 1, index) for index in range(1, 10000)]

generator = random.Random(20261210)
MAX_INPUT_CASES = []
for _ in range(30):
    edges = []
    for _ in range(100000):
        before = generator.randint(1, 10000)
        after = generator.randint(1, 10000)
        while after == before:
            after = generator.randint(1, 10000)
        edges.append((before, after))
    MAX_INPUT_CASES.append((10000, edges))
MAX_INPUT = document(MAX_INPUT_CASES)
MAX_INPUT_EXPECTED = expected_of(MAX_INPUT_CASES)

MAX_OUTPUT_CASES = [(10000, CHAIN) for _ in range(30)]
MAX_OUTPUT = document(MAX_OUTPUT_CASES)
MAX_OUTPUT_EXPECTED = expected_of(MAX_OUTPUT_CASES)

suite = Suite("GCPC11C", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(2, [(1, 2)])]),
    document([(2, [(2, 1)])]),
    document([(2, [(1, 2), (2, 1)])]),
    document([(3, [(1, 2), (1, 3)])]),
])
suite.add_many("03_boundary", [
    document([(1, [])]),
    document([(10000, [])]),
    document([(10000, CHAIN)]),
    document([(10000, REVERSE_CHAIN)]),
])
suite.add_many("04_structured", [
    document([(10, [(index, index + 1) for index in range(1, 10)])]),
    document([(10, [(index + 1, index) for index in range(1, 10)])]),
    document([(10, [(1, index) for index in range(2, 11)])]),
    document([(3, [(1, 2), (1, 2), (2, 3)])]),
])
suite.add_many("05_adversarial", [
    document([(4, [(1, 2), (1, 3), (2, 4), (3, 4)])]),
    document([(4, [(1, 2), (2, 1)])]),
    document([(5, [(1, 2), (2, 1), (4, 5)])]),
    document([(2, [(1, 2), (1, 2), (2, 1)])]),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        switch_count = rng.randint(1, 8)
        hint_count = rng.randint(0, 12) if switch_count > 1 else 0
        edges = []
        for _ in range(hint_count):
            before = rng.randint(1, switch_count)
            after = rng.randint(1, switch_count)
            while after == before:
                after = rng.randint(1, switch_count)
            edges.append((before, after))
        cases.append((switch_count, edges))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    possible = [(before, after) for before in range(1, 4) for after in range(1, 4)
                if before != after]
    cases = []
    for chosen in range(1 << len(possible)):
        edges = [edge for index, edge in enumerate(possible) if (chosen >> index) & 1]
        cases.append((3, edges))
    for index in range(0, len(cases), 8):
        yield f"g{index:03d}", document(cases[index:index + 8])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thirty_full_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "thirty_chains", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3  2 \n 1  2 \n 3  1 \n",
    "1\r\n3 2\r\n1 2\r\n3 1\r\n",
])
suite.add_many("11_state", [
    document([(3, [(1, 2)]), (3, [(1, 2)])]),
    document([(3, [(1, 2)]), (2, [(2, 1)])]),
])
suite.add_many("12_numeric", [
    document([(10000, [(10000, 9999)])]),
    document([(10000, [(1, 10000), (10000, 1)])]),
])
suite.add("13_long_run", "duplicated_chain",
          document([(10000, CHAIN + CHAIN)]))
suite.add("14_extreme", "full_acyclic",
          document([(10000, [(index % 9999 + 1,
                               index % 9999 + 1 + 1 + (index // 9999) % (10000 - (index % 9999 + 1)))
                              for index in range(100000)])]))
suite.add("15_envelope", "no_final_newline", "1\n3 2\n1 2\n3 1", raw=True)
suite.add("15_envelope", "tabs", "1\n3\t2\n1\t2\n3\t1\n")
suite.add("16_recursion", "deep_chain",
          document([(10000, CHAIN), (2, [(1, 2)])]))
generator = random.Random(20261211)
dense_edges = []
while len(dense_edges) < 100000:
    source = generator.randint(1, 9999)
    target = generator.randint(2, 10000)
    if source != target:
        dense_edges.append((source, target))
suite.add("17_memory", "dense_layered", document([(10000, dense_edges)]))
suite.skip("18_precision", "only integer counters are used, so there is no rounding anywhere")
suite.skip("19_collision", "nodes are array indices, so no hashing or key clustering exists")
suite.add_many("20_heuristic_trap", [
    document([(5, [(1, 2), (2, 3), (2, 4), (3, 5), (4, 5)])]),
    document([(7, [(1, 2), (2, 3), (3, 4), (4, 5), (4, 6), (5, 7), (6, 7)])]),
    document([(4, [(1, 2), (2, 3), (3, 2), (4, 1)])]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
