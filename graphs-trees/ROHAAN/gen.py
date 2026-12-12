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

SAMPLE = "1\n3\n0 1 1\n1 0 1\n1 9 0\n2\n2 1\n3 2\n"


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    lines = []
    for case_index in range(1, case_count + 1):
        station_count = int(tokens[position])
        position += 1
        distance = []
        for _ in range(station_count):
            distance.append([int(value) for value in tokens[position:position + station_count]])
            position += station_count
        for middle in range(station_count):
            through = distance[middle]
            for start in range(station_count):
                row = distance[start]
                reach = row[middle]
                for end in range(station_count):
                    candidate = reach + through[end]
                    if candidate < row[end]:
                        row[end] = candidate
        order_count = int(tokens[position])
        position += 1
        total = 0
        for _ in range(order_count):
            source = int(tokens[position]) - 1
            destination = int(tokens[position + 1]) - 1
            position += 2
            total += distance[source][destination]
        lines.append(f"Case #{case_index}: {total}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "Case #1: 3\n"


def document(cases):
    text = f"{len(cases)}\n"
    for matrix, orders in cases:
        text += f"{len(matrix)}\n"
        for row in matrix:
            text += " ".join(map(str, row)) + "\n"
        text += f"{len(orders)}\n"
        for source, destination in orders:
            text += f"{source} {destination}\n"
    return text


def uniform(n, weight):
    return [[0 if i == j else weight(i, j) for j in range(n)] for i in range(n)]


def chain_matrix(n, step):
    return [[0 if i == j else (step if abs(i - j) == 1 else 1000000)
             for j in range(n)] for i in range(n)]


def star_matrix(n, weight):
    return [[0 if i == j else (weight if i == 0 or j == 0 else 1000000)
             for j in range(n)] for i in range(n)]


def random_case(rng):
    n = rng.randint(2, 50)
    matrix = uniform(n, lambda i, j: rng.randint(1, 1000000))
    orders = [(rng.randint(1, n), rng.randint(1, n)) for _ in range(rng.randint(1, 50))]
    return matrix, orders


MAX_MATRIX = uniform(50, lambda i, j: 1000000)
MAX_ORDERS = [(index % 50 + 1, (index * 7) % 50 + 1) for index in range(50)]
MAX_INPUT = document([(MAX_MATRIX, MAX_ORDERS)] * 50)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

OUTPUT_MATRIX = uniform(50, lambda i, j: 200000)
OUTPUT_ORDERS = [(1, 2)] * 50
MAX_OUTPUT = document([(OUTPUT_MATRIX, OUTPUT_ORDERS)] * 50)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ROHAAN", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([([[0]], [(1, 1)])]),
    document([([[0, 5], [7, 0]], [(1, 2), (2, 1)])]),
    document([([[0, 1], [1, 0]], [(1, 1)])]),
    document([([[0, 2], [3, 0]], [(2, 2)])]),
])
suite.add_many("03_boundary", [
    document([(uniform(50, lambda i, j: 1), [(1, 50)] * 50)]),
    document([(uniform(50, lambda i, j: 1000000), [(50, 1)] * 50)]),
    document([(uniform(2, lambda i, j: 1000000), [(1, 2), (2, 1)])]),
    document([(uniform(50, lambda i, j: 1 if (i + j) % 2 else 1000000), [(1, 50), (50, 1)])]),
])
suite.add_many("04_structured", [
    document([(chain_matrix(50, 1000), [(1, 50), (50, 1)])]),
    document([(star_matrix(50, 7), [(1, 25), (25, 1), (25, 49)])]),
    document([(uniform(50, lambda i, j: (i * 31 + j * 17) % 1000000 + 1), [(1, 50)] * 10)]),
    document([(uniform(20, lambda i, j: 5), [(1, 20)] * 20)]),
    document([(uniform(3, lambda i, j: (i + j) % 2 + 1), [(1, 2), (2, 3), (3, 1)])]),
])
suite.add_many("05_adversarial", [
    document([([[0, 9, 1], [9, 0, 9], [1, 9, 0]], [(1, 2), (3, 2)])]),
    document([(uniform(50, lambda i, j: 1000000 if j == (i + 1) % 50 else 1), [(1, 2)])]),
    document([([[0, 1000000, 1000000, 1000000],
                [1, 0, 1000000, 1000000],
                [1, 1, 0, 1000000],
                [1, 1, 1, 0]], [(4, 1), (3, 1), (2, 1)])]),
    document([(uniform(50, lambda i, j: (51 - i) * (j + 1)), [(1, 50), (50, 1)])]),
])

