#!/usr/bin/env python3
import heapq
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

MAX_INPUT_BYTES = 2 * 1024 * 1024
MAX_OUTPUT_BYTES = 4000


def lis_length(sequence):
    tails = []
    for value in sequence:
        low, high = 0, len(tails)
        while low < high:
            middle = (low + high) // 2
            if tails[middle] < value:
                low = middle + 1
            else:
                high = middle
        if low == len(tails):
            tails.append(value)
        else:
            tails[low] = value
    return len(tails)


def parse_input(text):
    tokens = [int(token) for token in text.split()]
    cursor = 0
    case_count = tokens[cursor]
    cursor += 1
    cases = []
    for _ in range(case_count):
        vertex_count = tokens[cursor]
        cursor += 1
        edges = []
        for _ in range(vertex_count - 1):
            first = tokens[cursor] - 1
            second = tokens[cursor + 1] - 1
            cursor += 2
            edges.append((first, second))
        cases.append((vertex_count, edges))
    return cases


def oracle(text):
    answers = []
    for vertex_count, edges in parse_input(text):
        graph = [[] for _ in range(vertex_count)]
        for first, second in edges:
            graph[first].append(second)
            graph[second].append(first)
        best = 1
        for start in range(vertex_count):
            labels = [start + 1]
            ending = [1]
            frames = [(start, -1, 0)]
            while frames:
                node, previous, cursor = frames[-1]
                if cursor >= len(graph[node]):
                    frames.pop()
                    labels.pop()
                    ending.pop()
                    continue
                frames[-1] = (node, previous, cursor + 1)
                neighbor = graph[node][cursor]
                if neighbor == previous:
                    continue
                value = neighbor + 1
                longest = 1
                for position in range(len(labels)):
                    if labels[position] < value and ending[position] + 1 > longest:
                        longest = ending[position] + 1
                labels.append(value)
                ending.append(longest)
                if longest > best:
                    best = longest
                frames.append((neighbor, node, 0))
        answers.append(str(best))
    return "\n".join(answers) + "\n"


SAMPLE = """2
12
3 1
1 4
4 12
12 8
4 5
5 11
5 6
5 2
3 9
9 10
9 7
12
1 8
8 6
8 3
3 12
3 10
3 5
5 4
5 2
1 9
9 11
9 7
"""


def chain_text(order):
    return (str(1) + "\n" + str(len(order)) + "\n"
            + "".join(f"{order[index]} {order[index + 1]}\n"
                      for index in range(len(order) - 1)))


def chain_answer(order):
    return max(lis_length(order), lis_length(order[::-1]))


def star_text(vertex_count, center):
    edges = [(center, vertex) for vertex in range(1, vertex_count + 1) if vertex != center]
    return (str(1) + "\n" + str(vertex_count) + "\n"
            + "".join(f"{first} {second}\n" for first, second in edges))


def star_answer(vertex_count, center):
    if vertex_count == 1:
        return 1
    if vertex_count == 2:
        return 2
    has_smaller = center > 1
    has_larger = center < vertex_count
    return 3 if has_smaller and has_larger else 2


def tree_text(vertex_count, edges):
    return (str(1) + "\n" + str(vertex_count) + "\n"
            + "".join(f"{first} {second}\n" for first, second in edges))


def many_cases_text(cases):
    return (str(len(cases)) + "\n"
            + "".join(str(vertex_count) + "\n"
                      + "".join(f"{first} {second}\n" for first, second in edges)
                      for vertex_count, edges in cases))


def prufer_tree(sequence, vertex_count):
    degree = [1] * (vertex_count + 1)
    for value in sequence:
        degree[value] += 1
    leaves = [vertex for vertex in range(1, vertex_count + 1) if degree[vertex] == 1]
    heapq.heapify(leaves)
    edges = []
    for value in sequence:
        leaf = heapq.heappop(leaves)
        edges.append((leaf, value))
        degree[value] -= 1
        if degree[value] == 1:
            heapq.heappush(leaves, value)
    first = heapq.heappop(leaves)
    second = heapq.heappop(leaves)
    edges.append((first, second))
    return edges


def all_trees(vertex_count):
    from itertools import product
    if vertex_count == 2:
        return [[]]
    return [list(sequence) for sequence in product(range(1, vertex_count + 1), repeat=vertex_count - 2)]


def random_tree(rng, vertex_count):
    return [(vertex, rng.randint(1, vertex - 1)) for vertex in range(2, vertex_count + 1)]


