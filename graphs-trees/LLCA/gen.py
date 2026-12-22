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

CODE = "LLCA"
SAMPLE = "4\n3 42 7\n2 2 6\n2 1 105\n4 10 13\n"
MIN_BRANCHING = 2
MAX_BRANCHING = 100
MAX_VALUE = 2_000_000_000
MAX_CASES = 100
MAX_INPUT_BYTES = 2600
MAX_OUTPUT_BYTES = 1100


def parent_of(node, branching):
    if node <= 1:
        return 1
    return (node - 2) // branching + 1


def ancestor_set(node, branching):
    chain = set()
    while True:
        chain.add(node)
        if node == 1:
            return chain
        node = parent_of(node, branching)


def oracle(text):
    tokens = text.split()
    cursor = 0
    count = int(tokens[cursor]); cursor += 1
    answers = []
    for _ in range(count):
        branching = int(tokens[cursor])
        first = int(tokens[cursor + 1])
        second = int(tokens[cursor + 2])
        cursor += 3
        shared = ancestor_set(first, branching) & ancestor_set(second, branching)
        answers.append(str(max(shared)))
    return "\n".join(answers) + "\n"


def brute_parent_map(branching, limit):
    parent_map = {1: 1}
    order = [1]
    cursor = 0
    while cursor < len(order):
        node = order[cursor]; cursor += 1
        for _ in range(branching):
            child = len(order) + 1
            if child > limit:
                return parent_map
            parent_map[child] = node
            order.append(child)
    return parent_map


def brute_answer(first, second, parent_map):
    chain = set()
    node = first
    while True:
        chain.add(node)
        if node == 1:
            break
        node = parent_map[node]
    node = second
    while node not in chain:
        node = parent_map[node]
    return node


def block(triples):
    return str(len(triples)) + "\n" + "".join(
        f"{branching} {first} {second}\n"
        for branching, first, second in triples)


def random_block(rng, per_seed):
    triples = []
    for _ in range(per_seed):
        branching = rng.randint(MIN_BRANCHING, MAX_BRANCHING)
        first = rng.randint(1, MAX_VALUE)
        second = rng.randint(1, MAX_VALUE)
        triples.append((branching, first, second))
    return block(triples)


def exhaustive_blocks():
    triples = [(branching, first, second)
               for branching in (2, 3, 4)
               for first in range(1, 13)
               for second in range(1, 13)]
    for start in range(0, len(triples), MAX_CASES):
        yield f"c{start:04d}", block(triples[start:start + MAX_CASES])


assert oracle(SAMPLE) == "2\n1\n1\n3\n"
for branching in (2, 3, 5):
    parent_map = brute_parent_map(branching, 120)
    for first in range(1, 80):
        for second in range(1, 80):
            assert brute_answer(first, second, parent_map) == max(
                ancestor_set(first, branching) & ancestor_set(second, branching))

suite = Suite(CODE, oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES)

suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    block([(2, 1, 1)]),
    block([(2, 1, 2)]),
    block([(2, 2, 1)]),
    block([(100, 1, 1)]),
    block([(2, 2, 3)]),
])

suite.add_many("03_boundary", [
    block([(2, 1, MAX_VALUE)]),
    block([(MAX_BRANCHING, MAX_VALUE, 1)]),
    block([(MAX_BRANCHING, 1, MAX_VALUE)]),
    block([(2, MAX_VALUE, MAX_VALUE)]),
    block([(MAX_BRANCHING, MAX_VALUE, MAX_VALUE - 1)]),
    block([(2, MAX_VALUE - 1, MAX_VALUE)]),
])

suite.add_many("04_structured", [
    block([(2, 7, 7)] * MAX_CASES),
    block([(2, index + 1, index + 1) for index in range(MAX_CASES)]),
    block([(2, MAX_CASES - index, MAX_CASES - index) for index in range(MAX_CASES)]),
    block([(2 + index % 5, 1000 + index, 2000 - index) for index in range(MAX_CASES)]),
    block([(3, 9, 11), (3, 11, 9), (9, 3, 3), (11, 3, 9), (3, 3, 9)] * 20),
    block([(2, 1024 + index % 8, 1024 + index % 8) for index in range(MAX_CASES)]),
])

