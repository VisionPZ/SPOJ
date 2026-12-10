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

MAX_PEOPLE = 10000
MAX_RELATIONS = 50000
MAX_QUERIES = 10000
LONG_NAME_LENGTH = 49

SAMPLE = """3 2
Person1 Person2
Person1 Person3
2
2 Person2 Person3 Person1
1 Person1 Person2 Person1 Person3
"""
SAMPLE_OUT = """NOT STABLE
STABLE
"""


def name_for(index):
    return "P" + str(index).zfill(LONG_NAME_LENGTH - 1)


def parse(text):
    tokens = text.split()
    cursor = 0
    people = int(tokens[cursor])
    cursor += 1
    relation_count = int(tokens[cursor])
    cursor += 1
    edges = []
    for _ in range(relation_count):
        edges.append((tokens[cursor], tokens[cursor + 1]))
        cursor += 2
    query_count = int(tokens[cursor])
    cursor += 1
    queries = []
    for _ in range(query_count):
        kind = int(tokens[cursor])
        cursor += 1
        if kind == 1:
            queries.append((1, tokens[cursor], tokens[cursor + 1], tokens[cursor + 2], tokens[cursor + 3]))
            cursor += 4
        else:
            queries.append((2, tokens[cursor], tokens[cursor + 1], tokens[cursor + 2], None))
            cursor += 3
    return people, edges, queries


def connected(names, edges, start, target, removed_vertex=None, removed_edge=None):
    if start == removed_vertex or target == removed_vertex:
        return False
    if start == target:
        return True
    graph = {}
    for first, second in edges:
        if removed_edge is not None and {first, second} == removed_edge:
            removed_edge = None
            continue
        if first == removed_vertex or second == removed_vertex:
            continue
        graph.setdefault(first, []).append(second)
        graph.setdefault(second, []).append(first)
    seen = {start}
    queue = deque([start])
    while queue:
        current = queue.popleft()
        for neighbor in graph.get(current, []):
            if neighbor == target:
                return True
            if neighbor not in seen:
                seen.add(neighbor)
                queue.append(neighbor)
    return False


def answer_query(edges, query):
    if query[0] == 1:
        _, first, second, third, fourth = query
        pair = {third, fourth}
        if any({left, right} == pair for left, right in edges):
            return "STABLE" if connected(None, edges, first, second, removed_edge=pair) else "NOT STABLE"
        return "STABLE" if connected(None, edges, first, second) else "NOT STABLE"
    _, first, second, third, _ = query
    return "STABLE" if connected(None, edges, first, second, removed_vertex=third) else "NOT STABLE"


def oracle(text):
    _, edges, queries = parse(text)
    return "\n".join(answer_query(edges, query) for query in queries) + "\n"


def encode(people, edges, queries):
    if not 1 <= people <= MAX_PEOPLE:
        raise ValueError("people out of range")
    if not 1 <= len(edges) <= MAX_RELATIONS:
        raise ValueError("relations out of range")
    if not 1 <= len(queries) <= MAX_QUERIES:
        raise ValueError("queries out of range")
    lines = [f"{people} {len(edges)}"]
    lines.extend(f"{first} {second}" for first, second in edges)
    lines.append(str(len(queries)))
    for query in queries:
        lines.append(" ".join(str(token) for token in query if token is not None))
    return "\n".join(lines) + "\n"


def answers_all_stable(count):
    return "\n".join(["STABLE"] * count) + "\n"


def answers_all_not_stable(count):
    return "\n".join(["NOT STABLE"] * count) + "\n"


def chain_edges(people):
    names = [name_for(index) for index in range(people)]
    return names, [(names[index], names[index + 1]) for index in range(people - 1)]


def repeat_edge(name_a, name_b, count):
    return [(name_a, name_b)] * count


assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("2 1\nA B\n2\n1 A B C D\n2 A B A\n") == "STABLE\nNOT STABLE\n"
assert oracle("3 2\nA B\nB C\n2\n1 A C B C\n2 A C B\n") == "NOT STABLE\nNOT STABLE\n"
assert oracle("4 3\nA B\nB C\nC D\n2\n1 A D B C\n2 A D B\n") == "NOT STABLE\nNOT STABLE\n"
assert oracle("3 3\nA B\nA B\nB C\n2\n1 A C A B\n2 A C B\n") == "STABLE\nNOT STABLE\n"

long_names, long_chain = chain_edges(MAX_PEOPLE)
max_input_edges = long_chain + repeat_edge(long_names[0], long_names[1], MAX_RELATIONS - len(long_chain))
max_input_queries = [(1, long_names[0], long_names[1], long_names[0], long_names[1])
                     for _ in range(MAX_QUERIES)]
MAX_INPUT = encode(MAX_PEOPLE, max_input_edges, max_input_queries)
MAX_INPUT_BYTES = len(MAX_INPUT.encode())
MAX_INPUT_OUTPUT = answers_all_stable(MAX_QUERIES)

