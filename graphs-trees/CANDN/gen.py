#!/usr/bin/env python3
import heapq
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

SAMPLE = (
    "5 3 2 1 6\n"
    "3 4 10\n"
    "4 5 10\n"
    "5 1 3\n"
    "5 2 4\n"
    "1 3 23\n"
    "2 3 24\n"
    "8 1 7 8 8\n"
    "1 2 1\n"
    "2 4 1\n"
    "2 3 1\n"
    "4 5 1\n"
    "3 5 1\n"
    "5 6 1\n"
    "6 8 1\n"
    "6 7 1\n"
    "-1 -1 -1 -1 -1\n"
)

MAX_JUNCTIONS = 5000
MAX_STREETS = 150000
MAX_LENGTH = 10000


def build_adjacency(junction_count, edges):
    adjacency = [[] for _ in range(junction_count + 1)]
    for first, second, length in edges:
        adjacency[first].append((second, length))
        adjacency[second].append((first, length))
    return adjacency


def dijkstra(junction_count, adjacency, source):
    distance = [None] * (junction_count + 1)
    distance[source] = 0
    pending = [(0, source)]
    while pending:
        current, junction = heapq.heappop(pending)
        if current != distance[junction]:
            continue
        for neighbor, length in adjacency[junction]:
            candidate = current + length
            if distance[neighbor] is None or candidate < distance[neighbor]:
                distance[neighbor] = candidate
                heapq.heappush(pending, (candidate, neighbor))
    return distance


def solve_case(junction_count, bar, charly, nito, edges):
    adjacency = build_adjacency(junction_count, edges)
    from_bar = dijkstra(junction_count, adjacency, bar)
    from_charly = dijkstra(junction_count, adjacency, charly)
    from_nito = dijkstra(junction_count, adjacency, nito)
    charly_distance = from_bar[charly]
    nito_distance = from_bar[nito]
    together = 0
    for junction in range(1, junction_count + 1):
        if from_bar[junction] is None:
            continue
        if from_charly[junction] is None or from_nito[junction] is None:
            continue
        if from_bar[junction] + from_charly[junction] != charly_distance:
            continue
        if from_bar[junction] + from_nito[junction] != nito_distance:
            continue
        together = max(together, from_bar[junction])
    return together, charly_distance - together, nito_distance - together


def parse_cases(text):
    tokens = text.split()
    position = 0
    cases = []
    while position < len(tokens):
        junction_count = int(tokens[position])
        position += 1
        if junction_count == -1:
            break
        bar = int(tokens[position])
        charly = int(tokens[position + 1])
        nito = int(tokens[position + 2])
        street_count = int(tokens[position + 3])
        position += 4
        edges = []
        for _ in range(street_count):
            edges.append((int(tokens[position]), int(tokens[position + 1]),
                          int(tokens[position + 2])))
            position += 3
        cases.append((junction_count, bar, charly, nito, edges))
    return cases


def oracle(text):
    lines = []
    for case in parse_cases(text):
        together, charly_alone, nito_alone = solve_case(*case)
        lines.append(f"{together} {charly_alone} {nito_alone}\n")
    return "".join(lines)


def document(cases):
    parts = []
    for junction_count, bar, charly, nito, edges in cases:
        parts.append(f"{junction_count} {bar} {charly} {nito} {len(edges)}\n")
        for first, second, length in edges:
            parts.append(f"{first} {second} {length}\n")
    parts.append("-1 -1 -1 -1 -1\n")
    return "".join(parts)


def connected(case):
    junction_count, bar, charly, nito, edges = case
    adjacency = build_adjacency(junction_count, edges)
    seen = {bar}
    pending = [bar]
    while pending:
        junction = pending.pop()
        for neighbor, _ in adjacency[junction]:
            if neighbor not in seen:
                seen.add(neighbor)
                pending.append(neighbor)
    return charly in seen and nito in seen


def brute_together(case):
    junction_count, bar, charly, nito, edges = case
    adjacency = build_adjacency(junction_count, edges)

    def shortest_paths(source, target):
        distance = dijkstra(junction_count, adjacency, source)
        if distance[target] is None:
            return []
        paths = []
        path = [source]

        def walk(junction, travelled):
            if junction == target:
                paths.append(list(path))
                return
            for neighbor, length in adjacency[junction]:
                if distance[neighbor] == travelled + length:
                    path.append(neighbor)
                    walk(neighbor, travelled + length)
                    path.pop()

        walk(source, 0)
        return paths

    charly_paths = shortest_paths(bar, charly)
    nito_paths = shortest_paths(bar, nito)
    best = 0
    for first_path in charly_paths:
        for second_path in nito_paths:
            travelled = 0
            for step in range(1, min(len(first_path), len(second_path))):
                if first_path[step] != second_path[step]:
                    break
                previous = first_path[step - 1]
                current = first_path[step]
                travelled += next(length for neighbor, length
                                  in adjacency[previous] if neighbor == current)
            best = max(best, travelled)
    return best


