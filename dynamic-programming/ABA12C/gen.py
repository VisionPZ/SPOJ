#!/usr/bin/env python3
import heapq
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

SAMPLE = "2\n3 5\n-1 -1 4 5 -1\n5 5\n1 2 3 4 5\n"
INFINITE = 10 ** 9


def parse(text):
    tokens = text.split()
    position = 1
    cases = []
    for _ in range(int(tokens[0])):
        friends, target = int(tokens[position]), int(tokens[position + 1])
        position += 2
        prices = [int(tokens[position + offset]) for offset in range(target)]
        position += target
        cases.append((friends, target, prices))
    return cases


def dijkstra(friends, target, prices):
    best = {(0, 0): 0}
    heap = [(0, 0, 0)]
    while heap:
        cost, weight, used = heapq.heappop(heap)
        if best.get((weight, used)) != cost:
            continue
        if weight == target:
            return cost
        if used == friends:
            continue
        for size in range(1, target - weight + 1):
            price = prices[size - 1]
            if price < 0:
                continue
            state = (weight + size, used + 1)
            candidate = cost + price
            if candidate < best.get(state, INFINITE):
                best[state] = candidate
                heapq.heappush(heap, (candidate, weight + size, used + 1))
    return -1


def brute(friends, target, prices):
    best = INFINITE

    def recurse(weight, used, cost):
        nonlocal best
        if weight == target:
            best = min(best, cost)
            return
        if used == friends or cost >= best:
            return
        for size in range(1, target - weight + 1):
            if prices[size - 1] >= 0:
                recurse(weight + size, used + 1, cost + prices[size - 1])

    recurse(0, 0, 0)
    return -1 if best == INFINITE else best


def oracle(text):
    return "\n".join(str(dijkstra(*case)) for case in parse(text)) + "\n"


assert oracle(SAMPLE) == "-1\n5\n"

for trial in range(80):
    generator = random.Random(6100 + trial)
    friends = generator.randint(1, 4)
    target = generator.randint(1, 8)
    prices = [generator.choice([-1, 1, 2, 3, 5]) for _ in range(target)]
    assert dijkstra(friends, target, prices) == brute(friends, target, prices), (friends, target, prices)


def document(cases):
    text = f"{len(cases)}\n"
    for friends, target, prices in cases:
        text += f"{friends} {target}\n" + " ".join(map(str, prices)) + "\n"
    return text


def random_case(generator, limit):
    friends = generator.randint(1, limit)
    target = generator.randint(1, limit)
    prices = [generator.choice([-1, generator.randint(1, 1000)]) for _ in range(target)]
    return friends, target, prices


generator = random.Random(20261210)
MAX_CASES = [random_case(generator, 100) for _ in range(100)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(100, 100, [index + 1 for index in range(100)])] * 100)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ABA12C", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1, [5])]),
    document([(1, 1, [-1])]),
    document([(2, 2, [1, 1])]),
    document([(2, 2, [-1, 1])]),
])
suite.add_many("03_boundary", [
    document([(100, 100, [index + 1 for index in range(100)])]),
    document([(1, 100, [1000] * 100)]),
    document([(100, 1, [1000])]),
])
suite.add_many("04_structured", [
    document([(5, 5, [1, 2, 3, 4, 5])]),
    document([(5, 5, [5, 4, 3, 2, 1])]),
    document([(3, 6, [2, 2, 2, 2, 2, 2])]),
])
suite.add_many("05_adversarial", [
    document([(10, 10, [-1] * 9 + [1])]),
    document([(1, 10, [1] * 10)]),
    document([(10, 10, [1] + [-1] * 9)]),
])

suite.random_cases(lambda rng, count: document([random_case(rng, 12) for _ in range(3)]),
                   seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for target in (1, 2, 3, 4):
        for prices in ([1] * target, [-1] * target, list(range(1, target + 1)),
                       list(range(target, 0, -1))):
            for friends in (1, 2, 4):
                cases.append((friends, target, prices))
    for start in range(0, len(cases), 6):
        yield f"g{start:03d}", document(cases[start:start + 6])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 1  1 \n 5 \n",
    "1\r\n1 1\r\n5\r\n",
    "1\n1 2\n3 4",
])
suite.add("12_numeric", "maximum_price", document([(1, 1, [1000]), (100, 100, [1000] * 100)]))
suite.add("13_long_run", "many_cases", document(MAX_CASES * 2))
suite.add("14_extreme", "combined_maxima", document([(100, 100, [1] * 100)] * 100))
suite.add("15_envelope", "no_final_newline", "1\n1 1\n5", raw=True)
suite.add("15_envelope", "tabs", "1\n1\t1\n5\n")
suite.skip("11_state", "each test case rebuilds the table, and the input is a fresh sequence")
suite.skip("16_recursion", "the table is filled iteratively")
suite.skip("17_memory", "a hundred by a hundred integer table")
suite.skip("18_precision", "prices are small integers and the sums are exact")
suite.skip("19_collision", "weights are indexed directly, never hashed")
suite.skip("20_heuristic_trap", "the layered dynamic program is exact, with no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