max_output_queries = []
for index in range(MAX_QUERIES):
    middle = (index % (MAX_PEOPLE - 1)) + 1
    max_output_queries.append((1, long_names[0], long_names[MAX_PEOPLE - 1],
                               long_names[middle - 1], long_names[middle]))
MAX_OUTPUT = encode(MAX_PEOPLE, long_chain, max_output_queries)
MAX_OUTPUT_BYTES = len(answers_all_not_stable(MAX_QUERIES).encode())
assert MAX_OUTPUT_BYTES >= 110000

suite = Suite("QSTABLE", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    encode(1, [("A", "A")], [(2, "A", "A", "A", None)]),
    encode(2, [("A", "B")], [(1, "A", "B", "A", "B"), (2, "A", "B", "A", None)]),
    encode(3, [("A", "B"), ("B", "C")], [(1, "A", "C", "A", "B"), (2, "A", "C", "B", None)]),
    encode(3, [("A", "B"), ("A", "B")], [(1, "A", "B", "A", "B"), (2, "A", "B", "C", None)]),
    encode(4, [("A", "B"), ("C", "D")], [(2, "A", "B", "C", None), (1, "A", "B", "C", "D")]),
    encode(5, [("A", "B"), ("B", "C"), ("C", "D"), ("D", "E")],
           [(2, "A", "E", "C", None), (1, "A", "E", "C", "D")]),
])
suite.add_many("03_boundary", [
    encode(MAX_PEOPLE, [(long_names[0], long_names[1])],
           [(1, long_names[0], long_names[1], long_names[0], long_names[1])]),
    encode(MAX_PEOPLE, long_chain,
           [(1, long_names[0], long_names[MAX_PEOPLE - 1],
             long_names[MAX_PEOPLE - 2], long_names[MAX_PEOPLE - 1])]),
    encode(MAX_PEOPLE, [(long_names[0], long_names[1])] * MAX_RELATIONS,
           [(1, long_names[0], long_names[1], long_names[0], long_names[1])] * 3),
])
suite.add_many("04_structured", [
    encode(10, [(f"n{index}", f"n{index + 1}") for index in range(9)],
           [(2, "n0", "n9", "n4", None), (1, "n0", "n9", "n4", "n5"), (2, "n0", "n9", "n0", None)]),
    encode(10, [("n0", f"n{index}") for index in range(1, 10)],
           [(1, "n1", "n2", "n0", "n1"), (2, "n0", "n5", "n1", None)]),
    encode(10, [(f"n{index}", f"n{(index + 1) % 10}") for index in range(10)],
           [(1, "n0", "n5", "n0", "n1"), (2, "n0", "n5", "n3", None)]),
    encode(12, [(f"n{index % 6}", f"n{(index + 1) % 6}") for index in range(18)],
           [(1, "n0", "n3", "n0", "n1")]),
    encode(8, [("n0", "n1"), ("n2", "n3"), ("n4", "n5"), ("n6", "n7")],
           [(2, "n0", "n1", "n2", None), (1, "n0", "n4", "n0", "n1")]),
])
suite.add_many("05_adversarial", [
    encode(MAX_PEOPLE, long_chain,
           [(1, long_names[0], long_names[MAX_PEOPLE - 1],
             long_names[4999], long_names[5000])]),
    encode(MAX_PEOPLE, long_chain,
           [(2, long_names[0], long_names[MAX_PEOPLE - 1], long_names[5000], None)]),
    encode(MAX_PEOPLE, [(long_names[0], long_names[index]) for index in range(1, MAX_PEOPLE)],
           [(1, long_names[1], long_names[2], long_names[0], long_names[1]),
            (2, long_names[1], long_names[2], long_names[3], None)]),
])


def random_case(rng):
    people = rng.randint(1, 12)
    names = [f"R{index}" for index in range(people)]
    relations = []
    for _ in range(rng.randint(1, 18)):
        relations.append((rng.choice(names), rng.choice(names)))
    queries = []
    for _ in range(rng.randint(1, 10)):
        if rng.random() < 0.5 or people < 2:
            queries.append((1, rng.choice(names), rng.choice(names), rng.choice(names), rng.choice(names)))
        else:
            queries.append((2, rng.choice(names), rng.choice(names), rng.choice(names), None))
    return encode(people, relations, queries)


for seed in range(32):
    seed_rng = random.Random(20260000 + seed * 7919)
    suite.add("06_random", f"s{seed:02d}", random_case(seed_rng), seed=seed)


