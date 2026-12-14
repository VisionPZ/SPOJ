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

SAMPLE = "2\n1 2\n3 4\n4 3\n2 1\n3\nA 1 1 2\nB 0 1 3\nA 0 0 10\n"


def read_matrix(tokens, position, size):
    matrix = []
    for _ in range(size):
        matrix.append([int(token) for token in tokens[position:position + size]])
        position += size
    return matrix, position


def oracle(text):
    tokens = text.split()
    position = 0
    size = int(tokens[position])
    position += 1
    a, position = read_matrix(tokens, position, size)
    b, position = read_matrix(tokens, position, size)
    count = int(tokens[position])
    position += 1
    column_a = [sum(a[i][j] for i in range(size)) for j in range(size)]
    row_b = [sum(b[i][j] for j in range(size)) for i in range(size)]
    total = sum(column_a[k] * row_b[k] for k in range(size))
    answers = []
    for _ in range(count):
        which = tokens[position]
        i = int(tokens[position + 1])
        j = int(tokens[position + 2])
        value = int(tokens[position + 3])
        position += 4
        if which == "A":
            delta = value - a[i][j]
            a[i][j] = value
            column_a[j] += delta
            total += delta * row_b[j]
        else:
            delta = value - b[i][j]
            b[i][j] = value
            row_b[i] += delta
            total += delta * column_a[i]
        answers.append(str(total))
    return "\n".join(answers) + "\n"


def brute(text):
    tokens = text.split()
    position = 0
    size = int(tokens[position])
    position += 1
    a, position = read_matrix(tokens, position, size)
    b, position = read_matrix(tokens, position, size)
    count = int(tokens[position])
    position += 1
    answers = []
    for _ in range(count):
        which = tokens[position]
        i = int(tokens[position + 1])
        j = int(tokens[position + 2])
        value = int(tokens[position + 3])
        position += 4
        (a if which == "A" else b)[i][j] = value
        total = 0
        for row in range(size):
            for column in range(size):
                total += sum(a[row][k] * b[k][column] for k in range(size))
        answers.append(str(total))
    return "\n".join(answers) + "\n"


