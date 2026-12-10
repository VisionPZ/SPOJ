#!/usr/bin/env python3
import random
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE_FIRST = "6 1 2 3 1 1 2"


def valid(sequence, case):
    n, a0, b0, l0, a1, b1, l1 = case
    if len(sequence) != n:
        return False
    zeros = [0]
    for character in sequence:
        zeros.append(zeros[-1] + (character == '0'))
    for start in range(n - l0 + 1):
        if not a0 <= zeros[start + l0] - zeros[start] <= b0:
            return False
    for start in range(n - l1 + 1):
        if not a1 <= l1 - (zeros[start + l1] - zeros[start]) <= b1:
            return False
    return True


def brute(case):
    n = case[0]
    for value in range(1 << n):
        sequence = format(value, f"0{n}b")
        if valid(sequence, case):
            return sequence
    return "-1"


def spfa(case):
    n, a0, b0, l0, a1, b1, l1 = case
    adjacency = [[] for _ in range(n + 1)]
    for position in range(n):
        adjacency[position].append((position + 1, 1))
        adjacency[position + 1].append((position, 0))
    for start in range(n - l0 + 1):
        adjacency[start].append((start + l0, b0))
        adjacency[start + l0].append((start, -a0))
    for start in range(n - l1 + 1):
        adjacency[start].append((start + l1, l1 - a1))
        adjacency[start + l1].append((start, b1 - l1))
    infinite = 10 ** 9
    distance = [infinite] * (n + 1)
    distance[0] = 0
    queued = [False] * (n + 1)
    relaxations = [0] * (n + 1)
    queue = deque([0])
    queued[0] = True
    while queue:
        node = queue.popleft()
        queued[node] = False
        for target, weight in adjacency[node]:
            if distance[node] + weight < distance[target]:
                distance[target] = distance[node] + weight
                relaxations[target] += 1
                if relaxations[target] > n:
                    return "-1"
                if not queued[target]:
                    queue.append(target)
                    queued[target] = True
    return "".join('0' if distance[position + 1] - distance[position] == 1 else '1'
                   for position in range(n))


def solve_case(case):
    return brute(case) if case[0] <= 14 else spfa(case)


def parse(text):
    cases = []
    for line in text.splitlines():
        parts = line.split()
        if len(parts) == 7:
            cases.append(tuple(int(part) for part in parts))
    return cases


def oracle(text):
    return "\n".join(solve_case(case) for case in parse(text)) + "\n"


for trial in range(80):
    generator = random.Random(500 + trial)
    n = generator.randint(3, 10)
    l0 = generator.randint(1, n)
    l1 = generator.randint(1, n)
    a0 = generator.randint(0, l0)
    b0 = generator.randint(a0, l0)
    a1 = generator.randint(0, l1)
    b1 = generator.randint(a1, l1)
    case = (n, a0, b0, l0, a1, b1, l1)
    found = brute(case)
    searched = spfa(case)
    assert (found == "-1") == (searched == "-1"), (case, found, searched)
    if searched != "-1":
        assert valid(searched, case), (case, searched)


def document(cases):
    return "".join(" ".join(str(value) for value in case) + "\n" for case in cases)


def random_case(generator):
    n = generator.randint(3, 60)
    l0 = generator.randint(1, n)
    l1 = generator.randint(1, n)
    a0 = generator.randint(0, l0)
    b0 = generator.randint(a0, l0)
    a1 = generator.randint(0, l1)
    b1 = generator.randint(a1, l1)
    return (n, a0, b0, l0, a1, b1, l1)


def random_block(generator, count):
    return document([random_case(generator) for _ in range(5)])


