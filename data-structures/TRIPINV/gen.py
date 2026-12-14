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

SAMPLE = "4\n3 3 2 1\n"


def triples_brute(values):
    total = 0
    for i in range(len(values)):
        for j in range(i + 1, len(values)):
            if values[i] <= values[j]:
                continue
            for k in range(j + 1, len(values)):
                if values[j] > values[k]:
                    total += 1
    return total


def triples_fast(values):
    n = len(values)
    bit = [0] * (n + 1)

    def add(pos):
        while pos <= n:
            bit[pos] += 1
            pos += pos & -pos

    def prefix(pos):
        total = 0
        while pos > 0:
            total += bit[pos]
            pos -= pos & -pos
        return total

    left = [0] * n
    for i, value in enumerate(values):
        left[i] = i - prefix(value)
        add(value)
    for pos in range(n + 1):
        bit[pos] = 0
    total = 0
    for i in range(n - 1, -1, -1):
        total += left[i] * prefix(values[i] - 1)
        add(values[i])
    return total


for seed in range(200):
    generator = random.Random(9100 + seed)
    size = generator.randint(1, 8)
    sample = [generator.randint(1, size) for _ in range(size)]
    assert triples_brute(sample) == triples_fast(sample), sample


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    values = [int(token) for token in tokens[1:1 + count]]
    return str(triples_fast(values)) + "\n"


assert oracle(SAMPLE) == "2\n"


def document(values):
    return f"{len(values)}\n" + " ".join(map(str, values)) + "\n"


generator = random.Random(20261214)
MAX_INPUT = document([100000] * 100000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(list(range(100000, 0, -1)))
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("TRIPINV", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([1, 1]),
    document([1, 1, 1]),
    document([1, 1, 1, 1]),
    document([1, 2, 2]),
])
suite.add_many("03_boundary", [
    document([1] * 100000),
    document(list(range(1, 100001))),
    document([100000] + [1] * 99999),
    document([1] * 99999 + [100000]),
])
suite.add_many("04_structured", [
    document(list(range(1, 1001))),
    document(list(range(1000, 0, -1))),
    document([7] * 1000),
    document([index % 2 + 1 for index in range(1000)]),
    document([(index * 37) % 1000 + 1 for index in range(1000)]),
    document(sorted((index * 37) % 997 + 1 for index in range(1000))),
])
suite.add_many("05_adversarial", [
    document(list(range(99999, 0, -1))),
    document([index // 2 + 1 if index % 2 == 0 else 100000 - index // 2
              for index in range(100000)]),
    document([2 if index % 2 else 1 for index in range(100000)]),
])
def random_block(rng, count):
    size = rng.randint(5, 800)
    return document([rng.randint(1, size) for _ in range(size)])


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    for permutation in itertools.permutations(range(1, 4)):
        yield "p3_" + "".join(map(str, permutation)), document(list(permutation))
    for permutation in itertools.permutations(range(1, 5)):
        yield "p4_" + "".join(map(str, permutation)), document(list(permutation))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "all_max_values", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "strictly_decreasing", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 4 \n 3  3  2  1 \n",
    "4\n 3 3 2 1\n",
])
suite.add_many("11_state", [
    document([5, 4, 3, 2, 1]),
    document([6, 1, 5, 2, 4, 3]),
    document([7, 1, 6, 2, 5, 3, 4]),
])
suite.add_many("12_numeric", [
    document([100000] * 50000 + [1] * 50000),
    document([100000] * 99999 + [1]),
    document([2, 1] * 50000),
])
suite.add_many("13_long_run", [
    document([(index + 50000) % 100000 + 1 for index in range(100000)]),
    document([(index + 99999) % 100000 + 1 for index in range(100000)]),
])
suite.add_many("14_extreme", [
    document([99999, 100000] + list(range(99998, 0, -1))),
    document(list(range(100000, 2, -1)) + [1, 2]),
])
suite.add_many("15_envelope", [
    "4\n3\t3\t2\t1\n",
    "4\r\n3 3 2 1\r\n",
    "4\n03 03 02 01\n",
    "4\n3 3 2 1 \n",
])
suite.add("15_envelope", "no_final_newline", "4\n3 3 2 1", raw=True)
suite.skip("16_recursion", "the Fenwick tree is walked by an iterative loop, so no recursion depth exists")
suite.add("17_memory", "permutation_allocation",
          document([(index * 7919) % 100000 + 1 for index in range(100000)]))
suite.add_many("18_precision", [
    document(list(range(3000, 0, -1))),
    document([2, 1] * 1200),
])
suite.add_many("19_collision", [
    document([index % 3 + 1 for index in range(100000)]),
    document([2] * 100000),
])
suite.add_many("20_heuristic_trap", [
    document([5, 1, 4, 2, 3]),
    document([3, 1, 4, 2, 6, 5]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
