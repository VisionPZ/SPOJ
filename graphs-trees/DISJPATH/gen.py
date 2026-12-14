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

SAMPLE = """3 5
3 4 5
3 4 5
1 2
1 2
1 2
4 5
3 4 5
3 4 5
1 2
1 2
1 2
0 0
"""

SAMPLE_OUT = """Case 1:
1 3 2
1 4 2
1 5 2

Case 2:
Impossible

"""


def solve_case(nodes, routes, adjacency):
    target = []
    capacity = []
    initial = []
    arcs = [[] for _ in range(2 * nodes)]

    def add_arc(start, end, cap):
        index = len(target)
        target.append(end)
        capacity.append(cap)
        initial.append(cap)
        arcs[start].append(index)
        target.append(start)
        capacity.append(0)
        initial.append(0)
        arcs[end].append(index + 1)

    for vertex in range(nodes):
        add_arc(2 * vertex, 2 * vertex + 1, routes if vertex < 2 else 1)
    for vertex in range(nodes):
        for neighbor in adjacency[vertex]:
            add_arc(2 * vertex + 1, 2 * (neighbor - 1), 1)

    source = 0
    sink = 3
    parent = [-1] * (2 * nodes)
    queue = []

    def augment():
        for index in range(len(parent)):
            parent[index] = -1
        queue.clear()
        queue.append(source)
        parent[source] = -2
        position = 0
        while position < len(queue):
            node = queue[position]
            position += 1
            if node == sink:
                break
            for arc in arcs[node]:
                following = target[arc]
                if capacity[arc] > 0 and parent[following] == -1:
                    parent[following] = arc
                    queue.append(following)
        if parent[sink] == -1:
            return 0
        pushed = 10 ** 9
        node = sink
        while node != source:
            arc = parent[node]
            pushed = min(pushed, capacity[arc])
            node = target[arc ^ 1]
        node = sink
        while node != source:
            arc = parent[node]
            capacity[arc] -= pushed
            capacity[arc ^ 1] += pushed
            node = target[arc ^ 1]
        return pushed

    flow = 0
    while flow < routes:
        pushed = augment()
        if pushed == 0:
            break
        flow += pushed
    if flow < routes:
        return None
    paths = []
    for _ in range(routes):
        for index in range(len(parent)):
            parent[index] = -1
        queue.clear()
        queue.append(source)
        parent[source] = -2
        position = 0
        while position < len(queue):
            node = queue[position]
            position += 1
            if node == sink:
                break
            for arc in arcs[node]:
                following = target[arc]
                if (initial[arc] > 0 and capacity[arc] < initial[arc]
                        and parent[following] == -1):
                    parent[following] = arc
                    queue.append(following)
        path_arcs = []
        node = sink
        while node != source:
            arc = parent[node]
            path_arcs.append(arc)
            node = target[arc ^ 1]
        for arc in path_arcs:
            capacity[arc] += 1
            capacity[arc ^ 1] -= 1
        route = [0]
        started = False
        for arc in reversed(path_arcs):
            following = target[arc]
            if following % 2 == 1:
                if not started:
                    started = True
                    continue
                route.append(following // 2)
        paths.append(route)
    return paths


def reference_flow(nodes, routes, adjacency):
    size = 2 * nodes + 2
    source = size - 2
    sink = size - 1
    graph = [[] for _ in range(size)]

    def add(start, end, cap):
        graph[start].append([end, cap, len(graph[end])])
        graph[end].append([start, 0, len(graph[start]) - 1])

    for vertex in range(nodes):
        add(2 * vertex, 2 * vertex + 1, routes if vertex < 2 else 1)
    for vertex in range(nodes):
        for neighbor in adjacency[vertex]:
            add(2 * vertex + 1, 2 * (neighbor - 1), 1)
    add(source, 0, routes)
    add(3, sink, routes)
    flow = 0
    while flow < routes:
        parent = [None] * size
        parent[source] = (None, None)
        queue = [source]
        for node in queue:
            for edge in graph[node]:
                if edge[1] > 0 and parent[edge[0]] is None:
                    parent[edge[0]] = (node, edge)
                    queue.append(edge[0])
        if parent[sink] is None:
            break
        node = sink
        while node != source:
            previous, edge = parent[node]
            edge[1] -= 1
            graph[edge[0]][edge[2]][1] += 1
            node = previous
        flow += 1
    return flow


def all_simple_paths(adjacency):
    paths = []

    def walk(current, visited, trail):
        if current == 1:
            paths.append(trail[:])
            return
        for neighbor in adjacency[current]:
            following = neighbor - 1
            if following not in visited:
                visited.add(following)
                trail.append(following)
                walk(following, visited, trail)
                trail.pop()
                visited.remove(following)

    walk(0, {0}, [0])
    return paths


def brute_possible(nodes, routes, adjacency):
    interiors = [frozenset(path[1:-1]) for path in all_simple_paths(adjacency)]

    def search(index, used):
        if index == routes:
            return True
        for interior in interiors:
            if not (interior & used):
                if search(index + 1, used | interior):
                    return True
        return False

    return search(0, frozenset())


def parse_document(text):
    lines = text.splitlines()
    cases = []
    position = 0
    while position < len(lines):
        tokens = lines[position].split()
        position += 1
        if not tokens:
            continue
        routes = int(tokens[0])
        nodes = int(tokens[1])
        if routes == 0 and nodes == 0:
            break
        adjacency = []
        for _ in range(nodes):
            while position < len(lines) and not lines[position].split():
                position += 1
            adjacency.append([int(value) for value in lines[position].split()])
            position += 1
        cases.append((routes, nodes, adjacency))
    return cases


def parse_output(text):
    answers = []
    for chunk in text.split("Case ")[1:]:
        lines = [line for line in chunk.splitlines()[1:] if line.strip()]
        if lines and lines[0].strip() == "Impossible":
            answers.append(None)
        else:
            answers.append([[int(value) for value in line.split()]
                            for line in lines])
    return answers


def oracle(text):
    answers = []
    for case_number, (routes, nodes, adjacency) in enumerate(
            parse_document(text), start=1):
        paths = solve_case(nodes, routes, adjacency)
        answers.append("Case {}:".format(case_number))
        if paths is None:
            answers.append("Impossible")
        else:
            for path in paths:
                answers.append(" ".join(str(vertex + 1) for vertex in path))
        answers.append("")
    return "\n".join(answers) + "\n"


def check_document(text):
    expected = oracle(text)
    cases = parse_document(text)
    answers = parse_output(expected)
    assert len(cases) == len(answers), (text, expected)
    for (routes, nodes, adjacency), paths in zip(cases, answers):
        reachable = reference_flow(nodes, routes, adjacency) >= routes
        assert reachable == (paths is not None), (text, expected, paths)
        if paths is None:
            continue
        assert len(paths) == routes, (text, expected)
        used = set()
        for path in paths:
            assert path[0] == 1 and path[-1] == 2, (text, path)
            assert len(set(path)) == len(path), (text, path)
            for first, second in zip(path, path[1:]):
                assert second in adjacency[first - 1], (text, path)
            interior = set(path[1:-1])
            assert not (interior & used), (text, path)
            used |= interior
        if nodes <= 6 and routes <= 3:
            assert brute_possible(nodes, routes, adjacency), (text, expected)
    return expected


assert check_document(SAMPLE) == SAMPLE_OUT


def document(cases):
    lines = []
    for routes, adjacency in cases:
        lines.append("{} {}".format(routes, len(adjacency)))
        for neighbors in adjacency:
            lines.append(" ".join(str(value) for value in neighbors))
    lines.append("0 0")
    return "\n".join(lines) + "\n"


def build(nodes, edges, routes):
    adjacency = [[] for _ in range(nodes)]
    for first, second in edges:
        adjacency[first].append(second + 1)
        adjacency[second].append(first + 1)
    assert all(adjacency)
    return routes, adjacency


def chain(nodes):
    return [(index, index + 1) for index in range(nodes - 1)]


def long_chain(nodes):
    if nodes <= 2:
        return [(0, 1)]
    return ([(0, 2)] + [(vertex, vertex + 1) for vertex in range(2, nodes - 1)]
            + [(nodes - 1, 1)])


def cycle(nodes):
    return chain(nodes) + [(nodes - 1, 0)]


def grid(rows, columns):
    edges = []
    for row in range(rows):
        for column in range(columns):
            vertex = row * columns + column
            if column + 1 < columns:
                edges.append((vertex, vertex + 1))
            if row + 1 < rows:
                edges.append((vertex, vertex + columns))
    return edges


def complete(nodes):
    return [(first, second) for first in range(nodes)
            for second in range(first + 1, nodes)]


def corridor_case(lengths):
    edges = []
    next_vertex = 2
    for length in lengths:
        previous = 0
        for _ in range(length):
            edges.append((previous, next_vertex))
            previous = next_vertex
            next_vertex += 1
        edges.append((previous, 1))
    return next_vertex, edges


def random_edges(rng, nodes, extra):
    edges = [(rng.randrange(vertex), vertex) for vertex in range(1, nodes)]
    seen = {tuple(sorted(edge)) for edge in edges}
    attempts = 0
    while extra > 0 and attempts < 400:
        attempts += 1
        first = rng.randrange(nodes)
        second = rng.randrange(nodes)
        if first == second:
            continue
        key = (min(first, second), max(first, second))
        if key in seen:
            continue
        seen.add(key)
        edges.append(key)
        extra -= 1
    return edges


def dense_case(rng, nodes, degree, routes):
    edges = set()
    for vertex in range(1, nodes):
        edges.add((rng.randrange(vertex), vertex))
    target = nodes * degree // 2
    while len(edges) < target:
        first = rng.randrange(nodes)
        second = rng.randrange(nodes)
        if first == second:
            continue
        edges.add((min(first, second), max(first, second)))
    return build(nodes, sorted(edges), routes)


INPUT_RNG = random.Random(20261214)
MAX_INPUT = document([
    dense_case(INPUT_RNG, 5000, 50, 2),
    build(*corridor_case([40] * 100), 100),
    build(5000, long_chain(5000), 1),
])
MAX_INPUT_EXPECTED = check_document(MAX_INPUT)

MAX_OUTPUT = document(
    [build(5000, long_chain(5000), 1) for _ in range(6)]
    + [build(*corridor_case([48] * 100), 100) for _ in range(2)])
MAX_OUTPUT_EXPECTED = check_document(MAX_OUTPUT)

suite = Suite("DISJPATH", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("utf-8")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("utf-8")))

