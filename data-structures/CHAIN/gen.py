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

SAMPLE = "1\n100 7\n1 101 1\n2 1 2\n2 2 3\n2 3 3\n1 1 3\n2 3 1\n1 5 5\n"


def parse(text):
    tokens = text.split()
    position = 0
    block_count = int(tokens[position])
    position += 1
    blocks = []
    for _ in range(block_count):
        animal_count = int(tokens[position])
        piece_count = int(tokens[position + 1])
        position += 2
        pieces = []
        for _ in range(piece_count):
            pieces.append((int(tokens[position]), int(tokens[position + 1]),
                           int(tokens[position + 2])))
            position += 3
        blocks.append((animal_count, pieces))
    return blocks


def brute_count(animal_count, pieces):
    assignments = list(itertools.product(range(3), repeat=animal_count))
    false_count = 0
    for kind, first, second in pieces:
        if first > animal_count or second > animal_count:
            false_count += 1
            continue
        wanted = 0 if kind == 1 else 1
        kept = [assignment for assignment in assignments
                if (assignment[first - 1] - assignment[second - 1]) % 3 == wanted]
        if kept:
            assignments = kept
        else:
            false_count += 1
    return false_count


def dsu_count(animal_count, pieces):
    parent = list(range(animal_count + 1))
    size = [1] * (animal_count + 1)
    relation = [0] * (animal_count + 1)

    def find(node):
        path = []
        while parent[node] != node:
            path.append(node)
            node = parent[node]
        root = node
        running = 0
        for member in reversed(path):
            running = (relation[member] + running) % 3
            relation[member] = running
            parent[member] = root
        return root

    false_count = 0
    for kind, first, second in pieces:
        if first > animal_count or second > animal_count:
            false_count += 1
            continue
        first_root = find(first)
        second_root = find(second)
        first_relation = relation[first]
        second_relation = relation[second]
        if first_root == second_root:
            difference = (first_relation - second_relation) % 3
            wanted = 0 if kind == 1 else 1
            if difference != wanted:
                false_count += 1
            continue
        target = ((second_relation - first_relation) % 3 if kind == 1
                  else (second_relation + 1 - first_relation) % 3)
        if size[first_root] < size[second_root]:
            parent[first_root] = second_root
            relation[first_root] = target
            size[second_root] += size[first_root]
        else:
            parent[second_root] = first_root
            relation[second_root] = (3 - target) % 3
            size[first_root] += size[second_root]
    return false_count


