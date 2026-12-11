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

SAMPLE = "7 3\n2 3 5 4 2 1 6\n3 5\n2 5\n4 6\n"


def parse(text):
    tokens = text.split()
    count, balls = int(tokens[0]), int(tokens[1])
    heights = [0] + [int(tokens[2 + index]) for index in range(count)]
    position = 2 + count
    queries = []
    for _ in range(balls):
        queries.append((int(tokens[position]), int(tokens[position + 1])))
        position += 2
    return heights, queries


def count_naive(heights, queries):
    successful = 0
    for from_city, to_city in queries:
        left, right = sorted((from_city, to_city))
        highest = max(heights[left + 1:right], default=-1)
        if highest <= heights[from_city]:
            successful += 1
    return successful


def oracle(text):
    heights, queries = parse(text)
    if len(heights) * len(queries) <= 2000000:
        return f"{count_naive(heights, queries)}\n"
    count = len(heights) - 1
    levels = count.bit_length()
    table = [heights[:]]
    for level in range(1, levels):
        previous = table[-1]
        span = 1 << (level - 1)
        table.append([0] * (count + 1) + [])
        current = table[-1]
        for index in range(1, count - (1 << level) + 2):
            current[index] = max(previous[index], previous[index + span])
    logs = [0] * (count + 1)
    for index in range(2, count + 1):
        logs[index] = logs[index // 2] + 1
    successful = 0
    for from_city, to_city in queries:
        left, right = sorted((from_city, to_city))
        if right - left <= 1:
            successful += 1
            continue
        start, end = left + 1, right - 1
        level = logs[end - start + 1]
        highest = max(table[level][start], table[level][end - (1 << level) + 1])
        if highest <= heights[from_city]:
            successful += 1
    return f"{successful}\n"


assert oracle(SAMPLE) == "2\n"


def document(heights, queries):
    return (f"{len(heights) - 1} {len(queries)}\n"
            + " ".join(map(str, heights[1:])) + "\n"
            + "".join(f"{a} {b}\n" for a, b in queries))


generator = random.Random(20261210)
MAX_HEIGHTS = [0] + [generator.randint(1, 10 ** 9) for _ in range(50000)]
MAX_QUERIES = [(generator.randint(1, 50000), generator.randint(1, 50000)) for _ in range(50000)]
MAX_INPUT = document(MAX_HEIGHTS, MAX_QUERIES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([0] + [index + 1 for index in range(50000)],
                      [(1, 50000)] * 50000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("THRBL", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([0, 5], [(1, 1)]),
    document([0, 5], [(1, 2)]),
    document([0, 5, 1], [(1, 3)]),
    document([0, 5, 6], [(1, 3)]),
    document([0, 5, 6], [(2, 1)]),
    document([0, 4, 2, 7], [(1, 3), (3, 1), (2, 2)]),
])
suite.add_many("03_boundary", [
    document([0] + [10 ** 9] * 50000, [(1, 50000)]),
    document([0] + [1] * 50000, [(1, 50000)]),
    document([0] + list(range(1, 50001)), [(1, 50000)]),
    document([0] + list(range(50000, 0, -1)), [(50000, 1)]),
])
suite.add_many("04_structured", [
    document([0] + [index % 2 for index in range(1, 100)], [(index, index + 50) for index in range(1, 50)]),
    document([0] + list(range(100, 0, -1)), [(index, 100) for index in range(1, 100)]),
])
suite.add_many("05_adversarial", [
    document([0, 1, 100, 1, 2], [(1, 4), (4, 1)]),
    document([0, 100, 1, 100, 5], [(2, 4)]),
])

suite.random_cases(lambda rng, count: document(
    [0] + [rng.randint(1, 100) for _ in range(20)],
    [(rng.randint(1, 20), rng.randint(1, 20)) for _ in range(10)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for values in ([1, 2], [2, 1], [1, 3, 2], [2, 1, 3]):
        for query in ((1, 2), (1, 3), (2, 3), (3, 1)):
            cases.append(([0] + values, [query]))
    for start in range(0, len(cases), 5):
        yield f"g{start:03d}", "".join(document(h, q) for h, q in cases[start:start + 5])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_input", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "many_balls", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3  2 \n 1  2  3 \n 1 3 \n 2 3 \n",
    "3 2\r\n1 2 3\r\n1 3\r\n2 3\r\n",
])
suite.add("12_numeric", "maximum_height", document([0, 10 ** 9, 10 ** 9], [(1, 2), (2, 1)]))
suite.add("13_long_run", "many_intervals", document([0] + [index % 1000 for index in range(50000)], [(1, 50000)]))
suite.add("14_extreme", "combined_maxima", document([0] + [10 ** 9] * 50000, [(index + 1, 50000 - index) for index in range(500)]))
suite.add("15_envelope", "no_final_newline", "2 1\n5 4\n1 2", raw=True)
suite.add("15_envelope", "tabs", "2\t1\n5\t4\n1\t2\n")
suite.skip("11_state", "one run with independent queries")
suite.skip("16_recursion", "the sparse table is built iteratively")
suite.skip("17_memory", "fifty thousand entries times seventeen levels")
suite.skip("18_precision", "heights and maxima are exact 64-bit integers")
suite.skip("19_collision", "positions are indexed directly")
suite.skip("20_heuristic_trap", "the range maximum is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