suite.sample(SAMPLE)


def add_case(cls, label, text, raw=False):
    suite.add(cls, label, text, raw=raw, expected=check_document(text))


def add_cases(cls, items):
    for index, item in enumerate(items):
        if isinstance(item, tuple):
            add_case(cls, item[0], item[1], item[2])
        else:
            add_case(cls, "c{:03d}".format(index), item)


add_cases("02_tiny", [
    document([build(2, [(0, 1)], 1)]),
    document([build(2, [(0, 1)], 2)]),
    document([build(2, [(0, 1)], 100)]),
    document([build(3, [(0, 1), (1, 2), (0, 2)], 2)]),
    document([build(3, [(0, 1), (1, 2), (0, 2)], 3)]),
    document([build(4, [(0, 2), (1, 3)], 1)]),
])

add_cases("03_boundary", [
    document([build(*corridor_case([1] * 100), 100)]),
    document([build(*corridor_case([1] * 99), 100)]),
    document([build(101, complete(101), 100)]),
    document([build(101, complete(101), 99)]),
])

add_cases("04_structured", [
    document([build(10, long_chain(10), 1)]),
    document([build(10, cycle(10), 2)]),
    document([build(10, cycle(10), 3)]),
    document([build(12, grid(3, 4), 2)]),
    document([build(5, complete(5), 4)]),
    document([build(5, complete(5), 5)]),
    document([build(15, [(0, vertex) for vertex in range(1, 15)]
                   + [(vertex, 1) for vertex in range(2, 15)], 1)]),
    document([build(9, [(0, vertex) for vertex in range(1, 9)], 2)]),
])