suite.add_many("05_adversarial", [
    block([(2, MAX_VALUE, MAX_VALUE - 1)] * MAX_CASES),
    block([(2, MAX_VALUE - index, MAX_VALUE - index - 1) for index in range(MAX_CASES)]),
    block([(2, 1, MAX_VALUE - index) for index in range(MAX_CASES)]),
    block([(2, MAX_VALUE - index, 1) for index in range(MAX_CASES)]),
])

suite.random_cases(random_block, seeds=32, per_seed=MAX_CASES)

suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "longest_lines",
          block([(MAX_BRANCHING, MAX_VALUE, MAX_VALUE)] * MAX_CASES))
suite.add("09_max_output", "widest_answers",
          block([(3, MAX_VALUE, MAX_VALUE)] * MAX_CASES))

suite.add_many("10_format", [
    " 4 \n 3 42 7 \n 2 2 6 \n 2 1 105 \n 4 10 13 \n",
    "4\n3\t42\t7\n2\t2\t6\n2\t1\t105\n4\t10\t13\n",
    "4\r\n3 42 7\r\n2 2 6\r\n2 1 105\r\n4 10 13\r\n",
    "\n\n4\n\n3 42 7\n\n2 2 6\n\n2 1 105\n\n4 10 13\n\n",
    "2\n3 42 7\n3 42 7\n",
])

suite.add_many("11_state", [
    block([(4, 12345, 67890)] * MAX_CASES),
    block([(4, 12345, 67890), (4, 67890, 12345)] * 50),
    block([(2 + index % 7, index * 37 + 1, index * 53 + 1) for index in range(MAX_CASES)]),
])

suite.add_many("12_numeric", [
    block([(2, MAX_VALUE, MAX_VALUE), (MAX_BRANCHING, MAX_VALUE, MAX_VALUE)]),
    block([(2, 1, MAX_VALUE), (MAX_BRANCHING, 1, MAX_VALUE), (2, MAX_VALUE, 1)]),
    block([(2, 2 ** 30, 2 ** 30 + 1), (2, 2 ** 30 - 1, 2 ** 30)]),
])

suite.add("13_long_run", "deepest_repeated",
          block([(2, MAX_VALUE, MAX_VALUE - 3)] * MAX_CASES))
suite.add("14_extreme", "combined_maxima",
          block([(2, MAX_VALUE, MAX_VALUE)] * MAX_CASES))

suite.add("15_envelope", "no_trailing_newline", "1\n2 5 9", raw=True)
suite.add("15_envelope", "leading_zeros", "1\n002 0005 0009\n", raw=True)
suite.add("15_envelope", "tabs", "1\n2\t5\t9\n", raw=True)
suite.add("15_envelope", "carriage_returns", "1\r\n2 5 9\r\n", raw=True)
suite.add("15_envelope", "trailing_spaces", "1  \n2 5 9   \n", raw=True)
suite.add("15_envelope", "blank_separators", "1\n\n\n2 5 9\n\n", raw=True)
suite.add("15_envelope", "huge_token",
          "1\n2 00000000000000000000000005 9\n", raw=True)

suite.skip("16_recursion",
           "with branching at least 2 the tree is at most 31 levels deep and the solution lifts nodes in a loop, so recursion depth is bounded")
suite.skip("17_memory",
           "the solution keeps one input buffer of a few kilobytes and an output buffer, with no large table to allocate")
suite.skip("18_precision",
           "the statement uses only integer node labels and the solution does exact integer division, with no floating point")
suite.skip("19_collision",
           "the solution uses no hash container, only scalar arithmetic on node labels, so there is no key set to collide")
suite.skip("20_heuristic_trap",
           "the common ancestor is unique and the lifting step is exact, so there is no greedy or approximate choice to trap")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
