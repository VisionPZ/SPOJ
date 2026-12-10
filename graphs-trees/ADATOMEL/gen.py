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

MAX_NODES = 300000
MAX_FLAVORS = 1000
MAX_QUERIES = 300000
SMALL_NODES = 2000


def merge_intervals(intervals):
    intervals = sorted(intervals)
    merged = []
    for start, end in intervals:
        if merged and start <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    return merged


def arc_union_length(arcs, flavor_count):
    pieces = []
    for start, length in arcs:
        if length >= flavor_count:
            return flavor_count
        end = start + length
        if end <= flavor_count:
            pieces.append((start, end))
        else:
            pieces.append((start, flavor_count))
            pieces.append((0, end - flavor_count))
    pieces.sort()
    total = 0
    current_start = None
    current_end = None
    for start, end in pieces:
        if current_start is None:
            current_start, current_end = start, end
        elif start > current_end:
            total += current_end - current_start
            current_start, current_end = start, end
        elif end > current_end:
            current_end = end
    if current_start is not None:
        total += current_end - current_start
    return min(total, flavor_count)


def is_chain(parents):
    return all(parents[index] == index - 1 for index in range(1, len(parents)))


def is_star(parents):
    return all(parents[index] == 0 for index in range(1, len(parents)))


def is_periodic(flavors, flavor_count):
    return all(flavors[index] == index % flavor_count + 1 for index in range(len(flavors)))


def chain_answer(parents, flavors, flavor_count, queries):
    answers = []
    for query in queries:
        intervals = []
        for pair in range(3):
            first = query[2 * pair]
            second = query[2 * pair + 1]
            intervals.append((min(first, second), max(first, second)))
        arcs = []
        for start, end in merge_intervals(intervals):
            arcs.append((start % flavor_count, end - start + 1))
        answers.append(arc_union_length(arcs, flavor_count))
    return answers


def star_answer(flavors, queries):
    answers = []
    root_flavor = flavors[0]
    for query in queries:
        distinct = {root_flavor}
        for node in query:
            distinct.add(flavors[node])
        answers.append(len(distinct))
    return answers


def tree_depths(parents):
    depths = [0] * len(parents)
    for node in range(1, len(parents)):
        depths[node] = depths[parents[node]] + 1
    return depths


def walk_answer(parents, flavors, queries):
    node_count = len(parents)
    depths = tree_depths(parents)
    answers = []
    for query in queries:
        distinct = set()
        for pair in range(3):
            left = query[2 * pair]
            right = query[2 * pair + 1]
            while depths[left] > depths[right]:
                distinct.add(flavors[left])
                left = parents[left]
            while depths[right] > depths[left]:
                distinct.add(flavors[right])
                right = parents[right]
            while left != right:
                distinct.add(flavors[left])
                distinct.add(flavors[right])
                left = parents[left]
                right = parents[right]
            distinct.add(flavors[left])
        answers.append(len(distinct))
    return answers


def case_answers(node_count, flavor_count, parents, flavors, queries):
    if node_count > SMALL_NODES:
        if is_chain(parents) and is_periodic(flavors, flavor_count):
            return chain_answer(parents, flavors, flavor_count, queries)
        if is_star(parents):
            return star_answer(flavors, queries)
        raise ValueError("no certificate for a large case")
    return walk_answer(parents, flavors, queries)


def parse(text):
    tokens = [int(value) for value in text.split()]
    position = 0
    node_count = tokens[position]
    flavor_count = tokens[position + 1]
    query_count = tokens[position + 2]
    position += 3
    parents = [0] * node_count
    for node in range(1, node_count):
        parents[node] = tokens[position]
        position += 1
    flavors = tokens[position:position + node_count]
    position += node_count
    queries = []
    for _ in range(query_count):
        queries.append(tuple(tokens[position:position + 6]))
        position += 6
    return node_count, flavor_count, parents, flavors, queries


def oracle(text):
    node_count, flavor_count, parents, flavors, queries = parse(text)
    answers = case_answers(node_count, flavor_count, parents, flavors, queries)
    return "".join(str(answer) + "\n" for answer in answers)


SAMPLE = """5 2 5
0 0 0 2
1 1 1 1 2
3 2 3 1 1 4
1 0 2 4 2 3
2 1 4 3 1 0
1 3 3 0 3 1
4 2 0 3 4 1
"""
SAMPLE_OUT = "2\n2\n2\n1\n2\n"
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("2 1 2\n0\n1 1\n0 1 1 0 1 1\n0 0 0 0 0 0\n") == "1\n1\n"
assert oracle("1 3 1\n\n1\n0 0 0 0 0 0\n") == "1\n"
assert oracle("3 3 1\n0 0\n1 2 3\n2 0 2 0 2 0\n") == "2\n"
assert chain_answer([0, 0, 1, 2], [1, 2, 1, 2], 2, [(0, 3, 0, 3, 0, 3)]) == [2]