for trial in range(150):
    generator = random.Random(9100 + trial)
    junction_count = generator.randint(3, 6)
    possible = [(a, b) for a in range(1, junction_count + 1)
                for b in range(a + 1, junction_count + 1)]
    street_count = generator.randint(2, min(len(possible), 7))
    pairs = generator.sample(possible, street_count)
    edges = [(a, b, generator.randint(1, 5)) for a, b in pairs]
    bar, charly, nito = generator.sample(range(1, junction_count + 1), 3)
    case = (junction_count, bar, charly, nito, edges)
    if not connected(case):
        continue
    expected = solve_case(*case)[0]
    assert expected == brute_together(case), case

assert oracle(SAMPLE) == "20 4 3\n4 1 1\n"

generator = random.Random(20261214)


def random_case(rng, max_junctions=30, max_streets=120, max_length=MAX_LENGTH):
    junction_count = rng.randint(3, max_junctions)
    bar, charly, nito = rng.sample(range(1, junction_count + 1), 3)
    pairs = {}

    def add_path(source, target):
        nodes = [source]
        current = source
        while current != target:
            options = [node for node in range(1, junction_count + 1)
                       if node not in nodes]
            following = rng.choice(options)
            key = (min(current, following), max(current, following))
            if key not in pairs:
                pairs[key] = rng.randint(1, max_length)
            nodes.append(following)
            current = following

    add_path(bar, charly)
    add_path(bar, nito)
    possible = junction_count * (junction_count - 1) // 2
    street_count = rng.randint(len(pairs), min(possible, max_streets))
    while len(pairs) < street_count:
        first = rng.randint(1, junction_count)
        second = rng.randint(1, junction_count)
        if first == second:
            continue
        key = (min(first, second), max(first, second))
        if key in pairs:
            continue
        pairs[key] = rng.randint(1, max_length)
    edges = [(a, b, length) for (a, b), length in pairs.items()]
    rng.shuffle(edges)
    return (junction_count, bar, charly, nito, edges)


def path_case(junction_count, bar, charly, nito, length=MAX_LENGTH):
    edges = [(node, node + 1, length) for node in range(1, junction_count)]
    return (junction_count, bar, charly, nito, edges)


def max_edges(seed, weight_for):
    rng = random.Random(seed)
    pairs = set()
    edges = []
    while len(edges) < MAX_STREETS:
        first = rng.randint(1, MAX_JUNCTIONS)
        second = rng.randint(1, MAX_JUNCTIONS)
        if first == second:
            continue
        key = (min(first, second), max(first, second))
        if key in pairs:
            continue
        pairs.add(key)
        edges.append((first, second, weight_for(rng)))
    return edges


MAX_INPUT = document([(MAX_JUNCTIONS, 1, 2, 3,
                       max_edges(1, lambda rng: rng.randint(1, MAX_LENGTH)))])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

branch = [(node, node + 1, MAX_LENGTH) for node in range(1, 3000)]
branch += [(node, node + 1, MAX_LENGTH) for node in range(3000, 4000)]
branch += [(node, node + 1, MAX_LENGTH) for node in range(4000, 5000)]
MAX_OUTPUT = document([(5000, 1, 4000, 5000, branch)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("CANDN", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(3, 1, 2, 3, [(1, 2, 1), (2, 3, 1)])]),
    document([(3, 2, 1, 3, [(1, 2, 5), (2, 3, 7)])]),
    document([(3, 1, 3, 2, [(1, 3, 4), (3, 2, 6)])]),
    document([(3, 1, 2, 3, [(1, 2, 1), (2, 3, 1), (1, 3, 1)])]),
])
suite.add_many("03_boundary", [
    document([(MAX_JUNCTIONS, 1, 2, 3, [(1, 2, 1), (2, 3, 1)])]),
    document([(MAX_JUNCTIONS, 4998, 4999, 5000, [(4998, 4999, MAX_LENGTH), (4999, 5000, MAX_LENGTH)])]),
    document([(4, 1, 2, 3, [(1, 2, 1), (2, 3, 1)])]),
    document([(3, 1, 2, 3, [(1, 2, MAX_LENGTH), (2, 3, MAX_LENGTH), (1, 3, MAX_LENGTH)])]),
])
suite.add_many("04_structured", [
    document([path_case(10, 1, 10, 5, length=1)]),
    document([(10, 1, 10, 5, [(node + 1, node, 1) for node in range(1, 10)])]),
    document([(10, 1, 5, 7, [(1, node, node) for node in range(2, 11)])]),
    document([(12, 1, 5, 9, [(node, node % 12 + 1, 3) for node in range(1, 13)])]),
    document([path_case(500, 1, 500, 250, length=MAX_LENGTH)]),
])
suite.add_many("05_adversarial", [
    document([(6, 1, 5, 6, [(1, 2, 10), (1, 3, 10), (2, 4, 10), (3, 4, 10),
                           (4, 5, 10), (4, 6, 10)])]),
    document([(6, 1, 5, 6, [(1, 2, 5), (2, 5, 5), (1, 3, 5), (3, 6, 5),
                           (2, 3, 1)])]),
    document([(7, 1, 6, 7, [(1, 2, 1), (2, 3, 1), (3, 6, 1), (1, 4, 1),
                           (4, 5, 1), (5, 7, 1), (3, 5, 1)])]),
    document([(8, 1, 6, 8, [(1, 2, 4), (2, 3, 4), (3, 6, 4), (1, 4, 4),
                           (4, 5, 4), (5, 8, 4), (3, 5, 4), (2, 4, 4)])]),
])


