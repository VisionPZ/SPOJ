#!/usr/bin/env python3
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

SAMPLE = "3\n1033 8179\n1373 8017\n1033 1033\n"


def primes_below(limit):
    flags = [True] * limit
    flags[0] = flags[1] = False
    for value in range(2, int(limit ** 0.5) + 1):
        if flags[value]:
            flags[value * value::value] = [False] * len(range(value * value, limit, value))
    return [value for value in range(1000, limit) if flags[value]]


PRIMES = primes_below(10000)
PRIME_SET = set(PRIMES)


def distance_by_layers(start, goal):
    if start == goal:
        return 0
    seen = {start}
    frontier = [start]
    depth = 0
    while frontier:
        depth += 1
        following = []
        for current in frontier:
            text = str(current)
            for position in range(4):
                for digit in '0123456789':
                    if digit == text[position]:
                        continue
                    if position == 0 and digit == '0':
                        continue
                    candidate = int(text[:position] + digit + text[position + 1:])
                    if candidate in seen or candidate not in PRIME_SET:
                        continue
                    if candidate == goal:
                        return depth
                    seen.add(candidate)
                    following.append(candidate)
        frontier = following
    return -1


def depth_limited(start, goal, limit):
    if start == goal:
        return 0
    if limit == 0:
        return -1
    text = str(start)
    for position in range(4):
        for digit in '0123456789':
            if digit == text[position] or (position == 0 and digit == '0'):
                continue
            candidate = int(text[:position] + digit + text[position + 1:])
            if candidate not in PRIME_SET:
                continue
            found = depth_limited(candidate, goal, limit - 1)
            if found >= 0:
                return found + 1
    return -1


def oracle(text):
    tokens = text.split()
    lines = []
    for index in range(1, 2 * int(tokens[0]) + 1, 2):
        start, goal = int(tokens[index]), int(tokens[index + 1])
        steps = distance_by_layers(start, goal)
        lines.append("Impossible" if steps < 0 else str(steps))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "6\n7\n0\n"

generator = random.Random(77)
checked = 0
for trial in range(40):
    start = generator.choice(PRIMES)
    goal = generator.choice(PRIMES)
    exact = distance_by_layers(start, goal)
    if 0 <= exact <= 6:
        assert depth_limited(start, goal, exact) == exact
        checked += 1


def document(pairs):
    return f"{len(pairs)}\n" + "".join(f"{start} {goal}\n" for start, goal in pairs)


generator = random.Random(20261210)
MAX_PAIRS = [(generator.choice(PRIMES), generator.choice(PRIMES)) for _ in range(100)]
MAX_INPUT = document(MAX_PAIRS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(1009, PRIMES[-1])] * 100)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("PPATH", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1033, 1033)]),
    document([(1033, 1033), (1033, 1033)]),
    document([(1009, 1013)]),
    document([(1009, 9973)]),
])
suite.add_many("03_boundary", [
    document([(9973, 1009)]),
    document([(1009, 1009)]),
])
suite.add_many("04_structured", [
    document([(1009 + 2 * index, 1009 + 2 * index) for index in range(10)]),
    document([(1033, 8179), (8179, 1033)]),
])
suite.add_many("05_adversarial", [
    document([(1009, 9973), (9973, 1009), (1009, 9973)]),
    document([(9001, 1009), (9001, 9007)]),
])
suite.random_cases(lambda rng, count: document(
    [(rng.choice(PRIMES), rng.choice(PRIMES)) for _ in range(4)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    chosen = PRIMES[:12]
    pairs = [(first, second) for first in chosen for second in chosen]
    for start in range(0, len(pairs), 8):
        yield f"g{start:03d}", document(pairs[start:start + 8])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_queries", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 1009  1013 \n",
    "1\r\n1009 1013\r\n",
    "1\n1013 1009",
])
suite.add_many("11_state", [
    document([(1009, 1013)] * 3),
    document([(1009, 1013), (1013, 1009), (1009, 1013)]),
])
suite.add("12_numeric", "four_digit_edges", document([(1009, 9973), (9973, 1009)]))
suite.add("13_long_run", "many_queries", document(MAX_PAIRS * 2))
suite.add("14_extreme", "combined_maxima", document([(1009, 9973), (9973, 1009)] * 50))
suite.add("15_envelope", "no_final_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add("15_envelope", "tabs", "1\n1009\t1013\n")
suite.skip("16_recursion", "the breadth-first search uses an explicit queue")
suite.skip("17_memory", "a ten-thousand entry distance array")
suite.skip("18_precision", "the answer is an exact edge count")
suite.skip("19_collision", "the visited table is indexed by the prime itself")
suite.skip("20_heuristic_trap", "breadth-first search is exact, with no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
