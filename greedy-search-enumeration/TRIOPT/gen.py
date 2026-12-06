#!/usr/bin/env python3
import itertools
import math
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

MAX_S = 1000000
NAMES = ("sin", "cos")


def pair_amplitude(second, third, remaining):
    if second == 0 and third == 0:
        return 2.0 * abs(math.sin(remaining / 2.0))
    if second == 1 and third == 1:
        return 2.0 * abs(math.cos(remaining / 2.0))
    return math.sqrt(2.0 + 2.0 * math.sin(remaining))


def brute(first, second, third, mode, total):
    best = -1e100 if mode == 0 else 1e100
    functions = (math.sin, math.cos)
    for x in range(1, total - 1):
        for y in range(1, total - x):
            z = total - x - y
            if z < 1:
                continue
            value = functions[first](x) + functions[second](y) + functions[third](z)
            if mode == 0:
                if value > best:
                    best = value
            else:
                if value < best:
                    best = value
    return best


def heuristic(first, second, third, mode, total):
    functions = (math.sin, math.cos)
    first_values = [0.0] * (total + 1)
    second_values = [0.0] * (total + 1)
    third_values = [0.0] * (total + 1)
    for index in range(1, total + 1):
        first_values[index] = functions[first](index)
        second_values[index] = functions[second](index)
        third_values[index] = functions[third](index)
    sign = 1.0 if mode == 0 else -1.0
    candidates = []
    for x in range(1, total - 1):
        remaining = total - x
        score = first_values[x] + sign * pair_amplitude(second, third, remaining)
        position = len(candidates)
        for index, (old_score, old_x) in enumerate(candidates):
            if (sign > 0 and score > old_score) or (sign < 0 and score < old_score):
                position = index
                break
        if position < 20:
            candidates.insert(position, (score, x))
            if len(candidates) > 20:
                candidates.pop()
    best = -1e100 if mode == 0 else 1e100
    for _, x in candidates:
        remaining = total - x
        for y in range(1, remaining):
            z = remaining - y
            value = first_values[x] + second_values[y] + third_values[z]
            if mode == 0:
                if value > best:
                    best = value
            else:
                if value < best:
                    best = value
    return best


@lru_cache(maxsize=None)
def solve_case(first, second, third, mode, total):
    return brute(first, second, third, mode, total) if total <= 300 else heuristic(first, second, third, mode, total)


def oracle(text):
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    case_count = int(lines[0])
    cursor = 1
    answers = []
    for _ in range(case_count):
        first = 0 if lines[cursor] == "sin" else 1
        second = 0 if lines[cursor + 1] == "sin" else 1
        third = 0 if lines[cursor + 2] == "sin" else 1
        mode = 0 if lines[cursor + 3] == "max" else 1
        total = int(lines[cursor + 4])
        cursor += 5
        value = solve_case(first, second, third, mode, total)
        answers.append(f"{value:.10f}")
    return "\n".join(answers) + "\n"


def document(cases):
    lines = [str(len(cases))]
    for first, second, third, mode, total in cases:
        lines.append(NAMES[first])
        lines.append(NAMES[second])
        lines.append(NAMES[third])
        lines.append("max" if mode == 0 else "min")
        lines.append(str(total))
    return "\n".join(lines) + "\n"


def random_cases(rng, count, low, high):
    cases = []
    for _ in range(count):
        cases.append((rng.randrange(2), rng.randrange(2), rng.randrange(2), rng.randrange(2), rng.randint(low, high)))
    return cases


assert oracle(document([(0, 1, 0, 0, 10)])) == "2.7787651403\n"
assert oracle(document([(0, 0, 0, 0, 3)])) == "2.5244129544\n"
assert oracle(document([(1, 1, 1, 1, 3)])) == "1.6209069176\n"
assert oracle(document([(0, 0, 0, 0, 10)])) == "2.6723002162\n"

suite = Suite("TRIOPT", oracle, ROOT)
suite.sample(document([(0, 1, 0, 0, 10)]))
suite.add_many("02_tiny", [
    document([(0, 0, 0, 0, 3)]),
    document([(0, 0, 0, 1, 3)]),
    document([(1, 1, 1, 0, 3)]),
    document([(1, 1, 1, 1, 3)]),
    document([(0, 1, 0, 0, 4)]),
])
suite.add_many("03_boundary", [
    document([(0, 0, 0, 0, 300)]),
    document([(1, 1, 1, 1, 300)]),
    document([(0, 1, 1, 0, 301)]),
    document([(0, 1, 1, 1, 301)]),
    document([(0, 0, 0, 0, 999999)]),
])
suite.add_many("04_structured", [
    document([(first, second, third, mode, 20)
              for first in range(2) for second in range(2)
              for third in range(2) for mode in range(2)]),
    document([(0, 0, 0, 0, 60), (1, 1, 1, 0, 60), (0, 1, 0, 0, 60), (1, 0, 1, 0, 60)]),
    document([(0, 0, 0, 1, 60), (1, 1, 1, 1, 60), (0, 1, 0, 1, 60), (1, 0, 1, 1, 60)]),
])
suite.add_many("05_adversarial", [
    document([(0, 0, 0, 0, 1000)] * 65),
    document([(1, 1, 1, 1, 1000)] * 65),
    document([(0, 1, 0, 0, 100000)] * 5),
])
suite.random_cases(lambda rng, count: document(random_cases(rng, max(1, count // 20), 3, 120)), seeds=16, per_seed=200)
suite.exhaustive_cases(lambda: [
    (f"s{total}", document([(first, second, third, mode, total)
                            for first in range(2) for second in range(2)
                            for third in range(2) for mode in range(2)]))
    for total in range(3, 9)
])
suite.add("08_max_input", "cases", document([(0, 0, 0, 0, MAX_S)] * 65))
suite.add("09_max_output", "cases", document(random_cases(random.Random(9), 65, 3, 20)))
suite.add_many("10_format", [
    document([(0, 1, 0, 0, 10)]).replace("\n", "\r\n"),
    "3\nsin\ncos\nsin\nmax\n10\ncos\ncos\ncos\nmin\n20\nsin\nsin\nsin\nmax\n15\n",
])
suite.add_many("11_state", [
    document([(0, 1, 0, 0, 10), (1, 1, 1, 1, 20), (0, 1, 0, 0, 10), (1, 0, 1, 0, 30)] * 10),
    document([(0, 0, 0, 0, 50), (1, 1, 1, 1, 50)] * 20),
])
suite.add_many("12_numeric", [
    document([(0, 0, 0, 0, 999997)]),
    document([(1, 1, 1, 1, 999996)]),
    document([(0, 1, 1, 0, 3), (1, 0, 0, 1, 3)]),
])

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
