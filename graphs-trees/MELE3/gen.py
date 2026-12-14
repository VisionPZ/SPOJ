#!/usr/bin/env python3
import heapq
import math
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

FLOOR_LIMIT = 1000
ELEVATOR_LIMIT = 50000

SAMPLE = "10 4\n1 5\n5 10\n5 7\n7 10\n"
SAMPLE_SECOND = "10 3\n1 5\n3 5\n3 10\n"
SAMPLE_THIRD = "20 5\n1 7\n7 20\n4 7\n4 10\n10 20\n"


def document(floor_count, pairs):
    return f"{floor_count} {len(pairs)}\n" + "".join(f"{a} {b}\n" for a, b in pairs)


def parse(text):
    tokens = text.split()
    floor_count = int(tokens[0])
    elevator_count = int(tokens[1])
    pairs = []
    position = 2
    for _ in range(elevator_count):
        pairs.append((int(tokens[position]), int(tokens[position + 1])))
        position += 2
    return floor_count, pairs


def solve(floor_count, pairs):
    incident = [[] for _ in range(floor_count + 1)]
    for index, (a, b) in enumerate(pairs):
        incident[a].append(index)
        incident[b].append(index)
    best = [math.inf] * (floor_count + 1)
    best[1] = 0
    pending = [(0, 1)]
    while pending:
        when, floor = heapq.heappop(pending)
        if when != best[floor]:
            continue
        if floor == floor_count:
            break
        for elevator in incident[floor]:
            a, b = pairs[elevator]
            span = b - a
            period = 10 * span
            phase = 0 if a == floor else 5 * span
            wait = (phase - when) % period
            target = b if a == floor else a
            arrival = when + wait + 5 * span
            if arrival < best[target]:
                best[target] = arrival
                heapq.heappush(pending, (arrival, target))
    return best[floor_count]


def brute(floor_count, pairs):
    cycle = 1
    for a, b in pairs:
        cycle = cycle * (2 * (b - a)) // math.gcd(cycle, 2 * (b - a))
    horizon = 10 * cycle + 200

    def position(elevator, tick):
        a, b = pairs[elevator]
        span = b - a
        offset = tick % (2 * span)
        return a + offset if offset <= span else a + (2 * span - offset)

    riding = set()
    standing = {1}
    for tick in range(horizon + 1):
        changed = True
        while changed:
            changed = False
            for elevator in range(len(pairs)):
                here = position(elevator, tick)
                if elevator in riding:
                    if here in pairs[elevator] and here not in standing:
                        standing.add(here)
                        changed = True
                elif here in standing and here in pairs[elevator]:
                    riding.add(elevator)
                    changed = True
        if floor_count in standing:
            return tick * 5
        if tick == horizon:
            return None
        next_standing = set(standing)
        for elevator in riding:
            ahead = position(elevator, tick + 1)
            if ahead in pairs[elevator]:
                next_standing.add(ahead)
        standing = next_standing
    return None


def oracle(text):
    floor_count, pairs = parse(text)
    return f"{solve(floor_count, pairs)}\n"


rng_check = random.Random(13579)
checked = 0
while checked < 150:
    small = rng_check.randint(2, 7)
    space = [(a, b) for b in range(2, small + 1) for a in range(1, b)]
    rng_check.shuffle(space)
    picked = space[: rng_check.randint(1, min(len(space), 5))]
    parent = list(range(small + 1))

    def find(node):
        while parent[node] != node:
            node = parent[node]
        return node

    for a, b in picked:
        parent[find(a)] = find(b)
    if find(1) != find(small):
        continue
    assert solve(small, picked) == brute(small, picked), (small, picked)
    checked += 1

assert oracle(SAMPLE) == "45\n"
assert oracle(SAMPLE_SECOND) == "105\n"
assert oracle(SAMPLE_THIRD) == "150\n"


def connectable(floor_count, pairs):
    parent = list(range(floor_count + 1))

    def find(node):
        while parent[node] != node:
            node = parent[node]
        return node

    for a, b in pairs:
        parent[find(a)] = find(b)
    return find(1) == find(floor_count)


def longest_input():
    all_pairs = [(a, b) for b in range(2, FLOOR_LIMIT + 1) for a in range(1, b)]
    ordered = sorted(all_pairs, key=lambda pair: (-len(f"{pair[0]} {pair[1]}"), pair))
    chosen = [(1, FLOOR_LIMIT)]
    for pair in ordered:
        if len(chosen) == ELEVATOR_LIMIT:
            break
        if pair != (1, FLOOR_LIMIT):
            chosen.append(pair)
    chosen.sort()
    return document(FLOOR_LIMIT, chosen)


def greedy_chain(floor_count):
    pairs = []
    remaining = set(range(2, floor_count + 1))
    floor = 1
    when = 0
    while remaining:
        if remaining == {floor_count}:
            options = [floor_count]
        else:
            options = [g for g in remaining if g != floor_count]
        pick = None
        best_gain = -1
        for g in options:
            a, b = min(floor, g), max(floor, g)
            span = b - a
            phase = 0 if floor == a else 5 * span
            gain = (phase - when) % (10 * span) + 5 * span
            if gain > best_gain:
                best_gain = gain
                pick = g
        g = pick
        a, b = min(floor, g), max(floor, g)
        span = b - a
        phase = 0 if floor == a else 5 * span
        when += (phase - when) % (10 * span) + 5 * span
        pairs.append((a, b))
        remaining.remove(g)
        floor = g
    return pairs


def fill_to_limit(base, seed, low, high):
    pairs = list(base)
    seen = set(pairs)
    rng = random.Random(seed)
    while len(pairs) < ELEVATOR_LIMIT:
        a = rng.randint(low, high - 1)
        b = rng.randint(a + 1, high)
        if (a, b) not in seen:
            seen.add((a, b))
            pairs.append((a, b))
    return pairs


