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

MAX_NODES = 50
MAX_RANK = 200
MAX_LENGTH = 10000


def enumerate_paths(nodes, start, goal, edges):
    results = []

    def visit(node, path, visited, cost):
        if node == goal:
            results.append((cost, tuple(path)))
            return
        for neighbour in range(1, nodes + 1):
            length = edges[node][neighbour]
            if length == 0 or neighbour in visited:
                continue
            visited.add(neighbour)
            path.append(neighbour)
            visit(neighbour, path, visited, cost + length)
            path.pop()
            visited.remove(neighbour)

    visit(start, [start], {start}, 0)
    results.sort()
    return results


def oracle(text):
    tokens = [int(value) for value in text.split()]
    cursor = 0
    answers = []
    while True:
        nodes = tokens[cursor]
        edge_count = tokens[cursor + 1]
        rank = tokens[cursor + 2]
        start = tokens[cursor + 3]
        goal = tokens[cursor + 4]
        cursor += 5
        if nodes == 0 and edge_count == 0 and rank == 0 and start == 0 and goal == 0:
            break
        edges = [[0] * (nodes + 1) for _ in range(nodes + 1)]
        for _ in range(edge_count):
            from_node = tokens[cursor]
            to_node = tokens[cursor + 1]
            length = tokens[cursor + 2]
            cursor += 3
            edges[from_node][to_node] = length
        paths = enumerate_paths(nodes, start, goal, edges)
        if len(paths) < rank:
            answers.append("None")
        else:
            answers.append("-".join(str(node) for node in paths[rank - 1][1]))
    return "".join(answer + "\n" for answer in answers)


SAMPLE = """5 20 10 1 5
1 2 1
1 3 2
1 4 1
1 5 3
2 1 1
2 3 1
2 4 2
2 5 2
3 1 1
3 2 2
3 4 1
3 5 1
4 1 1
4 2 1
4 3 1
4 5 2
5 1 1
5 2 1
5 3 1
5 4 1
4 6 1 1 4
2 4 2
1 3 2
1 2 1
1 4 3
2 3 1
3 4 1
3 3 5 1 3
1 2 1
2 3 1
1 3 1
0 0 0 0 0
"""
SAMPLE_OUT = "1-2-4-3-5\n1-2-3-4\nNone\n"
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("2 1 1 1 2\n1 2 7\n0 0 0 0 0\n") == "1-2\n"
assert oracle("2 1 2 1 2\n1 2 7\n0 0 0 0 0\n") == "None\n"
assert oracle("3 3 2 1 3\n1 2 1\n2 3 1\n1 3 5\n0 0 0 0 0\n") == "1-3\n"
assert oracle("2 0 1 1 2\n0 0 0 0 0\n") == "None\n"


def uniform_answer(start, goal, intermediates, rank):
    if rank == 1:
        return f"{start}-{goal}"
    if rank <= 1 + len(intermediates):
        return f"{start}-{intermediates[rank - 2]}-{goal}"
    index = rank - 1 - len(intermediates)
    per_first = len(intermediates) - 1
    first_position = (index - 1) // per_first
    second_position = (index - 1) % per_first
    first_node = intermediates[first_position]
    remaining = [node for node in intermediates if node != first_node]
    return f"{start}-{first_node}-{remaining[second_position]}-{goal}"


def dataset_text(nodes, rank, edges, start, goal):
    lines = [f"{nodes} {len(edges)} {rank} {start} {goal}"]
    lines.extend(f"{first} {second} {length}" for first, second, length in edges)
    return lines


def complete_edges(nodes, weight):
    return [(first, second, weight)
            for first in range(1, nodes + 1)
            for second in range(1, nodes + 1)
            if first != second]


def complete_file(count, rank_of):
    lines = []
    for index in range(count):
        rank = rank_of(index) % MAX_RANK + 1
        lines.extend(dataset_text(MAX_NODES, rank,
                                  complete_edges(MAX_NODES, 1), 1, MAX_NODES))
    lines.append("0 0 0 0 0")
    return "\n".join(lines) + "\n", rank_of


def complete_expected(count, rank_of):
    intermediates = list(range(2, MAX_NODES))
    answers = []
    for index in range(count):
        rank = rank_of(index) % MAX_RANK + 1
        answers.append(uniform_answer(1, MAX_NODES, intermediates, rank))
    return "".join(answer + "\n" for answer in answers)


def finalize(lines):
    lines.append("0 0 0 0 0")
    return "\n".join(lines) + "\n"


def random_block(rng, count):
    lines = []
    for _ in range(count):
        nodes = rng.randint(2, 6)
        edges = []
        for first in range(1, nodes + 1):
            for second in range(1, nodes + 1):
                if first != second and rng.random() < 0.6:
                    edges.append((first, second, rng.randint(1, 9)))
        start = rng.randint(1, nodes)
        goal = rng.randint(1, nodes)
        while goal == start:
            goal = rng.randint(1, nodes)
        rank = rng.randint(1, 20)
        lines.extend(dataset_text(nodes, rank, edges, start, goal))
    return finalize(lines)


