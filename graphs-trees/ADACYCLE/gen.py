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

SAMPLE = "5\n0 1 1 1 1\n1 0 0 0 1\n0 0 1 1 0\n0 0 1 0 0\n0 0 0 1 0\n"
SAMPLE_TWO = "5\n0 1 0 0 1\n0 0 1 0 0\n0 0 0 1 0\n0 0 0 0 1\n1 0 0 0 0\n"


def matrix_from_text(text):
    tokens = text.split()
    count = int(tokens[0])
    rows = []
    position = 1
    for _ in range(count):
        rows.append([int(value) for value in tokens[position:position + count]])
        position += count
    return rows


def cycle_lengths(matrix):
    count = len(matrix)
    outgoing = []
    incoming = [0] * count
    for row in range(count):
        bits = 0
        for column in range(count):
            if matrix[row][column]:
                bits |= 1 << column
                incoming[column] |= 1 << row
        outgoing.append(bits)
    answers = []
    for source in range(count):
        back = incoming[source]
        frontier = 1 << source
        visited = frontier
        distance = 0
        result = None
        while True:
            if frontier & back:
                result = distance + 1
                break
            gathered = 0
            bits = frontier
            while bits:
                low = bits & -bits
                gathered |= outgoing[low.bit_length() - 1]
                bits ^= low
            following = gathered & ~visited
            if not following:
                break
            visited |= following
            frontier = following
            distance += 1
        answers.append(result)
    return answers


def brute(matrix):
    count = len(matrix)
    infinity = 10 ** 9
    distance = [[infinity] * count for _ in range(count)]
    for row in range(count):
        distance[row][row] = 0
        for column in range(count):
            if matrix[row][column]:
                distance[row][column] = 1
    for middle in range(count):
        for row in range(count):
            for column in range(count):
                through = distance[row][middle] + distance[middle][column]
                if through < distance[row][column]:
                    distance[row][column] = through
    answers = []
    for source in range(count):
        best = 1 if matrix[source][source] else None
        for target in range(count):
            if target == source or not matrix[target][source]:
                continue
            if distance[source][target] >= infinity:
                continue
            candidate = distance[source][target] + 1
            if best is None or candidate < best:
                best = candidate
        answers.append(best)
    return answers


for trial in range(400):
    generator = random.Random(1200 + trial)
    size = generator.randint(1, 4)
    sample_matrix = [[generator.randint(0, 1) for _ in range(size)] for _ in range(size)]
    assert cycle_lengths(sample_matrix) == brute(sample_matrix), sample_matrix


def oracle(text):
    answers = cycle_lengths(matrix_from_text(text))
    return "\n".join("NO WAY" if answer is None else str(answer) for answer in answers) + "\n"


assert oracle(SAMPLE) == "2\n2\n1\n2\nNO WAY\n"
assert oracle(SAMPLE_TWO) == "2\n5\n5\n5\n2\n"


def document(matrix):
    lines = [str(len(matrix))]
    lines.extend(" ".join(map(str, row)) for row in matrix)
    return "\n".join(lines) + "\n"


def ring(size):
    return [[1 if (column - row) % size == 1 else 0 for column in range(size)]
            for row in range(size)]


def reverse_ring(size):
    return [[1 if (row - column) % size == 1 else 0 for column in range(size)]
            for row in range(size)]


def upper_dag(size):
    return [[1 if column > row else 0 for column in range(size)] for row in range(size)]


def lower_dag(size):
    return [[1 if column < row else 0 for column in range(size)] for row in range(size)]


def identity(size):
    return [[1 if row == column else 0 for column in range(size)] for row in range(size)]


def complete(size):
    return [[1] * size for _ in range(size)]


def star(size):
    matrix = [[0] * size for _ in range(size)]
    for node in range(1, size):
        matrix[0][node] = 1
        matrix[node][0] = 1
    return matrix