MAX_INPUT = longest_input()
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(FLOOR_LIMIT, greedy_chain(FLOOR_LIMIT))
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
LONG_RUN = document(FLOOR_LIMIT, fill_to_limit(
    [(1, b) for b in range(2, FLOOR_LIMIT + 1)] + [(a, FLOOR_LIMIT) for a in range(2, FLOOR_LIMIT)],
    424242, 2, FLOOR_LIMIT))
EXTREME = document(FLOOR_LIMIT, fill_to_limit(
    [(i, i + 1) for i in range(1, FLOOR_LIMIT)], 777, 500, FLOOR_LIMIT))
MEMORY = document(FLOOR_LIMIT, fill_to_limit([(1, FLOOR_LIMIT)], 31337, 1, FLOOR_LIMIT))
COLLISION = document(FLOOR_LIMIT, [(a, b) for a in range(1, 201) for b in range(801, FLOOR_LIMIT + 1)])
PRECISION = document(997, greedy_chain(997))
TRAP = document(FLOOR_LIMIT, [(1, 2), (2, FLOOR_LIMIT), (1, FLOOR_LIMIT)])


def random_document(rng, count):
    floor_count = rng.randint(30, FLOOR_LIMIT)
    interior = rng.sample(range(2, floor_count), min(floor_count - 2, rng.randint(0, 6)))
    route = [1] + sorted(interior) + [floor_count]
    pairs = []
    seen = set()
    for first, second in zip(route, route[1:]):
        pair = (min(first, second), max(first, second))
        if pair not in seen:
            seen.add(pair)
            pairs.append(pair)
    ceiling = min(rng.choice([100, 1000, 2000]), floor_count * (floor_count - 1) // 2)
    target = rng.randint(max(len(pairs), 30), max(len(pairs), ceiling))
    while len(pairs) < target:
        a = rng.randint(1, floor_count - 1)
        b = rng.randint(a + 1, floor_count)
        if (a, b) not in seen:
            seen.add((a, b))
            pairs.append((a, b))
    rng.shuffle(pairs)
    return document(floor_count, pairs)


def exhaustive_blocks():
    space = [(a, b) for b in range(2, 5) for a in range(1, b)]
    for mask in range(1 << len(space)):
        chosen = [space[i] for i in range(len(space)) if mask >> i & 1]
        if chosen and connectable(4, chosen):
            yield f"m{mask:02d}", document(4, chosen)


suite = Suite("MELE3", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add("01_sample", "second", SAMPLE_SECOND)
suite.add("01_sample", "third", SAMPLE_THIRD)
suite.add_many("02_tiny", [
    document(2, [(1, 2)]),
    document(3, [(1, 3)]),
    document(3, [(1, 2), (2, 3)]),
    document(3, [(1, 3), (2, 3)]),
])
suite.add_many("03_boundary", [
    document(1000, [(1, 1000)]),
    document(1000, [(1, 999), (999, 1000)]),
    document(1000, [(1, 2), (2, 1000)]),
    document(4, [(1, 4), (2, 3)]),
])
suite.add_many("04_structured", [
    document(1000, [(i, i + 1) for i in range(1, 1000)]),
    document(1000, [(1, b) for b in range(2, 1001)]),
    document(1000, [(a, 1000) for a in range(1, 1000)]),
    document(7, [(1, 2), (1, 3), (1, 4), (2, 3), (2, 4), (3, 4), (4, 5), (5, 6), (6, 7)]),
    document(5, [(1, 5), (1, 4), (2, 5), (2, 4), (3, 5), (3, 4)]),
])
suite.add_many("05_adversarial", [
    document(1000, [(1, 1000)] + [(a, b) for a in range(1, 31) for b in range(a + 1, 31)]),
    document(1000, [(1, 2), (2, 3), (3, 1000), (1, 1000), (2, 1000), (3, 999)]),
    document(1000, [(a, 1000) for a in range(1, 1000)] + [(1, 2), (2, 3)]),
])
suite.random_cases(random_document, seeds=32, per_seed=3)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "longest_lines", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "zigzag_chain", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 10 3 \n1 5\n\n3 5\n3 10\n",
    "10 3\r\n1 5\r\n3 5\r\n3 10\r\n",
    "10 3\n1\t5\n3\t5\n3\t10\n",
])
suite.add_many("11_state", [
    "20 5\n10 20\n4 10\n4 7\n7 20\n1 7\n",
    "20 5\n1 7\n4 10\n4 7\n7 20\n10 20\n",
])
suite.add_many("12_numeric", [
    document(1000, [(1, 998), (998, 1000), (1, 1000)]),
    document(1000, [(1, 1000), (999, 1000)]),
    document(1000, [(1, 1000), (1, 999), (2, 1000)]),
])
suite.add("13_long_run", "fifty_thousand", LONG_RUN)
suite.add("14_extreme", "chain_plus_dense", EXTREME)
suite.add("15_envelope", "no_final_newline", "10 3\n1 5\n3 5\n3 10", raw=True)
suite.add("15_envelope", "trailing_spaces", "10 3\n1 5 \n3 5\t\n3 10\n")
suite.add("16_recursion", "deep_chain", document(1000, [(i, i + 1) for i in range(999, 0, -1)]))
suite.add("17_memory", "fifty_thousand_random", MEMORY)
suite.add("18_precision", "prime_chain", PRECISION)
suite.add("19_collision", "two_clusters", COLLISION)
suite.add("20_heuristic_trap", "short_hop_baits", TRAP)

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
