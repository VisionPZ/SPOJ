#!/usr/bin/env python3
import random
import sys
from array import array
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MODULUS = 10 ** 9
DIRECT_LIMIT = 2000000
MAX_INDEX = 10 ** 18
MAX_TESTS = 10000

direct_cache = None
direct_reach = 0
subtree_memo = {}


def direct_prefix(limit):
    global direct_cache, direct_reach
    if direct_cache is not None and direct_reach >= limit:
        return direct_cache
    reach = max(limit, 2)
    values = array("q", bytes(8 * (reach + 1)))
    values[1] = 1
    values[2] = 1
    for index in range(3, reach + 1):
        previous = values[index - 1]
        values[index] = values[previous] + values[index - previous]
    prefix = array("q", bytes(8 * (reach + 1)))
    running = 0
    for index in range(1, reach + 1):
        running = (running + values[index]) % MODULUS
        prefix[index] = running
    direct_cache = prefix
    direct_reach = reach
    return prefix


def complete_subtree(depth, degree, last):
    if depth < 0:
        return [], []
    if depth == 0:
        return [1], [0]
    key = (depth, degree, last)
    cached = subtree_memo.get(key)
    if cached is not None:
        return cached
    counts = []
    parents = []
    for child in range(1, degree + 1):
        child_last = child == degree and last
        child_degree = child + (1 if child_last else 0)
        child_counts, child_parents = complete_subtree(depth - 1, child_degree, child_last)
        if not child_counts:
            continue
        if not counts:
            counts = child_counts[:]
            parents = child_parents[:]
            continue
        top = len(counts) - 1
        for level in range(top):
            parents[level] = (parents[level] + child_parents[level] +
                              (child_counts[level] % MODULUS) *
                              (counts[level + 1] % MODULUS)) % MODULUS
            counts[level] += child_counts[level]
        counts[top] += child_counts[-1]
    if counts:
        parents[-1] = counts[-1] % MODULUS
    parents.append(0)
    counts.append(1)
    subtree_memo[key] = (counts, parents)
    return counts, parents


def partial_subtree(depth, degree, remaining_nodes, last, max_depth):
    counts = []
    parents = []
    remaining = remaining_nodes
    for child in range(1, degree + 1):
        child_last = child == degree and last
        child_degree = child + (1 if child_last else 0)
        if remaining == 0:
            full_counts, full_parents = complete_subtree(max_depth - 1 - depth, child_degree, child_last)
            child_counts = [0] + full_counts
            child_parents = [0] + full_parents
        else:
            full_counts, full_parents = complete_subtree(max_depth - depth, child_degree, child_last)
            if full_counts and full_counts[0] <= remaining:
                remaining -= full_counts[0]
                child_counts, child_parents = full_counts, full_parents
            else:
                child_counts, child_parents = partial_subtree(depth + 1, child_degree, remaining,
                                                              child_last, max_depth)
                remaining = 0
        if not child_counts:
            continue
        if not counts:
            counts = child_counts[:]
            parents = child_parents[:]
            continue
        top = len(counts) - 1
        for level in range(top):
            parents[level] = (parents[level] + child_parents[level] +
                              (child_counts[level] % MODULUS) *
                              (counts[level + 1] % MODULUS)) % MODULUS
            counts[level] += child_counts[level]
        counts[top] += child_counts[-1]
    if counts:
        parents[-1] = counts[-1] % MODULUS
    parents.append(0)
    counts.append(1)
    return counts, parents


@lru_cache(maxsize=None)
def tree_sum(target):
    if target <= 2:
        return target
    generation = (target - 1).bit_length()
    half = 1 << (generation - 1)
    counts, parents = partial_subtree(0, 1, target - half, True, generation - 1)
    total = 2
    power = 1
    top = len(counts) - 1
    for level in range(2, len(counts)):
        index = top - level
        total = (total + parents[index] + power * (counts[index] % MODULUS)) % MODULUS
        power = (power * 2) % MODULUS
    return total


def answer(target):
    if target <= DIRECT_LIMIT:
        return direct_prefix(target)[target]
    return tree_sum(target)


def oracle(text):
    tokens = [int(token) for token in text.split()]
    case_count = tokens[0]
    wanted = tokens[1:1 + case_count]
    answers = []
    largest = max(wanted)
    prefix = direct_prefix(min(largest, DIRECT_LIMIT))
    for value in wanted:
        if value <= DIRECT_LIMIT:
            answers.append(str(prefix[value]))
        else:
            answers.append(str(tree_sum(value)))
    return "\n".join(answers) + "\n"


def block(values):
    return str(len(values)) + "\n" + "".join(str(value) + "\n" for value in values)


SAMPLE = """10
1
2
3
4
5
10
100
1000
1000000
1000000000
"""
SAMPLE_OUT = """1
2
4
6
9
32
2818
269446
334706485
137951847
"""

