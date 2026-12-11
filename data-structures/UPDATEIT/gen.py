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

SAMPLE = "1\n5 3\n0 1 7\n2 4 6\n1 3 2\n3\n0\n3\n4\n"


def parse(text):
    tokens = text.split()
    position = 1
    cases = []
    for _ in range(int(tokens[0])):
        n, u = int(tokens[position]), int(tokens[position + 1])
        position += 2
        updates = []
        for _ in range(u):
            updates.append((int(tokens[position]), int(tokens[position + 1]),
                            int(tokens[position + 2])))
            position += 3
        q = int(tokens[position])
        position += 1
        queries = [int(tokens[position + offset]) for offset in range(q)]
        position += q
        cases.append((n, updates, queries))
    return cases


def fenwick_answers(n, updates, queries):
    tree = [0] * (n + 1)

    def add(position, value):
        position += 1
        while position <= n:
            tree[position] += value
            position += position & -position

    def prefix(position):
        position += 1
        total = 0
        while position > 0:
            total += tree[position]
            position -= position & -position
        return total

    for left, right, value in updates:
        add(left, value)
        if right + 1 < n:
            add(right + 1, -value)
    return [prefix(query) for query in queries]


def oracle(text):
    lines = []
    for n, updates, queries in parse(text):
        lines.extend(str(value) for value in fenwick_answers(n, updates, queries))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "7\n8\n6\n"

for trial in range(80):
    generator = random.Random(3300 + trial)
    n = generator.randint(1, 12)
    updates = []
    for _ in range(generator.randint(1, 10)):
        left = generator.randrange(n)
        right = generator.randrange(left, n)
        updates.append((left, right, generator.randint(0, 10)))
    queries = [generator.randrange(n) for _ in range(5)]
    naive = [0] * n
    for left, right, value in updates:
        for position in range(left, right + 1):
            naive[position] += value
    assert fenwick_answers(n, updates, queries) == [naive[q] for q in queries]


def document(cases):
    text = f"{len(cases)}\n"
    for n, updates, queries in cases:
        text += f"{n} {len(updates)}\n"
        text += "".join(f"{left} {right} {value}\n" for left, right, value in updates)
        text += f"{len(queries)}\n" + "".join(f"{query}\n" for query in queries)
    return text


def random_case(generator, limit):
    n = generator.randint(1, limit)
    updates = []
    for _ in range(generator.randint(1, limit)):
        left = generator.randrange(n)
        right = generator.randrange(left, n)
        updates.append((left, right, generator.randint(0, 10000)))
    queries = [generator.randrange(n) for _ in range(generator.randint(1, limit))]
    return n, updates, queries


generator = random.Random(20261210)
MAX_CASES = [random_case(generator, 10000) for _ in range(2)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(10000, [(0, 9999, 10000)] * 100000,
                        [index % 10000 for index in range(10000)])])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("UPDATEIT", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, [(0, 0, 5)], [0])]),
    document([(2, [(0, 1, 3)], [0, 1])]),
    document([(3, [(1, 2, 4)], [0, 1, 2])]),
    document([(5, [(0, 4, 1)], [0, 4])]),
])
suite.add_many("03_boundary", [
    document([(10000, [(0, 9999, 10000)], [0, 9999])]),
    document([(1, [(0, 0, 10000)], [0])]),
    document([(10000, [(index, index, index) for index in range(10000)],
               [index for index in range(10000)])]),
])
suite.add_many("04_structured", [
    document([(10, [(index, 9 - index, 1) for index in range(10)], list(range(10)))]),
    document([(10, [(0, 9, index) for index in range(10)], [5])]),
    document([(10, [(index, index + 1, 2) for index in range(9)], list(range(10)))]),
])
suite.add_many("05_adversarial", [
    document([(5, [(0, 4, 10000)] * 100000, [2])]),
    document([(5, [(2, 2, 10000)] * 100000, [0, 2, 4])]),
])

suite.random_cases(lambda rng, count: document([random_case(rng, 30) for _ in range(2)]),
                   seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for n in (3, 4):
        for left in range(n):
            for right in range(left, n):
                cases.append((n, [(left, right, 1)], [0, n - 1]))
    for start in range(0, len(cases), 5):
        yield f"g{start:03d}", document(cases[start:start + 5])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "many_queries", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 5  3 \n 0 1 7 \n 2 4 6 \n 1 3 2 \n 3 \n 0 \n 3 \n 4 \n",
    "1\r\n5 3\r\n0 1 7\r\n2 4 6\r\n1 3 2\r\n3\r\n0\r\n3\r\n4\r\n",
])
suite.add_many("11_state", [
    document([(5, [(0, 1, 7)], [0, 1]), (5, [(0, 1, 7)], [0, 1])]),
    document([(5, [(0, 1, 7)], [0, 1]), (2, [(0, 1, 3)], [0]), (5, [(0, 1, 7)], [0, 1])]),
])
suite.add("12_numeric", "large_values", document([(10, [(0, 9, 10000)] * 100000, [0, 9])]))
suite.add("13_long_run", "many_updates",
          document([(10000, [(0, 9999, 1) for index in range(100000)],
                     [index % 10000 for index in range(100)])]))
suite.add("14_extreme", "combined_maxima",
          document([(10000, [(0, 9999, 10000)] * 100000, [index for index in range(9999, -1, -1)])]))
suite.add("15_envelope", "no_final_newline", "1\n2 1\n0 1 5\n1\n0", raw=True)
suite.add("15_envelope", "tabs", "1\n2\t1\n0\t1\t5\n1\n0\n")
suite.skip("16_recursion", "a difference array and one prefix pass")
suite.skip("17_memory", "arrays of at most ten thousand 64-bit values")
suite.skip("18_precision", "values are exact integers, summed in 64 bits")
suite.skip("19_collision", "indices are used directly, never hashed")
suite.skip("20_heuristic_trap", "the difference array is exact, with no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
