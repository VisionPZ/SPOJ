#!/usr/bin/env python3
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MOD = 10007


def oracle_case(node_count, edges):
    adjacency = [[] for _ in range(node_count + 1)]
    for first, second in edges:
        adjacency[first].append(second)
        adjacency[second].append(first)
    parent = [0] * (node_count + 1)
    order = []
    stack = [1]
    parent[1] = -1
    while stack:
        node = stack.pop()
        order.append(node)
        for neighbor in adjacency[node]:
            if neighbor != parent[node]:
                parent[neighbor] = node
                stack.append(neighbor)
    inside_size = [0] * (node_count + 1)
    outside_size = [0] * (node_count + 1)
    inside_ways = [1] * (node_count + 1)
    outside_ways = [1] * (node_count + 1)
    for node in reversed(order):
        inside_size[node] = 1
        outside_size[node] = 0
        for child in adjacency[node]:
            if child == parent[node]:
                continue
            inside_size[node] += outside_size[child]
            inside_ways[node] = inside_ways[node] * outside_ways[child] % MOD
            if inside_size[child] > outside_size[child]:
                outside_size[node] += inside_size[child]
                outside_ways[node] = outside_ways[node] * inside_ways[child] % MOD
            elif outside_size[child] > inside_size[child]:
                outside_size[node] += outside_size[child]
                outside_ways[node] = outside_ways[node] * outside_ways[child] % MOD
            else:
                outside_size[node] += inside_size[child]
                tied = (inside_ways[child] + outside_ways[child]) % MOD
                outside_ways[node] = outside_ways[node] * tied % MOD
    if inside_size[1] > outside_size[1]:
        independent_size = inside_size[1]
        independent_ways = inside_ways[1]
    elif outside_size[1] > inside_size[1]:
        independent_size = outside_size[1]
        independent_ways = outside_ways[1]
    else:
        independent_size = inside_size[1]
        independent_ways = (inside_ways[1] + outside_ways[1]) % MOD
    return node_count - independent_size, independent_ways % MOD


def oracle(text):
    tokens = text.split()
    cursor = 0
    case_count = int(tokens[cursor])
    cursor += 1
    answers = []
    for _ in range(case_count):
        node_count = int(tokens[cursor])
        cursor += 1
        edges = []
        for _ in range(node_count - 1):
            first = int(tokens[cursor])
            second = int(tokens[cursor + 1])
            cursor += 2
            edges.append((first, second))
        minimum, ways = oracle_case(node_count, edges)
        answers.append(f"{minimum} {ways}")
    return "\n".join(answers) + "\n"


def brute_force(node_count, edges):
    best_size = node_count + 1
    best_count = 0
    for mask in range(1 << node_count):
        size = bin(mask).count("1")
        if size > best_size:
            continue
        if all(mask & (1 << (first - 1)) or mask & (1 << (second - 1))
               for first, second in edges):
            if size < best_size:
                best_size = size
                best_count = 0
            best_count += 1
    return best_size, best_count % MOD


def write(name, cases):
    body = []
    for node_count, edges in cases:
        body.append(str(node_count) + "\n")
        body.extend(f"{first} {second}\n" for first, second in edges)
    input_text = str(len(cases)) + "\n" + "".join(body)
    (ROOT / "in" / f"{name}.txt").write_text(input_text)
    (ROOT / "out" / f"{name}.out").write_text(oracle(input_text))


def random_tree(node_count, rng):
    return [(rng.randint(1, index - 1), index) for index in range(2, node_count + 1)]


SAMPLE_INPUT = "2\n4\n1 2\n2 3\n3 4\n3\n1 2\n1 3\n"
assert oracle(SAMPLE_INPUT) == "2 3\n1 1\n"
assert oracle_case(1, []) == (0, 1)
assert oracle_case(2, [(1, 2)]) == (1, 2)

rng = random.Random(918273)
for _ in range(300):
    node_count = rng.randint(1, 14)
    edges = random_tree(node_count, rng)
    assert oracle_case(node_count, edges) == brute_force(node_count, edges)


def build():
    path_four = [(1, 2), (2, 3), (3, 4)]
    star_three = [(1, 2), (1, 3)]
    write("2_edges", [
        (1, []), (2, [(1, 2)]), (3, star_three), (4, path_four),
        (5, [(1, 2), (2, 3), (3, 4), (4, 5)]),
        (6, [(1, 2), (1, 3), (1, 4), (4, 5), (4, 6)]),
        (7, [(1, 2), (2, 3), (2, 4), (4, 5), (4, 6), (6, 7)]),
    ])
    large = 100010
    write("3_wide", [
        (large, [(index, index + 1) for index in range(1, large)]),
        (large, [(1, index) for index in range(2, large + 1)]),
        (large, random_tree(large, rng)),
    ])
    random_cases = []
    for _ in range(12):
        node_count = rng.randint(200, 3000)
        random_cases.append((node_count, random_tree(node_count, rng)))
    write("4_random", random_cases)
    io_cases = []
    for _ in range(5):
        node_count = 100000
        io_cases.append((node_count, random_tree(node_count, rng)))
    write("5_io", io_cases)


(ROOT / "in").mkdir(exist_ok=True)
(ROOT / "out").mkdir(exist_ok=True)
(ROOT / "in" / "1_sample.txt").write_text(SAMPLE_INPUT)
(ROOT / "out" / "1_sample.out").write_text(oracle(SAMPLE_INPUT))
build()