def random_block(rng, count):
    cases = []
    for _ in range(count):
        vertex_count = rng.randint(1, 14)
        if vertex_count == 1:
            cases.append((1, []))
            continue
        kind = rng.random()
        if kind < 0.55:
            cases.append((vertex_count, random_tree(rng, vertex_count)))
        elif kind < 0.75:
            order = list(range(1, vertex_count + 1))
            rng.shuffle(order)
            cases.append((vertex_count, [(order[index], order[index + 1])
                                         for index in range(vertex_count - 1)]))
        else:
            center = rng.randint(1, vertex_count)
            cases.append((vertex_count, [(center, vertex)
                                         for vertex in range(1, vertex_count + 1)
                                         if vertex != center]))
    return many_cases_text(cases)


def exhaustive_blocks():
    cases = []
    for vertex_count in range(2, 6):
        for sequence in all_trees(vertex_count):
            cases.append((vertex_count, prufer_tree(sequence, vertex_count)))
    yield ("all_labeled_trees_upto5", many_cases_text(cases))


assert oracle(SAMPLE) == "4\n5\n"
assert oracle("1\n1\n") == "1\n"
assert oracle("1\n2\n1 2\n") == "2\n"
assert oracle("1\n3\n1 2\n2 3\n") == "3\n"
assert oracle("1\n4\n2 1\n2 3\n2 4\n") == "3\n"
assert oracle("1\n4\n1 2\n1 3\n1 4\n") == "2\n"
assert oracle(chain_text([2, 1, 4, 3])) == "2\n"
assert chain_answer([3, 1, 2]) == 2
assert star_answer(5, 3) == 3
assert star_answer(5, 1) == 2
assert oracle("1\n6\n1 2\n2 4\n1 3\n3 5\n5 6\n") == "4\n"
assert chain_answer(list(range(1, 100001))) == 100000

max_chain_order = list(range(1, 100001))
second_order = list(range(65000, 0, -1))
max_chain = chain_text(max_chain_order)
second_chain = chain_text(second_order)
max_input_text = (str(2) + "\n" + max_chain.split("\n", 1)[1] + second_chain.split("\n", 1)[1])
max_input_expected = f"{chain_answer(max_chain_order)}\n{chain_answer(second_order)}\n"
assert len(max_input_text.encode("utf-8")) <= MAX_INPUT_BYTES

output_cases = [(285, [(vertex, vertex + 1) for vertex in range(1, 285)]) for _ in range(1000)]
max_output_text = many_cases_text(output_cases)
max_output_expected = "285\n" * 1000
assert len(max_output_text.encode("utf-8")) <= MAX_INPUT_BYTES
assert len(max_output_expected.encode("utf-8")) == MAX_OUTPUT_BYTES

rng = random.Random(20261203)
suite = Suite("LISTREE", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES,
              max_output_bytes=MAX_OUTPUT_BYTES)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    "1\n1\n",
    "1\n2\n1 2\n",
    "1\n2\n2 1\n",
    "1\n3\n1 2\n2 3\n",
    "1\n3\n3 2\n2 1\n",
    "1\n3\n1 2\n1 3\n",
    "1\n4\n2 1\n2 3\n2 4\n",
    "2\n1\n2\n1 2\n",
])

suite.add_many("03_boundary", [
    "1\n1\n\n",
    "1\n2\n1  2\n",
    chain_text([1, 2, 3, 4, 5]),
    chain_text([5, 4, 3, 2, 1]),
    "1000\n" + "1\n" * 1000,
])
suite.add("03_boundary", "chain60k", chain_text(list(range(60000, 0, -1))),
          expected="60000\n")

