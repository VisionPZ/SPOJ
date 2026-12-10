#!/usr/bin/env python3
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

SAMPLE = "2\n\n4\n2\n0 1\n1 2\n\n3\n0\n"


def parse(text):
    tokens = text.split()
    position = 1
    cases = []
    for _ in range(int(tokens[0])):
        peers = int(tokens[position])
        edges = int(tokens[position + 1])
        position += 2
        pairs = []
        for _ in range(edges):
            pairs.append((int(tokens[position]), int(tokens[position + 1])))
            position += 2
        cases.append((peers, pairs))
    return cases


def oracle(text):
    lines = []
    for peers, pairs in parse(text):
        parent = list(range(peers))

        def find(node):
            while parent[node] != node:
                parent[node] = parent[parent[node]]
                node = parent[node]
            return node

        components = peers
        for first, second in pairs:
            first_root = find(first)
            second_root = find(second)
            if first_root != second_root:
                parent[first_root] = second_root
                components -= 1
        lines.append(str(components))
    return "\n".join(lines) + "\n"


def brute(peers, pairs):
    adjacency = [set() for _ in range(peers)]
    for first, second in pairs:
        adjacency[first].add(second)
        adjacency[second].add(first)
    seen = [False] * peers
    components = 0
    for start in range(peers):
        if seen[start]:
            continue
        components += 1
        stack = [start]
        seen[start] = True
        while stack:
            node = stack.pop()
            for other in adjacency[node]:
                if not seen[other]:
                    seen[other] = True
                    stack.append(other)
    return components


assert oracle(SAMPLE) == "2\n3\n"

for trial in range(120):
    generator = random.Random(9900 + trial)
    peers = generator.randint(2, 12)
    edges = generator.randint(0, peers // 2)
    pairs = [(generator.randrange(peers), generator.randrange(peers)) for _ in range(edges)]
    text = f"1\n{peers} {edges}\n" + "".join(f"{a} {b}\n" for a, b in pairs)
    assert int(oracle(text)) == brute(peers, pairs), (peers, pairs)


def document(cases):
    text = f"{len(cases)}\n"
    for peers, pairs in cases:
        text += f"{peers}\n{len(pairs)}\n" + "".join(f"{a} {b}\n" for a, b in pairs)
    return text


def random_case(generator, limit):
    peers = generator.randint(2, limit)
    edges = generator.randint(0, peers // 2)
    return peers, [(generator.randrange(peers), generator.randrange(peers)) for _ in range(edges)]


generator = random.Random(20261210)
MAX_CASES = [random_case(generator, 100000) for _ in range(10)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(100000, [(index, index + 1) for index in range(0, 50000)])])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("CAM5", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(2, [])]),
    document([(2, [(0, 1)])]),
    document([(3, [(0, 1)])]),
    document([(3, [(0, 1), (1, 2)])]),
])
suite.add_many("03_boundary", [
    document([(100000, [])]),
    document([(100000, [(index, index + 1) for index in range(0, 99999)])]),
    document([(100000, [(0, 1)] * 50000)]),
])
suite.add_many("04_structured", [
    document([(10, [(index, (index + 1) % 10) for index in range(10)])]),
    document([(10, [(index, index + 5) for index in range(5)])]),
    document([(10, [(0, 5), (5, 0), (1, 6), (6, 1)])]),
])
suite.add_many("05_adversarial", [
    document([(5, [(0, 1), (2, 3), (1, 2)])]),
    document([(6, [(0, 1), (2, 3), (4, 5)])]),
    document([(5, [(0, 1), (0, 1), (0, 1)])]),
])

suite.random_cases(lambda rng, count: document([random_case(rng, 40) for _ in range(3)]),
                   seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [(3, [(0, 1)]), (3, [(1, 2)]), (3, [(0, 1), (1, 2)]), (3, [(0, 1), (0, 2)]),
             (4, [(0, 1), (2, 3)]), (4, [(0, 1), (1, 2), (2, 3)])]
    for start in range(0, len(cases), 3):
        yield f"g{start:03d}", document(cases[start:start + 3])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "one_max_case", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2 \n 1 \n 0  1 \n",
    "1\r\n2\r\n1\r\n0 1\r\n",
    "1\n5\n1\n0 1",
])
suite.add_many("11_state", [
    document([(4, [(0, 1)]), (4, [(0, 1)])]),
    document([(4, [(0, 1)]), (2, []), (4, [(0, 1)])]),
])
suite.add("12_numeric", "identity_edges",
          document([(5, [(0, 0), (1, 1), (2, 2)])]))
suite.add("13_long_run", "many_cases", document(MAX_CASES * 2))
suite.add("14_extreme", "combined_maxima",
          document([(100000, [(index % 1000, (index + 1) % 1000) for index in range(50000)])]))
suite.add("15_envelope", "no_final_newline", "1\n2\n0", raw=True)
suite.add("15_envelope", "tabs", "2\n2\t0\n4\t2\n0\t1\n1\t2\n")
suite.skip("16_recursion", "union-find is iterative with path halving")
suite.skip("17_memory", "parent and size arrays of a hundred thousand entries")
suite.skip("18_precision", "component counts are exact integers")
suite.skip("19_collision", "peers are indexed directly, never hashed")
suite.skip("20_heuristic_trap", "counting components is exact, with no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
