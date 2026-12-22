#!/usr/bin/env python3
import math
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

import mpmath as mp

CODE = "ELEC"
mp.mp.dps = 40

SAMPLE_INPUT = """5 10 3
3 1 12.317 -0.779
5 3 30.107 0.289
5 1 27.447 -22.649
4 2 15.351 24.371
5 5 19.63 -3.549
2 2 11.841 18.757
4 5 4.834 -16.542
3 5 5.022 -22.387
2 5 24.768 -22.356
5 2 27.351 12.053
1 2
2 3
3 3

10 10 4
9 8 6.36 17.411
1 3 27.596 -6.484
9 10 4.735 -8.282
8 8 6.901 27.939
8 4 14.894 3.729
5 4 14.311 -2.422
10 10 11.009 6.225
4 4 3.196 -32.703
10 9 15.282 -14.799
3 9 20.473 27.158
10 9
8 1
2 9
9 6
"""

SAMPLE_OUTPUT = """23.37 -7.26
19.61 -6.97
0.00 0.00

3.79 -5.46
54.43 38.09
no connection
no connection

"""

MAX_NODES = 100
MAX_CONNECTIONS = 1000
MAX_QUERIES = 10
MIN_PART = 1e-3
MAX_PART = 1e3

MAX_INPUT_BYTES = 120000
MAX_OUTPUT_BYTES = 20000


def fixed2(value):
    scaled = value * 100
    if scaled >= 0:
        rounded = int(mp.floor(scaled + mp.mpf("0.5")))
    else:
        rounded = -int(mp.floor(-scaled + mp.mpf("0.5")))
    sign = "-" if rounded < 0 else ""
    rounded = abs(rounded)
    return f"{sign}{rounded // 100}.{rounded % 100:02d}"


def format_complex(value):
    return fixed2(value.real) + " " + fixed2(value.imag)


def oracle(text):
    tokens = text.split()
    pos = 0
    lines = []
    while pos + 2 < len(tokens):
        node_count = int(tokens[pos])
        connection_count = int(tokens[pos + 1])
        query_count = int(tokens[pos + 2])
        pos += 3
        if node_count == 0 and connection_count == 0 and query_count == 0:
            break
        edges = []
        for _ in range(connection_count):
            first = int(tokens[pos]) - 1
            second = int(tokens[pos + 1]) - 1
            real = mp.mpf(tokens[pos + 2])
            imag = mp.mpf(tokens[pos + 3])
            pos += 4
            if first != second:
                edges.append((first, second, mp.mpc(real, imag)))
        parent = list(range(node_count))

        def find_root(node):
            while parent[node] != node:
                parent[node] = parent[parent[node]]
                node = parent[node]
            return node

        for first, second, _ in edges:
            root_first = find_root(first)
            root_second = find_root(second)
            if root_first != root_second:
                parent[root_first] = root_second
        laplacian_by_component = {}

        def component_data(node):
            root = find_root(node)
            if root not in laplacian_by_component:
                members = [member for member in range(node_count)
                           if find_root(member) == root]
                position = {member: index for index, member in enumerate(members)}
                size = len(members)
                laplacian = mp.matrix(size, size)
                for first, second, impedance_value in edges:
                    if first in position and second in position:
                        admittance = 1 / impedance_value
                        laplacian[position[first], position[first]] += admittance
                        laplacian[position[second], position[second]] += admittance
                        laplacian[position[first], position[second]] -= admittance
                        laplacian[position[second], position[first]] -= admittance
                laplacian_by_component[root] = (laplacian, position, {})
            return laplacian_by_component[root]

        for _ in range(query_count):
            first = int(tokens[pos]) - 1
            second = int(tokens[pos + 1]) - 1
            pos += 2
            if first == second:
                lines.append("0.00 0.00")
            elif find_root(first) != find_root(second):
                lines.append("no connection")
            else:
                laplacian, position, determinant_cache = component_data(first)
                first_index = position[first]
                second_index = position[second]

                def principal_determinant(removed, laplacian=laplacian,
                                          position=position,
                                          determinant_cache=determinant_cache):
                    key = tuple(sorted(removed))
                    if key not in determinant_cache:
                        keep = [index for index in range(len(position))
                                if index not in removed]
                        if keep:
                            minor = mp.matrix([[laplacian[i, j] for j in keep]
                                               for i in keep])
                            determinant_cache[key] = mp.det(minor)
                        else:
                            determinant_cache[key] = mp.mpf(1)
                    return determinant_cache[key]

                numerator = principal_determinant({first_index, second_index})
                denominator = principal_determinant({first_index})
                lines.append(format_complex(numerator / denominator))
        lines.append("")
    return "\n".join(lines) + "\n"