suite.add_many("04_structured", [
    chain_text(list(range(1, 41))),
    chain_text(list(range(40, 0, -1))),
    chain_text([1, 40, 2, 39, 3, 38, 4, 37, 5, 36, 6, 35, 7, 34, 8, 33, 9, 32, 10, 31, 11, 30, 12, 29, 13, 28, 14, 27, 15, 26, 16, 25, 17, 24, 18, 23, 19, 22, 20, 21]),
    chain_text([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 21, 22, 23, 24, 25, 11, 12, 13, 14, 15, 26, 27, 28, 29, 30, 16, 17, 18, 19, 20]),
    tree_text(63, [(vertex, vertex // 2) for vertex in range(2, 64)]),
    tree_text(40, random_tree(rng, 40)),
    many_cases_text([(6, [(1, 2), (2, 3), (3, 4), (4, 5), (5, 6)])] * 6),
])

permuted = list(range(1, 100001))
random.Random(41).shuffle(permuted)
adversarial_chain = chain_text(permuted)
adversarial_answer = chain_answer(permuted)
assert 100 <= adversarial_answer < 100000
suite.add("05_adversarial", "chain100k", adversarial_chain, expected=f"{adversarial_answer}\n")

blocks = []
for block_index in range(2000):
    blocks.extend(range(block_index * 50 + 1, block_index * 50 + 51))
suite.add("05_adversarial", "blocks100k", chain_text(blocks), expected=f"{chain_answer(blocks)}\n")

suite.add("05_adversarial", "star100k", star_text(100000, 50000),
          expected=f"{star_answer(100000, 50000)}\n")
zigzag_order = [value for pair in zip(range(1, 101), range(200, 100, -1)) for value in pair]
suite.add("05_adversarial", "zigzag", chain_text(zigzag_order),
          expected=f"{chain_answer(zigzag_order)}\n")

suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "twocases", max_input_text, expected=max_input_expected)
suite.add("09_max_output", "thousand", max_output_text, expected=max_output_expected)

suite.add_many("10_format", [
    "1\n3\n\n1 2\n\n2 3\n",
    "1\r\n3\r\n1 2\r\n2 3\r\n",
    "1\n3\n  1   2\n2 3   \n",
    " 2 \n 1 \n 2 \n 1 2 \n 3 \n 1 2 \n 2 3 \n",
])

state_tree = [(1, 2), (1, 3), (3, 4), (3, 5), (5, 6)]
state_text = many_cases_text([(6, state_tree)] * 40)
suite.add("11_state", "repeat", state_text)
suite.add("11_state", "mixed", many_cases_text(
    [(6, state_tree), (4, [(1, 4), (4, 2), (2, 3)])] * 20))
suite.add("11_state", "grow", many_cases_text(
    [(vertex_count, [(vertex, vertex - 1) for vertex in range(2, vertex_count + 1)])
     for vertex_count in range(2, 102)]))

numeric_chain = chain_text(list(range(1, 100000)))
suite.add("12_numeric", "maxanswer", numeric_chain, expected="99999\n")
suite.add("12_numeric", "minshape", "1\n1\n \n", expected="1\n")
suite.add("12_numeric", "starcenter1", star_text(100000, 1), expected="2\n")
suite.add("12_numeric", "starcenterN", star_text(99999, 99999), expected="2\n")
suite.add("12_numeric", "edgepairs", many_cases_text(
    [(2, [(1, 2)])] + [(3, [(2, 1), (2, 3)])] + [(2, [(2, 1)])]),
    expected=None)

long_cases = []
long_expected = []
long_rng = random.Random(20261206)
for case_index in range(40):
    order = list(range(1, 4001))
    long_rng.shuffle(order)
    long_cases.append((4000, [(order[index], order[index + 1]) for index in range(3999)]))
    long_expected.append(f"{chain_answer(order)}\n")
long_text = many_cases_text(long_cases)
assert len(long_text.encode("utf-8")) <= MAX_INPUT_BYTES
suite.add("13_long_run", "fortythousands", long_text, expected="".join(long_expected))

extreme_cases = [(100000, [(vertex, vertex + 1) for vertex in range(1, 100000)]),
                 (78000, [(vertex, vertex + 1) for vertex in range(1, 78000)])]
extreme_cases.extend([(1, [])] * 998)
extreme_text = many_cases_text(extreme_cases)
assert len(extreme_text.encode("utf-8")) <= MAX_INPUT_BYTES
extreme_expected = "100000\n78000\n" + "1\n" * 998
suite.add("14_extreme", "combined", extreme_text, expected=extreme_expected)

suite.add("15_envelope", "eof", "1\r\n3\r\n\t1\t2\r\n\r\n2 3   ", raw=True)
suite.add("16_recursion", "deepchain", chain_text(list(range(100000, 0, -1))),
          expected="100000\n")
suite.add("17_memory", "star", star_text(100000, 12345), expected="3\n")
suite.skip("18_precision", "every label and answer is an integer, so the statement has no floating-point rounding")
suite.skip("19_collision", "the program stores the tree in flat integer arrays and never hashes a key")
suite.add("20_heuristic_trap", "greedybranch",
          tree_text(6, [(1, 2), (2, 4), (1, 3), (3, 5), (5, 6)]))

report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
