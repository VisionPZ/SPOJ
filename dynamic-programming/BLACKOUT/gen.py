#!/usr/bin/env python3
import random
import sys
from itertools import accumulate
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "3 3 2 20\n1 2 3\n4 5 6\n7 8 9\n1 1 3 3\n1 1 2 2\n"
SAMPLE2 = "4 3 3 76\n1 4 9\n5 5 2\n2 1 9\n9 1 9\n2 1 4 3\n1 1 4 3\n2 1 3 2\n"


def tokens(text):
    for line in text.splitlines():
        for token in line.split():
            yield token


def solve(text):
    stream = tokens(text)
    n = int(next(stream))
    m = int(next(stream))
    q = int(next(stream))
    k = int(next(stream))
    prefix = [[0] * (m + 1)]
    for _ in range(n):
        row = [int(next(stream)) for _ in range(m)]
        running = list(accumulate(row))
        previous = prefix[-1]
        prefix.append([0] + [above + right for above, right in zip(previous[1:], running)])
    dp = [0] * (k + 1)
    for _ in range(q):
        r1 = int(next(stream))
        c1 = int(next(stream))
        r2 = int(next(stream))
        c2 = int(next(stream))
        if r1 > r2:
            r1, r2 = r2, r1
        if c1 > c2:
            c1, c2 = c2, c1
        weight = prefix[r2][c2] - prefix[r1 - 1][c2] - prefix[r2][c1 - 1] + prefix[r1 - 1][c1 - 1]
        area = (r2 - r1 + 1) * (c2 - c1 + 1)
        if weight > k:
            continue
        for capacity in range(k, weight - 1, -1):
            candidate = dp[capacity - weight] + area
            if candidate > dp[capacity]:
                dp[capacity] = candidate
    return f"{dp[k]}\n"


def brute(text):
    stream = iter(text.split())
    n = int(next(stream))
    m = int(next(stream))
    q = int(next(stream))
    k = int(next(stream))
    grid = [[int(next(stream)) for _ in range(m)] for _ in range(n)]
    items = []
    for _ in range(q):
        r1 = int(next(stream))
        c1 = int(next(stream))
        r2 = int(next(stream))
        c2 = int(next(stream))
        if r1 > r2:
            r1, r2 = r2, r1
        if c1 > c2:
            c1, c2 = c2, c1
        weight = sum(grid[i][j] for i in range(r1 - 1, r2) for j in range(c1 - 1, c2))
        items.append((weight, (r2 - r1 + 1) * (c2 - c1 + 1)))
    best = 0
    for mask in range(1 << q):
        total_weight = 0
        total_area = 0
        for index, (weight, area) in enumerate(items):
            if mask >> index & 1:
                total_weight += weight
                total_area += area
        if total_weight <= k and total_area > best:
            best = total_area
    return f"{best}\n"


for trial in range(200):
    generator = random.Random(9100 + trial)
    n = generator.randint(1, 4)
    m = generator.randint(1, 4)
    q = generator.randint(1, 8)
    grid = [[generator.randint(0, 3) for _ in range(m)] for _ in range(n)]
    queries = []
    for _ in range(q):
        r1 = generator.randint(1, n)
        r2 = generator.randint(1, n)
        c1 = generator.randint(1, m)
        c2 = generator.randint(1, m)
        queries.append((r1, c1, r2, c2))
    k = generator.randint(0, 8)
    text = f"{n} {m} {q} {k}\n"
    text += "".join(" ".join(map(str, row)) + "\n" for row in grid)
    text += "".join(" ".join(map(str, query)) + "\n" for query in queries)
    assert solve(text) == brute(text), text


def document(n, m, q, k, grid, queries):
    lines = [f"{n} {m} {q} {k}"]
    lines.extend(" ".join(str(value) for value in row) for row in grid)
    lines.extend(" ".join(str(value) for value in query) for query in queries)
    return "\n".join(lines) + "\n"


assert solve(SAMPLE) == "4\n"
assert solve(SAMPLE2) == "16\n"

BIG_N = 2000
BIG_M = 2000
BIG_Q = 1000
BIG_K = 1000

generator = random.Random(20261214)
BIG_GRID = [[generator.randint(0, 1000) for _ in range(BIG_M)] for _ in range(BIG_N)]
BIG_QUERIES = [(1, 1, 1, 1)]
while len(BIG_QUERIES) < BIG_Q:
    if len(BIG_QUERIES) % 2 == 0:
        r1 = generator.randint(1, BIG_N)
        c1 = generator.randint(1, BIG_M)
        r2 = min(BIG_N, r1 + generator.randint(0, 2))
        c2 = min(BIG_M, c1 + generator.randint(0, 2))
    else:
        r1 = generator.randint(1, BIG_N)
        r2 = generator.randint(r1, BIG_N)
        c1 = generator.randint(1, BIG_M)
        c2 = generator.randint(c1, BIG_M)
    BIG_QUERIES.append((r1, c1, r2, c2))
