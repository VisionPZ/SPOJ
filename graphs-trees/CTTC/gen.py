#!/usr/bin/env python3
import random
import sys
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "2\n3\n1 2 2 3 3 1\n6\n1 2 4 4 2 3 5 5 6 6 3 1\n"
SAMPLE_OUTPUT = (
    "Case 1:\n1 -> 2\n2 -> 0\n3 -> 0\n\n"
    "Case 2:\n1 -> 2\n2 -> 1\n3 -> 2\n4 -> 0\n5 -> 0\n6 -> 0\n\n"
)


def children_of(sequence, node_count):
    children = [0] * (node_count + 1)
    seen = [False] * (node_count + 1)
    stack = []
    for node in sequence:
        if not seen[node]:
            seen[node] = True
            if stack:
                children[stack[-1]] += 1
            stack.append(node)
        else:
            stack.pop()
    return children


def oracle(text):
    tokens = [int(token) for token in text.split()]
    position = 0
    case_count = tokens[position]
    position += 1
    lines = []
    for case_index in range(1, case_count + 1):
        node_count = tokens[position]
        position += 1
        sequence = tokens[position:position + 2 * node_count]
        position += 2 * node_count
        children = children_of(sequence, node_count)
        lines.append("Case %d:" % case_index)
        for node in range(1, node_count + 1):
            lines.append("%d -> %d" % (node, children[node]))
        lines.append("")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == SAMPLE_OUTPUT


def sequence_of(children, node=1):
    result = [node]
    for child in children[node]:
        result.extend(sequence_of(children, child))
    result.append(node)
    return result