generator = random.Random(20261210)
MAX_CASES = [(1000, 300, 400, 500, 300, 400, 500),
             (1000, 0, 1000, 7, 0, 1000, 11),
             (1000, 499, 501, 999, 499, 501, 999),
             (1000, 1, 999, 1, 1, 999, 1),
             (1000, 250, 750, 1000, 250, 750, 1000)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MANY_CASES = [(1000, 250, 750, 1000, 250, 750, 1000)] * 5
MAX_OUTPUT = document(MANY_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

SAMPLE = document([(6, 1, 2, 3, 1, 1, 2), (10, 0, 10, 5, 0, 10, 5),
                   (10, 5, 5, 5, 5, 5, 5), (3, 1, 1, 2, 1, 1, 2),
                   (100, 40, 60, 50, 40, 60, 50)])
SAMPLE_EXPECTED = oracle(SAMPLE)

suite = Suite("SEQ1", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.add("01_sample", "sample", SAMPLE, expected=SAMPLE_EXPECTED)
suite.add_many("02_tiny", [
    document([(3, 0, 3, 3, 0, 3, 3)]),
    document([(3, 1, 1, 1, 1, 1, 1)]),
    document([(3, 3, 3, 3, 3, 3, 3)]),
    document([(3, 0, 0, 3, 1, 1, 1)]),
    document([(4, 2, 2, 2, 2, 2, 2)]),
])
suite.add_many("03_boundary", [
    document([(1000, 0, 1000, 1, 0, 1000, 1)]),
    document([(1000, 0, 1000, 1000, 0, 1000, 1000)]),
    document([(1000, 1000, 1000, 1000, 0, 0, 1000)]),
    document([(4, 0, 4, 4, 0, 4, 4)]),
])
suite.add_many("04_structured", [
    document([(100, 25, 25, 50, 25, 25, 50)]),
    document([(100, 50, 50, 100, 50, 50, 100)]),
    document([(100, 1, 1, 2, 1, 1, 2)]),
    document([(100, 0, 50, 100, 0, 50, 100)]),
])
suite.add_many("05_adversarial", [
    document([(10, 5, 5, 5, 5, 5, 5)]),
    document([(10, 0, 0, 5, 5, 5, 5)]),
    document([(999, 333, 333, 999, 333, 333, 999)]),
    document([(1000, 500, 500, 1000, 500, 500, 999)]),
])

suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for n in (4, 5):
        for l0 in range(1, n + 1):
            for l1 in range(1, n + 1):
                for a0, b0 in ((0, l0), (1, l0), (0, 1)):
                    for a1, b1 in ((0, l1), (1, l1), (0, 1)):
                        cases.append((n, a0, b0, l0, a1, b1, l1))
    for start in range(0, len(cases), 5):
        yield f"g{start:03d}", document(cases[start:start + 5])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "five_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "long_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 6 1 2 3 1 1 2 \n 10 0 10 5 0 10 5 \n 10 5 5 5 5 5 5 \n 3 1 1 2 1 1 2 \n 100 40 60 50 40 60 50 \n",
    "6\t1\t2\t3\t1\t1\t2\n10\t0\t10\t5\t0\t10\t5\n10\t5\t5\t5\t5\t5\t5\n3\t1\t1\t2\t1\t1\t2\n100\t40\t60\t50\t40\t60\t50\n",
    "6 1 2 3 1 1 2\r\n10 0 10 5 0 10 5\r\n10 5 5 5 5 5 5\r\n3 1 1 2 1 1 2\r\n100 40 60 50 40 60 50\r\n",
])
suite.add_many("11_state", [
    document([(6, 1, 2, 3, 1, 1, 2)] * 3),
    document([(6, 1, 2, 3, 1, 1, 2), (10, 5, 5, 5, 5, 5, 5), (6, 1, 2, 3, 1, 1, 2)]),
    document([(999, 333, 333, 999, 333, 333, 999), (10, 0, 10, 5, 0, 10, 5)]),
])
suite.add("12_numeric", "half_half_windows",
          document([(1000, 500, 500, 500, 500, 500, 500)]))
suite.add("13_long_run", "eight_max_inputs", document(MAX_CASES * 8))
suite.add("14_extreme", "combined_maxima",
          document(MAX_CASES + [(1000, 0, 0, 1000, 1000, 1000, 1000),
                                (1000, 1000, 1000, 1, 0, 0, 1)]))
suite.add("15_envelope", "no_final_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add("15_envelope", "tabs", "6\t1\t2\t3\t1\t1\t2\n")
suite.add("20_heuristic_trap", "greedy_zeros_fails",
          document([(11, 5, 5, 5, 5, 5, 4)]))
suite.skip("16_recursion", "the shortest path relaxation is iterative with no recursion")
suite.skip("17_memory", "the graph has at most 1001 nodes and 6000 edges, a few dozen kilobytes")
suite.skip("18_precision", "all window bounds are integers and the prefix counts are exact")
suite.skip("19_collision", "nodes are indexed directly by prefix length, with no hashing")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
