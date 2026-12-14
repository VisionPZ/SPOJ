#!/usr/bin/env python3
import heapq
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

SAMPLE = "2 1\n5 10\n100 100\n11\n"
SAMPLE2 = "3 2\n1 65\n5 23\n2 99\n10\n2\n"


def document(pieces, bags):
    text = f"{len(pieces)} {len(bags)}\n"
    for mass, value in pieces:
        text += f"{mass} {value}\n"
    for capacity in bags:
        text += f"{capacity}\n"
    return text


def oracle(text):
    tokens = text.split()
    position = 0
    count = int(tokens[position])
    bag_count = int(tokens[position + 1])
    position += 2
    pieces = []
    for _ in range(count):
        mass = int(tokens[position])
        value = int(tokens[position + 1])
        position += 2
        pieces.append((mass, value))
    bags = [int(tokens[position + offset]) for offset in range(bag_count)]
    pieces.sort()
    bags.sort()
    heap = []
    pointer = 0
    total = 0
    for capacity in bags:
        while pointer < count and pieces[pointer][0] <= capacity:
            heapq.heappush(heap, -pieces[pointer][1])
            pointer += 1
        if heap:
            total -= heapq.heappop(heap)
    return f"{total}\n"


def brute(pieces, bags):
    count = len(pieces)
    bag_count = len(bags)

    @lru_cache(maxsize=None)
    def best(index, mask):
        if index == count:
            return 0
        answer = best(index + 1, mask)
        for slot in range(bag_count):
            if not (mask >> slot) & 1 and bags[slot] >= pieces[index][0]:
                answer = max(answer,
                             pieces[index][1] + best(index + 1, mask | (1 << slot)))
        return answer

    return best(0, 0)


for trial in range(300):
    generator = random.Random(4200 + trial)
    pieces = tuple((generator.randint(1, 4), generator.randint(1, 9))
                   for _ in range(generator.randint(0, 4)))
    bags = tuple(generator.randint(1, 5)
                 for _ in range(generator.randint(0, 3)))
    text = document(pieces, bags)
    assert int(oracle(text).strip()) == brute(pieces, bags), (pieces, bags)

assert oracle(SAMPLE) == "10\n"
assert oracle(SAMPLE2) == "164\n"

generator = random.Random(20261214)
MAX_INPUT = document(
    [(generator.randint(1, 1000000), generator.randint(1, 1000000))
     for _ in range(300000)],
    [generator.randint(1, 100000000) for _ in range(300000)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(1, 1000000)] * 300000, [100000000] * 300000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "300000000000\n"

suite = Suite("LOPOV", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add("01_sample", "second", SAMPLE2)
suite.add_many("02_tiny", [
    document([(1, 1)], [1]),
    document([(1, 1)], [2]),
    document([(2, 5)], [1]),
    document([(1, 3), (1, 4)], [1]),
])
suite.add_many("03_boundary", [
    document([(1000000, 1000000)], [100000000]),
    document([(1000000, 1000000)], [999999]),
    document([(1, 1000000)], [1]),
    document([(1, 1), (1, 1)], [1]),
])
suite.add_many("04_structured", [
    document([(index + 1, index + 1) for index in range(100)],
             [index + 1 for index in range(100)]),
    document([(100 - index, index + 1) for index in range(100)], [100] * 100),
    document([(3, 7)] * 50, [3] * 25 + [2] * 25),
    document([(2, 10), (1, 9), (2, 8), (1, 7)], [2, 1]),
])
suite.add_many("05_adversarial", [
    document([(2, 10), (3, 9)], [2, 3]),
    document([(1, 1), (2, 100)], [2]),
    document([(8, 100), (3, 99)], [10, 2]),
    document([(5, 10), (6, 11)], [6, 10]),
])

suite.random_cases(lambda rng, count: document(
    [(rng.randint(1, 1000), rng.randint(1, 1000))
     for _ in range(rng.randint(0, 40))],
    [rng.randint(1, 1000) for _ in range(rng.randint(0, 40))]),
    seeds=32, per_seed=20)


def exhaustive_cases():
    for mass in (1, 2):
        for value in (1, 2, 3):
            for capacity in (1, 2, 3):
                yield document([(mass, value)], [capacity])
    for first_mass in (1, 2):
        for first_value in (1, 2, 3):
            for second_mass in (1, 2):
                for second_value in (1, 2, 3):
                    yield document([(first_mass, first_value),
                                    (second_mass, second_value)], [2])


suite.exhaustive_cases(lambda: (
    (f"g{index:03d}", text)
    for index, text in enumerate(exhaustive_cases())
    if text not in {case["text"] for case in suite.cases}))
suite.add("08_max_input", "max_nk", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_fit", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2  1 \n 5  10 \n 100  100 \n 11 \n",
    "2 1\r\n5 10\r\n100 100\r\n11\r\n",
])
suite.add_many("11_state", [
    document([(2, 5), (3, 7)], [3, 2]),
    document([(2, 5), (3, 7)], [2, 3]),
])
suite.add("12_numeric", "largest_values",
          document([(1000000, 1000000)] * 3, [100000000] * 3))
suite.add("13_long_run", "long_case", document(
    [(index % 1000000 + 1, 1) for index in range(300000)],
    [100000000] * 300000))
suite.add("14_extreme", "combined_maxima", document(
    [(1000000, 1000000)] * 300000, [100000000] * 300000))
suite.add("15_envelope", "no_final_newline", "2 1\n5 10\n100 100\n11", raw=True)
suite.add("15_envelope", "tabs", "2\t1\n5\t10\n100\t100\n11\n")
suite.add_many("20_heuristic_trap", [
    document([(3, 100), (1, 1)], [1, 3]),
    document([(2, 100), (2, 100), (3, 50)], [3, 2]),
    document([(1, 1000), (100, 999)], [100, 1]),
])
suite.skip("16_recursion", "the greedy loop is iterative with no recursion at all")
suite.skip("17_memory", "two flat vectors and one heap are the whole state")
suite.skip("18_precision", "values are integers and the sum is exact in 64 bits")
suite.skip("19_collision", "no hashing or keyed container is used anywhere")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
