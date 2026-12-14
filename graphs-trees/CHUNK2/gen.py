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

SAMPLE = "1\n10 6\n1 2\n2 3\n3 4\n4 5\n6 7\n9 10\n"

_primes = []


def kth_prime(index):
    while len(_primes) < index:
        candidate = 2 if not _primes else _primes[-1] + 1
        while True:
            prime = True
            for known in _primes:
                if known * known > candidate:
                    break
                if candidate % known == 0:
                    prime = False
                    break
            if prime:
                break
            candidate += 1
        _primes.append(candidate)
    return _primes[index - 1]


def oracle(text):
    tokens = text.split()
    position = 0
    test_count = int(tokens[position])
    position += 1
    answers = []
    for _ in range(test_count):
        girl_count = int(tokens[position])
        edge_count = int(tokens[position + 1])
        position += 2
        adjacency = [[] for _ in range(girl_count + 1)]
        for _ in range(edge_count):
            first = int(tokens[position])
            second = int(tokens[position + 1])
            position += 2
            adjacency[first].append(second)
            adjacency[second].append(first)
        visited = [False] * (girl_count + 1)
        largest = 0
        for start in range(1, girl_count + 1):
            if visited[start]:
                continue
            visited[start] = True
            pending = deque([start])
            size = 0
            while pending:
                node = pending.popleft()
                size += 1
                for neighbour in adjacency[node]:
                    if not visited[neighbour]:
                        visited[neighbour] = True
                        pending.append(neighbour)
            largest = max(largest, size)
        if edge_count == 0:
            answers.append("-1")
        else:
            answers.append(str(kth_prime(largest)))
    return "\n".join(answers) + "\n"


def document(cases):
    text = f"{len(cases)}\n"
    for girl_count, edges in cases:
        text += f"{girl_count} {len(edges)}\n"
        for first, second in edges:
            text += f"{first} {second}\n"
    return text


def chain(girl_count, reverse=False):
    edges = [(index, index + 1) for index in range(1, girl_count)]
    if reverse:
        edges.reverse()
    return edges


def star(girl_count):
    return [(1, index) for index in range(2, girl_count + 1)]


assert oracle(SAMPLE) == "11\n"
assert kth_prime(5) == 11
assert kth_prime(100000) == 1299709

generator = random.Random(20261214)
MAX_CASES = []
for _ in range(6):
    edges = [(generator.randint(1, 100000), generator.randint(1, 100000))
             for _ in range(100000)]
    MAX_CASES.append((100000, edges))
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT_CASES = [(100000, chain(100000))] + [(2, [(1, 2)]) for _ in range(99)]
MAX_OUTPUT = document(MAX_OUTPUT_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

EXTREME = document([(100000, chain(100000))] + [(100000, []) for _ in range(99)])
EXTREME_EXPECTED = oracle(EXTREME)

MAX_OUTPUT_BYTES = max(len(MAX_OUTPUT_EXPECTED.encode("ascii")),
                      len(EXTREME_EXPECTED.encode("ascii")))

suite = Suite("CHUNK2", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=MAX_OUTPUT_BYTES)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, [])]),
    document([(2, [])]),
    document([(2, [(1, 2)])]),
    document([(1, [(1, 1)])]),
    document([(5, [])]),
])
suite.add_many("03_boundary", [
    document([(100000, [])]),
    document([(100000, chain(100000))]),
    document([(100000, [(1, 100000)])]),
    document([(100000, star(100000))]),
    document([(2, [(1, 2), (1, 2)])]),
])
suite.add_many("04_structured", [
    document([(1000, chain(1000))]),
    document([(1000, chain(1000, reverse=True))]),
    document([(1000, [(1, 2)] * 1000)]),
    document([(1000, [(2 * index - 1, 2 * index) for index in range(1, 501)])]),
    document([(1000, chain(500) + [(first + 500, second + 500) for first, second in chain(500)])]),
])
adversarial_generator = random.Random(4242)
shuffled_chain = chain(100000)
adversarial_generator.shuffle(shuffled_chain)
shuffled_star = star(100000)
adversarial_generator.shuffle(shuffled_star)
suite.add_many("05_adversarial", [
    document([(100000, shuffled_chain)]),
    document([(100000, shuffled_star)]),
    document([(100000, [(index, index) for index in range(1, 100001)])]),
    document([(100000, chain(50000) + chain(50000))]),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        girl_count = rng.randint(1, 300)
        edge_count = rng.randint(0, girl_count)
        edges = [(rng.randint(1, girl_count), rng.randint(1, girl_count))
                 for _ in range(edge_count)]
        cases.append((girl_count, edges))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for girl_count in range(1, 5):
        pairs = [(first, second) for first in range(1, girl_count + 1)
                 for second in range(first + 1, girl_count + 1)]
        for mask in range(1 << len(pairs)):
            edges = [pairs[bit] for bit in range(len(pairs)) if mask >> bit & 1]
            if len(edges) <= girl_count:
                cases.append((girl_count, edges))
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "six_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "one_max_group", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 2 \n 1  2 \n 2  3 \n",
    "1\r\n3 2\r\n1 2\r\n2 3\r\n",
    "1\n\n3 2\n\n1 2\n\n2 3\n\n",
    "\t1\n\t3 2\n1\t2\n2\t3\n",
    "2\n1 0\n2 1\n1 2\n",
])
suite.add_many("11_state", [
    document([(100, chain(100)), (100, chain(100)), (100, chain(100))]),
    document([(50, star(50)), (50, chain(50)), (50, star(50))]),
    document([(100000, []), (100000, chain(100000)), (100000, [])]),
])
suite.add_many("12_numeric", [
    document([(100000, [(1, 100000), (2, 99999), (3, 99998)])]),
    document([(100000, chain(100000, reverse=True))]),
    document([(100000, [(index % 100000 + 1, (index * 7919) % 100000 + 1)
                        for index in range(100000)])]),
])
suite.add("13_long_run", "hundred_max_cases",
          document([(100000, [(1, 2)]) for _ in range(100)]))
suite.add("14_extreme", "combined_maxima", EXTREME, expected=EXTREME_EXPECTED)
suite.add("15_envelope", "no_final_newline", "1\n3 2\n1 2\n2 3", raw=True)
suite.add_many("15_envelope", [
    "1\n3 2\n1\t2\n2\t3\n",
    "2\r\n3 2\r\n1 2\r\n2 3\r\n1 0\r\n",
    "1 \n3 2 \n1 2 \n2 3 \n",
    "\n1\n\n3 2\n1 2\n\n2 3\n",
])
suite.skip("16_recursion", "the solution is an iterative disjoint-set union with no recursive calls")
suite.add("17_memory", "max_allocation",
          document([(100000, list(reversed(star(100000))))]))
suite.skip("18_precision", "every value is an integer, with no floating point anywhere")
suite.skip("19_collision", "disjoint-set union indexes arrays directly, with no hash table")
suite.skip("20_heuristic_trap", "the answer is exact component counting followed by a prime lookup")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
