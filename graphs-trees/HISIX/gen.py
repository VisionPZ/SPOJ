#!/usr/bin/env python3
import random
import re
import sys
from pathlib import Path

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components, dijkstra

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

CODE = "HISIX"
MAX_CASES = 100
MAX_EDGES = 100000
MAX_COST = 1000
MAX_NAME_LENGTH = 10
LETTERS = "abcdefghijklmnopqrstuvwxyz"
TOKEN_PATTERN = re.compile(r"[a-z]+|[0-9]+")
SAMPLE = (
    "3\n"
    "2\n"
    "john judy 1\n"
    "mary peter 1\n"
    "3\n"
    "john judy 7\n"
    "john peter 2\n"
    "judy peter 2\n"
    "7\n"
    "john judy 3\n"
    "katie peter 4\n"
    "john peter 2\n"
    "judy mary 1\n"
    "peter mary 2\n"
    "john katie 1\n"
    "katie mary 1\n"
)


def short_name(index):
    return chr(97 + index // 26 % 26) + chr(97 + index % 26)


def make_name(rng, length=None):
    if length is None:
        length = rng.randint(1, MAX_NAME_LENGTH)
    return "".join(rng.choice(LETTERS) for _ in range(length))


def unique_names(rng, count, length=None, prefix=""):
    names = []
    seen = set()
    while len(names) < count:
        name = prefix + make_name(rng, length)
        if name in seen or len(name) > MAX_NAME_LENGTH:
            continue
        seen.add(name)
        names.append(name)
    return names


def render_case(edges):
    body = "".join(f"{first} {second} {cost}\n" for first, second, cost in edges)
    return f"{len(edges)}\n" + body


def render_input(cases):
    return f"{len(cases)}\n" + "".join(cases)


def separation(pairs):
    ids = {}
    for first_name, second_name, _ in pairs:
        for name in (first_name, second_name):
            if name not in ids:
                ids[name] = len(ids)
    vertex_count = len(ids)
    if vertex_count == 0:
        return 0
    best = {}
    for first_name, second_name, cost in pairs:
        left = ids[first_name]
        right = ids[second_name]
        if left > right:
            left, right = right, left
        key = (left, right)
        if key not in best or cost < best[key]:
            best[key] = cost
    rows = []
    columns = []
    weights = []
    for (left, right), cost in best.items():
        rows.extend((left, right))
        columns.extend((right, left))
        weights.extend((cost, cost))
    graph = csr_matrix(
        (np.array(weights, dtype=np.float64), (np.array(rows), np.array(columns))),
        shape=(vertex_count, vertex_count))
    component_count, _ = connected_components(graph, directed=False)
    if component_count > 1:
        return "INFINITE"
    distances = dijkstra(graph, directed=False)
    return int(distances.max())


def brute_separation(pairs):
    ids = {}
    edges = []
    for first_name, second_name, cost in pairs:
        for name in (first_name, second_name):
            if name not in ids:
                ids[name] = len(ids)
        edges.append((ids[first_name], ids[second_name], cost))
    vertex_count = len(ids)
    if vertex_count == 0:
        return 0
    infinity = 10 ** 18
    distance = [[infinity] * vertex_count for _ in range(vertex_count)]
    for vertex in range(vertex_count):
        distance[vertex][vertex] = 0
    adjacency = [[] for _ in range(vertex_count)]
    for left, right, cost in edges:
        adjacency[left].append(right)
        adjacency[right].append(left)
        if cost < distance[left][right]:
            distance[left][right] = cost
            distance[right][left] = cost
    seen = {0}
    stack = [0]
    while stack:
        vertex = stack.pop()
        for neighbor in adjacency[vertex]:
            if neighbor not in seen:
                seen.add(neighbor)
                stack.append(neighbor)
    if len(seen) != vertex_count:
        return "INFINITE"
    for middle in range(vertex_count):
        for source in range(vertex_count):
            through = distance[source][middle]
            if through == infinity:
                continue
            for target in range(vertex_count):
                candidate = through + distance[middle][target]
                if candidate < distance[source][target]:
                    distance[source][target] = candidate
    return max(max(row) for row in distance)


def oracle(text):
    tokens = TOKEN_PATTERN.findall(text)
    position = 0
    case_count = int(tokens[position])
    position += 1
    lines = []
    for case_index in range(1, case_count + 1):
        edge_count = int(tokens[position])
        position += 1
        pairs = []
        for _ in range(edge_count):
            first_name = tokens[position]
            second_name = tokens[position + 1]
            cost = int(tokens[position + 2])
            position += 3
            pairs.append((first_name, second_name, cost))
        lines.append(f"Case #{case_index}: {separation(pairs)}")
    return "\n".join(lines) + "\n"


def random_case(rng, vertex_range=(2, 8), edge_target=None,
                cost_range=(1, MAX_COST), name_length=None):
    vertex_count = rng.randint(*vertex_range)
    names = unique_names(rng, vertex_count, name_length)
    possible = [(left, right) for left in range(vertex_count)
                for right in range(left + 1, vertex_count)]
    rng.shuffle(possible)
    if edge_target is None:
        edge_count = rng.randint(1, len(possible))
    else:
        edge_count = min(edge_target, len(possible))
    edges = [(names[left], names[right], rng.randint(*cost_range))
             for left, right in possible[:edge_count]]
    rng.shuffle(edges)
    return render_case(edges)


def connected_case(rng, vertex_count, edge_count, cost_range=(1, MAX_COST)):
    names = unique_names(rng, vertex_count, length=MAX_NAME_LENGTH)
    pairs = set()
    edges = []
    for index in range(vertex_count - 1):
        pairs.add((index, index + 1))
        edges.append((names[index], names[index + 1], rng.randint(*cost_range)))
    while len(edges) < edge_count:
        left = rng.randrange(vertex_count)
        right = rng.randrange(vertex_count)
        if left == right:
            continue
        if left > right:
            left, right = right, left
        if (left, right) in pairs:
            continue
        pairs.add((left, right))
        edges.append((names[left], names[right], rng.randint(*cost_range)))
    rng.shuffle(edges)
    return render_case(edges)


def random_block(rng, per_seed):
    cases = []
    for _ in range(rng.randint(1, 3)):
        cases.append(random_case(rng, vertex_range=(25, 80),
                                 edge_target=per_seed, cost_range=(1, MAX_COST)))
    return render_input(cases)


def exhaustive_blocks():
    for vertex_count in (2, 3, 4):
        names = [chr(97 + index) for index in range(vertex_count)]
        possible = [(left, right) for left in range(vertex_count)
                    for right in range(left + 1, vertex_count)]
        for state in range(3 ** len(possible)):
            digits = state
            edges = []
            for left, right in possible:
                kind = digits % 3
                digits //= 3
                if kind > 0:
                    edges.append((names[left], names[right], kind))
            if edges:
                yield edges


def packed_exhaustive():
    cases = [render_case(edges) for edges in exhaustive_blocks()]
    for start in range(0, len(cases), MAX_CASES):
        chunk = cases[start:start + MAX_CASES]
        yield f"pack{start:04d}", render_input(chunk)


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=2700000, max_output_bytes=2000)

    assert oracle(SAMPLE) == (
        "Case #1: INFINITE\nCase #2: 4\nCase #3: 3\n")
    assert separation([("john", "judy", 7), ("john", "peter", 2),
                       ("judy", "peter", 2)]) == 4
    assert separation([("a", "b", 1), ("c", "d", 1)]) == "INFINITE"
    assert separation([("a", "b", 1), ("b", "c", 1), ("a", "c", 1000)]) == 2
    for seed in range(25):
        rng = random.Random(seed)
        pairs = []
        names = unique_names(rng, rng.randint(2, 7), length=2)
        for _ in range(rng.randint(1, 10)):
            left, right = rng.sample(range(len(names)), 2)
            pairs.append((names[left], names[right], rng.randint(1, 50)))
        assert separation(pairs) == brute_separation(pairs), (seed, pairs)

    suite.sample(SAMPLE)

    suite.add("02_tiny", "one_edge", "1\n1\na b 1\n")
    suite.add("02_tiny", "one_edge_max_cost", "1\n1\nq z 1000\n")
    suite.add("02_tiny", "two_components", "1\n2\na b 1\nc d 1\n")
    suite.add("02_tiny", "three_vertex_path", "1\n2\na b 2\nb c 3\n")

    suite.add("03_boundary", "min_cost", "1\n1\nm n 1\n")
    suite.add("03_boundary", "max_cost", "1\n1\nm n 1000\n")
    suite.add("03_boundary", "short_and_long_name", "1\n1\na abcdefghij 7\n")
    suite.add("03_boundary", "max_cost_path", "1\n2\nm n 1000\nn o 1000\n")
    suite.add("03_boundary", "max_cost_star", "1\n3\nhub leafa 1000\nhub leafb 1000\nhub leafc 1000\n")

    rng = random.Random(4242)
    star_names = unique_names(rng, 21, length=5)
    path_names = unique_names(rng, 20, length=5)
    complete_names = unique_names(rng, 10, length=5)
    equal_names = unique_names(rng, 30, length=5)
    cycle_names = unique_names(rng, 25, length=5)
    suite.add("04_structured", "star", render_input([render_case(
        [(star_names[0], star_names[index], rng.randint(1, MAX_COST))
         for index in range(1, 21)])]))
    suite.add("04_structured", "path", render_input([render_case(
        [(path_names[index], path_names[index + 1], rng.randint(1, MAX_COST))
         for index in range(19)])]))
    suite.add("04_structured", "complete_ten", render_input([render_case(
        [(complete_names[left], complete_names[right], rng.randint(1, MAX_COST))
         for left in range(10) for right in range(left + 1, 10)])]))
    suite.add("04_structured", "all_equal", render_input([render_case(
        [(equal_names[index], equal_names[(index + 1) % 30], 5)
         for index in range(30)])]))
    suite.add("04_structured", "cycle", render_input([render_case(
        [(cycle_names[index], cycle_names[(index + 1) % 25], rng.randint(1, MAX_COST))
         for index in range(25)])]))

    long_path_names = unique_names(rng, 200, length=4)
    wide_star_names = unique_names(rng, 101, length=4)
    dense_names = unique_names(rng, 60, length=4)
    detour_names = unique_names(rng, 4, length=6)
    suite.add("05_adversarial", "long_path", render_input([render_case(
        [(long_path_names[index], long_path_names[index + 1], 1000)
         for index in range(199)])]))
    suite.add("05_adversarial", "wide_star", render_input([render_case(
        [(wide_star_names[0], wide_star_names[index], rng.randint(1, MAX_COST))
         for index in range(1, 101)])]))
    suite.add("05_adversarial", "dense_unit", render_input([render_case(
        [(dense_names[left], dense_names[right], 1)
         for left in range(60) for right in range(left + 1, 60)])]))
    suite.add("05_adversarial", "heavy_direct_light_detour", render_input([render_case(
        [(detour_names[0], detour_names[1], 1000),
         (detour_names[1], detour_names[2], 1),
         (detour_names[2], detour_names[3], 1),
         (detour_names[0], detour_names[3], 1000)])]))

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(packed_exhaustive)

    rng = random.Random(808)
    max_cases = []
    for _ in range(MAX_CASES):
        max_cases.append(random_case(rng, vertex_range=(60, 60),
                                     edge_target=1000, name_length=MAX_NAME_LENGTH))
    suite.add("08_max_input", "hundred_cases", render_input(max_cases))
    suite.add("08_max_input", "wide_sparse", render_input([connected_case(rng, 4000, 4000)]))
    suite.add("08_max_input", "wide_dense", render_input([connected_case(rng, 1000, MAX_EDGES)]))

    infinite_cases = []
    for case_index in range(MAX_CASES):
        base = 4 * case_index
        names = [short_name(base + offset) for offset in range(4)]
        infinite_cases.append(render_case(
            [(names[0], names[1], 1), (names[2], names[3], 1)]))
    suite.add("09_max_output", "hundred_infinite", render_input(infinite_cases))

    suite.add("10_format", "spaces", " 1 \n 1 \n a  b  5 \n", raw=True)
    suite.add("10_format", "tabs", "1\n1\na\tb\t5\n", raw=True)
    suite.add("10_format", "carriage_returns", "1\r\n1\r\na b 5\r\n", raw=True)
    suite.add("10_format", "glued_after_weight", "1\n1\na b 5c d 6\n", raw=True)
    suite.add("10_format", "blank_lines_between", "\n1\n\n1\n\na b 5\n\n", raw=True)

    state_names = unique_names(rng, 6, length=5)
    state_a = render_case([(state_names[0], state_names[1], 3),
                           (state_names[1], state_names[2], 4),
                           (state_names[2], state_names[3], 5)])
    state_b = render_case([(state_names[3], state_names[4], 7),
                           (state_names[4], state_names[5], 2)])
    suite.add("11_state", "same_case_many_times", render_input([state_a] * 50))
    suite.add("11_state", "alternating", render_input([state_a, state_b] * 25))
    suite.add("11_state", "mixed_then_repeat",
              render_input([state_a, state_b, state_a, state_b, state_a]))

    numeric_path_names = unique_names(rng, 500, length=3)
    numeric_star_names = unique_names(rng, 40, length=3)
    numeric_complete_names = unique_names(rng, 40, length=3)
    suite.add("12_numeric", "max_cost_path", render_input([render_case(
        [(numeric_path_names[index], numeric_path_names[index + 1], 1000)
         for index in range(499)])]))
    suite.add("12_numeric", "max_cost_star", render_input([render_case(
        [(numeric_star_names[0], numeric_star_names[index], 1000)
         for index in range(1, 40)])]))
    suite.add("12_numeric", "max_cost_complete", render_input([render_case(
        [(numeric_complete_names[left], numeric_complete_names[right], 1000)
         for left in range(40) for right in range(left + 1, 40)])]))
    suite.add("12_numeric", "mixed_one_and_max", render_input([render_case(
        [(numeric_path_names[index], numeric_path_names[index + 1],
          1 if index % 2 == 0 else 1000)
         for index in range(400)])]))

    long_run_cases = [random_case(rng, vertex_range=(80, 80), edge_target=600)
                      for _ in range(MAX_CASES)]
    suite.add("13_long_run", "hundred_dense_cases", render_input(long_run_cases))

    extreme_first = random_case(rng, vertex_range=(350, 350),
                                edge_target=30000, cost_range=(1000, 1000),
                                name_length=MAX_NAME_LENGTH)
    extreme_rest = []
    for case_index in range(MAX_CASES - 1):
        names = unique_names(rng, 3, length=4)
        extreme_rest.append(render_case(
            [(names[0], names[1], 1000), (names[1], names[2], 1000)]))
    suite.add("14_extreme", "combined_maxima",
              render_input([extreme_first] + extreme_rest))

    suite.add("15_envelope", "no_trailing_newline", "1\n1\na b 5", raw=True)
    suite.add("15_envelope", "tabs_carriage_returns", "1\r\n1\r\na\tb\t5\r\n", raw=True)
    suite.add("15_envelope", "leading_zeros", "1\n1\na b 0005\n", raw=True)
    suite.add("15_envelope", "zero_padded_token", "1\n1\na b " + "0" * 400 + "7\n", raw=True)
    suite.add("15_envelope", "trailing_spaces", "1\n1\na b 5 \n \n", raw=True)
    suite.add("15_envelope", "blank_only_separators", "\n\n1\n\n1\n\na b 5\n\n", raw=True)

    memory_names = unique_names(rng, 900, length=MAX_NAME_LENGTH)
    memory_pairs = [(left, right) for left in range(900) for right in range(left + 1, 900)]
    rng.shuffle(memory_pairs)
    memory_edges = [(memory_names[left], memory_names[right], rng.randint(1, MAX_COST))
                    for left, right in memory_pairs[:MAX_EDGES]]
    suite.add("17_memory", "max_matrix", render_input([render_case(memory_edges)]))

    collision_prefix = "abcdefgh"
    collision_names = unique_names(rng, 300, length=2, prefix=collision_prefix)
    collision_pairs = [(left, right) for left in range(300) for right in range(left + 1, 300)]
    rng.shuffle(collision_pairs)
    suite.add("19_collision", "shared_prefix_names", render_input([render_case(
        [(collision_names[left], collision_names[right], rng.randint(1, MAX_COST))
         for left, right in collision_pairs[:1000]])]))

    trap_names = unique_names(rng, 5, length=3)
    suite.add("20_heuristic_trap", "heavy_direct_edge", render_input([render_case(
        [(trap_names[0], trap_names[1], 1), (trap_names[1], trap_names[2], 1),
         (trap_names[0], trap_names[2], 1000)])]))
    suite.add("20_heuristic_trap", "hop_greedy", render_input([render_case(
        [(trap_names[0], trap_names[1], 1), (trap_names[1], trap_names[2], 1),
         (trap_names[2], trap_names[3], 1), (trap_names[3], trap_names[4], 1),
         (trap_names[0], trap_names[4], 1000), (trap_names[0], trap_names[2], 500)])]))

    suite.skip("16_recursion",
               "The separation search uses an explicit heap and flat loops over vertices; the statement defines no recursive structure.")
    suite.skip("18_precision",
               "Every connection cost is an integer from 1 to 1000; the statement has no floating point values.")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