assert oracle(SAMPLE) == SAMPLE_OUT
assert answer(1) == 1
assert answer(2) == 2
assert answer(5) == 9
assert answer(10) == 32
assert answer(100) == 2818
assert answer(1000000) == 334706485
assert answer(10 ** 9) == 137951847
assert answer(10 ** 18) == 538475658
assert answer(10 ** 12) == 555218708

for spot in range(1, 400):
    assert answer(spot) == direct_prefix(400)[spot], spot
checker = random.Random(424242)
for _ in range(300):
    spot = checker.randint(1, 300000)
    assert tree_sum(spot) == direct_prefix(300000)[spot], spot


def masked_random(rng, count):
    values = []
    for _ in range(count):
        shape = rng.random()
        if shape < 0.2:
            values.append(rng.randint(1, 1000))
        elif shape < 0.5:
            values.append(rng.randint(1, 2000000))
        elif shape < 0.8:
            values.append(rng.randint(2000000, 10 ** 12))
        else:
            values.append(rng.randint(10 ** 12, MAX_INDEX))
    return block(values)


def exhaustive_blocks():
    yield "upto200", block(list(range(1, 201)))
    yield "upto1000", block(list(range(201, 1001)))
    yield "pairs", block([left * 7 + right for left in range(1, 9) for right in range(1, 9)])
    yield "triples", block([first * 16 + second * 4 + third
                            for first in range(1, 5) for second in range(1, 5) for third in range(1, 5)])


suite = Suite("HC10000", oracle, ROOT)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    block([1]),
    block([2]),
    block([3]),
    block([1, 2, 3, 4, 5]),
    block([1, 2, 3, 4, 5, 6, 7, 8, 9, 10]),
    block([10, 11, 12]),
    block([2] * 7),
])
suite.add_many("03_boundary", [
    block([1] * 3),
    block([MAX_INDEX]),
    block([MAX_INDEX - 1]),
    block([MAX_INDEX - 2]),
    block([MAX_INDEX - 3]),
    block([10 ** 9]),
    block([10 ** 9 - 1]),
    block([10 ** 9 + 1]),
    block([(1 << 59)]),
    block([(1 << 59) - 1, (1 << 59), (1 << 59) + 1]),
    block([(1 << 40) - 1, (1 << 40), (1 << 40) + 1]),
    block([DIRECT_LIMIT - 1, DIRECT_LIMIT, DIRECT_LIMIT + 1]),
    block([2, MAX_INDEX]),
])
ascending = [1 + index * (MAX_INDEX - 1) // 199 for index in range(200)]
suite.add_many("04_structured", [
    block(ascending),
    block(list(reversed(ascending))),
    block([MAX_INDEX] * 200),
    block([7] * 150),
    block([value for value in ascending[:50] for _ in range(2)]),
    block([1 if index % 2 == 0 else MAX_INDEX for index in range(200)]),
    block(sorted([10 ** 12 + index for index in range(100)] + [10 ** 18 - index for index in range(100)])),
])
suite.add_many("05_adversarial", [
    block([MAX_INDEX] * (MAX_TESTS - 1) + [1]),
    block([MAX_INDEX - 1] * MAX_TESTS),
    block([(1 << 59)] * MAX_TESTS),
    block([(1 << 59) + 1] * MAX_TESTS),
    block([MAX_INDEX if index % 2 == 0 else MAX_INDEX - 1 for index in range(MAX_TESTS)]),
])
suite.random_cases(masked_random, seeds=16, per_seed=60)
suite.exhaustive_cases(exhaustive_blocks)
suite.add_many("08_max_input", [
    block([MAX_INDEX] * MAX_TESTS),
])
max_output_values = [MAX_INDEX - index for index in range(64)]
suite.add_many("09_max_output", [
    block([max_output_values[index % 64] for index in range(MAX_TESTS)]),
])
suite.add_many("10_format", [
    "5\r\n1\r\n2\r\n10\r\n1000\r\n1000000000\r\n",
    "5\n1\n2\n10\n1000\n1000000000",
    "  5 \n\n1\n\n2\n\n10\n\n1000\n\n1000000000\n\n",
    "5\t1\t2\t10\t1000\t1000000000\n",
    "6\n1\n1\n1\n1\n1\n1\n",
])
suite.add_many("11_state", [
    block([MAX_INDEX] * 120),
    block([1, 2, 3] * 40),
    block([5, MAX_INDEX] * 60),
    block([MAX_INDEX, 1] * 60),
    block([1000000000, 1, 1000000000] * 40),
])
suite.add_many("12_numeric", [
    block([MAX_INDEX, MAX_INDEX - 1, MAX_INDEX - 2]),
    block([999999999999999999, 1000000000, 999999999]),
    block([10 ** 18 - index * 999999937 for index in range(50)]),
    block([10 ** 9 * (index + 1) for index in range(20)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