greedy_trap = [(0, 2), (2, 3), (3, 1), (2, 4), (4, 5), (5, 1),
               (0, 6), (6, 3), (3, 7), (7, 1)]
bottleneck = [(0, 2), (2, 1), (0, 3), (3, 2), (2, 4), (4, 1)]

add_cases("05_adversarial", [
    document([build(8, greedy_trap, 2)]),
    document([build(5, bottleneck, 2)]),
    document([build(5, bottleneck, 1)]),
    document([build(*corridor_case([3, 3, 3]), 3)]),
    document([build(*corridor_case([3, 3, 3]), 4)]),
])


def random_document(rng, count):
    cases = []
    used = set()
    while len(cases) < count:
        kind = rng.randrange(5)
        nodes = rng.randint(2, 14)
        if kind == 0:
            edges = random_edges(rng, nodes, 0)
        elif kind == 1:
            edges = random_edges(rng, nodes, rng.randint(1, nodes))
        elif kind == 2:
            edges = chain(nodes)
        elif kind == 3:
            edges = cycle(nodes) if nodes >= 3 else chain(nodes)
        else:
            edges = long_chain(nodes)
        routes = rng.randint(1, 5)
        key = (nodes, tuple(sorted(edges)), routes)
        if key in used:
            continue
        used.add(key)
        cases.append(build(nodes, edges, routes))
    return document(cases)


