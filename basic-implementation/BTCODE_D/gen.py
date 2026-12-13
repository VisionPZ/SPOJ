#!/usr/bin/env python3
import itertools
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

SAMPLE = """1
2 3
1 2 3
3 2 1
3 2 1
1 2 3
4 5 2
3 1 6
"""


def formula(case):
    m, n, a, b, c = case
    total = 0
    for i in range(m):
        best = 0
        for j in range(n):
            best = max(best, min(a[i][j], b[i][j]) * c[i][j])
        total += best
    return total


def brute(case):
    m, n, a, b, c = case
    best_total = 0
    for choice in itertools.product(range(n), repeat=m):
        total = sum(min(a[i][j], b[i][j]) * c[i][j] for i, j in enumerate(choice))
        best_total = max(best_total, total)
    return best_total


for trial in range(200):
    generator = random.Random(6800 + trial)
    m = generator.randint(1, 3)
    n = generator.randint(1, 3)
    a = [[generator.randint(1, 5) for _ in range(n)] for _ in range(m)]
    b = [[generator.randint(1, 5) for _ in range(n)] for _ in range(m)]
    c = [[generator.randint(0, 5) for _ in range(n)] for _ in range(m)]
    case = (m, n, a, b, c)
    assert formula(case) == brute(case), case


def parse(text):
    tokens = text.split()
    position = 1
    cases = []
    for _ in range(int(tokens[0])):
        m = int(tokens[position])
        n = int(tokens[position + 1])
        position += 2
        matrices = []
        for _ in range(3):
            matrix = []
            for _ in range(m):
                matrix.append([int(tokens[position + j]) for j in range(n)])
                position += n
            matrices.append(matrix)
        cases.append((m, n, matrices[0], matrices[1], matrices[2]))
    return cases


def oracle(text):
    return "\n".join(str(formula(case)) for case in parse(text)) + "\n"


assert oracle(SAMPLE) == "16\n"


def document(cases):
    text = f"{len(cases)}\n"
    for m, n, a, b, c in cases:
        text += f"{m} {n}\n"
        for matrix in (a, b, c):
            for row in matrix:
                text += " ".join(map(str, row)) + "\n"
    return text


def single(m, n, a, b, c):
    return document([(m, n, a, b, c)])


generator = random.Random(20261210)
MAX_CASES = []
for _ in range(50):
    a = [[generator.randint(1, 5000) for _ in range(100)] for _ in range(100)]
    b = [[generator.randint(1, 5000) for _ in range(100)] for _ in range(100)]
    c = [[generator.randint(0, 10**9) for _ in range(100)] for _ in range(100)]
    MAX_CASES.append((100, 100, a, b, c))
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT = document([
    (100, 1, [[5000]] * 100, [[5000]] * 100, [[10**9]] * 100)
    for _ in range(50)
])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("BTCODE_D", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    single(1, 1, [[1]], [[1]], [[1]]),
    single(1, 1, [[1]], [[1]], [[0]]),
    single(1, 1, [[1]], [[5000]], [[7]]),
    single(1, 1, [[5000]], [[1]], [[7]]),
    single(1, 2, [[1, 2]], [[2, 1]], [[3, 4]]),
    single(2, 1, [[1], [2]], [[2], [1]], [[5], [6]]),
    single(3, 1, [[1], [1], [1]], [[1], [1], [1]], [[1], [2], [3]]),
])
suite.add_many("03_boundary", [
    single(1, 1, [[1]], [[1]], [[999999999]]),
    single(1, 1, [[5000]], [[5000]], [[1000000000]]),
    single(1, 1, [[5000]], [[1]], [[1000000000]]),
    single(1, 1, [[1]], [[5000]], [[1000000000]]),
    single(1, 1, [[5000]], [[5000]], [[0]]),
    single(100, 1, [[5000]] * 100, [[5000]] * 100, [[1000000000]] * 100),
    single(1, 100, [[5000] * 100], [[5000] * 100], [[1000000000] * 100]),
])
suite.add_many("04_structured", [
    single(1, 5, [[1, 2, 3, 4, 5]], [[5, 4, 3, 2, 1]], [[1, 2, 3, 4, 5]]),
    single(1, 5, [[1, 2, 3, 4, 5]], [[5, 4, 3, 2, 1]], [[5, 4, 3, 2, 1]]),
    single(1, 4, [[3, 3, 3, 3]], [[3, 3, 3, 3]], [[9, 9, 9, 9]]),
    single(1, 4, [[1, 2, 1, 2]], [[2, 1, 2, 1]], [[10, 0, 10, 0]]),
    single(4, 1, [[1], [1], [1], [1]], [[1], [1], [1], [1]], [[1], [1], [1], [1]]),
    single(2, 3, [[1, 2, 3], [3, 2, 1]], [[3, 2, 1], [1, 2, 3]], [[5, 6, 3], [4, 2, 7]]),
])
suite.add_many("05_adversarial", [
    single(1, 2, [[1, 3]], [[100, 3]], [[1000, 600]]),
    single(1, 2, [[100, 2]], [[1, 2]], [[50, 40]]),
    single(1, 2, [[1, 5]], [[100, 5]], [[10, 3]]),
    single(2, 1, [[5000], [5000]], [[5000], [5000]], [[1000000000], [1000000000]]),
    single(1, 3, [[1, 1, 1]], [[1, 1, 1]], [[0, 1000000000, 1]]),
    single(1, 3, [[5000, 1, 5000]], [[1, 5000, 5000]], [[1, 1, 1]]),
])

