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

SAMPLE = "4 2\n1 3 3 3\n1 1\n2 4\n"


def formula(values):
    return values[0] if len(values) == 1 else 0


def brute(values):
    total = 0
    for mask in range(1 << len(values)):
        value = 0
        for index, element in enumerate(values):
            if mask >> index & 1:
                value ^= element
        total ^= value
    return total


for trial in range(500):
    generator = random.Random(9000 + trial)
    values = [generator.randint(0, 15) for _ in range(generator.randint(1, 6))]
    assert formula(values) == brute(values), values


def document(n, values, queries):
    text = f"{n} {len(queries)}\n"
    text += " ".join(map(str, values)) + "\n"
    for left, right in queries:
        text += f"{left} {right}\n"
    return text


def oracle(text):
    tokens = text.split()
    position = 0
    n = int(tokens[position])
    q = int(tokens[position + 1])
    position += 2
    values = [int(tokens[position + offset]) for offset in range(n)]
    position += n
    lines = []
    for _ in range(q):
        left = int(tokens[position])
        right = int(tokens[position + 1])
        position += 2
        lines.append(str(values[left - 1]) if left == right else "0")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "1\n0\n"

generator = random.Random(20261214)
MAX_N = 100000
MAX_Q = 100000
MAX_VALUES = [generator.randint(0, 1000000000) for _ in range(MAX_N)]
MAX_QUERIES = []
for _ in range(MAX_Q):
    left = generator.randint(1, MAX_N)
    right = generator.randint(1, MAX_N)
    if left > right:
        left, right = right, left
    MAX_QUERIES.append((left, right))
MAX_INPUT = document(MAX_N, MAX_VALUES, MAX_QUERIES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(MAX_N, [1000000000] * MAX_N,
                      [(index, index) for index in range(1, MAX_N + 1)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

MAX_INPUT_BYTES = max(len(MAX_INPUT.encode("ascii")), len(MAX_OUTPUT.encode("ascii")))
MAX_OUTPUT_BYTES = max(len(MAX_INPUT_EXPECTED.encode("ascii")),
                      len(MAX_OUTPUT_EXPECTED.encode("ascii")))


def random_block(rng, count):
    n = rng.randint(1, 1000)
    values = [rng.randint(0, 1000000000) for _ in range(n)]
    queries = []
    for _ in range(rng.randint(1, count)):
        left = rng.randint(1, n)
        right = rng.randint(1, n)
        if left > right:
            left, right = right, left
        queries.append((left, right))
    return document(n, values, queries)


suite = Suite("FRNDZND", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES,
              max_output_bytes=MAX_OUTPUT_BYTES)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(1, [7], [(1, 1)]),
    document(2, [8, 9], [(1, 2)]),
    document(2, [8, 9], [(1, 1), (2, 2)]),
])
suite.add_many("03_boundary", [
    document(2, [0, 1000000000], [(1, 2), (1, 1), (2, 2)]),
    document(1, [1000000000], [(1, 1)]),
    document(MAX_N, [1000000000] * MAX_N, [(1, MAX_N), (1, 1), (MAX_N, MAX_N)]),
])
suite.add_many("04_structured", [
    document(1000, list(range(1000)), [(1, 1000), (1, 500), (500, 1000), (500, 500)]),
    document(1000, list(range(999, -1, -1)), [(1, 1000), (2, 999)]),
    document(1000, [5] * 1000, [(1, 1000), (7, 7), (700, 900)]),
    document(1000, [index % 2 for index in range(1000)], [(1, 1000), (1, 999), (2, 1000)]),
    document(1000, [index % 7 for index in range(1000)], [(1, 1000), (3, 3), (100, 800)]),
])
suite.add_many("05_adversarial", [
    document(MAX_N, [0] * MAX_N, [(1, MAX_N)] * MAX_Q),
    document(MAX_N, [1000000000] * MAX_N, [(1, MAX_N)] * MAX_Q),
])
suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    for n in (1, 2):
        for values in itertools.product(range(3), repeat=n):
            queries = [(left, right) for left in range(1, n + 1)
                       for right in range(left, n + 1)]
            yield f"n{n}_{''.join(map(str, values))}", document(n, list(values), queries)
    for values in itertools.product(range(2), repeat=3):
        queries = [(left, right) for left in range(1, 4) for right in range(left, 4)]
        yield f"n3_{''.join(map(str, values))}", document(3, list(values), queries)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_case", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_single", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "4  2\n\n1  3 3 3\n1  1\n2 4\n",
    "4 2\r\n1 3 3 3\r\n1 1\r\n2 4\r\n",
    "4 2\n1\t3\t3\t3\n1 1\n2 4\n",
])
suite.add_many("11_state", [
    document(3, [4, 5, 6], [(2, 2)] * 5),
    document(3, [4, 5, 6], [(2, 2), (2, 3), (2, 2), (1, 3), (2, 2)]),
])
suite.add_many("12_numeric", [
    document(3, [1000000000, 0, 1000000000], [(1, 3), (1, 1), (2, 2), (3, 3)]),
    document(2, [0, 0], [(1, 2), (1, 1)]),
])
suite.add("13_long_run", "growing_ranges",
          document(MAX_N, [1] * MAX_N, [(1, right) for right in range(1, MAX_N + 1)]))
suite.add("14_extreme", "combined_maxima",
          document(MAX_N, [1000000000 if index % 2 else 0 for index in range(MAX_N)],
                   [(index + 1, index + 1) for index in range(0, MAX_N, 2)]
                   + [(1, MAX_N)] * (MAX_Q - MAX_N // 2)))
suite.add("15_envelope", "no_final_newline", "4 2\n1 3 3 3\n1 1\n2 4", raw=True)
suite.add("15_envelope", "leading_zeros",
          "004 002\n001 003 003 003\n001 001 \n002 004\n")
suite.skip("16_recursion", "no recursion or chained structure exists beyond two loops")
suite.skip("17_memory", "one 100000 entry array is the entire allocation")
suite.skip("18_precision", "answers are exact copies or zero, with no arithmetic")
suite.skip("19_collision", "no hashing or keyed lookup is used anywhere")
suite.skip("20_heuristic_trap", "the subset parity argument is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
print(f"max input {report['max_input_bytes']}B / {MAX_INPUT_BYTES}B, "
      f"max output {report['max_output_bytes']}B / {MAX_OUTPUT_BYTES}B")
