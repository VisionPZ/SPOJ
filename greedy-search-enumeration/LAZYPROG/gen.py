#!/usr/bin/env python3
import heapq
import random
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent

SAMPLE_INPUT = """1
2
20 50 100
10 100 50
"""
SAMPLE_OUTPUT = "5.00\n"


def greedy_cost(contracts):
    jobs = sorted(contracts, key=lambda job: job[2])
    active = []
    elapsed = 0
    cost = Fraction(0)
    for speed, duration, deadline in jobs:
        elapsed += duration
        heapq.heappush(active, (-speed, duration))
        while elapsed > deadline:
            negative_speed, remaining = active[0]
            fastest = -negative_speed
            reduced = min(remaining, elapsed - deadline)
            cost += Fraction(reduced, fastest)
            elapsed -= reduced
            remaining -= reduced
            if remaining == 0:
                heapq.heappop(active)
            else:
                active[0] = (negative_speed, remaining)
    return cost


def brute_cost(contracts):
    from itertools import permutations
    best = None
    for order in permutations(range(len(contracts))):
        active = []
        elapsed = 0
        cost = Fraction(0)
        for index in order:
            speed, duration, deadline = contracts[index]
            elapsed += duration
            heapq.heappush(active, (-speed, (speed, duration)))
            while elapsed > deadline:
                negative_speed, (fastest, remaining) = active[0]
                reduced = min(remaining, elapsed - deadline)
                cost += Fraction(reduced, fastest)
                elapsed -= reduced
                remaining -= reduced
                if remaining == 0:
                    heapq.heappop(active)
                else:
                    active[0] = (negative_speed, (fastest, remaining))
        if best is None or cost < best:
            best = cost
    return best


def oracle(text):
    tokens = list(map(int, text.split()))
    cursor = 0
    case_count = tokens[cursor]
    cursor += 1
    answers = []
    for _ in range(case_count):
        count = tokens[cursor]
        cursor += 1
        contracts = []
        for _ in range(count):
            contracts.append((tokens[cursor], tokens[cursor + 1], tokens[cursor + 2]))
            cursor += 3
        cost = greedy_cost(contracts)
        answers.append(f"{float(cost):.2f}")
    return "\n".join(answers) + "\n"


assert oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT
assert greedy_cost([(6, 26, 20), (3, 17, 30)]) == Fraction(13, 6)
assert f"{float(greedy_cost([(6, 26, 20), (3, 17, 30)])):.2f}" == "2.17"
check_rng = random.Random(31337)
for _ in range(40):
    small = [(check_rng.randint(1, 12), check_rng.randint(1, 20),
              check_rng.randint(1, 35)) for _ in range(5)]
    assert greedy_cost(small) == brute_cost(small)


def write(name, cases):
    input_text = str(len(cases)) + "\n"
    for contracts in cases:
        input_text += str(len(contracts)) + "\n"
        input_text += "".join(f"{speed} {duration} {deadline}\n"
                              for speed, duration, deadline in contracts)
    (ROOT / "in" / (name + ".txt")).write_text(input_text)
    (ROOT / "out" / (name + ".out")).write_text(oracle(input_text))


def random_case(count, rng):
    return [(rng.randint(1, 10000), rng.randint(1, 10000),
             rng.randint(1, 1000000000)) for _ in range(count)]


def safe_case(count, rng):
    while True:
        case = random_case(count, rng)
        scaled = greedy_cost(case) * 100
        if scaled.denominator != 2:
            return case


(ROOT / "in").mkdir(exist_ok=True)
(ROOT / "out").mkdir(exist_ok=True)
(ROOT / "in" / "1_sample.txt").write_text(SAMPLE_INPUT)
(ROOT / "out" / "1_sample.out").write_text(SAMPLE_OUTPUT)

write("2_edges", [
    [(1, 1, 1)],
    [(1, 10000, 1)],
    [(10000, 1, 1000000000)],
    [(1, 10000, 1000000000)],
    [(10000, 10000, 1)],
    [(5, 10, 10), (5, 10, 10), (5, 10, 10)],
    [(7, 3, 1), (1, 9, 2), (3, 4, 3), (2, 8, 4)],
])

rng = random.Random(20261129)
write("3_wide", [safe_case(100000, rng), safe_case(50000, rng)])

write("4_random", [safe_case(rng.randint(1, 2500), rng) for _ in range(20)])

write("5_io", [safe_case(2000, rng) for _ in range(45)])