def exhaustive_blocks():
    base = [(1, 2), (1, 3), (2, 3)]
    cases = []
    for options in itertools.product((0, 1, 2), repeat=3):
        edges = [(a, b, weight) for (a, b), weight in zip(base, options) if weight]
        if len(edges) < 2:
            continue
        for bar, charly, nito in itertools.permutations((1, 2, 3)):
            case = (3, bar, charly, nito, edges)
            if connected(case):
                cases.append(case)
    for index in range(0, len(cases), 27):
        yield f"g{index:03d}", document(cases[index:index + 27])


suite.exhaustive_cases(exhaustive_blocks)
suite.random_cases(
    lambda rng, count: document([random_case(rng) for _ in range(count)]),
    seeds=32, per_seed=4)
suite.add("08_max_input", "full_graph", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "long_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "4  1 2 3 3\n1 2 1\n2 3 1\n3 4 1\n-1 -1 -1 -1 -1\n",
    "4 1 2 3 3\r\n1 2 1\r\n2 3 1\r\n3 4 1\r\n-1 -1 -1 -1 -1\r\n",
    "  4 1 2 3 3  \n 1 2 1 \n 2 3 1 \n 3 4 1 \n-1 -1 -1 -1 -1\n",
])
suite.add_many("11_state", [
    document([(5, 1, 2, 3, [(1, 2, 7), (2, 3, 7), (3, 4, 7), (4, 5, 7)]),
              (5, 1, 2, 3, [(1, 2, 7), (2, 3, 7), (3, 4, 7), (4, 5, 7)])]),
    document([(5, 1, 2, 3, [(1, 2, 7), (2, 3, 7), (3, 4, 7), (4, 5, 7)]),
              (5, 1, 2, 3, [(4, 5, 7), (3, 4, 7), (2, 3, 7), (1, 2, 7)])]),
])
suite.add_many("12_numeric", [
    document([path_case(MAX_JUNCTIONS, 1, MAX_JUNCTIONS, MAX_JUNCTIONS - 1)]),
    document([(4, 1, 3, 4, [(1, 2, MAX_LENGTH), (2, 3, MAX_LENGTH),
                           (1, 4, MAX_LENGTH), (4, 3, MAX_LENGTH - 1)])]),
    document([(3, 1, 2, 3, [(1, 2, MAX_LENGTH), (2, 3, MAX_LENGTH),
                           (1, 3, MAX_LENGTH - 1)])]),
])
suite.add("13_long_run", "twenty_paths",
           document([path_case(MAX_JUNCTIONS, 1, MAX_JUNCTIONS, 2500)
                     for _ in range(20)]))
suite.add("14_extreme", "max_everything",
           document([(MAX_JUNCTIONS, 1, 2, 3,
                      max_edges(2, lambda rng: MAX_LENGTH))]))
suite.add("15_envelope", "no_final_newline",
          "3 1 2 3 2\n1 2 5\n2 3 7\n-1 -1 -1 -1 -1", raw=True)
suite.add("15_envelope", "tabs",
          "3\t1\t2\t3\t2\n1\t2\t5\n2\t3\t7\n-1\t-1\t-1\t-1\t-1\n")
suite.add("15_envelope", "trailing_spaces",
          "3 1 2 3 2 \n1 2 5 \n2 3 7 \n-1 -1 -1 -1 -1 \n")
suite.skip("16_recursion", "the solution is an iterative Dijkstra with no recursive calls")
suite.add("17_memory", "max_allocation",
          document([(MAX_JUNCTIONS, 1, 2, 3,
                     max_edges(3, lambda rng: 1))]))
suite.add("18_precision", "long_weight_chain",
          document([path_case(MAX_JUNCTIONS, 1, MAX_JUNCTIONS, MAX_JUNCTIONS // 2,
                              length=MAX_LENGTH)]))
suite.skip("19_collision", "no hashing or unordered containers appear in the solution")
suite.add_many("20_heuristic_trap", [
    document([(6, 1, 4, 6, [(1, 2, 1), (2, 3, 1), (3, 4, 1), (1, 5, 1),
                           (5, 6, 1), (3, 6, 1)])]),
    document([(7, 1, 6, 7, [(1, 2, 3), (2, 6, 3), (1, 3, 3), (3, 7, 3),
                           (2, 4, 3), (4, 7, 3), (3, 5, 3), (5, 6, 3)])]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
