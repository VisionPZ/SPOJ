#!/usr/bin/env python3
import random
import sys
from bisect import bisect_left, bisect_right
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MAX_N = 100000
MAX_Q = 100000
MAX_PRICE = 10**9

SAMPLE = """7
1 3 2 1 5 2 2
4
1 2
1 5
3 5
4 5
"""


def document(prices, queries):
    text = f"{len(prices)}\n" + " ".join(map(str, prices)) + "\n"
    text += f"{len(queries)}\n"
    for low, high in queries:
        text += f"{low} {high}\n"
    return text


def oracle(text):
    tokens = text.split()
    position = 0
    count = int(tokens[position])
    position += 1
    prices = sorted(int(tokens[position + offset]) for offset in range(count))
    position += count
    prefix = [0]
    for price in prices:
        prefix.append(prefix[-1] + price)
    queries = int(tokens[position])
    position += 1
    lines = []
    for _ in range(queries):
        low = int(tokens[position])
        high = int(tokens[position + 1])
        position += 2
        if low > high:
            lines.append("0")
            continue
        first = bisect_left(prices, low)
        last = bisect_right(prices, high)
        lines.append(str(prefix[last] - prefix[first]))
    return "\n".join(lines) + "\n"


def brute(prices, queries):
    lines = []
    for low, high in queries:
        if low > high:
            lines.append("0")
        else:
            lines.append(str(sum(price for price in prices if low <= price <= high)))
    return "\n".join(lines) + "\n"


for trial in range(200):
    generator = random.Random(9300 + trial)
    prices = [generator.randint(1, 20) for _ in range(generator.randint(1, 8))]
    queries = []
    for _ in range(generator.randint(1, 10)):
        low = generator.randint(0, 21)
        queries.append((low, generator.randint(0, 21)))
    assert oracle(document(prices, queries)) == brute(prices, queries), (prices, queries)


assert oracle(SAMPLE) == "8\n16\n8\n5\n"


def random_document(rng, count):
    prices = [rng.randint(1, MAX_PRICE) for _ in range(rng.randint(1, 40))]
    queries = []
    for _ in range(count):
        low = rng.randint(1, MAX_PRICE)
        queries.append((low, rng.randint(low, MAX_PRICE)))
    return document(prices, queries)


generator = random.Random(20261210)
MAX_INPUT = document(
    [generator.randint(1, MAX_PRICE) for _ in range(MAX_N)],
    [(lambda low: (low, generator.randint(low, MAX_PRICE)))(generator.randint(1, MAX_PRICE))
     for _ in range(MAX_Q)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([MAX_PRICE] * MAX_N, [(1, MAX_PRICE)] * MAX_Q)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("SGIFT", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([5], [(1, 10)]),
    document([5], [(6, 10)]),
    document([1], [(1, 1)]),
    document([1, 1], [(1, 1)]),
])
suite.add_many("03_boundary", [
    document([MAX_PRICE], [(1, MAX_PRICE)]),
    document([1], [(1, MAX_PRICE)]),
    document([1, MAX_PRICE], [(1, 1), (MAX_PRICE, MAX_PRICE), (2, MAX_PRICE - 1)]),
    document([5], [(1, 4), (1, 5), (5, 5), (6, 10)]),
    document([2, 3], [(3, 2)]),
])
suite.add_many("04_structured", [
    document(list(range(1, 1001)), [(1, 1000), (500, 500), (0, 1), (1000, 2000), (250, 750)]),
    document(list(range(1000, 0, -1)), [(1, 1000), (500, 500), (0, 1), (1000, 2000), (250, 750)]),
    document([7] * 1000, [(1, 7), (8, 9), (7, 7)]),
    document([1, 2] * 500, [(1, 1), (2, 2), (1, 2)]),
    document([2 * index for index in range(1, 501)], [(1, 1000), (2, 2), (3, 4)]),
])
suite.add_many("05_adversarial", [
    document([1, MAX_PRICE], [(2, MAX_PRICE - 1), (MAX_PRICE, 1), (1, 1), (MAX_PRICE, MAX_PRICE)]),
    document([500] * 100, [(501, 1000), (1, 499), (499, 501)]),
    document(list(range(1, 101)), [(index, index) for index in range(1, 101)]),
    document([MAX_PRICE, 1], [(1, MAX_PRICE)]),
    document([3, 1, 2], [(2, 2), (1, 3), (3, 1)]),
])

suite.random_cases(random_document, seeds=32, per_seed=20)


def exhaustive_blocks():
    index = 0
    for first in range(1, 4):
        for second in range(1, 4):
            queries = [(low, high) for low in range(0, 5) for high in range(0, 5)]
            yield f"g{index:03d}", document([first, second], queries)
            index += 1
    for first in range(1, 3):
        for second in range(1, 3):
            for third in range(1, 3):
                yield f"g{index:03d}", document(
                    [first, second, third],
                    [(1, 1), (2, 2), (3, 3), (1, 3), (2, 1)])
                index += 1


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_document", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_covered", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 7 \n 1  3 2 1 5 2 2 \n\n 4 \n1  2\n1 5\n 3 5 \n4 5\n",
    "7\r\n1 3 2 1 5 2 2\r\n4\r\n1 2\r\n1 5\r\n3 5\r\n4 5\r\n",
    "3\n1\t2\t3\n2\n1\t2\n2\t3\n",
])
suite.add_many("11_state", [
    document([1, 2, 3], [(1, 2)] * 5),
    document([1, 2, 3], [(1, 2), (2, 3), (1, 2), (2, 3), (1, 3)]),
    document([5, 5, 5], [(5, 5)] * 3),
])
suite.add_many("12_numeric", [
    document([MAX_PRICE] * MAX_N, [(1, MAX_PRICE)]),
    document([MAX_PRICE] * (MAX_N - 1) + [1], [(1, MAX_PRICE)]),
    document([999999999] * 1000, [(1, MAX_PRICE), (999999999, 999999999)]),
])
suite.add("13_long_run", "ascending", document(list(range(1, MAX_N + 1)), [(1, MAX_N)]))
suite.add("14_extreme", "combined_maxima", document(
    [MAX_PRICE] * MAX_N,
    [((1, MAX_PRICE), (1, MAX_PRICE - 1))[index % 2] for index in range(MAX_Q)]))
suite.add("15_envelope", "no_final_newline", "2\n4 6\n1\n4 6", raw=True)
suite.add_many("15_envelope", [
    "2\n4\t6\n2\n1\t9\n5\t5\n",
    "2\n0004 0006\n2\n0004 0006\n0001 0005\n",
    "1\n7 \n1\n7 7 \n",
])
suite.skip("16_recursion", "the binary search is iterative with no recursion or chain")
suite.add("17_memory", "largest_allocation", document(
    [random.Random(7).randint(1, MAX_PRICE) for _ in range(MAX_N)], [(1, MAX_PRICE)]))
suite.add("18_precision", "wide_sums", document(
    [999999999 if index % 2 else MAX_PRICE for index in range(MAX_N)],
    [(1, MAX_PRICE)] * 10))
suite.skip("19_collision", "no hashing is used; the sort compares integer keys directly")
suite.add_many("20_heuristic_trap", [
    document([100, 1, 50, 2], [(2, 100), (51, 99), (1, 1)]),
    document([1, 1000000], [(2, 999999)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