MAX_INPUT = document(BIG_N, BIG_M, BIG_Q, BIG_K, BIG_GRID, BIG_QUERIES)
MAX_INPUT_EXPECTED = solve(MAX_INPUT)

MAX_OUTPUT_INPUT = document(
    BIG_N, BIG_M, BIG_Q, BIG_K,
    [[0] * BIG_M for _ in range(BIG_N)],
    [(1, 1, BIG_N, BIG_M)] * BIG_Q)
MAX_OUTPUT_EXPECTED = solve(MAX_OUTPUT_INPUT)
assert MAX_OUTPUT_EXPECTED == "4000000000\n"

suite = Suite("BLACKOUT", solve, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")),
              max_total_bytes=96 * 1024 * 1024)
suite.sample(SAMPLE)
suite.add("01_sample", "sample2", SAMPLE2)

suite.add_many("02_tiny", [
    "1 1 1 1\n0\n1 1 1 1\n",
    "1 1 1 1\n1\n1 1 1 1\n",
    "1 2 1 2\n1 1\n1 1 1 2\n",
    "1 1 2 1000\n5\n1 1 1 1\n1 1 1 1\n",
    "2 2 1 1\n1 0\n0 0\n1 1 2 2\n",
])

boundary = []
boundary.append(document(1, 2000, 2, 1000, [[1000] * 2000], [(1, 1, 1, 1), (1, 1, 1, 2000)]))
boundary.append(document(2000, 1, 2, 1000, [[1] for _ in range(2000)], [(1, 1, 2000, 1), (1, 1, 1, 1)]))
boundary.append(document(200, 200, 1, 1000, [[1000] * 200 for _ in range(200)], [(1, 1, 1, 1)]))
boundary.append(document(1, 1, 1, 1000, [[0]], [(1, 1, 1, 1)]))
boundary.append(document(200, 200, 1, 1, [[0] * 200 for _ in range(200)], [(1, 1, 200, 200)]))
suite.add_many("03_boundary", boundary)

structured = []


def structured_case(n, m, k, grid, queries):
    return document(n, m, len(queries), k, grid, queries)


structured.append(structured_case(50, 50, 500, [[i * 50 + j for j in range(50)] for i in range(50)],
                                  [(1, 1, 50, 50), (1, 1, 25, 25), (25, 25, 50, 50), (7, 7, 7, 7), (1, 50, 50, 1)]))
structured.append(structured_case(50, 50, 500, [[(49 - i) * 50 + (49 - j) for j in range(50)] for i in range(50)],
                                  [(1, 1, 50, 50), (10, 10, 40, 40), (1, 1, 1, 50), (50, 1, 50, 50), (2, 3, 48, 47)]))
structured.append(structured_case(40, 40, 400, [[7] * 40 for _ in range(40)],
                                  [(1, 1, 40, 40), (5, 5, 35, 35), (1, 1, 1, 1), (10, 10, 19, 19), (20, 20, 40, 40)]))
structured.append(structured_case(40, 40, 1000, [[0 if (i + j) % 2 == 0 else 1000 for j in range(40)] for i in range(40)],
                                  [(1, 1, 40, 40), (1, 1, 2, 2), (2, 2, 3, 3), (1, 1, 40, 1), (1, 1, 1, 40)]))
structured.append(structured_case(30, 30, 250, [[(i * j) % 11 for j in range(30)] for i in range(30)],
                                  [(1, 1, 30, 30), (3, 3, 27, 27), (1, 30, 30, 1), (15, 15, 15, 15), (1, 1, 15, 30)]))
suite.add_many("04_structured", structured)

adversarial = []
adversarial.append(document(100, 100, 1000, 1000, [[1000] * 100 for _ in range(100)], [(1 + (i % 100), 1 + (i % 100), 1 + (i % 100), 1 + (i % 100)) for i in range(1000)]))
trap_grid = [[1] * 10]
trap_queries = [(1, 1, 1, 10), (1, 1, 1, 6), (1, 1, 1, 5)]
adversarial.append(document(1, 10, 3, 10, trap_grid, trap_queries))
adversarial.append(document(1, 2, 2, 999, [[1, 1000]], [(1, 1, 1, 1), (1, 2, 1, 2)]))
adversarial.append(document(50, 50, 1000, 1000, [[1000] * 50 for _ in range(50)], [(1, 1, 1, 1)] * 1000))
suite.add_many("05_adversarial", adversarial)


