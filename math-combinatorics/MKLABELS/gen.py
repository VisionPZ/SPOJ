#!/usr/bin/env python3
import itertools
import random
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "2\n3\n4\n5\n0\n"


def determinant(matrix):
    size = len(matrix)
    if size == 0:
        return 1
    rows = [row[:] for row in matrix]
    sign = 1
    previous = 1
    for pivot in range(size - 1):
        if rows[pivot][pivot] == 0:
            swap = next((row for row in range(pivot + 1, size) if rows[row][pivot] != 0), None)
            if swap is None:
                return 0
            rows[pivot], rows[swap] = rows[swap], rows[pivot]
            sign = -sign
        for row in range(pivot + 1, size):
            for column in range(pivot + 1, size):
                rows[row][column] = (
                    rows[row][column] * rows[pivot][pivot]
                    - rows[row][pivot] * rows[pivot][column]
                ) // previous
        previous = rows[pivot][pivot]
    return sign * rows[size - 1][size - 1]


@lru_cache(maxsize=None)
def matrix_tree_count(vertexCount):
    if vertexCount <= 2:
        return 1
    size = vertexCount - 1
    laplacian = [[vertexCount - 1 if row == column else -1 for column in range(size)]
                 for row in range(size)]
    return determinant(laplacian)


@lru_cache(maxsize=None)
def brute_force_count(vertexCount):
    if vertexCount <= 2:
        return 1
    edges = list(itertools.combinations(range(vertexCount), 2))
    total = 0
    for chosen in itertools.combinations(edges, vertexCount - 1):
        parent = list(range(vertexCount))

        def find(node):
            while parent[node] != node:
                parent[node] = parent[parent[node]]
                node = parent[node]
            return node

        acyclic = True
        for left, right in chosen:
            leftRoot = find(left)
            rightRoot = find(right)
            if leftRoot == rightRoot:
                acyclic = False
                break
            parent[leftRoot] = rightRoot
        if acyclic and len({find(node) for node in range(vertexCount)}) == 1:
            total += 1
    return total


for trial in range(1, 7):
    assert matrix_tree_count(trial) == brute_force_count(trial), trial
assert [matrix_tree_count(trial) for trial in range(1, 6)] == [1, 1, 3, 16, 125]


def oracle(text):
    lines = []
    for token in text.split():
        vertexCount = int(token)
        if vertexCount == 0:
            break
        lines.append(
            f"Case {len(lines) + 1}, N = {vertexCount}, "
            f"# of different labelings = {matrix_tree_count(vertexCount)}")
    return "\n".join(lines) + ("\n" if lines else "")


assert oracle(SAMPLE) == (
    "Case 1, N = 2, # of different labelings = 1\n"
    "Case 2, N = 3, # of different labelings = 3\n"
    "Case 3, N = 4, # of different labelings = 16\n"
    "Case 4, N = 5, # of different labelings = 125\n")


def document(values):
    return "".join(f"{value}\n" for value in values) + "0\n"


MAX_CASES = [10] * 100000
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([10] * 99999)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("MKLABELS", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "0\n",
    document([1]),
    document([2]),
    document([1, 1]),
    document([2, 1]),
])
suite.add_many("03_boundary", [
    document([1, 10]),
    document([10, 1]),
    document([1] * 10),
    document([10] * 10),
])
suite.add_many("04_structured", [
    document(list(range(1, 11))),
    document(list(range(10, 0, -1))),
    document([10] * 20),
    document([1, 10] * 10),
    document([9, 10] * 10),
])
suite.add_many("05_adversarial", [
    document([10] * 1000),
    document([1] * 1000),
])
suite.random_cases(lambda rng, count: document(
    [rng.randint(1, 10) for _ in range(rng.randint(1, 40))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    singles = [value for pair in zip(range(1, 6), range(10, 5, -1)) for value in pair]
    yield "singles", document(singles)
    pairs = [[first, second] for first in range(1, 11) for second in range(1, 11)]
    for index in range(0, len(pairs), 10):
        yield f"pairs{index:03d}", document(sum(pairs[index:index + 10], []))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_thousand_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_thousand_wide", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 3 \n 0 \n",
    "2\r\n3\r\n0\r\n",
    "2\t3\t0\t",
    "2\n\n3\n0\n",
    "0002\n0003\n0\n",
])
suite.add_many("11_state", [
    document([2, 3, 4]),
    document([2, 3, 4, 2, 3, 4]),
    document([10, 10, 10, 1, 10, 10]),
])
suite.add_many("12_numeric", [
    document([10] * 10 + [9] * 10),
    document([9] * 10 + [10] * 10),
    document([10, 9] * 10),
])
suite.add("13_long_run", "hundred_thousand_nines", document([9] * 100000))
suite.add("14_extreme", "cycling_maxima", document([10, 9, 8, 7, 6, 5, 4, 3, 2, 1] * 10000))
suite.add_many("15_envelope", [
    "2\t3\t0\n",
    "2 \n3 \n0 \n",
    "00002\n00010\n0\n",
])
suite.add("15_envelope", "no_final_newline", "2\n3\n0", raw=True)
suite.skip("16_recursion", "the program is one flat loop over at most 10 vertices, with no recursion")
suite.skip("17_memory", "the program keeps one 64-bit counter, so memory is constant")
suite.skip("18_precision", "every count is an exact integer below 10^8 in 64-bit arithmetic")
suite.skip("19_collision", "no hash container is used, only integer multiplication")
suite.skip("20_heuristic_trap", "Cayley's formula is exact, so there is no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