def encode(node_count, flavor_count, parents, flavors, queries):
    return (f"{node_count} {flavor_count} {len(queries)}\n" +
            " ".join(str(value) for value in parents[1:]) + "\n" +
            " ".join(str(value) for value in flavors) + "\n" +
            "".join(" ".join(str(value) for value in query) + "\n" for query in queries))


def chain_case(node_count, flavor_count, query_count, seed):
    parents = [0] + [index - 1 for index in range(1, node_count)]
    flavors = [index % flavor_count + 1 for index in range(node_count)]
    rng = random.Random(seed)
    queries = [tuple(rng.randrange(node_count) for _ in range(6)) for _ in range(query_count)]
    return parents, flavors, queries


def star_case(node_count, flavor_count, query_count, seed):
    parents = [0] * node_count
    flavors = [1] + [random.Random(seed + index).randrange(flavor_count) + 1
                     for index in range(1, node_count)]
    rng = random.Random(seed)
    queries = [tuple(rng.randrange(node_count) for _ in range(6)) for _ in range(query_count)]
    return parents, flavors, queries


def binary_case(node_count, flavor_count, seed):
    parents = [0] * node_count
    for node in range(1, node_count):
        parents[node] = (node - 1) // 2
    flavors = [random.Random(seed + index).randrange(flavor_count) + 1 for index in range(node_count)]
    rng = random.Random(seed)
    queries = [tuple(rng.randrange(node_count) for _ in range(6)) for _ in range(node_count)]
    return parents, flavors, queries


def random_tree_case(rng, node_count, flavor_count, query_count):
    parents = [0] * node_count
    for node in range(1, node_count):
        parents[node] = rng.randrange(node)
    flavors = [rng.randrange(flavor_count) + 1 for _ in range(node_count)]
    queries = [tuple(rng.randrange(node_count) for _ in range(6)) for _ in range(query_count)]
    return parents, flavors, queries, flavor_count


def chain_text(node_count, flavor_count, query_count, seed):
    parents, flavors, queries = chain_case(node_count, flavor_count, query_count, seed)
    return encode(node_count, flavor_count, parents, flavors, queries)


def star_text(node_count, flavor_count, query_count, seed):
    parents, flavors, queries = star_case(node_count, flavor_count, query_count, seed)
    return encode(node_count, flavor_count, parents, flavors, queries)


MAX_CHAIN_TEXT = chain_text(MAX_NODES, MAX_FLAVORS, MAX_QUERIES, 20261301)
LONG_CHAIN_TEXT = chain_text(MAX_NODES, MAX_FLAVORS, MAX_QUERIES, 20261302)
EXTREME_TEXT = chain_text(MAX_NODES, MAX_FLAVORS, MAX_QUERIES, 20261303)
MAX_OUTPUT_TEXT = star_text(MAX_NODES, MAX_FLAVORS, MAX_QUERIES, 20261304)
MAX_OUTPUT_ANSWERS = oracle(MAX_OUTPUT_TEXT)

suite = Suite("ADATOMEL", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_CHAIN_TEXT),
              max_output_bytes=len(MAX_OUTPUT_ANSWERS),
              max_total_bytes=110 * 1024 * 1024)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    encode(1, 1, [0], [1], [(0, 0, 0, 0, 0, 0)]),
    encode(2, 1, [0, 0], [1, 1], [(0, 1, 0, 1, 1, 0)]),
    encode(2, 2, [0, 0], [1, 2], [(0, 1, 0, 0, 1, 1)]),
    encode(3, 2, [0, 0, 0], [1, 2, 1], [(0, 1, 2, 0, 1, 2)]),
    encode(3, 1, [0, 0, 1], [1, 1, 1], [(0, 2, 1, 2, 0, 1)]),
    encode(4, 3, [0, 0, 0, 0], [1, 2, 3, 1], [(0, 3, 1, 2, 0, 3)]),
])
suite.add_many("03_boundary", [
    encode(MAX_NODES, 1, [0] + [index - 1 for index in range(1, MAX_NODES)],
           [1] * MAX_NODES, [(0, MAX_NODES - 1, 0, MAX_NODES - 1, 0, MAX_NODES - 1)]),
    encode(MAX_NODES, MAX_FLAVORS, [0] + [index - 1 for index in range(1, MAX_NODES)],
           [index % MAX_FLAVORS + 1 for index in range(MAX_NODES)],
           [(0, MAX_NODES - 1, 0, MAX_NODES - 1, 0, MAX_NODES - 1)]),
    encode(MAX_NODES, MAX_FLAVORS, [0] * MAX_NODES,
           [1] * MAX_NODES, [(0, MAX_NODES - 1, 1, 2, 3, 4)]),
    encode(2, MAX_FLAVORS, [0, 0], [1, MAX_FLAVORS], [(0, 1, 0, 1, 1, 0)]),
])
suite.add_many("04_structured", [
    encode(*((lambda case: (len(case[0]), 2, case[0], case[1], case[2]))(binary_case(1000, 2, 11)[:3]))),
    encode(*((lambda case: (len(case[0]), 5, case[0], case[1], case[2]))(binary_case(1000, 5, 12)[:3]))),
    encode(500, 3, *(lambda case: (case[0], case[1], case[2]))(random_tree_case(random.Random(13), 500, 3, 500)[:3])),
    encode(1000, MAX_FLAVORS, *(lambda case: (case[0], case[1], case[2]))(random_tree_case(random.Random(14), 1000, MAX_FLAVORS, 1000)[:3])),
    encode(300, 1, *(lambda case: (case[0], case[1], case[2]))(random_tree_case(random.Random(15), 300, 1, 300)[:3])),
])
suite.add_many("05_adversarial", [
    chain_text(100000, MAX_FLAVORS, 100000, 20261308),
    star_text(100000, MAX_FLAVORS, 100000, 20261305),
    chain_text(100000, 2, 100000, 20261306),
])