def random_document(rng, count):
    n = rng.randint(1, 30)
    m = rng.randint(1, 30)
    grid = [[rng.randint(0, 20) for _ in range(m)] for _ in range(n)]
    q = rng.randint(1, 10)
    queries = []
    for _ in range(q):
        r1 = rng.randint(1, n)
        r2 = rng.randint(r1, n)
        c1 = rng.randint(1, m)
        c2 = rng.randint(c1, m)
        queries.append((r1, c1, r2, c2))
    k = rng.randint(max(1, max(max(row) for row in grid)), 60)
    return document(n, m, q, k, grid, queries)


suite.random_cases(random_document, seeds=32, per_seed=20)


def exhaustive_blocks():
    for a in range(0, 3):
        for b in range(0, 3):
            for k in (2, 3, 4):
                yield f"m{a}{b}k{k}", document(2, 1, 2, k, [[a], [b]], [(1, 1, 1, 1), (1, 1, 2, 1)])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_limits", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "zero_matrix", MAX_OUTPUT_INPUT, expected=MAX_OUTPUT_EXPECTED)

suite.add_many("10_format", [
    " 1  1  1  1 \n 5 \n 1 1 1 1 \n",
    "1 1 1 1\r\n5\r\n1 1 1 1\r\n",
    "1\t1\t1\t1\n5\n1\t1\t1\t1\n",
    "1 1 1 1\n\n5\n\n1 1 1 1\n",
])
suite.add("10_format", "no_final_newline", "1 1 1 1\n5\n1 1 1 1", raw=True)

suite.add_many("11_state", [
    document(3, 3, 100, 20, [[1, 2, 3], [4, 5, 6], [7, 8, 9]], [(1, 1, 2, 2)] * 100),
    document(2, 2, 50, 7, [[1, 1], [1, 1]], [(1, 1, 1, 1)] * 50),
    document(2, 2, 60, 3, [[1, 2], [3, 4]], [(1, 1, 2, 2), (1, 1, 1, 1)] * 30),
])

numeric_grid = [[1000] * 1075 for _ in range(2000)]
for column in range(516):
    numeric_grid[0][column] = 0
numeric_grid[0][516] = 647
for row in range(1999):
    numeric_grid[row][1074] = 0
numeric_grid[1999][1074] = 1
numeric_queries = [(1, 1, 2000, 1074), (1, 1, 2000, 1075), (1, 1, 1, 1)]
numeric = document(2000, 1075, 3, 1000, numeric_grid, numeric_queries)
sum_a = sum(numeric_grid[i][j] for i in range(2000) for j in range(1074))
sum_b = sum_a + sum(numeric_grid[i][1074] for i in range(2000))
assert sum_a == 2 ** 31 - 1, sum_a
assert sum_b == 2 ** 31, sum_b
assert solve(numeric) == "1\n"
suite.add("12_numeric", "int32_boundary", numeric)

suite.add("13_long_run", "max_repeats",
          document(2000, 1000, 1000, 1000, [[1] * 1000 for _ in range(2000)], [(1, 1, 1, 1000)] * 1000))

suite.add("14_extreme", "combined_maxima",
          document(2000, 2000, 1000, 1000, [[1000] * 2000 for _ in range(2000)],
                   [(1, 1, 2000, 2000)] + [(1 + (i % 2000), 1 + (i % 2000), 1 + (i % 2000), 1 + (i % 2000)) for i in range(999)]))

suite.add_many("15_envelope", [
    "0001 0002 0001 0010\n0005 0007\n0001 0001 0001 0002\n",
    "1 1 1 10\n5 \n1 1 1 1 \n",
    "1\t1\t1\t10\r\n5\r\n1\t1\t1\t1\r\n",
])
suite.add("15_envelope", "eof_without_newline", "1 1 1 10\n5\n1 1 1 1", raw=True)

suite.skip("16_recursion", "no recursion is used: prefix sums and the knapsack sweep are iterative loops")
suite.add("17_memory", "prefix_table",
          document(2000, 2000, 1000, 1000, [[(i * 7 + j * 13) % 10 for j in range(2000)] for i in range(2000)],
                   [(1 + (i % 1999), 1 + (i % 1999), 2000, 2000) for i in range(1000)]))
suite.add("18_precision", "dp_over_int32",
          document(2000, 2000, 1000, 1000, [[0] * 2000 for _ in range(2000)],
                   [(1, 1, 2000, 2000)] * 537 + [(1, 1, 1, 1)] * 463))
suite.skip("19_collision", "no hashing or keyed containers are used: prefix sums and the knapsack array are exact indexes")
suite.add_many("20_heuristic_trap", [
    document(1, 8, 3, 9, [[1] * 8], [(1, 1, 1, 8), (1, 1, 1, 5), (1, 1, 1, 4)]),
    document(1, 3, 3, 7, [[6, 4, 3]], [(1, 1, 1, 1), (1, 2, 1, 2), (1, 3, 1, 3)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
