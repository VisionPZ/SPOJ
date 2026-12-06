#!/usr/bin/env python3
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

MAX_NODES = 100000
MAX_QUERIES = 100000
MAX_TEAM = 100000


def pairs_from_counts(counts):
    return sum(count * (count - 1) // 2 for count in counts.values())


def oracle(text):
    tokens = [int(token) for token in text.split()]
    cursor = 0
    node_count = tokens[cursor]
    query_count = tokens[cursor + 1]
    cursor += 2
    teams = tokens[cursor:cursor + node_count]
    cursor += node_count
    adjacency = [[] for _ in range(node_count)]
    for _ in range(node_count - 1):
        first = tokens[cursor]
        second = tokens[cursor + 1]
        cursor += 2
        adjacency[first].append(second)
        adjacency[second].append(first)
    operations = []
    for _ in range(query_count):
        kind = tokens[cursor]
        cursor += 1
        if kind == 1:
            operations.append((1, tokens[cursor], tokens[cursor + 1]))
            cursor += 2
        else:
            operations.append((2, tokens[cursor], tokens[cursor + 1]))
            cursor += 2
    degrees = [len(neighbours) for neighbours in adjacency]
    center = -1
    if node_count > 2:
        for node in range(node_count):
            if degrees[node] == node_count - 1:
                center = node
                break
    is_path = all(degree <= 2 for degree in degrees)
    full_range = is_path and all(
        operation[0] == 1 or {operation[1], operation[2]} == {0, node_count - 1}
        for operation in operations)
    answers = []
    if center >= 0:
        working = teams[:]
        for operation in operations:
            if operation[0] == 1:
                working[operation[1]] = operation[2]
                continue
            first = operation[1]
            second = operation[2]
            if first == second:
                answers.append("0")
                continue
            counts = {}
            for node in {first, center, second}:
                counts[working[node]] = counts.get(working[node], 0) + 1
            answers.append(str(pairs_from_counts(counts)))
    elif full_range:
        working = teams[:]
        counts = {}
        happiness = 0
        for team in working:
            happiness += counts.get(team, 0)
            counts[team] = counts.get(team, 0) + 1
        for operation in operations:
            if operation[0] == 1:
                node = operation[1]
                old_team = working[node]
                new_team = operation[2]
                if old_team != new_team:
                    counts[old_team] -= 1
                    happiness -= counts[old_team]
                    happiness += counts.get(new_team, 0)
                    counts[new_team] = counts.get(new_team, 0) + 1
                    working[node] = new_team
            else:
                answers.append(str(happiness))
    else:
        working = teams[:]
        for operation in operations:
            if operation[0] == 1:
                working[operation[1]] = operation[2]
                continue
            start = operation[1]
            finish = operation[2]
            previous = [-2] * node_count
            previous[start] = -1
            queue = deque([start])
            while queue:
                current = queue.popleft()
                if current == finish:
                    break
                for neighbour in adjacency[current]:
                    if previous[neighbour] == -2:
                        previous[neighbour] = current
                        queue.append(neighbour)
            counts = {}
            current = finish
            while current != -1:
                team = working[current]
                counts[team] = counts.get(team, 0) + 1
                current = previous[current]
            answers.append(str(pairs_from_counts(counts)))
    return "\n".join(answers) + ("\n" if answers else "")


SAMPLE = """7 8
0 0 1 2 1 1 2
0 1
1 5
1 2
2 4
2 3
3 6
2 4 5
2 0 6
2 1 3
1 1 2
1 2 2
2 4 5
2 0 6
2 1 3
"""
SAMPLE_OUT = "3\n2\n0\n2\n6\n3\n"
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1 1\n0\n2 0 0\n") == "0\n"
assert oracle("2 2\n0 0\n0 1\n2 0 1\n1 0 1\n") == "1\n"
assert oracle("3 3\n0 0 0\n0 1\n1 2\n2 0 2\n1 2 0\n2 0 2\n") == "3\n3\n"
assert oracle("4 2\n0 1 0 1\n0 1\n1 2\n2 3\n2 0 3\n1 1 0\n") == "2\n"


def render(node_count, teams, edges, operations):
    lines = [f"{node_count} {len(operations)}", " ".join(str(team) for team in teams)]
    lines.extend(f"{first} {second}" for first, second in edges)
    lines.extend(f"{kind} {first} {second}" for kind, first, second in operations)
    return "\n".join(lines) + "\n"


def random_block(rng, count):
    size = rng.choice([1, 2, 3, 5, 10, 25, 50])
    teams = [rng.randint(0, min(MAX_TEAM, max(1, size))) for _ in range(size)]
    edges = [(rng.randint(0, node - 1), node) for node in range(1, size)]
    operations = []
    for _ in range(count):
        if rng.random() < 0.3:
            operations.append((1, rng.randrange(size), rng.randint(0, min(MAX_TEAM, size * 2))))
        else:
            operations.append((2, rng.randrange(size), rng.randrange(size)))
    return render(size, teams, edges, operations)


def exhaustive_blocks():
    trees = [
        [(0, 1), (1, 2)],
        [(0, 2), (2, 1)],
        [(1, 0), (0, 2)],
    ]
    for tree_number, edges in enumerate(trees):
        for mask in range(8):
            teams = [(mask >> bit) & 1 for bit in range(3)]
            operations = []
            for first in range(3):
                for second in range(3):
                    operations.append((2, first, second))
            operations.append((1, 1, 2))
            operations.append((2, 0, 2))
            yield f"t{tree_number}m{mask}", render(3, teams, edges, operations)


def add_named(cls, items):
    for label, text in items:
        suite.add(cls, label, text)


suite = Suite("ADAFTBLL", oracle, ROOT, level=2,
              max_input_bytes=2200000, max_output_bytes=1100000,
              max_total_bytes=96 * 1024 * 1024)
suite.sample(SAMPLE)

add_named("02_tiny", [
    ("one_node", render(1, [0], [], [(2, 0, 0), (1, 0, 5), (2, 0, 0)])),
    ("two_nodes", render(2, [0, 1], [(0, 1)], [(2, 0, 1), (2, 1, 0), (1, 1, 0), (2, 0, 1)])),
    ("three_path", render(3, [0, 0, 1], [(0, 1), (1, 2)], [(2, 0, 2), (1, 1, 0), (2, 0, 2)])),
    ("no_queries", render(2, [0, 0], [(0, 1)], [(1, 0, 1)])),
])

star_edges = [(0, node) for node in range(1, 500)]
add_named("03_boundary", [
    ("star_min_teams", render(500, [0] * 500, star_edges,
                              [(2, 1, 499), (2, 0, 499), (2, 250, 250)])),
    ("max_team_id", render(500, [MAX_TEAM] * 500, star_edges,
                           [(2, 1, 2), (1, 3, 0), (2, 1, 3)])),
    ("long_path", render(500, [index % 3 for index in range(500)],
                         [(index - 1, index) for index in range(1, 500)],
                         [(2, 0, 499), (2, 100, 400)])),
    ("two_nodes", render(2, [MAX_TEAM, 0], [(0, 1)], [(2, 0, 1), (1, 0, 0), (2, 0, 1)])),
])

structured_rng = random.Random(6101)
structured = [
    ("all_equal_path", render(2000, [7] * 2000,
                              [(index - 1, index) for index in range(1, 2000)],
                              [(2, 0, 1999), (2, 500, 1500)])),
    ("alternating_path", render(2000, [index % 2 for index in range(2000)],
                                [(index - 1, index) for index in range(1, 2000)],
                                [(2, 0, 1999), (2, 1, 1998)])),
    ("star", render(2000, [index % 4 for index in range(2000)],
                    [(0, node) for node in range(1, 2000)],
                    [(2, 1, 1999), (2, 0, 1000)])),
    ("binary", render(2000, [index % 5 for index in range(2000)],
                      [((node - 1) // 2, node) for node in range(1, 2000)],
                      [(2, 1999, 1000), (2, 1024, 1023)])),
    ("broom", render(2000, [index % 3 for index in range(2000)],
                     [(index - 1, index) for index in range(1, 1500)] +
                     [(1499, node) for node in range(1500, 2000)],
                     [(2, 0, 1999), (2, 700, 1600)])),
    ("all_distinct", render(2000, list(range(2000)),
                            [(index - 1, index) for index in range(1, 2000)],
                            [(2, 0, 1999), (2, 500, 1500), (1, 700, 3), (2, 0, 1999)])),
]
add_named("04_structured", structured)

adversarial_rng = random.Random(6201)
adversarial = []
star_ops = []
for index in range(20000):
    if index % 2 == 0:
        star_ops.append((2, adversarial_rng.randint(1, 4999), adversarial_rng.randint(1, 4999)))
    else:
        star_ops.append((1, adversarial_rng.randint(0, 4999), adversarial_rng.randint(0, 100)))
adversarial.append(("star_mixed", render(5000, [index % 7 for index in range(5000)],
                                         [(0, node) for node in range(1, 5000)], star_ops)))
full_ops = [(1, index % 5000, (index * 13) % 100) for index in range(10000)]
full_ops += [(2, 0, 4999) for _ in range(10000)]
adversarial.append(("path_full_range", render(5000, [0] * 5000,
                                              [(index - 1, index) for index in range(1, 5000)],
                                              full_ops)))
generic_edges = [(rng_node, node) for node, rng_node in
                 ((node, adversarial_rng.randint(0, node - 1)) for node in range(1, 3000))]
generic_ops = []
for index in range(3000):
    if index % 4 == 0:
        generic_ops.append((1, adversarial_rng.randrange(3000), adversarial_rng.randint(0, 1000)))
    else:
        generic_ops.append((2, adversarial_rng.randrange(3000), adversarial_rng.randrange(3000)))
adversarial.append(("random_tree", render(3000, [index % 11 for index in range(3000)],
                                          generic_edges, generic_ops)))
adversarial.append(("broom", render(3000, [index % 2 for index in range(3000)],
                                    [(index - 1, index) for index in range(1, 2000)] +
                                    [(1999, node) for node in range(2000, 3000)],
                                    [(2, 0, 2999), (2, 1000, 2500)])))
add_named("05_adversarial", adversarial)

suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_blocks)

max_rng = random.Random(6301)
star_edges_big = [(0, node) for node in range(1, MAX_NODES)]
max_operations = []
for index in range(MAX_QUERIES):
    if index % 3 == 0:
        max_operations.append((1, max_rng.randrange(MAX_NODES), max_rng.randint(0, MAX_TEAM)))
    else:
        max_operations.append((2, max_rng.randint(1, MAX_NODES - 1),
                               max_rng.randint(1, MAX_NODES - 1)))
suite.add("08_max_input", "star_mixed", render(
    MAX_NODES, [index % 997 for index in range(MAX_NODES)], star_edges_big, max_operations))

path_edges_big = [(index - 1, index) for index in range(1, MAX_NODES)]
suite.add("09_max_output", "full_range", render(
    MAX_NODES, [0] * MAX_NODES, path_edges_big, [(2, 0, MAX_NODES - 1)] * MAX_QUERIES))

format_cases = [
    ("crlf", SAMPLE.replace("\n", "\r\n")),
    ("tabs", SAMPLE.replace(" ", "\t")),
    ("spare_spaces", "\n".join("  " + line.replace(" ", "   ") + "  " for line in SAMPLE.split("\n"))),
    ("no_final_newline", SAMPLE.rstrip("\n")),
    ("blank_runs", "\n\n" + SAMPLE.replace("\n", "\n\n") + "\n\n"),
]
for label, text in format_cases:
    suite.add("10_format", label, text, raw=True)

repeat_operations = [(1, 10, 1), (2, 0, 20), (1, 10, 0), (2, 0, 20)]
suite.add("11_state", "repeat_block", render(30, [index % 3 for index in range(30)],
                                             [(index - 1, index) for index in range(1, 30)],
                                             repeat_operations * 50))
suite.add("11_state", "same_query", render(2000, [index % 5 for index in range(2000)],
                                           [(index - 1, index) for index in range(1, 2000)],
                                           [(2, 0, 1999)] * 500))
suite.add("11_state", "mixed_blocks", render(500, [index % 7 for index in range(500)],
                                             [(index - 1, index) for index in range(1, 500)],
                                             [(1, index % 500, (index * 3) % 11) for index in range(300)] +
                                             [(2, 0, 499), (2, 250, 250)] * 100))

numeric_rng = random.Random(6401)
add_named("12_numeric", [
    ("max_team", render(2000, [MAX_TEAM] * 2000,
                        [(index - 1, index) for index in range(1, 2000)],
                        [(2, 0, 1999), (1, 1000, 0), (2, 0, 1999)])),
    ("max_pairs", render(2000, [0] * 2000,
                         [(index - 1, index) for index in range(1, 2000)],
                         [(2, 0, 1999)])),
    ("min_pairs", render(2000, list(range(2000)),
                         [(index - 1, index) for index in range(1, 2000)],
                         [(2, 0, 1999)])),
])

suite.add("13_long_run", "star_max", render(
    MAX_NODES, [index % 13 for index in range(MAX_NODES)], star_edges_big,
    [(2, numeric_rng.randint(1, MAX_NODES - 1), numeric_rng.randint(1, MAX_NODES - 1))
     if index % 2 == 0 else (1, numeric_rng.randrange(MAX_NODES), numeric_rng.randint(0, MAX_TEAM))
     for index in range(MAX_QUERIES)]))
suite.add("14_extreme", "max_all", render(
    MAX_NODES, [MAX_TEAM - index % 5000 for index in range(MAX_NODES)], star_edges_big,
    [(2, 1, MAX_NODES - 1) if index % 2 == 0 else (1, index % MAX_NODES, MAX_TEAM - 1)
     for index in range(MAX_QUERIES)]))

suite.add("15_envelope", "no_newline", render(2, [0, 0], [(0, 1)], [(2, 0, 1)]).rstrip("\n"), raw=True)
suite.add("15_envelope", "cr_only", "3 3\r0 0 1\r0 1\r1 2\r2 0 2\r1 1 0\r2 0 2\r", raw=True)
suite.add("15_envelope", "leading_zeros", "0003 0003\n000 000 001\n000 001\n001 002\n002 000 002\n001 001 000\n002 000 002\n", raw=True)

suite.add("16_recursion", "sorted_queries", render(
    MAX_NODES, [index % 3 for index in range(MAX_NODES)], star_edges_big,
    [(2, 1 + index % (MAX_NODES - 1), 1 + (index * 7919) % (MAX_NODES - 1))
     for index in range(MAX_QUERIES)]))
suite.add("17_memory", "star_deck", render(
    MAX_NODES, [0] * MAX_NODES, star_edges_big,
    [(2, 1, MAX_NODES - 1)] * 50000 + [(1, 1, 1)] * 50000))
suite.skip("18_precision", "Every team id, path length and pair count is an integer; the statement has no floating-point value to round.")
suite.skip("19_collision", "The solution stores team counts in a dense index array and never hashes a key, so no colliding key set exists in the statement.")
suite.skip("20_heuristic_trap", "The statement asks for exact pair counts on every path; the block ordering only schedules work and never chooses an answer, so no greedy counterexample exists.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
