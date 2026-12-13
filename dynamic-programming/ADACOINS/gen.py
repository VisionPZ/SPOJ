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

LIMIT = 100000
MASK = (1 << (LIMIT + 1)) - 1

SAMPLE = ("10 10\n"
          "1 2 2 3 5 30 31 90 100 100\n"
          "1 1\n1 5\n3 6\n2 9\n30 100\n1 10000\n30 32\n5 12\n9 29\n190 220\n")


def oracle(text):
    tokens = text.split()
    position = 0
    coin_count = int(tokens[position])
    position += 1
    query_count = int(tokens[position])
    position += 1
    reach = 1
    for _ in range(coin_count):
        reach = (reach | (reach << int(tokens[position]))) & MASK
        position += 1
    bits = bin(reach)[2:][::-1]
    prefix = [0] * (LIMIT + 1)
    running = 0
    for value in range(1, LIMIT + 1):
        if value < len(bits) and bits[value] == "1":
            running += 1
        prefix[value] = running
    lines = []
    for _ in range(query_count):
        begin = int(tokens[position])
        position += 1
        end = int(tokens[position])
        position += 1
        lines.append(str(prefix[end] - prefix[begin - 1]))
    return "\n".join(lines) + "\n"


def document(coins, queries):
    lines = [f"{len(coins)} {len(queries)}", " ".join(map(str, coins))]
    lines.extend(f"{begin} {end}" for begin, end in queries)
    return "\n".join(lines) + "\n"


def brute(coins, queries):
    sums = {0}
    for coin in coins:
        sums |= {value + coin for value in sums}
    return [str(sum(1 for value in sums if begin <= value <= end))
            for begin, end in queries]


for trial in range(200):
    generator = random.Random(4100 + trial)
    coins = [generator.randint(1, 20) for _ in range(generator.randint(1, 8))]
    queries = []
    for _ in range(generator.randint(1, 6)):
        begin = generator.randint(1, 40)
        queries.append((begin, generator.randint(begin, 40)))
    text = document(coins, queries)
    assert oracle(text) == "\n".join(brute(coins, queries)) + "\n", (coins, queries)


assert oracle(SAMPLE) == "1\n5\n4\n8\n40\n231\n3\n8\n5\n25\n"

MAX_INPUT = document([100000] * 10000, [(100000, 100000)] * 500000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_INPUT = document(list(range(1, 10001)), [(1, 100000)] * 500000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT_INPUT)

suite = Suite("ADACOINS", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1], [(1, 1)]),
    document([2], [(1, 1)]),
    document([100000], [(1, 100000)]),
    document([1], [(100000, 100000)]),
])
suite.add_many("03_boundary", [
    document([1], [(1, 100000)]),
    document([100000], [(99999, 100000)]),
    document([1, 100000], [(1, 1), (100000, 100000), (1, 100000)]),
    document([100000, 99999], [(100000, 100000)]),
])
suite.add_many("04_structured", [
    document(list(range(1, 101)), [(1, 100), (25, 75), (100, 100)]),
    document(list(range(100, 0, -1)), [(1, 100), (50, 50), (99, 100)]),
    document([7] * 100, [(1, 100), (7, 700), (1, 699)]),
    document([1, 1, 2, 2, 3, 3, 5, 5, 8, 8], [(1, 20), (5, 5), (9, 12)]),
    document([1, 100000] * 50, [(1, 100000), (2, 99999), (100000, 100000)]),
])
suite.add_many("05_adversarial", [
    document([1] * 10000, [(1, 100000), (5000, 5000), (9999, 10001)]),
    document([100000] * 10000, [(1, 100000), (100000, 100000), (99999, 99999)]),
    document([50000, 50000, 1], [(1, 100000), (50000, 50000), (50001, 50001)]),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, 100000) for _ in range(rng.randint(1, 60))],
    [(lambda b: (b, rng.randint(b, 100000)))(rng.randint(1, 100000))
     for _ in range(rng.randint(1, 30))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    index = 0
    for size in range(1, 4):
        for coins in itertools.combinations_with_replacement([1, 2, 3], size):
            queries = [(1, 6), (2, 3), (1, 1), (6, 6), (3, 4)]
            yield f"g{index:03d}", document(list(coins), queries)
            index += 1


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "worst_bytes", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_range_full", MAX_OUTPUT_INPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1  1 \n 5 \n 2  5 \n",
    "1 2\r\n1\r\n1 2\r\n2 2\r\n",
    "1\t2\n1\n1\t2\n2\t2\n",
    "1 1 \n\n 3 \n\n 1  3 \n",
    "01 01\n03\n01 03\n",
])
suite.add_many("11_state", [
    document([1, 2], [(1, 3), (1, 3), (2, 2), (2, 2)]),
    document([5], [(5, 5), (5, 5), (5, 5)]),
])
suite.add_many("12_numeric", [
    document([100000], [(100000, 100000)]),
    document([99999, 100000], [(1, 100000)]),
    document([1, 100000], [(100000, 100000)]),
    document(list(range(1, 449)), [(1, 100000)]),
])
suite.add("13_long_run", "repeated_full_range",
          document(list(range(1, 10001)), [(1, 100000)] * 200000))
suite.add("14_extreme", "combined_maxima",
          document([1] * 5000 + [100000] * 5000,
                   [(1, 100000), (100000, 100000)] * 250000))
suite.add_many("15_envelope", [
    "2 2\r\n2 3\r\n1 1\r\n2 3\r\n1 2\r\n",
    "2\t1\n5\t9\n3\t9\n",
    "1 1 \n1 \n1 1 \n",
])
suite.add("15_envelope", "no_final_newline", "1 1\n1\n1 1", raw=True)
suite.add("17_memory", "max_coin_line", document([100000] * 10000, [(1, 100000)]))
suite.skip("16_recursion", "the subset-sum pass over the bitset is fully iterative")
suite.skip("18_precision", "every answer is an exact integer count between 0 and 100000")
suite.skip("19_collision", "no hashing, keyed lookup or floating point appears anywhere")
suite.skip("20_heuristic_trap", "the bitset subset sum is exact, with no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