def random_block(rng, count):
    cases = []
    for _ in range(count):
        m = rng.randint(1, 12)
        n = rng.randint(1, 12)
        cases.append((
            m, n,
            [[rng.randint(1, 5000) for _ in range(n)] for _ in range(m)],
            [[rng.randint(1, 5000) for _ in range(n)] for _ in range(m)],
            [[rng.randint(0, 10**9) for _ in range(n)] for _ in range(m)],
        ))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [(1, 1, [[a]], [[b]], [[c]])
             for a in (1, 2) for b in (1, 2) for c in (0, 1, 2)]
    for index in range(0, len(cases), 6):
        yield f"g{index:03d}", document(cases[index:index + 6])
    cases = [(1, 2, [[a1, a2]], [[b1, b2]], [[c1, c2]])
             for a1 in (1, 2) for a2 in (1, 2)
             for b1 in (1, 2) for b2 in (1, 2)
             for c1 in (0, 2) for c2 in (0, 2)]
    for index in range(0, len(cases), 8):
        yield f"h{index:03d}", document(cases[index:index + 8])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "fifty_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "fifty_ceiling_cases", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "\n 1 \n\n 2   3 \n1 2 3\n3 2 1\n3 2 1\n1 2 3\n4 5 2\n3 1 6\n",
    "1\r\n1 2\r\n1 2\r\n3 4\r\n5 6\r\n",
    "2\n1 1\n1\n1\n1\n1 1\n2\n2\n2\n",
    "1\t2 3\n1 2 3\n3 2 1\n3 2 1\n1 2 3\n4 5 2\n3 1 6\n",
])
suite.add_many("11_state", [
    document([(1, 2, [[1, 1]], [[1, 1]], [[5, 6]]), (1, 2, [[1, 1]], [[1, 1]], [[5, 6]])]),
    document([(1, 2, [[1, 1]], [[1, 1]], [[5, 6]]), (1, 2, [[1, 1]], [[1, 1]], [[6, 5]])]),
    document([(2, 2, [[1, 2], [3, 4]], [[2, 1], [4, 3]], [[9, 1], [2, 8]]),
              (2, 2, [[3, 4], [1, 2]], [[4, 3], [2, 1]], [[2, 8], [9, 1]])]),
    document([(1, 1, [[5000]], [[5000]], [[1000000000]]),
              (1, 1, [[1]], [[1]], [[0]]),
              (1, 1, [[5000]], [[5000]], [[1000000000]])]),
])
suite.add_many("12_numeric", [
    single(100, 100, [[5000] * 100] * 100, [[5000] * 100] * 100, [[1000000000] * 100] * 100),
    single(1, 1, [[1]], [[1]], [[1000000000]]),
    single(2, 2, [[5000, 1], [1, 5000]], [[5000, 1], [1, 5000]], [[1000000000, 1000000000], [1000000000, 1000000000]]),
    single(1, 4, [[5000] * 4], [[5000] * 4], [[0, 1, 999999999, 1000000000]]),
    single(3, 3, [[1, 2, 3], [4, 5, 6], [7, 8, 9]], [[9, 8, 7], [6, 5, 4], [3, 2, 1]], [[1000000000, 0, 999999999], [0, 1000000000, 0], [999999999, 0, 1000000000]]),
])
suite.add("13_long_run", "fifty_mixed_cases", document([
    (100, 10,
     [[((i * 37 + j * 11) % 5000) + 1 for j in range(10)] for i in range(100)],
     [[((i * 53 + j * 17) % 5000) + 1 for j in range(10)] for i in range(100)],
     [[((i * 97 + j * 29) % 1000000001) for j in range(10)] for i in range(100)])
    for _ in range(50)
]))
suite.add("14_extreme", "combined_maxima", single(
    100, 100,
    [[5000 if (i + j) % 2 == 0 else 1 for j in range(100)] for i in range(100)],
    [[1 if (i + j) % 2 == 0 else 5000 for j in range(100)] for i in range(100)],
    [[1000000000 if (i * 100 + j) % 3 else 0 for j in range(100)] for i in range(100)],
))
suite.add("15_envelope", "no_final_newline", "1\n1 1\n5\n7\n9", raw=True)
suite.add_many("15_envelope", [
    "1\n1\t2\n1\t2\n3\t4\n5\t6\n",
    "1\n1 2\n0001 0002\n0003 0004\n0005 0006\n",
    "1\n1 1\n5 \n7 \n9 \n",
    "1\r\n1 1\r\n5\r\n7\r\n9\r\n",
])
suite.add_many("20_heuristic_trap", [
    single(2, 2, [[100, 2], [1, 1]], [[1, 2], [100, 1]], [[50, 40], [10, 10]]),
    single(2, 2, [[1, 2], [2, 1]], [[1, 1], [1, 1]], [[10, 20], [20, 10]]),
    single(1, 3, [[1, 1, 1]], [[1, 1, 1]], [[9, 5, 7]]),
    single(2, 1, [[3], [4]], [[5], [6]], [[7], [8]]),
    single(2, 3, [[2, 3, 1], [2, 1, 3]], [[2, 1, 3], [3, 2, 1]], [[5, 4, 1], [2, 3, 5]]),
])
suite.skip("16_recursion", "the solution is a flat double loop with no recursion or call chain")
suite.skip("17_memory", "two fixed 100x100 integer tables are the whole allocation, already exercised by the maximum input case")
suite.skip("18_precision", "all arithmetic is exact in 64-bit integers: the largest product is 5e12 and the largest sum is 5e14")
suite.skip("19_collision", "no hashing or keyed containers are used anywhere in the solution")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