def document(size, a, b, queries):
    lines = [str(size)]
    for row in a:
        lines.append(" ".join(str(value) for value in row))
    for row in b:
        lines.append(" ".join(str(value) for value in row))
    lines.append(str(len(queries)))
    for which, i, j, value in queries:
        lines.append(f"{which} {i} {j} {value}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "40\n40\n103\n"

for trial in range(200):
    generator = random.Random(7300 + trial)
    size = generator.randint(1, 4)
    a = [[generator.randint(-9, 9) for _ in range(size)] for _ in range(size)]
    b = [[generator.randint(-9, 9) for _ in range(size)] for _ in range(size)]
    queries = []
    for _ in range(generator.randint(1, 10)):
        queries.append((generator.choice("AB"), generator.randrange(size),
                        generator.randrange(size), generator.randint(-9, 9)))
    text = document(size, a, b, queries)
    assert oracle(text) == brute(text), text

N = 100
Q = 100000

max_queries = []
for index in range(Q):
    which = "A" if index % 2 == 0 else "B"
    value = 1000000 if (index // 2) % 2 == 0 else -1000000
    max_queries.append((which, 99, 99, value))
MAX_INPUT = document(N, [[-1000000] * N for _ in range(N)],
                     [[-1000000] * N for _ in range(N)], max_queries)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

out_queries = []
for index in range(Q):
    if index % 2 == 0:
        out_queries.append(("A", 99 - index % N, index % N, 1000000))
    else:
        out_queries.append(("B", index % N, 99 - index % N, -1000000))
MAX_OUTPUT = document(N, [[1000000] * N for _ in range(N)],
                      [[-1000000] * N for _ in range(N)], out_queries)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

MAX_INPUT_BYTES = max(len(MAX_INPUT), len(MAX_OUTPUT))
MAX_OUTPUT_BYTES = max(len(MAX_INPUT_EXPECTED), len(MAX_OUTPUT_EXPECTED))

suite = Suite("DCEPC12E", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES,
              max_output_bytes=MAX_OUTPUT_BYTES)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(1, [[0]], [[0]], [("A", 0, 0, 0)]),
    document(1, [[-1000000]], [[1000000]], [("B", 0, 0, -1000000)]),
    document(2, [[1, -1], [-1, 1]], [[-1, 1], [1, -1]],
             [("A", 0, 1, 7), ("B", 1, 0, -7)]),
    document(100, [[0] * 100 for _ in range(100)],
             [[0] * 100 for _ in range(100)], [("A", 0, 0, 1)]),
])
suite.add_many("03_boundary", [
    document(1, [[-1000000]], [[-1000000]], [("A", 0, 0, 1000000)]),
    document(2, [[1000000, -1000000], [-1000000, 1000000]],
             [[1000000, -1000000], [-1000000, 1000000]],
             [("A", 0, 0, -1000000), ("B", 1, 1, 1000000),
              ("A", 1, 1, 1000000), ("B", 0, 0, -1000000)]),
    document(100, [[1000000] * 100 for _ in range(100)],
             [[-1000000] * 100 for _ in range(100)],
             [("A", 0, 0, -1000000), ("B", 99, 99, 1000000),
              ("A", 99, 99, -1000000), ("B", 0, 0, 1000000)]),
])
suite.add_many("04_structured", [
    document(10, [[i * 10 + j for j in range(10)] for i in range(10)],
             [[i - j for j in range(10)] for i in range(10)],
             [("A", 0, 0, 5), ("B", 3, 3, -2), ("A", 9, 9, 0)]),
    document(10, [[1000000] * 10 for _ in range(10)],
             [[1000000] * 10 for _ in range(10)],
             [("A", 5, 5, -1000000), ("B", 5, 5, -1000000)]),
    document(10, [[(i + j) % 2 for j in range(10)] for i in range(10)],
             [[(i * j) % 3 for j in range(10)] for i in range(10)],
             [("A", 1, 1, 1000000), ("B", 1, 1, -1000000)]),
])
suite.add_many("05_adversarial", [
    document(2, [[1, 0], [0, 0]], [[0, 0], [0, 1]],
             [("A", 1, 1, 1000000), ("B", 0, 0, -1000000)]),
    document(3, [[1000000, 0, 0], [0, 0, 0], [0, 0, 0]],
             [[0, 0, 0], [0, 0, 0], [0, 0, 1000000]],
             [("A", 0, 0, -1000000), ("B", 2, 2, 1000000)]),
    document(2, [[1, 2], [3, 4]], [[5, 0], [1, 5]],
             [("A", 0, 1, 9), ("B", 0, 0, -9)]),
])


def random_block(generator, count):
    size = generator.randint(1, 12)
    a = [[generator.randint(-1000000, 1000000) for _ in range(size)]
         for _ in range(size)]
    b = [[generator.randint(-1000000, 1000000) for _ in range(size)]
         for _ in range(size)]
    queries = [(generator.choice("AB"), generator.randrange(size),
                generator.randrange(size), generator.randint(-1000000, 1000000))
               for _ in range(count)]
    return document(size, a, b, queries)


suite.random_cases(random_block, seeds=32, per_seed=50)


