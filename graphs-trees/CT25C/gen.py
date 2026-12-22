#!/usr/bin/env python3
import random
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

CODE = "CT25C"
SAMPLE = "3\n0 4 5\n4 0 9\n5 9 0\n2\n2 3 8\n1 2 1\n"
MAX_INPUT_BYTES = 630000
MAX_OUTPUT_BYTES = 3600


def floyd(matrix, cityCount):
    for mid in range(cityCount):
        column = matrix[:, mid].reshape(cityCount, 1)
        row = matrix[mid, :].reshape(1, cityCount)
        np.minimum(matrix, column + row, out=matrix)
    return matrix


def oracle(text):
    tokens = text.split()
    cursor = 0
    cityCount = int(tokens[cursor])
    cursor += 1
    edges = np.empty((cityCount, cityCount), dtype=np.int64)
    for rowIndex in range(cityCount):
        for columnIndex in range(cityCount):
            edges[rowIndex, columnIndex] = int(tokens[cursor])
            cursor += 1
    queryCount = int(tokens[cursor])
    cursor += 1
    roads = []
    for _ in range(queryCount):
        roads.append((int(tokens[cursor]) - 1, int(tokens[cursor + 1]) - 1,
                      int(tokens[cursor + 2])))
        cursor += 3
    answers = []
    for fromCity, toCity, length in roads:
        if length < edges[fromCity, toCity]:
            edges[fromCity, toCity] = length
            edges[toCity, fromCity] = length
        distances = floyd(edges.copy(), cityCount)
        answers.append(str(int(distances.sum()) // 2))
    return "\n".join(answers) + "\n"


def render(cityCount, matrix, roads):
    lines = [str(cityCount)]
    for rowIndex in range(cityCount):
        lines.append(" ".join(str(int(value)) for value in matrix[rowIndex]))
    lines.append(str(len(roads)))
    for fromCity, toCity, length in roads:
        lines.append(f"{fromCity + 1} {toCity + 1} {length}")
    return "\n".join(lines) + "\n"


def path_matrix(cityCount, weight=1000):
    matrix = np.zeros((cityCount, cityCount), dtype=np.int64)
    for left in range(cityCount):
        for right in range(cityCount):
            matrix[left, right] = abs(left - right) * weight
    return matrix


def complete_matrix(cityCount, weight=1000):
    matrix = np.full((cityCount, cityCount), weight, dtype=np.int64)
    np.fill_diagonal(matrix, 0)
    return matrix


def star_matrix(cityCount, weight=1000):
    matrix = np.full((cityCount, cityCount), 2 * weight, dtype=np.int64)
    np.fill_diagonal(matrix, 0)
    matrix[0, :] = weight
    matrix[:, 0] = weight
    matrix[0, 0] = 0
    return matrix


def ring_matrix(cityCount, weight=1000):
    matrix = np.zeros((cityCount, cityCount), dtype=np.int64)
    for left in range(cityCount):
        for right in range(cityCount):
            gap = abs(left - right)
            matrix[left, right] = min(gap, cityCount - gap) * weight
    return matrix


def random_distance_matrix(rng, cityCount, maxWeight):
    infinity = 10 ** 9
    adjacency = np.full((cityCount, cityCount), infinity, dtype=np.int64)
    np.fill_diagonal(adjacency, 0)
    order = list(range(cityCount))
    rng.shuffle(order)
    for index in range(1, cityCount):
        left = order[index]
        right = order[rng.randrange(index)]
        weight = rng.randint(1, maxWeight)
        adjacency[left, right] = weight
        adjacency[right, left] = weight
    for _ in range(rng.randint(0, cityCount)):
        left = rng.randrange(cityCount)
        right = rng.randrange(cityCount)
        if left == right:
            continue
        weight = rng.randint(1, maxWeight)
        if weight < adjacency[left, right]:
            adjacency[left, right] = weight
            adjacency[right, left] = weight
    return floyd(adjacency, cityCount)


def random_block(rng, per_seed):
    cityCount = rng.randint(2, 8)
    matrix = random_distance_matrix(rng, cityCount, 30)
    roads = []
    for _ in range(rng.randint(1, per_seed)):
        left = rng.randrange(cityCount)
        right = rng.randrange(cityCount)
        while right == left:
            right = rng.randrange(cityCount)
        roads.append((left, right, rng.randint(1, 30)))
    return render(cityCount, matrix, roads)


def exhaustive_inputs():
    for weight in range(1, 6):
        matrix = np.array([[0, weight], [weight, 0]], dtype=np.int64)
        for length in range(1, 6):
            yield f"pair_{weight}_{length}", render(2, matrix, [(0, 1, length)])


assert oracle(SAMPLE) == "17\n12\n"
assert oracle(render(4, path_matrix(4), [(0, 3, 500)])) == "6500\n"
assert oracle(render(3, complete_matrix(3, 1000), [(0, 2, 1)])) == "2001\n"

suite = Suite(CODE, oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES)

suite.sample(SAMPLE)

suite.add("02_tiny", "two_cities_improve",
          render(2, np.array([[0, 2], [2, 0]], dtype=np.int64), [(0, 1, 6)]))
suite.add("02_tiny", "two_cities_equal",
          render(2, np.array([[0, 7], [7, 0]], dtype=np.int64), [(0, 1, 7)]))
suite.add("02_tiny", "two_cities_parallel",
          render(2, complete_matrix(2, 1000), [(0, 1, 1), (1, 0, 1), (0, 1, 2)]))
suite.add("02_tiny", "three_cities_reverse_road",
          render(3, path_matrix(3, 5), [(2, 0, 1)]))
suite.add("02_tiny", "two_cities_long_road",
          render(2, np.array([[0, 3], [3, 0]], dtype=np.int64), [(0, 1, 1000)]))

suite.add("03_boundary", "minimum_weight_maximum_road",
          render(2, np.array([[0, 1], [1, 0]], dtype=np.int64), [(0, 1, 1000)]))
suite.add("03_boundary", "maximum_weight_minimum_road",
          render(2, complete_matrix(2, 1000), [(0, 1, 1)]))
suite.add("03_boundary", "max_cities_path_one_road",
          render(300, path_matrix(300), [(0, 299, 1)]))
suite.add("03_boundary", "max_cities_complete_one_road",
          render(300, complete_matrix(300), [(0, 299, 999)]))
suite.add("03_boundary", "three_cities_all_max",
          render(3, complete_matrix(3, 1000), [(0, 1, 1000), (1, 2, 1000), (0, 2, 1)]))

suite.add("04_structured", "path_sorted",
          render(10, path_matrix(10, 10), [(0, 9, 5)]))
suite.add("04_structured", "star_clustered",
          render(10, star_matrix(10, 10), [(1, 2, 3), (3, 4, 3), (5, 6, 19)]))
suite.add("04_structured", "complete_equal",
          render(10, complete_matrix(10, 7), [(0, 1, 7), (2, 3, 6), (4, 5, 8)]))
suite.add("04_structured", "ring_alternating",
          render(12, ring_matrix(12, 9), [(0, 6, 1), (1, 7, 1), (2, 8, 1)]))
suite.add("04_structured", "duplicate_roads",
          render(6, path_matrix(6, 4), [(0, 5, 2), (0, 5, 2), (0, 5, 3), (5, 0, 1)]))
suite.add("04_structured", "all_distinct_weights",
          render(8, random_distance_matrix(random.Random(11), 8, 1000),
                 [(0, 7, 3), (1, 6, 4), (2, 5, 5)]))
suite.add("04_structured", "not_shortest_matrix",
          render(3, np.array([[0, 4, 20], [4, 0, 4], [20, 4, 0]], dtype=np.int64),
                 [(0, 2, 10)]))

suite.add("05_adversarial", "star_center_shortcuts",
          render(300, star_matrix(300), [(0, city, 1) for city in range(1, 300)]))
suite.add("05_adversarial", "path_reverse_shortcuts",
          render(200, path_matrix(200), [(199 - city, 199, 1) for city in range(100)]))
suite.add("05_adversarial", "complete_descending_roads",
          render(250, complete_matrix(250), [(city % 250, (city * 7 + 3) % 250, 1000 - city % 999)
                                             for city in range(300)]))

suite.random_cases(random_block, seeds=32, per_seed=200)

suite.exhaustive_cases(exhaustive_inputs)

suite.add("08_max_input", "max_cities_path",
          render(300, path_matrix(300), [(0, 299, 1000)]))

suite.add("09_max_output", "max_cities_many_queries",
          render(300, path_matrix(300), [(city, city + 1, 1000) for city in range(299)] +
                 [(0, 299, 1000)]))

suite.add("10_format", "blank_lines_and_spaces",
          "3\n\n0 4 5\n4 0 9\n5 9 0\n\n2\n\n2 3 8\n1 2 1\n\n")
suite.add("10_format", "tabs_between_values",
          "3\n0\t4\t5\n4\t0\t9\n5\t9\t0\n2\n2\t3\t8\n1\t2\t1\n")
suite.add("10_format", "trailing_spaces",
          "3\n0 4 5  \n4 0 9 \n5 9 0\n2\n2 3 8 \n1 2 1\n")
suite.add("10_format", "repeated_cases_inside",
          render(3, path_matrix(3, 5), [(0, 1, 5), (1, 2, 5), (0, 2, 5), (0, 1, 4)]))

suite.add("11_state", "same_road_ten_times",
          render(5, path_matrix(5, 100), [(a, b, 1) for a, b in [(0, 4), (4, 0)] for _ in range(5)]))
suite.add("11_state", "mixed_blocks",
          render(6, complete_matrix(6, 50),
                 [(0, 1, 50), (0, 1, 49), (2, 3, 50), (2, 3, 10), (0, 1, 49), (4, 5, 1)]))
suite.add("11_state", "alternating_improve_reset",
          render(8, path_matrix(8, 10),
                 [(0, 7, 10), (0, 7, 9), (1, 6, 10), (1, 6, 8), (0, 7, 9), (2, 5, 1)]))

suite.add("12_numeric", "max_sum_path",
          render(300, path_matrix(300), [(0, 1, 1000), (0, 299, 1)]))
suite.add("12_numeric", "max_sum_complete",
          render(300, complete_matrix(300), [(0, 1, 1000)]))
suite.add("12_numeric", "max_weight_long_chain",
          render(300, path_matrix(300), [(city, 299, 1) for city in range(0, 300, 7)]))

suite.add("13_long_run", "max_cities_random_roads",
          render(300, complete_matrix(300),
                 [(city % 300, (city * 13 + 7) % 300 if (city * 13 + 7) % 300 != city % 300
                   else (city + 1) % 300, 1 + city % 1000) for city in range(300)]))

suite.add("14_extreme", "max_cities_path_shortcut_every_city",
          render(300, path_matrix(300), [(0, city, 1) for city in range(1, 300)]))

suite.add("15_envelope", "no_trailing_newline",
          "3\n0 4 5\n4 0 9\n5 9 0\n1\n2 3 8", raw=True)
suite.add("15_envelope", "leading_zeros",
          "0003\n0000 0004 0005\n0004 0000 0009\n0005 0009 0000\n0001\n0002 0003 0008\n", raw=True)
suite.add("15_envelope", "tabs_and_crlf",
          "3\r\n0\t4\t5\r\n4\t0\t9\r\n5\t9\t0\r\n1\r\n2\t3\t8\r\n", raw=True)
suite.add("15_envelope", "trailing_spaces_raw",
          "3\n0 4 5   \n4 0 9   \n5 9 0   \n1\n2 3 8   ", raw=True)
suite.add("15_envelope", "blank_only_separators",
          "\n\n3\n\n0 4 5\n\n4 0 9\n\n5 9 0\n\n1\n\n2 3 8\n\n", raw=True)

suite.add("17_memory", "max_cities_complete_two_roads",
          render(300, complete_matrix(300), [(0, 299, 1000), (1, 298, 1)]))

suite.skip("16_recursion",
           "the program runs flat Floyd-Warshall loops over a city matrix; the statement has no recursive structure")
suite.skip("18_precision",
           "all values are integers and the program adds them exactly; the statement has no floating-point values")
suite.skip("19_collision",
           "the program stores distances in a fixed array indexed by city pair; no hash container is involved")
suite.skip("20_heuristic_trap",
           "the program computes exact all-pairs shortest paths; there is no heuristic choice to trap")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
