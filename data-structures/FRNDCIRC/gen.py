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

SAMPLE = "1\n4\nLucy Patty\nPatty Alice\nAlice Mira\nTiffany Jayden\n"
SAMPLE_OUTPUT = "2\n3\n4\n2\n"


def find_root(parent, name):
    while parent[name] != name:
        parent[name] = parent[parent[name]]
        name = parent[name]
    return name


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        relation_count = int(tokens[position])
        position += 1
        parent = {}
        size = {}
        for _ in range(relation_count):
            first = tokens[position]
            second = tokens[position + 1]
            position += 2
            for name in (first, second):
                if name not in parent:
                    parent[name] = name
                    size[name] = 1
            first_root = find_root(parent, first)
            second_root = find_root(parent, second)
            if first_root != second_root:
                if size[first_root] < size[second_root]:
                    first_root, second_root = second_root, first_root
                parent[second_root] = first_root
                size[first_root] += size[second_root]
            lines.append(str(size[first_root]))
    return "".join(line + "\n" for line in lines)


def brute(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        relation_count = int(tokens[position])
        position += 1
        graph = {}
        for _ in range(relation_count):
            first = tokens[position]
            second = tokens[position + 1]
            position += 2
            graph.setdefault(first, set()).add(second)
            graph.setdefault(second, set()).add(first)
            seen = {first}
            pending = [first]
            while pending:
                node = pending.pop()
                for other in graph[node]:
                    if other not in seen:
                        seen.add(other)
                        pending.append(other)
            lines.append(str(len(seen)))
    return "".join(line + "\n" for line in lines)


def document(cases):
    parts = [f"{len(cases)}\n"]
    for relations in cases:
        parts.append(f"{len(relations)}\n")
        parts.extend(f"{first} {second}\n" for first, second in relations)
    return "".join(parts)


for trial in range(200):
    generator = random.Random(9000 + trial)
    cases = []
    for _ in range(generator.randint(1, 3)):
        pool = "ABCDE"[:generator.randint(2, 5)]
        relations = [(generator.choice(pool), generator.choice(pool))
                     for _ in range(generator.randint(0, 7))]
        cases.append(relations)
    text = document(cases)
    assert oracle(text) == brute(text), text

assert oracle(SAMPLE) == SAMPLE_OUTPUT


def make_pool(rng, count, length):
    alphabet = "abcdefghijklmnopqrstuvwxyz"
    seen = set()
    names = []
    while len(names) < count:
        candidate = "".join(rng.choice(alphabet) for _ in range(length))
        if candidate in seen:
            continue
        seen.add(candidate)
        names.append(candidate)
    return names


def relations_document(case_count, per_case, pool, rng):
    parts = [f"{case_count}\n"]
    for _ in range(case_count):
        parts.append(f"{per_case}\n")
        lines = []
        for _ in range(per_case):
            lines.append(f"{pool[rng.randrange(len(pool))]} {pool[rng.randrange(len(pool))]}\n")
        parts.append("".join(lines))
    return "".join(parts)


def chain_document(case_count, per_case, width=0):
    parts = [f"{case_count}\n"]
    for _ in range(case_count):
        parts.append(f"{per_case}\n")
        lines = []
        for index in range(1, per_case + 1):
            if width:
                lines.append(f"{index - 1:0{width}d} {index:0{width}d}\n")
            else:
                lines.append(f"{index - 1} {index}\n")
        parts.append("".join(lines))
    return "".join(parts)


generator = random.Random(20261212)
MAX_INPUT = relations_document(10, 100000, make_pool(generator, 400, 6), generator)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = chain_document(10, 100000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
LONG_RUN = relations_document(10, 100000, list("abcdefghijklmnopqrstuvwxyz"), generator)
LONG_RUN_EXPECTED = oracle(LONG_RUN)
EXTREME = relations_document(10, 100000, ["a", "b"], generator)
EXTREME_EXPECTED = oracle(EXTREME)
NUMERIC = chain_document(1, 100000, width=20)
NUMERIC_EXPECTED = oracle(NUMERIC)
COLLISION = relations_document(1, 50000, [
    "cluster" + f"{index:03d}" for index in range(200)
], generator)
COLLISION_EXPECTED = oracle(COLLISION)

suite = Suite("FRNDCIRC", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "1\n1\nA B\n",
    "1\n1\nA A\n",
    "1\n2\nA B\nA B\n",
    "1\n0\n",
])
suite.add_many("03_boundary", [
    document([[(f"n{index:02d}", f"n{index + 1:02d}") for index in range(1000)]]),
    document([[("A", "B")] for _ in range(10)]),
    document([[("a" * 20, "b" * 20)]]),
    document([[("Z", "Z"), ("Z", "Z")]]),
])
suite.add_many("04_structured", [
    document([[(f"p{index:03d}", f"p{index + 1:03d}") for index in range(500)]]),
    document([[(f"p{index:03d}", f"p{index - 1:03d}") for index in range(500, 0, -1)]]),
    document([[("same", "pair")] for _ in range(500)]),
    document([[("A", "B"), ("C", "D")] for _ in range(250)]),
    document([[("hub", f"leaf{index:03d}") for index in range(500)]]),
])
suite.add_many("05_adversarial", [
    document([[(f"c{index:05d}", f"c{index + 1:05d}") for index in range(20000)]
              + [("c00000", "c20000"), ("c20000", "c00000")]]),
    document([[("A", "B")] for _ in range(100000)]),
    document([[(f"x{index:04d}", f"x{index + 1:04d}") for index in range(0, 2000)]
              + [(f"y{index:04d}", f"y{index + 1:04d}") for index in range(0, 2000)]
              + [("x0000", "y2000")]]),
])
suite.random_cases(lambda rng, count: document([
    [(rng.choice("ABCDEFGH"), rng.choice("ABCDEFGH"))
     for _ in range(rng.randint(5, 60))]
    for _ in range(rng.randint(1, 3))
]), seeds=32, per_seed=20)


def exhaustive_blocks():
    pool = ["A", "B", "C"]
    sequences = []
    for first in pool:
        for second in pool:
            sequences.append([(first, second)])
            for third in pool:
                sequences.append([(first, second), (second, third)])
    for index in range(0, len(sequences), 10):
        yield f"g{index:03d}", document(sequences[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "ten_chains", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n A B \n B C \n C A \n",
    "1\r\n3\r\nA B\r\nB C\r\nC A\r\n",
    "1\t3\tA\tB\tB\tC\tC\tA\t",
    "1\n\n2\n\nA B\n\nB C\n\n",
])
suite.add_many("11_state", [
    document([[("A", "B"), ("B", "C")], [("A", "B"), ("B", "C")]]),
    document([[("A", "B")], [("B", "A")]]),
    document([[("A", "B"), ("B", "C")], [("A", "C")]]),
])
suite.add("12_numeric", "padded_chain", NUMERIC, expected=NUMERIC_EXPECTED)
suite.add("13_long_run", "ten_max_repeat", LONG_RUN, expected=LONG_RUN_EXPECTED)
suite.add("14_extreme", "ten_max_tiny_names", EXTREME, expected=EXTREME_EXPECTED)
suite.add("15_envelope", "no_final_newline", "1\n2\nA B\nB C", raw=True)
suite.add("15_envelope", "tabs", "1\n2\nA\tB\nB\tC\n")
suite.add("15_envelope", "crlf", "1\r\n2\r\nA B\r\nB C\r\n")
suite.add("15_envelope", "trailing_spaces", "1 \n2 \nA B \nB C \n")
suite.skip("16_recursion", "union-find is iterative and path compression bounds depth")
suite.skip("17_memory", "each test case holds at most 200001 nodes, a few megabytes")
suite.skip("18_precision", "only integer component sizes up to 200000 are counted")
suite.add("19_collision", "shared_prefix_names", COLLISION, expected=COLLISION_EXPECTED)
suite.skip("20_heuristic_trap", "union by size is exact, there is no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