def oracle(text):
    lines = []
    for animal_count, pieces in parse(text):
        if animal_count <= 5:
            lines.append(str(brute_count(animal_count, pieces)))
        else:
            lines.append(str(dsu_count(animal_count, pieces)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "3\n"

for animal_count in range(1, 5):
    for seed in range(40):
        generator = random.Random(seed * 131 + animal_count)
        pieces = [(generator.randint(1, 2), generator.randint(1, animal_count + 1),
                   generator.randint(1, animal_count + 1)) for _ in range(8)]
        assert brute_count(animal_count, pieces) == dsu_count(animal_count, pieces)


def document(blocks):
    text = f"{len(blocks)}\n"
    for animal_count, pieces in blocks:
        text += f"{animal_count} {len(pieces)}\n"
        text += "".join(f"{kind} {first} {second}\n" for kind, first, second in pieces)
    return text


def block(animal_count, pieces):
    return (animal_count, pieces)


def random_block(generator, count):
    blocks = []
    for _ in range(2):
        animal_count = generator.choice([3, 10, 50, 500, 5000])
        pieces = []
        for _ in range(count):
            kind = generator.randint(1, 2)
            first = generator.randint(1, animal_count + 2)
            second = generator.randint(1, animal_count + 2)
            pieces.append((kind, first, second))
        blocks.append(block(animal_count, pieces))
    return document(blocks)


MAX_BLOCK = [
    block(50000, [(1 if index % 3 else 2, (index * 7919) % 50000 + 1,
                   (index * 104729) % 50000 + 1) for index in range(100000)]),
]
MAX_INPUT = document(MAX_BLOCK)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

max_output_blocks = []
for index in range(120):
    max_output_blocks.append(block(10, [(1 if index % 2 else 2, index % 10 + 1,
                                         (index * 3) % 10 + 1)]))
MAX_OUTPUT = document(max_output_blocks)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("CHAIN", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([block(1, [])]),
    document([block(1, [(2, 1, 1)])]),
    document([block(1, [(1, 1, 1)])]),
    document([block(2, [(1, 1, 2), (2, 1, 2)])]),
    document([block(2, [(2, 1, 2), (2, 2, 1)])]),
])
suite.add_many("03_boundary", [
    document([block(50000, [(1, 50000, 50000)])]),
    document([block(50000, [(1, 50001, 1)])]),
    document([block(50000, [(2, 1, 50001)])]),
    document([block(1, [(1, 1, 2)])]),
    document([block(50000, [(2, 50000, 1), (1, 50000, 1)])]),
])
suite.add_many("04_structured", [
    document([block(6, [(1, 1, 2), (1, 2, 3), (1, 3, 4), (2, 1, 2)])]),
    document([block(6, [(2, 1, 2), (2, 2, 3), (2, 3, 1), (1, 1, 2)])]),
    document([block(5, [(1, index, index + 1) for index in range(1, 5)] * 2)]),
    document([block(4, [(2, 1, 2)] * 8)]),
    document([block(4, [(1, 1, 2), (2, 1, 2), (1, 2, 1), (2, 2, 1)] * 2)]),
])
suite.add_many("05_adversarial", [
    document([block(3, [(2, index, index % 3 + 1) for index in range(1, 4)] * 3)]),
    document([block(50000, [(2, index, index + 1) for index in range(1, 50000)])]),
    document([block(50000, [(1, 1, 2)] * 1000 + [(2, 2, 1)] * 1000)]),
    document([block(7, [(1, 1, 7), (1, 7, 1), (2, 7, 1), (2, 1, 7)] * 5)]),
])

suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    pieces = [(kind, first, second) for kind in (1, 2)
              for first in (1, 2) for second in (1, 2)]
    ordered = [piece for first in pieces for second in pieces
               for piece in (first, second)]
    for start in range(0, len(ordered), 20):
        yield f"g{start:03d}", document([block(2, ordered[start:start + 20])])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_thousand", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "many_blocks", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3  4 \n 1 1 2 \n 2 2 3 \n 1 1 3 \n 2 3 1 \n",
    "1\r\n3 4\r\n1 1 2\r\n2 2 3\r\n1 1 3\r\n2 3 1\r\n",
    "\n\n1\n\n3 4\n\n1 1 2\n2 2 3\n\n1 1 3\n2 3 1\n\n",
])
suite.add_many("11_state", [
    document([block(4, [(1, 1, 2), (2, 2, 3)])] * 2),
    document([block(4, [(1, 1, 2), (2, 2, 3)]), block(2, [(1, 1, 2)]),
              block(4, [(1, 1, 2), (2, 2, 3)])]),
    document([block(4, [(1, 1, 2)]), block(4, [(2, 1, 2)])]),
])
suite.add_many("12_numeric", [
    document([block(1, [(2, 1, 1), (1, 1, 1)])]),
    document([block(50000, [(2, 50000, 50000)])]),
    document([block(2, [(2, 2, 1), (1, 2, 1), (2, 1, 2)])]),
])
suite.add("13_long_run", "five_max_blocks",
          document([MAX_BLOCK[0]] * 5))
suite.add("14_extreme", "combined_maxima",
          document([
              block(50000, [(2, index, index + 1) for index in range(1, 50000)] +
                    [(1, 1, 50000)] + [(2, index, index + 1) for index in range(1, 50000)]),
              block(50000, [(1, 1, index) for index in range(1, 50001)] +
                    [(2, index, 1) for index in range(1, 50001)]),
          ]))
suite.add("15_envelope", "no_final_newline", "1\n3 2\n1 1 2\n2 2 3", raw=True)
suite.add("15_envelope", "tabs", "1\n3\t2\n1\t1\t2\n2\t2\t3\n")
suite.skip("16_recursion",
           "union by size keeps the parent tree logarithmic, so find recursion stays shallow")
suite.skip("17_memory",
           "the disjoint set stores three integer arrays for at most 50000 animals")
suite.skip("18_precision", "the answer is an exact integer count with no arithmetic rounding")
suite.skip("19_collision", "animals are indexed directly as union-find nodes, not hashed")
suite.skip("20_heuristic_trap",
           "union-find checks each piece exactly, so no greedy choice can be trapped")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