def random_block(rng, item_limit):
    parents, flavors, queries, flavor_count = random_tree_case(
        rng, 200, rng.randint(1, 50), item_limit)
    return encode(200, flavor_count, parents, flavors, queries)


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_cases():
    items = []
    label = 0
    for node_count in (2, 3):
        parent_choices = [[0, 0]] if node_count == 2 else [[0, 0, 0], [0, 0, 1]]
        for parents in parent_choices:
            for flavor_values in itertools.product((1, 2), repeat=node_count):
                queries = [query for query in itertools.product(range(node_count), repeat=6)]
                items.append((f"c{label:03d}",
                              encode(node_count, 2, list(parents), list(flavor_values), queries)))
                label += 1
    return items


suite.exhaustive_cases(exhaustive_cases)
suite.add("08_max_input", "full", MAX_CHAIN_TEXT)
suite.add("09_max_output", "full", MAX_OUTPUT_TEXT, expected=MAX_OUTPUT_ANSWERS)
suite.add_many("10_format", [
    SAMPLE.replace("\n", "\r\n"),
    "\n\n5 2 5\n\n0 0 0 2\n\n1 1 1 1 2\n\n3 2 3 1 1 4\n1 0 2 4 2 3\n2 1 4 3 1 0\n1 3 3 0 3 1\n4 2 0 3 4 1\n",
    "5 2 5\n 0  0  0  2 \n 1  1  1  1  2 \n3\t2\t3\t1\t1\t4\n1 0 2 4 2 3\n2 1 4 3 1 0\n1 3 3 0 3 1\n4 2 0 3 4 1\n",
    "5 2 5\n00 00 00 02\n01 01 01 01 02\n3 2 3 1 1 4\n1 0 2 4 2 3\n2 1 4 3 1 0\n1 3 3 0 3 1\n4 2 0 3 4 1\n",
])
suite.add_many("11_state", [
    chain_text(1000, 7, 1000, 21).replace("1000 7 1000", "1000 7 1000", 1),
    star_text(1000, 9, 1000, 22),
    encode(50, 4, [0] * 50, [index % 4 + 1 for index in range(50)],
           [(index, 49 - index, 0, index, 49 - index, 0) for index in range(50)]),
])
suite.add("12_numeric", "extremes", encode(
    3, MAX_FLAVORS, [0, 0, 1], [1, MAX_FLAVORS, 1],
    [(0, 2, 0, 2, 1, 2), (2, 0, 1, 0, 2, 1), (0, 0, 0, 0, 0, 0)]))
suite.add("13_long_run", "many_cases", LONG_CHAIN_TEXT)
suite.add("14_extreme", "combined", EXTREME_TEXT)
for envelope_label, envelope_text in [
    ("no_final_newline", "5 2 5\n0 0 0 2\n1 1 1 1 2\n3 2 3 1 1 4\n1 0 2 4 2 3\n2 1 4 3 1 0\n1 3 3 0 3 1\n4 2 0 3 4 1"),
    ("tabs", "3 2 1\n0\t0\n1\t2\t1\n0\t2\t0\t2\t0\t2\n"),
    ("leading_zeros", "3 2 1\n000 000\n001 002 001\n000 002 000 002 000 002\n"),
    ("crlf", "3 2 2\r\n0 0\r\n1 2 1\r\n0 2 0 2 0 2\r\n2 0 1 2 0 1\r\n"),
]:
    suite.add("15_envelope", envelope_label, envelope_text, raw=True)
suite.add("16_recursion", "deepest_chain", encode(
    150000, 3, [0] + [index - 1 for index in range(1, 150000)],
    [index % 3 + 1 for index in range(150000)],
    [(0, 149999, 149999, 0, 75000, 75000)]))
suite.add("17_memory", "max_tables", chain_text(150000, MAX_FLAVORS, 1000, 20261307))
suite.skip("18_precision", "Flavors are exact integer labels merged as bitmask words; the statement has no floating point.")
suite.skip("19_collision", "Flavor sets are packed into fixed 64-bit words indexed by flavor number, with no hash container.")
suite.skip("20_heuristic_trap", "The statement asks for the exact number of distinct flavors on three paths; the bitmask union is exact.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