suite.random_cases(lambda rng, count: document(
    [random_case(rng) for _ in range(4)]), seeds=32, per_seed=4)


def exhaustive_blocks():
    cases = []
    for first in (1, 2, 5):
        for second in (1, 2, 5):
            cases.append(([[0, first], [second, 0]], [(1, 2), (2, 1)]))
    for first in (1, 4):
        for second in (1, 4):
            for third in (1, 4):
                cases.append(([[0, first, 4], [second, 0, third], [first, second, 0]],
                              [(1, 2), (2, 3), (3, 1)]))
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "fifty_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "largest_totals", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n 0  1  1 \n 1 0 1 \n 1 9 0 \n 2 \n 2 1 \n 3 2 \n",
    "1\r\n3\r\n0 1 1\r\n1 0 1\r\n1 9 0\r\n2\r\n2 1\r\n3 2\r\n",
    "2\n1\n0\n1\n1 1\n1\n0\n1\n1 1\n",
])
suite.add_many("11_state", [
    document([([[0, 3], [4, 0]], [(1, 2)]), ([[0, 3], [4, 0]], [(1, 2)]),
              ([[0, 3], [4, 0]], [(1, 2)])]),
    document([(uniform(50, lambda i, j: 1000000), [(1, 50)]),
              (uniform(2, lambda i, j: 1), [(1, 2)])]),
    document([([[0, 3], [4, 0]], [(1, 2)]), ([[0, 3], [4, 0]], [(2, 1)])]),
])
suite.add_many("12_numeric", [
    document([(uniform(50, lambda i, j: 1000000), [(1, 50), (50, 1)])]),
    document([([[0, 1000000], [1000000, 0]], [(1, 2), (2, 1), (1, 1)])]),
])
LONG_MATRIX = chain_matrix(50, 1)
LONG_ORDERS = [(index % 50 + 1, 50 - index % 50) for index in range(50)]
suite.add("13_long_run", "chain_repeated", document([(LONG_MATRIX, LONG_ORDERS)] * 50))
suite.add("14_extreme", "combined_maxima",
          document([(MAX_MATRIX, [(1, 50)] * 50)] * 50))
suite.add("15_envelope", "no_final_newline", "1\n2\n0 5\n5 0\n1\n1 2", raw=True)
suite.add("15_envelope", "tabs", "1\n2\n0\t5\n5\t0\n1\n1\t2\n")
suite.add("15_envelope", "crlf", "1\r\n2\r\n0 5\r\n5 0\r\n1\r\n1 2\r\n")
suite.add("15_envelope", "leading_zeros", "01\n02\n0 05\n05 0\n01\n01 02\n")
suite.skip("16_recursion", "Floyd-Warshall is three nested index loops, with no recursion to deepen")
suite.skip("17_memory", "the state is a 50x50 matrix of 64-bit integers, under 20 KB in total")
PRECISION = document([(chain_matrix(50, 1000000), [(1, 50)] * 50)])
suite.add("18_precision", "int32_overflow_total", PRECISION)
suite.skip("19_collision", "the algorithm uses no hashing or keyed lookup that could collide")
suite.add_many("20_heuristic_trap", [
    document([([[0, 7, 2], [7, 0, 7], [2, 7, 0]], [(1, 2), (3, 2), (2, 1)])]),
    document([(uniform(50, lambda i, j: 1000000 if j == i + 1 else 1), [(1, 50), (2, 50)])]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