def exhaustive_cases():
    subsets = []
    for mask in range(64):
        edges = []
        bit = 0
        for first in range(1, 4):
            for second in range(1, 4):
                if first != second:
                    if (mask >> bit) & 1:
                        edges.append((first, second, 1))
                    bit += 1
        subsets.append(edges)
    cases = []
    for edges in subsets:
        for rank in range(1, 5):
            cases.append((edges, rank))
    for group in range(0, len(cases), 16):
        lines = []
        for edges, rank in cases[group:group + 16]:
            lines.extend(dataset_text(3, rank, edges, 1, 3))
        yield f"g{group:03d}", finalize(lines)


def tail_clique_text(count=200):
    lines = []
    edges = []
    for node in range(1, 44):
        edges.append((node, node + 1, 1))
    for first in range(44, 51):
        for second in range(44, 51):
            if first != second:
                edges.append((first, second, 1))
    for index in range(count):
        rank = 147 + index % 54
        lines.extend(dataset_text(50, rank, edges, 1, 50))
    lines.append("0 0 0 0 0")
    return "\n".join(lines) + "\n"


small_rng = random.Random(20261204)

suite = Suite("MKTHPATH", oracle, ROOT, level=2,
              max_input_bytes=2000000, max_output_bytes=26000)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    finalize(dataset_text(2, 1, [(1, 2, 5)], 1, 2)),
    finalize(dataset_text(2, 2, [(1, 2, 5)], 1, 2)),
    finalize(dataset_text(2, 1, [], 1, 2)),
    finalize(dataset_text(3, 1, [(1, 3, 5), (1, 2, 1), (2, 3, 1)], 1, 3)),
    finalize(dataset_text(3, 2, [(1, 3, 5), (1, 2, 1), (2, 3, 1)], 1, 3)),
    finalize(dataset_text(3, 3, [(1, 3, 5), (1, 2, 1), (2, 3, 1)], 1, 3)),
])
one_edge_max = dataset_text(2, 1, [(2, 1, MAX_LENGTH)], 2, 1)
suite.add("03_boundary", "two_nodes", finalize(one_edge_max))
suite.add("03_boundary", "complete_first",
          finalize(dataset_text(MAX_NODES, 1, complete_edges(MAX_NODES, 1), 1, MAX_NODES)),
          expected="1-50\n")
suite.add("03_boundary", "complete_rank",
          finalize(dataset_text(MAX_NODES, MAX_RANK, complete_edges(MAX_NODES, 1), 1, MAX_NODES)),
          expected=uniform_answer(1, 50, list(range(2, 50)), MAX_RANK) + "\n")
suite.add("03_boundary", "no_edges",
          finalize(dataset_text(MAX_NODES, 1, [], 1, MAX_NODES)))
suite.add("03_boundary", "one_rank_short",
          finalize(dataset_text(2, 2, [(1, 2, MAX_LENGTH)], 1, 2)))
suite.add_many("04_structured", [
    finalize(dataset_text(6, 1, [(node, node + 1, 1) for node in range(1, 6)], 1, 6)),
    finalize(dataset_text(6, 1, [(node + 1, node, 1) for node in range(1, 6)], 1, 6)),
    finalize(dataset_text(6, 1, [(1, node, 1) for node in range(2, 7)] +
                          [(node, 6, 1) for node in range(2, 6)], 1, 6)),
    finalize(dataset_text(5, 6, complete_edges(5, 3), 1, 5)),
    finalize(dataset_text(5, 7, complete_edges(5, 3), 1, 5)),
    finalize(dataset_text(6, 4, [(1, 2, 2), (2, 3, 2), (3, 4, 2), (4, 5, 2),
                                 (5, 6, 2), (1, 6, 12), (1, 3, 4), (3, 6, 8)], 1, 6)),
])
trap_edges = [(first, second, 1) for first in range(1, 50) for second in range(1, 50)
              if first != second]
trap_edges += [(node, 50, MAX_LENGTH) for node in range(1, 50)]
suite.add("05_adversarial", "clique_trap",
          finalize(dataset_text(MAX_NODES, MAX_RANK, trap_edges, 1, 50)),
          expected=uniform_answer(1, 50, list(range(2, 50)), MAX_RANK) + "\n")
suite.add("05_adversarial", "deep_chain",
          finalize(dataset_text(MAX_NODES, 1,
                                [(node, node + 1, MAX_LENGTH) for node in range(1, 50)],
                                1, 50)))
suite.add("05_adversarial", "equal_weights",
          finalize(dataset_text(MAX_NODES, MAX_RANK, complete_edges(MAX_NODES, MAX_LENGTH), 1, 50)),
          expected=uniform_answer(1, 50, list(range(2, 50)), MAX_RANK) + "\n")