suite.random_cases(random_document, seeds=32, per_seed=6)


def exhaustive_blocks():
    vertices = 4
    all_edges = [(first, second) for first in range(vertices)
                 for second in range(first + 1, vertices)]
    cases = []
    for mask in range(1 << len(all_edges)):
        edges = [all_edges[index] for index in range(len(all_edges))
                 if mask >> index & 1]
        degree = [0] * vertices
        for first, second in edges:
            degree[first] += 1
            degree[second] += 1
        if min(degree) == 0:
            continue
        for routes in (1, 2):
            cases.append((routes, edges))
    for index in range(0, len(cases), 8):
        chunk = cases[index:index + 8]
        yield "g{:03d}".format(index), document(
            [build(vertices, edges, routes) for routes, edges in chunk])


suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "combined_document", MAX_INPUT,
          expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "long_routes", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)

add_cases("10_format", [
    " 1  2 \n 2 \n 1 \n0 0\n",
    "1\t2\n2\n1\n0 0\n",
    "01 02\n02\n01\n0 0\n",
    document([build(2, [(0, 1)], 1), build(3, [(0, 1), (1, 2), (0, 2)], 2)]),
    "\n1 2\n2\n1\n\n0 0\n",
])

add_cases("11_state", [
    document([build(3, cycle(3), 2), build(3, cycle(3), 2)]),
    document([build(3, cycle(3), 1), build(3, cycle(3), 2),
              build(3, cycle(3), 1)]),
    document([build(5, complete(5), 2), build(5, complete(5), 4)]),
])

add_cases("12_numeric", [
    document([build(5000, long_chain(5000), 100)]),
    document([build(*corridor_case([49] * 100), 100)]),
    document([build(3, [(0, 1), (1, 2), (0, 2)], 100)]),
])

add_case("13_long_run", "three_full_chains",
         document([build(5000, long_chain(5000), 1) for _ in range(3)]))

add_case("14_extreme", "full_floor_plan",
         document([build(*corridor_case([50] * 99 + [48]), 100)]))

add_case("15_envelope", "no_final_newline",
         "1 2\n2\n1\n0 0", raw=True)
add_case("15_envelope", "crlf",
         "1 2\r\n2\r\n1\r\n0 0\r\n")
add_case("15_envelope", "tabs_and_spaces",
         "1\t2\n 2 \n\t1\n0 0\n")

add_case("17_memory", "dense_network",
         document([dense_case(random.Random(777), 5000, 30, 2)]))

add_case("20_heuristic_trap", "chains_around_shortcut",
         document([build(10, greedy_trap + [(0, 8), (8, 9), (9, 1)], 3)]))

suite.skip("16_recursion",
           "the flow search is an iterative BFS queue, so the input depth never touches the call stack")
suite.skip("18_precision",
           "all arithmetic is exact integer capacities and vertex indices, with no floating point")
suite.skip("19_collision",
           "the network is indexed by plain integer arrays, so no hash container exists to collide")

report = suite.write()
print("{} cases across {} classes".format(
    report["case_count"],
    len(set(case["class"] for case in report["cases"]))))
