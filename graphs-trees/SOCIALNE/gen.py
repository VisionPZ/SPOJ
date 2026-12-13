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

SAMPLE = (
    "3\n"
    "NYN\nYNY\nNYN\n"
    "NYYY\nYNNY\nYNNN\nYYNN\n"
    "NNYNNNN\nNNYNNNN\nYYNYNNN\nNNYNYNN\nNNNYNYY\nNNNNYNN\nNNNNYNN\n"
)


def matrix_from_edges(m, edges):
    grid = [["N"] * m for _ in range(m)]
    for a, b in edges:
        grid[a][b] = "Y"
        grid[b][a] = "Y"
    return ["".join(row) for row in grid]


def empty(m):
    return matrix_from_edges(m, [])


def complete(m):
    return matrix_from_edges(m, [(a, b) for a in range(m) for b in range(a + 1, m)])


def star(m):
    return matrix_from_edges(m, [(0, other) for other in range(1, m)])


def path(m):
    return matrix_from_edges(m, [(index, index + 1) for index in range(m - 1)])


def cycle(m):
    return matrix_from_edges(m, [(index, (index + 1) % m) for index in range(m)])


def complete_bipartite(left, right):
    return matrix_from_edges(
        left + right, [(a, left + b) for a in range(left) for b in range(right)])


def loud(m=50):
    grid = [["N"] * m for _ in range(m)]
    for other in range(1, m):
        grid[0][other] = grid[other][0] = "Y"
    for a in range(1, m - 1):
        for b in range(a + 1, m - 1):
            grid[a][b] = grid[b][a] = "Y"
    return ["".join(row) for row in grid]


def random_matrix(rng, m, density):
    grid = [["N"] * m for _ in range(m)]
    for a in range(m):
        for b in range(a + 1, m):
            if rng.random() < density:
                grid[a][b] = grid[b][a] = "Y"
    return ["".join(row) for row in grid]


def solve(matrix):
    m = len(matrix)
    adjacency = []
    for row in matrix:
        mask = 0
        for other, char in enumerate(row):
            if char == "Y":
                mask |= 1 << other
        adjacency.append(mask)
    best_person, best_count = 0, -1
    for person in range(m):
        candidates = 0
        friends = adjacency[person]
        for friend in range(m):
            if (friends >> friend) & 1:
                candidates |= adjacency[friend]
        candidates &= ~adjacency[person]
        candidates &= ~(1 << person)
        count = bin(candidates).count("1")
        if count > best_count:
            best_person, best_count = person, count
    return best_person, best_count


def oracle(text):
    tokens = text.split()
    position = 0
    cases = int(tokens[position])
    position += 1
    lines = []
    for _ in range(cases):
        first = tokens[position]
        position += 1
        m = len(first)
        matrix = [first]
        for _ in range(m - 1):
            matrix.append(tokens[position])
            position += 1
        person, count = solve(matrix)
        lines.append(f"{person} {count}")
    return "\n".join(lines) + "\n"


def document(cases):
    text = f"{len(cases)}\n"
    for matrix in cases:
        text += "".join(row + "\n" for row in matrix)
    return text


assert oracle(SAMPLE) == "0 1\n2 2\n3 4\n"

generator = random.Random(20261213)
MAX_INPUT = document([random_matrix(generator, 50, 0.5) for _ in range(1000)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([loud()] * 1000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "49 48\n" * 1000

suite = Suite("SOCIALNE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([empty(1)]),
    document([empty(2)]),
    document([matrix_from_edges(2, [(0, 1)])]),
    document([empty(3)]),
])
suite.add_many("03_boundary", [
    document([complete(50)]),
    document([empty(50)]),
    document([matrix_from_edges(2, [(0, 1)]), empty(2)]),
])
suite.add_many("04_structured", [
    document([star(50)]),
    document([path(50)]),
    document([cycle(50)]),
    document([complete_bipartite(25, 25)]),
])
suite.add_many("05_adversarial", [
    document([path(4)]),
    document([empty(5)]),
    document([star(4)]),
])

suite.random_cases(lambda rng, count: document([
    random_matrix(rng, rng.randint(1, 50), rng.choice([0.1, 0.3, 0.5, 0.7, 0.9]))
    for _ in range(count)]), seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for m in range(1, 5):
        edges = [(a, b) for a in range(m) for b in range(a + 1, m)]
        for bits in range(1 << len(edges)):
            cases.append(matrix_from_edges(
                m, [edges[index] for index in range(len(edges)) if (bits >> index) & 1]))
    for index in range(0, len(cases), 8):
        yield f"g{index:03d}", document(cases[index:index + 8])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thousand_dense", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "thousand_loud", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n\n 3\nNYN\nYNY\nNYN\n",
    "1\r\n3\r\nNYN\r\nYNY\r\nNYN\r\n",
])
suite.add_many("11_state", [
    document([path(5), path(5)]),
    document([path(5), complete(5)]),
])
suite.add("12_numeric", "loud_and_complete", document([loud(), complete(50)]))
suite.add("13_long_run", "thousand_paths", document([path(10)] * 1000))
suite.add("14_extreme", "mixed_maxima", document([loud(), complete(50)] * 500))
suite.add("15_envelope", "no_final_newline", "1\n3\nNYN\nYNY\nNYN", raw=True)
suite.add("15_envelope", "tabs", "1\n3\nNYN\tYNY\tNYN\n")
suite.skip("16_recursion", "no recursion is used; the solution is an iterative bitmask union over at most 50 rows")
suite.skip("17_memory", "the whole state is one 64-bit mask per person, at most 50 persons")
suite.skip("18_precision", "counts are exact popcounts of small bitmasks, with no arithmetic rounding")
suite.skip("19_collision", "no hashing is used; the bitmask union is exact for every legal input")
suite.add("20_heuristic_trap", "highest_degree_loses", document([star(8)]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