def render_number(value):
    return f"{value:.3f}"


def render_case(node_count, connections, queries):
    lines = [f"{node_count} {len(connections)} {len(queries)}"]
    for first, second, real, imag in connections:
        lines.append(f"{first} {second} {render_number(real)} {render_number(imag)}")
    for first, second in queries:
        lines.append(f"{first} {second}")
    return "\n".join(lines) + "\n"


def document(cases, terminator=True):
    text = "\n".join(cases)
    if terminator:
        text += "0 0 0\n"
    return text


def impedance(rng, low=MIN_PART, high=MAX_PART):
    high = min(high, MAX_PART)
    magnitude = 10 ** rng.uniform(math.log10(low), math.log10(high))
    angle = rng.uniform(0, 2 * math.pi)
    real = magnitude * math.cos(angle)
    imag = magnitude * math.sin(angle)
    if real < 0:
        real = -real
    real = max(min(real, MAX_PART), -MAX_PART)
    imag = max(min(imag, MAX_PART), -MAX_PART)
    if abs(real) < MIN_PART:
        real = MIN_PART if real >= 0 else -MIN_PART
    if abs(imag) < MIN_PART:
        imag = MIN_PART if imag >= 0 else -MIN_PART
    return round(real, 3), round(imag, 3)


def random_connection(rng, node_count, low=MIN_PART, high=MAX_PART):
    first = rng.randint(1, node_count)
    second = rng.randint(1, node_count)
    real, imag = impedance(rng, low, high)
    return first, second, real, imag


def random_case(rng, node_count, connection_count, query_count, low=MIN_PART, high=MAX_PART):
    connections = [random_connection(rng, node_count, low, high)
                   for _ in range(connection_count)]
    queries = [(rng.randint(1, node_count), rng.randint(1, node_count))
               for _ in range(query_count)]
    return render_case(node_count, connections, queries)


def chain_case(rng, node_count, query_count, scale):
    connections = []
    for node in range(1, node_count):
        real, imag = impedance(rng, scale, scale * 10)
        connections.append((node, node + 1, real, imag))
    queries = [(1, node_count)] + [(rng.randint(1, node_count), rng.randint(1, node_count))
                                   for _ in range(query_count - 1)]
    return render_case(node_count, connections, queries)


def random_block(rng, per_seed):
    low, high = (MIN_PART, MAX_PART) if rng.random() < 0.5 else (0.5, 2.0)
    node_count = rng.randint(2, 12)
    query_count = rng.randint(5, MAX_QUERIES)
    connection_count = per_seed - query_count
    return random_case(rng, node_count, connection_count, query_count, low, high)


def exhaustive_inputs():
    choices = [None, (1.5, 0.5), (-2.0, 1.25)]
    pairs = [(1, 2), (2, 3), (1, 3)]
    index = 0
    for first_choice in choices:
        for second_choice in choices:
            for third_choice in choices:
                connections = []
                for (edge, choice) in zip(pairs, (first_choice, second_choice, third_choice)):
                    if choice is not None:
                        connections.append((edge[0], edge[1], choice[0], choice[1]))
                queries = [(1, 3), (1, 1), (2, 3)]
                yield (f"space{index:03d}", document([render_case(3, connections, queries)]))
                index += 1