def document(sequences):
    text = "%d\n" % len(sequences)
    for sequence in sequences:
        text += "%d\n" % (len(sequence) // 2)
        text += " ".join(str(node) for node in sequence) + "\n"
    return text


def tree_document(trees):
    return document([sequence_of(children) for children in trees])


def chain_tree(node_count, order=None):
    children = [[] for _ in range(node_count + 1)]
    if order is None:
        order = list(range(1, node_count + 1))
    for parent, child in zip(order, order[1:]):
        children[parent].append(child)
    return children


def star_tree(node_count, reverse=False):
    children = [[] for _ in range(node_count + 1)]
    labels = range(node_count, 1, -1) if reverse else range(2, node_count + 1)
    for node in labels:
        children[1].append(node)
    return children


def binary_tree(node_count):
    children = [[] for _ in range(node_count + 1)]
    for node in range(2, node_count + 1):
        children[node // 2].append(node)
    return children


def caterpillar_tree(node_count, spine):
    children = [[] for _ in range(node_count + 1)]
    for node in range(2, spine + 1):
        children[node - 1].append(node)
    for index, node in enumerate(range(spine + 1, node_count + 1)):
        children[1 + index % spine].append(node)
    return children


def broom_tree(node_count, depth):
    children = [[] for _ in range(node_count + 1)]
    current = 1
    for node in range(2, depth + 1):
        children[current].append(node)
        current = node
    for node in range(depth + 1, node_count + 1):
        children[current].append(node)
    return children


def random_tree(rng, node_count):
    children = [[] for _ in range(node_count + 1)]
    order = [1] + rng.sample(range(2, node_count + 1), node_count - 1)
    for index in range(1, node_count):
        parent = rng.choice(order[:index])
        children[parent].append(order[index])
    return children


def shuffled_chain(rng, node_count):
    order = [1] + rng.sample(range(2, node_count + 1), node_count - 1)
    return chain_tree(node_count, order)


generator = random.Random(20261214)
MAX_INPUT = tree_document([random_tree(generator, 100) for _ in range(20)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = tree_document([star_tree(100) for _ in range(20)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("CTTC", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    tree_document([chain_tree(1)]),
    tree_document([chain_tree(2)]),
    tree_document([chain_tree(3)]),
    tree_document([star_tree(3)]),
    document([[1, 1], [1, 2, 2, 1]]),
    document([[1, 2, 2, 3, 3, 1], [1, 1]]),
])
suite.add_many("03_boundary", [
    tree_document([chain_tree(100)]),
    tree_document([star_tree(100)]),
    tree_document([chain_tree(2)] * 20),
    document([[1, 1]] * 20),
    tree_document([random_tree(random.Random(1), 100)]),
])
suite.add_many("04_structured", [
    tree_document([binary_tree(100)]),
    tree_document([caterpillar_tree(100, 50)]),
    tree_document([caterpillar_tree(100, 2)]),
    tree_document([chain_tree(100, [1] + list(range(100, 1, -1)))]),
    tree_document([star_tree(100), chain_tree(100)]),
    tree_document([chain_tree(100), star_tree(100)]),
])
suite.add_many("05_adversarial", [
    tree_document([broom_tree(100, 50)]),
    tree_document([broom_tree(100, 90)]),
    document([[1, 2, 3, 3, 2, 4, 4, 1]]),
    document([[1, 2, 3, 4, 4, 3, 2, 5, 5, 1]]),
])
suite.random_cases(lambda rng, count: tree_document(
    [random_tree(rng, rng.randint(1, 100)) for _ in range(rng.randint(1, count))]),
    seeds=32, per_seed=20)


def increasing_trees(node_count):
    for choice in product(*[range(1, node) for node in range(2, node_count + 1)]):
        children = [[] for _ in range(node_count + 1)]
        for node, parent in zip(range(2, node_count + 1), choice):
            children[parent].append(node)
        yield children


def exhaustive_blocks():
    trees = []
    for node_count in range(2, 6):
        trees.extend(increasing_trees(node_count))
    for index in range(0, len(trees), 10):
        yield "g%03d" % index, tree_document(trees[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_full_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "twenty_stars", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n 1  2  2  3  3  1 \n",
    "1\r\n3\r\n1 2 2 3 3 1\r\n",
    "1\n3\n\t1\t2\t2\t3\t3\t1\n",
    "2\n1\n1 1\n\n1\n1 1\n",
])
suite.add_many("11_state", [
    tree_document([chain_tree(20), chain_tree(20), chain_tree(20)]),
    tree_document([chain_tree(20), star_tree(20)]),
    tree_document([star_tree(20), chain_tree(20)]),
])
suite.add_many("12_numeric", [
    tree_document([star_tree(100, reverse=True)]),
    tree_document([star_tree(100), chain_tree(100, [1] + list(range(100, 1, -1)))]),
])
suite.add("13_long_run", "twenty_binary", tree_document([binary_tree(100)] * 20))
suite.add("14_extreme", "alternating_max",
          tree_document([star_tree(100) if index % 2 == 0 else chain_tree(100)
                         for index in range(20)]))
suite.add("15_envelope", "no_final_newline", "1\n3\n1 2 2 3 3 1", raw=True)
suite.add("15_envelope", "tabs_and_crlf", "2\r\n3\r\n1\t2\t2\t3\t3\t1\r\n1\r\n1\t1\r\n")
suite.add("15_envelope", "trailing_spaces", "1 \n2 \n1 2 2 1   \n")
suite.add("16_recursion", "two_shuffled_chains",
          tree_document([shuffled_chain(random.Random(7), 100),
                         shuffled_chain(random.Random(8), 100)]))
suite.add("17_memory", "twenty_caterpillars",
          tree_document([caterpillar_tree(100, 25) for _ in range(20)]))
suite.skip("18_precision", "the answer is a small child count, exact in plain integers")
suite.skip("19_collision", "plain arrays and a stack are used, with no hashing at all")
suite.add_many("20_heuristic_trap", [
    document([[1, 2, 3, 3, 2, 4, 4, 1], [1, 2, 2, 3, 3, 1]]),
    document([[1, 2, 2, 3, 3, 4, 4, 1]]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
