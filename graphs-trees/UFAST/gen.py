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


def independent_answer(positions, maxDist):
    ordered = sorted(positions)
    agentCount = len(ordered)
    if agentCount == 1:
        return 0

    def feasible(budget):
        reachLo = max(0, ordered[0] - budget)
        reachHi = ordered[0] + budget
        for i in range(1, agentCount):
            reachLo = max(reachLo, max(0, ordered[i] - budget))
            reachHi = min(ordered[i] + budget, reachHi + maxDist)
            if reachLo > reachHi:
                return False
        return True

    lowBound = 0
    highBound = ordered[-1]
    while lowBound < highBound:
        midBound = (lowBound + highBound) // 2
        if feasible(midBound):
            highBound = midBound
        else:
            lowBound = midBound + 1
    return lowBound


def sequential_answer(positions, maxDist):
    ordered = sorted(positions)
    if len(ordered) == 1:
        return 0
    leftHeap = []
    rightHeap = []
    rightShift = 0
    minCost = 0

    def add_absolute(value):
        nonlocal minCost
        heapq.heappush(leftHeap, -value)
        heapq.heappush(rightHeap, value - rightShift)
        leftTop = -leftHeap[0]
        rightTop = rightHeap[0] + rightShift
        if leftTop > rightTop:
            minCost += leftTop - rightTop
            heapq.heappop(leftHeap)
            heapq.heappop(rightHeap)
            heapq.heappush(leftHeap, -rightTop)
            heapq.heappush(rightHeap, leftTop - rightShift)

    add_absolute(ordered[0])
    for i in range(1, len(ordered)):
        rightShift += maxDist
        add_absolute(ordered[i])
    return minCost


def brute_independent(positions, maxDist):
    ordered = sorted(positions)
    if len(ordered) == 1:
        return 0
    for budget in range(ordered[-1] + 1):
        reach = None
        for value in ordered:
            low = max(0, value - budget)
            high = value + budget
            if reach is None:
                reach = set(range(low, high + 1))
            else:
                nxt = set()
                for prior in reach:
                    for spot in range(max(low, prior), min(high, prior + maxDist) + 1):
                        nxt.add(spot)
                reach = nxt
            if not reach:
                break
        if reach:
            return budget
    return ordered[-1]


def brute_sequential(positions, maxDist):
    ordered = sorted(positions)
    if len(ordered) == 1:
        return 0
    top = ordered[-1]
    infinity = 10 ** 9
    previous = [abs(spot - ordered[0]) for spot in range(top + 1)]
    for value in ordered[1:]:
        current = [infinity] * (top + 1)
        for spot in range(top + 1):
            best = min(previous[max(0, spot - maxDist):spot + 1])
            current[spot] = best + abs(spot - value)
        previous = current
    return min(previous)


def oracle(text):
    tokens = text.split()
    cursor = 0
    caseCount = int(tokens[cursor])
    cursor += 1
    lines = []
    for _ in range(caseCount):
        agentCount = int(tokens[cursor])
        maxDist = int(tokens[cursor + 1])
        cursor += 2
        positions = [int(tokens[cursor + i]) for i in range(agentCount)]
        cursor += agentCount
        lines.append(f"{independent_answer(positions, maxDist)} "
                     f"{sequential_answer(positions, maxDist)}")
    return "\n".join(lines) + "\n"


assert independent_answer([10, 20, 30, 35], 3) == 8
assert sequential_answer([10, 20, 30, 35], 3) == 23
assert independent_answer([0, 1000], 1) == 500
assert sequential_answer([0, 1000], 1) == 999

for seed in range(40):
    rng = random.Random(seed)
    size = rng.randint(1, 5)
    dist = rng.randint(1, 5)
    points = [rng.randint(0, 12) for _ in range(size)]
    assert independent_answer(points, dist) == brute_independent(points, dist)
    assert sequential_answer(points, dist) == brute_sequential(points, dist)


def case_block(cases, one_per_line=False):
    lines = [str(len(cases))]
    for agentCount, maxDist, positions in cases:
        lines.append(f"{agentCount} {maxDist}")
        if one_per_line:
            lines.extend(str(value) for value in positions)
        else:
            lines.append(" ".join(str(value) for value in positions))
    return "\n".join(lines) + "\n"


def shuffled(rng, values):
    result = list(values)
    rng.shuffle(result)
    return result


def random_block(rng, count):
    cases = []
    for _ in range(count):
        style = rng.random()
        if style < 0.5:
            agentCount = rng.randint(1, 20)
        elif style < 0.8:
            agentCount = rng.randint(40, 100)
        else:
            agentCount = rng.choice([1, 2, 3, 99, 100])
        maxDist = rng.randint(1, 100)
        positions = [rng.randint(0, 1000) for _ in range(agentCount)]
        shape = rng.random()
        if shape < 0.45:
            positions = shuffled(rng, positions)
        elif shape < 0.7:
            positions.sort()
        elif shape < 0.85:
            positions = sorted(positions, reverse=True)
        else:
            base = rng.choice([0, 500, 1000])
            positions = [min(1000, max(0, base + rng.randint(-8, 8)))
                         for _ in range(agentCount)]
            positions = shuffled(rng, positions)
        cases.append((agentCount, maxDist, positions))
    return case_block(cases)


def exhaustive_blocks():
    cases = []
    for agentCount in (1, 2, 3):
        for maxDist in (1, 2, 3):
            for values in itertools.product(range(4), repeat=agentCount):
                cases.append((agentCount, maxDist, list(values)))
    for start in range(0, len(cases), 20):
        yield f"e{start // 20:02d}", case_block(cases[start:start + 20])


