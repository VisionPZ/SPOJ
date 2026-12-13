#!/usr/bin/env python3
import heapq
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

SAMPLE = "2\n4\n1 6 3 20\n3\n2 2 2\n"


def huffman(values):
    if len(values) < 2:
        return 0
    heap = list(values)
    heapq.heapify(heap)
    total = 0
    while len(heap) > 1:
        first = heapq.heappop(heap)
        second = heapq.heappop(heap)
        merged = first + second
        total += merged
        heapq.heappush(heap, merged)
    return total


@lru_cache(maxsize=None)
def brute(state):
    if len(state) < 2:
        return 0
    best = None
    for first in range(len(state)):
        for second in range(first + 1, len(state)):
            merged = state[first] + state[second]
            rest = list(state)
            rest.pop(second)
            rest.pop(first)
            rest.append(merged)
            candidate = merged + brute(tuple(sorted(rest)))
            if best is None or candidate < best:
                best = candidate
    return best


for count in range(0, 5):
    for values in itertools.combinations_with_replacement(range(1, 6), count):
        assert huffman(list(values)) == brute(tuple(sorted(values))), values

for trial in range(60):
    generator = random.Random(9100 + trial)
    count = generator.randint(1, 5)
    values = [generator.randint(1, 6) for _ in range(count)]
    assert huffman(values) == brute(tuple(sorted(values))), values


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    lines = []
    for _ in range(case_count):
        count = int(tokens[position])
        position += 1
        values = [int(tokens[position + offset]) for offset in range(count)]
        position += count
        lines.append(str(huffman(values)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "44\n10\n"


def document(cases):
    text = f"{len(cases)}\n"
    for values in cases:
        text += f"{len(values)}\n" + " ".join(map(str, values)) + "\n"
    return text


generator = random.Random(20261213)
MAX_VALUES = [1000000] * 1000000
MAX_INPUT = document([MAX_VALUES])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_CASES = [[1000000] * 10000 for _ in range(50)]
MAX_OUTPUT = document(MAX_OUTPUT_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("REDARR2", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[1]]),
    document([[7]]),
    document([[1, 1]]),
    document([[1, 2]]),
    document([[2, 2, 2]]),
    document([[1, 1, 1, 1]]),
])
suite.add_many("03_boundary", [
    document([[1000000]]),
    document([[1, 1000000]]),
    document([[1000000, 1000000]]),
    document([[1] * 1000]),
    document([[1000000] * 1001]),
])
suite.add_many("04_structured", [
    document([list(range(1, 1001))]),
    document([list(range(1000, 0, -1))]),
    document([[7] * 1000]),
    document([[index % 5 + 1 for index in range(1000)]]),
    document([[1 if index % 2 == 0 else 1000000 for index in range(1000)]]),
])
suite.add_many("05_adversarial", [
    document([[1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89]]),
    document([[1, 1000000] * 5000]),
    document([[999999, 1000000] * 5000]),
    document([[1, 3, 5, 7, 9, 11, 13, 15]]),
])

suite.random_cases(lambda rng, count: document(
    [[rng.randint(1, 1000000) for _ in range(rng.randint(1, 60))] for _ in range(5)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for count in range(1, 5):
        for values in itertools.combinations_with_replacement(range(1, 4), count):
            cases.append(list(values))
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_values", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "many_max_cases", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n 1  2  3 \n",
    "1\r\n3\r\n1 2 3\r\n",
    "\n2\n1\n5\n2\n7 8\n",
])
suite.add_many("11_state", [
    document([[1, 2], [1, 2]]),
    document([[5], [5], [5]]),
    document([[1000000, 1], [1, 1000000]]),
])
suite.add_many("12_numeric", [
    document([[1000000, 1000000, 1000000]]),
    document([[524288, 524288, 524288]]),
    document([[999983, 999979, 1000000, 1, 2]]),
])
suite.add("13_long_run", "ones", document([[1] * 1000000]))
suite.add("14_extreme", "alternating", document(
    [[1 if index % 2 == 0 else 1000000 for index in range(1000000)]]))
suite.add("15_envelope", "no_final_newline", "2\n4\n1 6 3 20\n3\n2 2 2", raw=True)
suite.add_many("15_envelope", [
    ("tabs", "1\n3\n1\t2\t3\n", ""),
    ("leading_zeros", "1\n3\n001 002 003\n", ""),
    ("trailing_spaces", "1\n2\n5 6   \n", ""),
])
suite.skip("16_recursion", "the merge loop is iterative over two queues with no recursive calls")
suite.skip("17_memory", "the peak allocation is the 10^6 element case already covered by 08_max_input")
suite.add_many("18_precision", [
    document([[2] * 100000]),
    document([[999983, 1000000, 1]]),
])
suite.add("19_collision", "clustered", document([[999999] * 1000 + [1000000] * 1000]))
suite.add("20_heuristic_trap", "merge_largest_fails", document([[1, 2, 3, 100]]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