def build_max_case(rng, node_count, connection_count, query_count):
    connections = [random_connection(rng, node_count) for _ in range(connection_count)]
    queries = [(rng.randint(1, node_count), rng.randint(1, node_count))
               for _ in range(query_count)]
    return render_case(node_count, connections, queries)


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES)

    assert oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT, oracle(SAMPLE_INPUT)
    assert oracle("1 0 0\n0 0 0\n") == "\n"
    assert oracle("2 0 1\n1 2\n0 0 0\n") == "no connection\n\n"
    assert oracle("2 1 1\n1 2 3 4\n1 2\n0 0 0\n") == "3.00 4.00\n\n"

    suite.sample(SAMPLE_INPUT)

    suite.add_many("02_tiny", [
        document([render_case(1, [], [])]),
        document([render_case(1, [], [(1, 1)])]),
        document([render_case(2, [], [(1, 2), (1, 1)])]),
        document([render_case(2, [(1, 2, 0.001, 0.001)], [(1, 2), (2, 1)])]),
        document([render_case(3, [(1, 2, 1.0, 0.5), (2, 3, 1.0, 0.5)], [(1, 3)])]),
    ])

    suite.add_many("03_boundary", [
        document([render_case(2, [(1, 2, 1000.0, 1000.0)], [(1, 2)])]),
        document([render_case(2, [(1, 2, 0.001, -0.001)], [(1, 2)])]),
        document([render_case(MAX_NODES, [], [(1, MAX_NODES), (MAX_NODES, 1), (50, 50)])]),
        document([render_case(2, [(1, 1, 1000.0, 1000.0), (2, 2, 0.001, 0.001),
                                  (1, 2, 1000.0, -1000.0)], [(1, 2)])]),
        document([render_case(MAX_NODES,
                              [(node, node + 1, 1000.0, 1000.0) for node in range(1, MAX_NODES)],
                              [(1, MAX_NODES), (MAX_NODES, MAX_NODES)])]),
    ])

    rng = random.Random(4321)
    suite.add_many("04_structured", [
        chain_case(rng, MAX_NODES, 2, 1.0),
        chain_case(rng, MAX_NODES, 2, 1000.0),
        document([render_case(MAX_NODES, [(1, 2, 7.5, -2.5)] * MAX_CONNECTIONS, [(1, 2)])]),
        document([render_case(2, [(1, 2, 1.5, 0.5), (2, 1, 1.5, 0.5), (1, 2, 3.0, -1.0),
                                  (2, 2, 9.0, 9.0), (1, 1, 4.0, 4.0)], [(1, 2), (2, 1)])]),
        document([render_case(MAX_NODES,
                              [(node, node + 1, 1.0 + (node % 7), 0.5 - (node % 5))
                               for node in range(1, MAX_NODES)], [(1, MAX_NODES)])]),
        document([render_case(MAX_NODES,
                              [(1 + (index % 10), 1 + ((index * 7) % 10), 2.0, 1.0)
                               for index in range(200)],
                              [(1, 10), (2, 9), (5, 5)])]),
    ])

    suite.add_many("05_adversarial", [
        document([build_max_case(rng, MAX_NODES, MAX_CONNECTIONS, 2)]),
        document([render_case(MAX_NODES,
                              [(1, node, 5.0, 2.0) for node in range(2, MAX_NODES + 1)] +
                              [(1, node, 3.0, -1.0) for node in range(2, MAX_NODES + 1)],
                              [(2, MAX_NODES), (1, 50)])]),
        document([render_case(MAX_NODES,
                              [(1, 2, 1000.0, 1000.0)] * 500 +
                              [(1, 2, 0.001, 0.001)] * 499 +
                              [(2, 1, 0.001, -0.001)], [(1, 2)])]),
        document([render_case(4, [(1, 2, 1.0, 1.0), (2, 4, 1.0, 1.0),
                                  (1, 3, 1.0, 1.0), (3, 4, 1.0, 1.0),
                                  (2, 3, 1000.0, 1000.0)], [(1, 4)])]),
    ])

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_inputs)

    max_cases = [build_max_case(rng, MAX_NODES, MAX_CONNECTIONS, 1) for _ in range(6)]
    suite.add("08_max_input", "max_cases", document(max_cases))

    many_small = []
    for index in range(200):
        connections = [(1, 2, 12.5 + index % 7, -3.25 - index % 5),
                       (2, 3, 8.125, 4.75), (3, 4, 0.5 + index % 3, 1.25),
                       (1, 4, 100.0 - index % 9, 33.5)]
        queries = [(1, 4), (1, 2), (2, 3), (3, 4), (1, 3), (2, 4), (1, 1), (2, 2),
                   (3, 3), (4, 4)]
        many_small.append(render_case(4, connections, queries))
    suite.add("09_max_output", "many_queries", document(many_small))

    suite.add_many("10_format", [
        document([render_case(3, [(1, 2, 1.5, 2.5), (2, 3, 3.5, -4.5)], [(1, 3)])],
                 terminator=False).replace("\n", "\r\n") + "0 0 0\r\n",
        " 3\t 2\t 2 \n 1\t2\t1.5\t2.5\n 2  3  3.5  -4.5\n 1 3\n 3 1\n 0 0 0\n",
        "\n\n" + render_case(2, [(1, 2, 1.5, 2.5)], [(1, 2)]) + "\n\n" +
        render_case(2, [(1, 2, 1.5, 2.5)], [(2, 1)]) + "\n\n0 0 0\n",
        "002 001 001\n01 02 1.5 2.5\n01 02\n0 0 0\n",
        "2 1 1\n1 2 1.5 2.5\n1 2",
        "1 0 2\n1 1\n1 1\n0 0 0\n",
    ])

    block_a = render_case(3, [(1, 2, 2.0, 1.0), (2, 3, 4.0, -1.0)], [(1, 3)])
    block_b = render_case(3, [(1, 3, 0.5, 0.25)], [(1, 3), (2, 2)])
    suite.add_many("11_state", [
        document([block_a, block_a]),
        document([block_a, block_b, block_a]),
        document([block_b, block_a, block_b, block_a]),
    ])

    suite.add_many("12_numeric", [
        chain_case(rng, MAX_NODES, 2, 1000.0),
        document([render_case(2, [(1, 2, 0.001, 0.001)] * MAX_CONNECTIONS, [(1, 2)])]),
        document([render_case(4, [(1, 2, -1000.0, 1000.0), (2, 4, -1000.0, -1000.0),
                                  (1, 3, -1000.0, 999.999), (3, 4, -1000.0, 999.999),
                                  (2, 3, 0.001, 0.001)], [(1, 4)])]),
        document([render_case(3, [(1, 2, 500.0, 500.0), (2, 3, 500.0, 500.0),
                                  (1, 3, -999.0, -999.0)], [(1, 3)])]),
    ])

    long_cases = [build_max_case(rng, MAX_NODES, MAX_CONNECTIONS, 2) for _ in range(4)]
    suite.add("13_long_run", "four_max_cases", document(long_cases))

    extreme_rng = random.Random(99)
    extreme_connections = [(extreme_rng.randint(1, MAX_NODES), extreme_rng.randint(1, MAX_NODES),
                            1000.0 if index % 2 else -1000.0,
                            -1000.0 if index % 3 else 999.999)
                           for index in range(MAX_CONNECTIONS)]
    suite.add("14_extreme", "combined_maxima",
              document([render_case(MAX_NODES, extreme_connections,
                                    [(1, MAX_NODES), (2, 99), (3, 98), (4, 97), (5, 96),
                                     (6, 95), (7, 94), (8, 93), (9, 92), (10, 91)])]))

    suite.add("15_envelope", "no_trailing_newline", "2 1 1\n1 2 1.5 2.5\n1 2", raw=True)
    suite.add("15_envelope", "tabs", "2\t1\t1\n1\t2\t1.5\t2.5\n1\t2\n0 0 0\n", raw=True)
    suite.add("15_envelope", "crlf", "2 1 1\r\n1 2 1.5 2.5\r\n1 2\r\n0 0 0\r\n", raw=True)
    suite.add("15_envelope", "trailing_spaces", "2 1 1   \n1 2 1.5 2.5   \n1 2   \n0 0 0   \n", raw=True)
    suite.add("15_envelope", "blank_only_separators",
              "\n\n2\n\n1\n\n1\n\n1 2 1.5 2.5\n\n1 2\n\n0 0 0\n", raw=True)
    suite.add("15_envelope", "long_token",
              "2 1 1\n1 2 1.000000000000000000000001 999.9999999999999999999\n1 2\n0 0 0\n", raw=True)

    suite.add("17_memory", "dense_max",
              document([build_max_case(rng, MAX_NODES, MAX_CONNECTIONS, 2)]))

    suite.add_many("18_precision", [
        document([render_case(MAX_NODES,
                              [(node, node + 1,
                                1000.0 if node % 2 else 0.001,
                                500.0 if node % 3 else -0.0015)
                               for node in range(1, MAX_NODES)], [(1, MAX_NODES)])]),
        document([render_case(2, [(1, 2, 100.0, 0.0), (1, 2, 100.0, 0.0),
                                  (1, 2, 0.1, 0.0)], [(1, 2)])]),
        document([render_case(3, [(1, 2, 1.0, 0.333333), (2, 3, 1.0, 0.666667),
                                  (1, 3, 0.333333, 1.0)], [(1, 3)])]),
        chain_case(rng, MAX_NODES, 2, 0.001),
    ])

    suite.add("20_heuristic_trap", "wheatstone_bridge",
              document([render_case(4, [(1, 2, 1.0, 0.0), (1, 3, 2.0, 0.0),
                                        (2, 4, 2.0, 0.0), (3, 4, 1.0, 0.0),
                                        (2, 3, 1.0, 0.0)], [(1, 4)])]))
    suite.add("20_heuristic_trap", "bridge_with_parallel_pairs",
              document([render_case(4, [(1, 2, 1.0, 1.0), (1, 2, 2.0, 0.5),
                                        (2, 4, 1.0, 2.0), (1, 3, 1.5, -0.5),
                                        (3, 4, 0.5, 1.5), (2, 3, 4.0, 4.0)],
                                    [(1, 4)])]))

    suite.skip("16_recursion",
               "the statement caps nodes at 100 and the elimination runs in flat loops, so no deep recursion is legal")
    suite.skip("19_collision",
               "the program indexes fixed arrays by node number, so there is no hash container to collide")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