def exhaustive_blocks():
    graphs = []
    names3 = ["A", "B", "C"]
    graphs.append((names3, [("A", "B"), ("B", "C")]))
    graphs.append((names3, [("A", "B"), ("B", "C"), ("C", "A")]))
    graphs.append((names3, [("A", "B"), ("A", "B"), ("B", "C")]))
    names4 = ["A", "B", "C", "D"]
    graphs.append((names4, [("A", "B"), ("B", "C"), ("C", "D")]))
    graphs.append((names4, [("A", "B"), ("A", "C"), ("A", "D")]))
    graphs.append((names4, [("A", "B"), ("C", "D")]))
    for graph_index, (names, relations) in enumerate(graphs):
        pairs = sorted(set(relations)) + [("A", "B")]
        queries = []
        for first in names:
            for second in names:
                for third in names:
                    queries.append((2, first, second, third, None))
                for third, fourth in pairs:
                    queries.append((1, first, second, third, fourth))
        for start in range(0, len(queries), 40):
            chunk = queries[start:start + 40]
            yield f"g{graph_index}_{start:05d}", encode(len(names), relations, chunk)


suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "long_names", MAX_INPUT, expected=MAX_INPUT_OUTPUT)
suite.add("09_max_output", "all_not_stable", MAX_OUTPUT, expected=answers_all_not_stable(MAX_QUERIES))
suite.add_many("10_format", [
    ("crlf", SAMPLE.replace("\n", "\r\n"), ""),
    ("blank_lines", "\n\n" + SAMPLE.replace("\n", "\n\n"), ""),
    ("spaces", " 3  2 \n Person1  Person2 \n Person1 Person3 \n 2 \n 2 Person2 Person3 Person1 \n 1 Person1 Person2 Person1 Person3 \n", ""),
])
suite.add("10_format", "no_trailing_newline", SAMPLE[:-1], raw=True)
suite.add_many("11_state", [
    ("repeat_edges", encode(5, [("A", "B")] * 20, [(1, "A", "B", "A", "B")] * 20), ""),
    ("repeat_queries", encode(5, [("A", "B"), ("B", "C")], [(2, "A", "C", "B", None)] * 30), ""),
])
suite.add_many("12_numeric", [
    ("max_labels", encode(MAX_PEOPLE, [(long_names[0], long_names[1])] * MAX_RELATIONS,
                          [(1, long_names[0], long_names[1], long_names[0], long_names[1])] * 5), ""),
    ("max_people_path", encode(MAX_PEOPLE, long_chain,
                               [(2, long_names[0], long_names[MAX_PEOPLE - 1], long_names[0], None)]), ""),
])
suite.add("13_long_run", "long_chain_work", encode(
    MAX_PEOPLE, long_chain,
    [(1, long_names[0], long_names[MAX_PEOPLE - 1],
      long_names[(MAX_PEOPLE - 1) - (index % (MAX_PEOPLE - 1)) - 1],
      long_names[(MAX_PEOPLE - 1) - (index % (MAX_PEOPLE - 1))])
     for index in range(MAX_QUERIES)]),
    expected=answers_all_not_stable(MAX_QUERIES))
suite.add("14_extreme", "star_extreme", encode(
    MAX_PEOPLE, [(long_names[0], long_names[index]) for index in range(1, MAX_PEOPLE)]
    + repeat_edge(long_names[0], long_names[1], MAX_RELATIONS - MAX_PEOPLE + 1),
    [(1, long_names[1], long_names[2], long_names[0], long_names[1]),
     (2, long_names[1], long_names[2], long_names[3], None)] * (MAX_QUERIES // 2)),
    expected="\n".join(["STABLE"] * MAX_QUERIES) + "\n")
suite.add("15_envelope", "final_spaces", SAMPLE[:-1] + "   ", raw=True)
suite.add_many("15_envelope", [
    ("tabs", SAMPLE.replace(" ", "\t"), ""),
    ("crlf_blank", "3 2\r\n\r\nPerson1 Person2\r\nPerson1 Person3\r\n2\r\n2 Person2 Person3 Person1\r\n1 Person1 Person2 Person1 Person3\r\n", ""),
    ("leading_spaces", " 3 2\n Person1 Person2\n Person1 Person3\n 2\n 2 Person2 Person3 Person1\n 1 Person1 Person2 Person1 Person3\n", ""),
])
suite.add("16_recursion", "deep_chain", encode(
    MAX_PEOPLE, long_chain,
    [(2, long_names[0], long_names[MAX_PEOPLE - 1], long_names[index], None)
     for index in range(1, 500)]), expected=answers_all_not_stable(499))
suite.add("17_memory", "parallel_edges", encode(
    MAX_PEOPLE, repeat_edge(long_names[0], long_names[1], MAX_RELATIONS),
    [(1, long_names[0], long_names[1], long_names[0], long_names[1])] * 10),
    expected=answers_all_stable(10))
suite.add("19_collision", "clustered_names", encode(
    MAX_PEOPLE,
    [(name_for(index), name_for(index + 1)) for index in range(MAX_PEOPLE - 1)],
    [(2, name_for(0), name_for(MAX_PEOPLE - 1), name_for(MAX_PEOPLE // 2), None)] * 10),
    expected=answers_all_not_stable(10))

suite.skip("18_precision", "The program compares discovery numbers and bits; no floating point value exists.")
suite.skip("20_heuristic_trap", "Bridge and cut-vertex tests are exact; the program makes no greedy choice.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
