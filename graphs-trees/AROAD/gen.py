#!/usr/bin/env python3
import itertools
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent
INF = 10 ** 9


def oracle(text):
    tokens = text.split()
    cursor = 0
    case_count = int(tokens[cursor]); cursor += 1
    answers = []
    for _ in range(case_count):
        city_count = int(tokens[cursor]); cursor += 1
        road_count = int(tokens[cursor]); cursor += 1
        capital_limit = int(tokens[cursor]); cursor += 1
        root_cost = [INF] * (city_count + 1)
        internal = []
        for _ in range(road_count):
            endpoint_a = int(tokens[cursor]); cursor += 1
            endpoint_b = int(tokens[cursor]); cursor += 1
            road_weight = int(tokens[cursor]); cursor += 1
            if endpoint_a == endpoint_b:
                continue
            if endpoint_a == 1 or endpoint_b == 1:
                neighbor = endpoint_b if endpoint_a == 1 else endpoint_a
                root_cost[neighbor] = min(root_cost[neighbor], road_weight)
            else:
                internal.append((endpoint_a, endpoint_b, road_weight))
        if city_count == 1:
            answers.append("0")
            continue
        candidates = []
        neighbors = [city for city in range(2, city_count + 1) if root_cost[city] < INF]
        for size in range(1, min(capital_limit, len(neighbors)) + 1):
            for chosen in itertools.combinations(neighbors, size):
                parent = list(range(city_count + 1))
                def find(node):
                    while parent[node] != node:
                        parent[node] = parent[parent[node]]
                        node = parent[node]
                    return node
                links = [(0, city, root_cost[city]) for city in chosen]
                links.extend(internal)
                links.sort(key=lambda edge: edge[2])
                total = 0
                for endpoint_a, endpoint_b, road_weight in links:
                    root_a = find(endpoint_a)
                    root_b = find(endpoint_b)
                    if root_a != root_b:
                        parent[root_a] = root_b
                        total += road_weight
                connected = len({find(city) for city in [0] + list(range(2, city_count + 1))}) == 1
                if connected:
                    candidates.append(total)
        answers.append(str(min(candidates)) if candidates else "NONE")
    return "\n".join(answers) + "\n"


def brute(text):
    tokens = text.split()
    cursor = 0
    case_count = int(tokens[cursor]); cursor += 1
    answers = []
    for _ in range(case_count):
        city_count = int(tokens[cursor]); cursor += 1
        road_count = int(tokens[cursor]); cursor += 1
        capital_limit = int(tokens[cursor]); cursor += 1
        edges = []
        for _ in range(road_count):
            endpoint_a = int(tokens[cursor]); cursor += 1
            endpoint_b = int(tokens[cursor]); cursor += 1
            road_weight = int(tokens[cursor]); cursor += 1
            if endpoint_a != endpoint_b:
                edges.append((endpoint_a, endpoint_b, road_weight))
        best = INF
        for chosen in itertools.combinations(edges, city_count - 1):
            parent = list(range(city_count + 1))
            def find(node):
                while parent[node] != node:
                    parent[node] = parent[parent[node]]
                    node = parent[node]
                return node
            okay = True
            for endpoint_a, endpoint_b, road_weight in chosen:
                root_a = find(endpoint_a)
                root_b = find(endpoint_b)
                if root_a == root_b:
                    okay = False
                    break
                parent[root_a] = root_b
            if not okay:
                continue
            degree = sum(1 for endpoint_a, endpoint_b, _ in chosen
                         if endpoint_a == 1 or endpoint_b == 1)
            if degree > capital_limit:
                continue
            best = min(best, sum(road_weight for _, _, road_weight in chosen))
        if best == INF:
            answers.append("0" if city_count == 1 else "NONE")
        else:
            answers.append(str(best))
    return "\n".join(answers) + "\n"


def render(cases):
    blocks = []
    for city_count, road_count, capital_limit, roads in cases:
        lines = [f"{city_count} {road_count} {capital_limit}"]
        lines.extend(f"{endpoint_a} {endpoint_b} {road_weight}" for endpoint_a, endpoint_b, road_weight in roads)
        blocks.append("\n".join(lines))
    return str(len(cases)) + "\n" + "\n\n".join(blocks) + "\n"


def write(name, cases):
    input_text = render(cases)
    (ROOT / "in" / f"{name}.txt").write_text(input_text)
    (ROOT / "out" / f"{name}.out").write_text(oracle(input_text))


SAMPLE_INPUT = """4
4 5 0
1 2 1
1 3 1
1 4 2
2 3 2
3 4 1000

4 5 1
1 2 1
1 3 1
1 4 2
2 3 2
3 4 1000

4 5 2
1 2 1
1 3 1
1 4 2
2 3 2
3 4 1000

4 5 3
1 2 1
1 3 1
1 4 2
2 3 2
3 4 1000
"""
SAMPLE_OUTPUT = "NONE\n1003\n5\n4\n"

assert oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT
assert oracle("1\n1 0 0\n") == "0\n"
assert oracle("1\n3 0 1\n") == "NONE\n"
assert oracle("1\n4 6 3\n" + "\n".join(
    f"{a} {b} 1" for a, b in [(1, 2), (1, 3), (1, 4), (2, 3), (2, 4), (3, 4)]) + "\n") == "3\n"

rng_check = random.Random(11)
for _ in range(120):
    city_count = rng_check.randint(1, 6)
    pairs = [(a, b) for a in range(1, city_count + 1) for b in range(a + 1, city_count + 1)]
    rng_check.shuffle(pairs)
    road_count = rng_check.randint(0, min(len(pairs), 7))
    roads = [(a, b, rng_check.randint(0, 6)) for a, b in pairs[:road_count]]
    capital_limit = rng_check.randint(0, 3)
    text = render([(city_count, road_count, capital_limit, roads)])
    assert oracle(text) == brute(text), (text, oracle(text), brute(text))


def random_case(rng, city_count, road_count, capital_limit):
    pairs = [(a, b) for a in range(1, city_count + 1) for b in range(a + 1, city_count + 1)]
    rng.shuffle(pairs)
    roads = [(a, b, rng.randint(0, 10000)) for a, b in pairs[:road_count]]
    return city_count, len(roads), capital_limit, roads


(ROOT / "in").mkdir(exist_ok=True)
(ROOT / "out").mkdir(exist_ok=True)
(ROOT / "in" / "1_sample.txt").write_text(SAMPLE_INPUT)
(ROOT / "out" / "1_sample.out").write_text(SAMPLE_OUTPUT)

write("2_edges", [
    random_case(random.Random(1), 1, 0, 0),
    (3, 0, 1, []),
    (3, 1, 3, [(1, 2, 5)]),
    (4, 2, 2, [(1, 2, 7), (3, 4, 1)]),
    random_case(random.Random(2), 4, 4, 1),
    (4, 5, 2, [(1, 2, 1), (1, 2, 9), (2, 3, 2), (3, 4, 3), (1, 4, 100)]),
])

wide_rng = random.Random(20261122)
write("3_wide", [random_case(wide_rng, 9, 18, wide_rng.randint(1, 4)) for _ in range(12)])

random_rng = random.Random(5150)
write("4_random", [random_case(random_rng, random_rng.randint(5, 9), random_rng.randint(3, 18),
                               random_rng.randint(0, 4)) for _ in range(20)])

io_rng = random.Random(987654)
write("5_io", [random_case(io_rng, 9, 12, io_rng.randint(2, 4)) for _ in range(40)])