SAMPLE = """2
4 3
10 20 30 35
5 3
1 2 3 4 30
"""

suite = Suite("UFAST", oracle, ROOT)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    case_block([
        (1, 1, [0]),
        (1, 100, [1000]),
        (1, 50, [500]),
        (2, 1, [0, 0]),
        (2, 1, [0, 1]),
        (2, 1, [0, 2]),
        (2, 100, [0, 1000]),
        (3, 1, [5, 5, 5]),
    ]),
    case_block([
        (2, 2, [1000, 0]),
        (3, 1, [0, 1, 2]),
        (3, 1, [2, 1, 0]),
        (4, 1, [10, 10, 10, 10]),
        (2, 99, [0, 1000]),
        (5, 1, [0, 1000, 0, 1000, 0]),
    ]),
])

suite.add_many("03_boundary", [
    case_block([
        (100, 1, [0] * 100),
        (100, 1, [1000] * 100),
        (100, 100, [0] * 100),
        (100, 100, [1000] * 100),
        (1, 1, [0]),
        (1, 100, [1000]),
    ]),
    case_block([
        (2, 1, [0, 1000]),
        (2, 100, [0, 1000]),
        (100, 1, [i * 10 for i in range(100)]),
        (100, 100, [0, 1000] * 50),
        (100, 1, [0] * 99 + [1000]),
        (100, 100, [0] * 99 + [1000]),
    ]),
])

suite.add_many("04_structured", [
    case_block([
        (5, 3, [1, 2, 3, 4, 30]),
        (5, 3, [30, 4, 3, 2, 1]),
        (5, 3, [7, 7, 7, 7, 7]),
        (6, 2, [0, 100, 200, 300, 400, 500]),
        (8, 5, [0, 10, 20, 30, 40, 50, 60, 70]),
        (10, 7, [0, 1000, 1, 999, 2, 998, 3, 997, 4, 996]),
        (10, 1, [500, 499, 501, 498, 502, 497, 503, 496, 504, 495]),
    ]),
    case_block([
        (10, 4, [5, 5, 5, 20, 20, 20, 35, 35, 35, 35]),
        (10, 3, [0, 0, 0, 0, 0, 1000, 1000, 1000, 1000, 1000]),
        (12, 1, [0, 0, 100, 100, 200, 200, 300, 300, 400, 400, 500, 500]),
        (9, 2, [1000, 0, 500, 250, 750, 125, 875, 375, 625]),
        (15, 10, [0] * 5 + [500] * 5 + [1000] * 5),
    ]),
])

suite.add_many("05_adversarial", [
    case_block([
        (4, 3, [35, 30, 20, 10]),
        (5, 3, [30, 4, 3, 2, 1]),
        (2, 3, [35, 10]),
        (100, 1, list(range(1000, 0, -10))),
        (100, 1, shuffled(random.Random(5), range(0, 1000, 10))),
        (100, 100, shuffled(random.Random(6), [i * 10 for i in range(100)])),
    ]),
    case_block([
        (100, 1, [0] * 50 + [1000] * 50),
        (100, 1, [1000] * 50 + [0] * 50),
        (100, 100, [0, 1000] * 50),
        (100, 100, [1000, 0] * 50),
        (100, 1, [1000 - i for i in range(100)]),
        (100, 100, [i % 2 * 1000 for i in range(100)]),
    ]),
])

for seed in range(16):
    rng = random.Random(9000 + seed)
    for chunk in range(3):
        suite.add("06_random", f"s{seed:02d}{chr(97 + chunk)}",
                  random_block(rng, 20), seed=seed)

suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "legal_max", case_block([
    (100, 100, [1000] * 100)
    for _ in range(20)
]))

suite.add("09_max_output", "legal_max", case_block([
    (100, 1, [0] * 50 + [1000] * 50)
    for _ in range(20)
]))

suite.add_many("10_format", [
    case_block([(4, 3, [10, 20, 30, 35]), (5, 3, [1, 2, 3, 4, 30])],
               one_per_line=True),
    "2\r\n\r\n4   3\r\n10 20 30 35  \r\n\r\n5 3\r\n1 2 3 4 30\r\n\r\n",
    "2\n4 3\n   10   20 30    35\n5 3\n1 2 3 4 30   \n",
    case_block([(4, 3, [10, 20, 30, 35]), (5, 3, [1, 2, 3, 4, 30])],
               one_per_line=True).replace("\n", "\r\n"),
])

suite.add_many("11_state", [
    case_block([(5, 3, [1, 2, 3, 4, 30])] * 20),
    case_block([(1, 1, [0]), (100, 1, [1000] * 100), (2, 1, [0, 1000])] * 6
               + [(4, 3, [35, 30, 20, 10])] * 2),
    case_block([(5, 3, [30, 4, 3, 2, 1]), (5, 3, [1, 2, 3, 4, 30]),
                (100, 100, [0, 1000] * 50), (2, 100, [0, 1000])] * 5),
])

suite.add_many("12_numeric", [
    case_block([
        (100, 1, [0] * 50 + [1000] * 50),
        (100, 1, [1000] * 50 + [0] * 50),
        (100, 100, [0] * 50 + [1000] * 50),
        (100, 100, [1000] * 50 + [0] * 50),
        (100, 1, [0] * 99 + [1000]),
        (100, 1, [1000] * 99 + [0]),
    ]),
    case_block([
        (2, 1, [0, 1000]),
        (2, 100, [0, 1000]),
        (3, 1, [0, 1000, 0]),
        (100, 1, list(range(100))),
        (100, 100, [1000] * 100),
        (100, 1, [0] * 100),
    ]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
