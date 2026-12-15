#!/usr/bin/env python3
import heapq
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

SAMPLE = "4\n7 1\n3 4\n9 2\n1 13\n"


def solve_case(pairs):
    running = 0
    prefixes = []
    for current, target in pairs:
        running += current - target
        prefixes.append(running)
    ordered = sorted(prefixes)
    median = ordered[len(ordered) // 2]
    return sum(abs(value - median) for value in prefixes)


def brute(piles, target):
    start = tuple(piles)
    goal = tuple(target)
    count = len(start)
    best = {start: 0}
    heap = [(0, start)]
    while heap:
        cost, state = heapq.heappop(heap)
        if cost > best.get(state, 1 << 60):
            continue
        if state == goal:
            return cost
        for index in range(count):
            if state[index] == 0:
                continue
            for step in (-1, 1):
                other = (index + step) % count
                following = list(state)
                following[index] -= 1
                following[other] += 1
                following = tuple(following)
                if cost + 1 < best.get(following, 1 << 60):
                    best[following] = cost + 1
                    heapq.heappush(heap, (cost + 1, following))
    return None


for trial in range(300):
    generator = random.Random(9100 + trial)
    count = generator.randint(2, 4)
    total = generator.randint(0, 6)
    piles = [0] * count
    target = [0] * count
    for _ in range(total):
        piles[generator.randrange(count)] += 1
        target[generator.randrange(count)] += 1
    pairs = list(zip(piles, target))
    assert solve_case(pairs) == brute(piles, target), pairs


def oracle(text):
    tokens = [int(token) for token in text.split()]
    position = 0
    lines = []
    while position < len(tokens):
        count = tokens[position]
        position += 1
        pairs = []
        for _ in range(count):
            pairs.append((tokens[position], tokens[position + 1]))
            position += 2
        lines.append(str(solve_case(pairs)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "13\n"


def document(pairs):
    text = f"{len(pairs)}\n"
    for current, target in pairs:
        text += f"{current} {target}\n"
    return text


MAX_INPUT = document([(1000, 1000)] * 100000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(1000, 1)] * 100000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("RESTACK", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "1\n5 5\n",
    "1\n1000 1000\n",
    "2\n1000 1\n1 1000\n",
    "2\n500 500\n500 500\n",
])
suite.add_many("03_boundary", [
    "2\n1 1000\n1000 1\n",
    "4\n1000 1000\n1 1\n1000 1000\n1 1\n",
    "3\n1000 1\n1 1000\n1 1\n",
    "3\n1 1000\n1000 1\n1 1\n",
    "2\n999 1000\n1000 999\n",
])
suite.add_many("04_structured", [
    document(list(zip(range(1, 1001), range(1000, 0, -1)))),
    document([(777, 777)] * 1000),
    document([(1 if index % 2 == 0 else 1000, 1000 if index % 2 == 0 else 1)
              for index in range(1000)]),
    document([(1, 1000)] * 500 + [(1000, 1)] * 500),
])
suite.add_many("05_adversarial", [
    document([(1000, 1)] + [(1, 1)] * 49999 + [(1, 1000)] + [(1, 1)] * 49999),
    document([(1000, 1), (1, 1000)] + [(1, 1)] * 99998),
    document([(1000, 1), (1000, 1), (1, 1000), (1, 1000)]),
    document([(1000, 1), (1, 1), (1, 1), (1, 1000), (1, 1)]),
])


def random_case(generator, _count):
    shape = generator.randrange(4)
    if shape == 0:
        count = generator.randint(1, 10)
    elif shape == 1:
        count = generator.randint(11, 1000)
    elif shape == 2:
        count = generator.randint(1001, 100000)
    else:
        count = generator.randint(1, 100000)
    current = [generator.randint(1, 1000) for _ in range(count)]
    target = [generator.randint(1, 1000) for _ in range(count)]
    difference = sum(current) - sum(target)
    for index in range(count):
        if difference == 0:
            break
        if difference > 0:
            take = min(difference, 1000 - target[index])
            target[index] += take
            difference -= take
        else:
            take = min(-difference, target[index] - 1)
            target[index] -= take
            difference += take
    assert difference == 0
    return document(list(zip(current, target)))


suite.random_cases(random_case, seeds=32, per_seed=1)


def exhaustive_blocks():
    entries = []
    for current in itertools.product(range(1, 4), repeat=2):
        for target in itertools.product(range(1, 4), repeat=2):
            if sum(current) == sum(target):
                entries.append(list(zip(current, target)))
    for current in itertools.product(range(1, 3), repeat=3):
        for target in itertools.product(range(1, 3), repeat=3):
            if sum(current) == sum(target):
                entries.append(list(zip(current, target)))
    for index, pairs in enumerate(entries):
        yield f"e{index:03d}", document(pairs)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "all_max_pairs", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "rising_prefix", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 4 \n 7  1 \n3\t4\n9 2\n1 13\n",
    "4\n7 1\n\n3 4\n9 2\n\n1 13\n",
    "0004\n0007 0001\n0003 0004\n0009 0002\n0001 0013\n",
])
suite.add_many("11_state", [
    SAMPLE + SAMPLE,
    "3\n1 2\n2 3\n3 1\n" + "2\n7 1\n1 7\n",
])
suite.add_many("12_numeric", [
    document([(1000, 1)] * 10000),
    document([(1000, 1), (1, 1000), (1000, 1), (1, 1000)]),
    document([(1000, 1), (1, 1), (1, 1000)]),
])
suite.add("13_long_run", "alternating_max",
         document([(1000, 1) if index % 2 == 0 else (1, 1000)
                   for index in range(100000)]))
suite.add("14_extreme", "mountain_max",
         document([(1000, 1)] * 50000 + [(1, 1000)] * 50000))
suite.add_many("15_envelope", [
    ("crlf", SAMPLE.replace("\n", "\r\n"), ""),
    ("trailing_spaces", "4 \n7 1 \n3 4 \n9 2 \n1 13 \n", ""),
    ("tabs", "4\n7\t1\n3\t4\n9\t2\n1\t13\n", ""),
])
suite.add("15_envelope", "no_final_newline", SAMPLE[:-1], raw=True)
suite.skip("16_recursion", "the scan over the circle is iterative, so no recursion depth exists")
suite.add("17_memory", "falling_prefix", document([(1, 1000)] * 100000))
suite.add("18_precision", "odd_max", document([(1000, 1)] * 99999))
suite.skip("19_collision", "only integer prefix sums and a median are used, with no hashing")
suite.add_many("20_heuristic_trap", [
    document([(1000, 1), (1, 1000), (1, 1), (1, 1)]),
    document([(10, 10), (10, 10), (20, 10), (10, 20)]),
    document([(1000, 1), (1000, 1), (1, 1), (1, 1000), (1, 1000)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
