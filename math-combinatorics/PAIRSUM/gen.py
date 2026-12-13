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

SAMPLE = "5\n2 0 1 3 3\n3\n0 2\n1 2\n3 4\n"


def build_prefix(values):
    prefix = [0]
    squares = [0]
    for value in values:
        prefix.append(prefix[-1] + value)
        squares.append(squares[-1] + value * value)
    return prefix, squares


def pair_sum(prefix, squares, u, v):
    total = prefix[v + 1] - prefix[u]
    square = squares[v + 1] - squares[u]
    return (total * total + square) // 2


def direct(values, u, v):
    total = 0
    for i in range(u, v + 1):
        for j in range(u, i + 1):
            total += values[i] * values[j]
    return total


for trial in range(200):
    generator = random.Random(9300 + trial)
    values = [generator.randint(0, 40) for _ in range(generator.randint(1, 6))]
    u = generator.randint(0, len(values) - 1)
    v = generator.randint(u, len(values) - 1)
    prefix, squares = build_prefix(values)
    assert pair_sum(prefix, squares, u, v) == direct(values, u, v), values


def oracle(text):
    tokens = text.split()
    position = 0
    count = int(tokens[position])
    position += 1
    values = [int(tokens[position + offset]) for offset in range(count)]
    position += count
    prefix, squares = build_prefix(values)
    query_count = int(tokens[position])
    position += 1
    lines = []
    for _ in range(query_count):
        u = int(tokens[position])
        v = int(tokens[position + 1])
        position += 2
        lines.append(str(pair_sum(prefix, squares, u, v)))
    return "\n".join(lines) + "\n"


def document(values, queries):
    text = f"{len(values)}\n" + " ".join(map(str, values)) + "\n"
    text += f"{len(queries)}\n"
    for u, v in queries:
        text += f"{u} {v}\n"
    return text


assert oracle(SAMPLE) == "7\n1\n27\n"

MAX_VALUES = [1000000] * 100000
MAX_INPUT = document(MAX_VALUES, [(99999, 99999)] * 100000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(MAX_VALUES, [(index % 2, 99999) for index in range(100000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("PAIRSUM", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "1\n0\n1\n0 0\n",
    "1\n1\n1\n0 0\n",
    "2\n1 2\n2\n0 0\n0 1\n",
    "2\n2 1\n2\n0 1\n1 1\n",
])
suite.add_many("03_boundary", [
    "1\n1000000\n1\n0 0\n",
    "3\n0 1000000 0\n3\n0 0\n1 1\n0 2\n",
    "2\n1000000 1000000\n3\n0 0\n1 1\n0 1\n",
    document([1000000] * 10, [(0, 9)]),
])
SORTED = list(range(1, 101))
REVERSED = SORTED[::-1]
EQUAL = [7] * 100
DUPLICATES = [index // 10 for index in range(100)]
ALTERNATING = [1000000 if index % 2 == 0 else 0 for index in range(100)]
suite.add_many("04_structured", [
    document(values, [(0, len(values) - 1), (0, 0), (len(values) - 1, len(values) - 1)])
    for values in (SORTED, REVERSED, EQUAL, DUPLICATES, ALTERNATING)
])
suite.add_many("05_adversarial", [
    document([1000000] * 20000, [(0, 19999)] * 20000),
    document([1000000 - index for index in range(20000)], [(0, 19999), (19999, 19999), (0, 0)]),
])


def random_block(rng, count):
    size = rng.randint(1, 60)
    values = [rng.randint(0, 1000000) for _ in range(size)]
    queries = []
    for _ in range(rng.randint(1, 60)):
        u = rng.randint(0, size - 1)
        v = rng.randint(u, size - 1)
        queries.append((u, v))
    return document(values, queries)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    for length in range(2, 4):
        for code in range(3 ** length):
            rest = code
            values = []
            for _ in range(length):
                values.append(rest % 3)
                rest //= 3
            queries = [(u, v) for u in range(length) for v in range(u, length)]
            yield f"l{length}_{code:03d}", document(values, queries)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_queries", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "alternating_bounds", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 5 \n 2 0 1 3 3 \n 3 \n 0 2 \n 1 2 \n 3 4 \n",
    "5\r\n2 0 1 3 3\r\n3\r\n0 2\r\n1 2\r\n3 4\r\n",
    "5\n2\t0\t1\t3\t3\n3\n0\t2\n1\t2\n3\t4\n",
])
suite.add_many("11_state", [
    document([2, 0, 1, 3, 3], [(0, 4), (0, 4), (0, 4)]),
    document([2, 0, 1, 3, 3], [(3, 4), (0, 2), (1, 2)]),
    document([2, 0, 1, 3, 3], [(1, 2), (0, 2), (3, 4)]),
])
suite.add_many("12_numeric", [
    document([1000000] * 99999, [(0, 99998)]),
    document([1000000 if index % 2 == 0 else 0 for index in range(1000)], [(0, 999), (0, 0), (999, 999)]),
])
suite.add("13_long_run", "ramp",
          document([index % 1000 for index in range(100000)],
                   [(index, min(99999, index + 10)) for index in range(100000)]))
suite.add("14_extreme", "combined_maxima",
          document([1000000] * 100000, [(index % 100000, 99999) for index in range(100000)]))
suite.add("15_envelope", "no_final_newline", "5\n2 0 1 3 3\n1\n0 4", raw=True)
suite.add("15_envelope", "leading_zeros", "3\n000002 0 000001\n2\n00 01\n0 02\n")
suite.add("15_envelope", "trailing_spaces", "3\n2 0 1\n2\n0 2 \n 1 1 \n\n")
suite.skip("16_recursion", "the solution is a flat prefix loop with no recursion or call chain")
suite.add("17_memory", "full_array",
          document([(index * 7919) % 1000001 for index in range(100000)], [(0, 99999)]))
suite.add_many("18_precision", [
    document([1000000 if index % 2 == 0 else 0 for index in range(99998)], [(0, 99997), (1, 99996)]),
    document([1000000] * 4000, [(0, 3999), (1000, 3000)]),
    document([1, 2], [(0, 1)]),
])
suite.skip("19_collision", "no hashing is used; prefix sums are indexed directly by position")
suite.skip("20_heuristic_trap", "the closed form is exact, so there is no greedy or heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