suite.add("05_adversarial", "two_routes",
          finalize(dataset_text(4, 6,
                                [(1, 2, 1), (2, 4, 1), (1, 3, 1), (3, 4, 1),
                                 (1, 4, 2), (2, 3, 1)], 1, 4)))
suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_cases)
max_rank_of = lambda index: (index * 7) % 49
max_input_text, _ = complete_file(110, max_rank_of)
suite.add("08_max_input", "full", max_input_text,
          expected=complete_expected(110, max_rank_of))
suite.add("09_max_output", "full", tail_clique_text())
suite.add_many("10_format", [
    "\n" + finalize(dataset_text(2, 1, [(1, 2, 5)], 1, 2)),
    "\r\n".join(finalize(dataset_text(2, 1, [(1, 2, 5)], 1, 2)).split("\n")),
    finalize(dataset_text(2, 1, [(1, 2, 5)], 1, 2)).replace(" ", "  "),
    "\n\n" + finalize(dataset_text(2, 1, [(1, 2, 5)], 1, 2)) + "\n",
    finalize(dataset_text(2, 1, [(1, 2, 5)], 1, 2)).replace(" ", "\t"),
])
state_block = "\n".join(dataset_text(4, 5, [(1, 2, 1), (2, 3, 1), (3, 4, 1), (1, 4, 9),
                                             (1, 3, 2), (2, 4, 2)], 1, 4)) + "\n"
state_empty = "\n".join(dataset_text(4, 1, [], 1, 4)) + "\n"
suite.add_many("11_state", [
    state_block * 10 + "0 0 0 0 0\n",
    state_block + state_empty + state_block + "0 0 0 0 0\n",
    state_block * 20 + "0 0 0 0 0\n",
])
suite.add_many("12_numeric", [
    finalize(dataset_text(2, 1, [(1, 2, MAX_LENGTH)], 1, 2)),
    finalize(dataset_text(3, 1, [(1, 2, MAX_LENGTH), (2, 3, MAX_LENGTH)], 1, 3)),
    finalize(dataset_text(3, 2, [(1, 2, MAX_LENGTH), (2, 3, MAX_LENGTH),
                                 (1, 3, 2 * MAX_LENGTH - 1)], 1, 3)),
    finalize(dataset_text(4, 3, [(1, 2, MAX_LENGTH), (2, 4, MAX_LENGTH),
                                 (1, 3, MAX_LENGTH), (3, 4, MAX_LENGTH),
                                 (1, 4, 2 * MAX_LENGTH)], 1, 4)),
])
long_rank_of = lambda index: (index * 11) % 49
long_text, _ = complete_file(80, long_rank_of)
suite.add("13_long_run", "full", long_text,
          expected=complete_expected(80, long_rank_of))
extreme_edges = complete_edges(MAX_NODES, MAX_LENGTH)
extreme_lines = []
extreme_answers = []
for index in range(40):
    rank = (index * 13) % MAX_RANK + 1
    extreme_lines.extend(dataset_text(MAX_NODES, rank, extreme_edges, 1, 50))
    extreme_answers.append(uniform_answer(1, 50, list(range(2, 50)), rank))
suite.add("14_extreme", "full", finalize(extreme_lines),
          expected="".join(answer + "\n" for answer in extreme_answers))
envelope_base = finalize(dataset_text(3, 1, [(1, 2, 1), (2, 3, 2)], 1, 3))
suite.add("15_envelope", "no_newline", envelope_base[:-1], raw=True, expected="1-2-3\n")
suite.add("15_envelope", "crlf", "\r\n".join(envelope_base.split("\n")))
suite.add("15_envelope", "leading_zeros",
          "003 0002 0001 0001 0003\n0001 0002 0001\n0002 0003 0002\n0 0 0 0 0\n",
          expected="1-2-3\n")
suite.add("15_envelope", "blank_lines", "\n\n" + envelope_base + "\n\n")
suite.add("15_envelope", "tabs", envelope_base.replace(" ", "\t") + "\n")
suite.add("17_memory", "full",
          finalize(dataset_text(MAX_NODES, MAX_RANK, complete_edges(MAX_NODES, 7), 1, 49)),
          expected=uniform_answer(1, 49, [node for node in range(2, 49) if node != 49] + [50],
                                  MAX_RANK) + "\n")
suite.skip("16_recursion",
            "the search keeps an explicit heap and the statement defines no recursive input depth")
suite.skip("18_precision",
            "all edge lengths are integers and the statement uses no floating-point arithmetic")
suite.skip("19_collision",
            "the statement has no hash container or string keys, only integer node labels")
suite.skip("20_heuristic_trap",
            "the shortest-path ranking is exact and the statement offers no greedy or approximate choice")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