def exhaustive_blocks():
    queries = [(which, 0, 0, value) for which in "AB" for value in (-2, -1, 0, 1, 2)]
    yield "n1_single", document(1, [[1]], [[-1]], queries)
    queries = [(which, i, j, value) for which in "AB" for i in range(2)
               for j in range(2) for value in (-1, 0, 1)]
    yield "n2_positions", document(2, [[1, 2], [3, 4]], [[5, 6], [7, 8]], queries)
    for av in range(-1, 2):
        for bv in range(-1, 2):
            yield f"pair_{av + 1}{bv + 1}", document(
                1, [[av]], [[bv]], [("A", 0, 0, bv), ("B", 0, 0, av)])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "worst_bytes", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "widest_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 1  2 \n 3 4 \n\n 4 3 \n 2 1 \n 3 \n A 1 1 2 \n B 0 1 3 \n A 0 0 10 \n",
    "2\r\n1 2\r\n3 4\r\n4 3\r\n2 1\r\n1\r\nA 0 1 -5\r\n",
    "2\n1\t2\n3\t4\n4\t3\n2\t1\n2\nB\t1\t1\t-7\nA\t0\t0\t0009\n",
    "1\n+5\n-5\n2\nA 0 0 +3\nB 0 0 -3\n",
])
suite.add_many("11_state", [
    document(2, [[1, 2], [3, 4]], [[5, 6], [7, 8]],
             [("A", 1, 1, 100), ("A", 1, 1, 4), ("B", 0, 0, -5), ("B", 0, 0, 5)]),
    document(1, [[0]], [[0]],
             [("A", 0, 0, 5), ("A", 0, 0, 0), ("B", 0, 0, -3), ("B", 0, 0, 0)]),
])
suite.add("12_numeric", "extreme_products", document(
    100, [[1000000] * 100 for _ in range(100)],
    [[1000000] * 100 for _ in range(100)],
    [("A", 0, 0, -1000000), ("B", 99, 99, -1000000), ("A", 99, 0, -1000000),
     ("B", 0, 99, -1000000), ("A", 50, 50, -1000000), ("B", 50, 50, -1000000)]))
long_queries = [("A" if index % 2 == 0 else "B", 0, 0, (index % 11) - 5)
                for index in range(Q)]
suite.add("13_long_run", "max_queries_min_size",
          document(1, [[3]], [[-2]], long_queries))
extreme_queries = []
for index in range(Q):
    which = "A" if index % 3 == 0 else "B"
    extreme_queries.append((which, 99 if index % 2 == 0 else 0, index % 100,
                            1000000 if index % 5 else -1000000))
suite.add("14_extreme", "combined_maxima", document(
    100, [[1000000 if (i + j) % 2 == 0 else -1000000 for j in range(100)]
          for i in range(100)],
    [[-1000000 if (i + j) % 2 == 0 else 1000000 for j in range(100)]
     for i in range(100)],
    extreme_queries))
suite.add("15_envelope", "no_final_newline",
          "1\n2\n3\n2\nA 0 0 5\nB 0 0 -5", raw=True)
suite.add("15_envelope", "tabs_and_spaces", " 1 \n 2 \n 3 \n 1 \n\tA\t0\t0\t7\t\n")
suite.skip("16_recursion", "the solution scans tokens in flat loops, so there is no recursion or chain depth")
suite.add("17_memory", "full_matrices", document(
    100, [[1000000 - (i * 100 + j) for j in range(100)] for i in range(100)],
    [[(i * 100 + j) - 1000000 for j in range(100)] for i in range(100)],
    [("A", 0, 0, 1000000), ("B", 99, 99, -1000000)]))
precision_queries = [("A" if index % 2 == 0 else "B", (index * 7) % 100,
                      (index * 13) % 100,
                      1000000 if (index // 100) % 2 == 0 else -1000000)
                     for index in range(Q)]
suite.add("18_precision", "signed_accumulation", document(
    100, [[1000000] * 100 for _ in range(100)],
    [[-1000000] * 100 for _ in range(100)], precision_queries))
suite.skip("19_collision", "no hashing or keyed lookup is used, only dense matrix indices")
suite.add("20_heuristic_trap", "marginal_mismatch", document(
    2, [[1, 2], [3, 4]], [[5, 0], [1, 5]],
    [("A", 0, 1, 9), ("B", 0, 0, -9), ("A", 1, 0, 4), ("B", 1, 1, 2)]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