def lollipop(path, circle):
    size = path + circle
    matrix = [[0] * size for _ in range(size)]
    for node in range(path - 1):
        matrix[node][node + 1] = 1
    for node in range(path, size):
        matrix[node][path + (node - path + 1) % circle] = 1
    matrix[path - 1][path] = 1
    return matrix


def random_matrix(generator, size, density):
    return [[1 if generator.random() < density else 0 for _ in range(size)]
            for _ in range(size)]


generator = random.Random(20261212)
MAX_MATRIX = random_matrix(generator, 2000, 0.5)
MAX_INPUT = document(MAX_MATRIX)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(upper_dag(2000))
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ADACYCLE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[0]]),
    document([[1]]),
    document([[0, 0, 0], [0, 0, 0], [0, 0, 0]]),
    document([[1, 1, 1], [1, 1, 1], [1, 1, 1]]),
])
suite.add_many("03_boundary", [
    document([[0, 1, 0], [0, 0, 1], [0, 0, 0]]),
    document(identity(3)),
    document([[0, 0, 1], [1, 0, 0], [0, 1, 0]]),
])
suite.add_many("04_structured", [
    document(ring(100)),
    document(reverse_ring(100)),
    document(complete(60)),
    document(star(100)),
    document(identity(100)),
])
suite.add_many("05_adversarial", [
    document(lollipop(1000, 1000)),
    document(ring(1000)),
    document(lower_dag(1000)),
])
suite.random_cases(lambda rng, count: document(random_matrix(
    rng, rng.randint(4, 40), rng.choice([0.05, 0.1, 0.3, 0.5, 0.9]))),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    matrices = [[[first, second], [third, fourth]]
                for first in range(2) for second in range(2)
                for third in range(2) for fourth in range(2)]
    for index, matrix in enumerate(matrices):
        yield f"g{index:03d}", document(matrix)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "dense_half", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_no_way", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 5 \n\n 0 1 1 1 1 \n1 0 0 0 1\n0 0 1 1 0\n0 0 1 0 0\n0 0 0 1 0 \n",
    "5\r\n0 1 1 1 1\r\n1 0 0 0 1\r\n0 0 1 1 0\r\n0 0 1 0 0\r\n0 0 0 1 0\r\n",
    "5\n0\t1\t1\t1\t1\n1\t0\t0\t0\t1\n0\t0\t1\t1\t0\n0\t0\t1\t0\t0\n0\t0\t0\t1\t0\n",
])
suite.add_many("11_state", [
    document([[0, 1, 0], [0, 0, 1], [1, 1, 0]]),
    document([[0, 0, 1], [1, 0, 1], [0, 1, 0]]),
    document(ring(50)),
    document(reverse_ring(50)),
])
suite.add_many("12_numeric", [
    document(complete(500)),
    document(complete(4)),
])
suite.add("13_long_run", "ring_max", document(ring(2000)))
suite.add("14_extreme", "ring_with_loops", document(
    [[1 if row == column or (column - row) % 2000 == 1 else 0 for column in range(2000)]
     for row in range(2000)]))
suite.add("15_envelope", "no_final_newline", "3\n0 1 0\n0 0 1\n1 0 0", raw=True)
suite.add("15_envelope", "tabs_and_crlf", "3\r\n0\t1\t0\r\n0\t0\t1\r\n1\t0\t0\r\n")
suite.add("16_recursion", "ring_odd", document(ring(1999)))
suite.add("17_memory", "dense_quarter", document(random_matrix(random.Random(777), 2000, 0.25)))
suite.add("20_heuristic_trap", "short_chord_after_long_path", document([
    [0, 1, 0, 0, 1],
    [0, 0, 1, 0, 0],
    [0, 0, 0, 1, 0],
    [1, 0, 0, 0, 0],
    [1, 0, 0, 0, 0],
]))
suite.skip("18_precision", "the answer is an exact edge count, with no arithmetic to round")
suite.skip("19_collision", "the graph is scanned by bitset position, with no hashing anywhere")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
