#!/usr/bin/env python3
import math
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

MAX_UPPER = 120999999
MAX_TOGETHER = 1222222
BRUTE_LIMIT = 1200
STREAM_LIMIT = 4000000

BRUTE_STATE = {"limit": 0, "triples": []}
TREE_STATE = {"limit": 0, "primitives": [], "hypotenuses": []}


def parse_queries(text):
    tokens = text.split()
    count = int(tokens[0])
    pairs = []
    index = 1
    for _ in range(count):
        pairs.append((int(tokens[index]), int(tokens[index + 1])))
        index += 2
    return pairs


def query_text(pairs):
    lines = [str(len(pairs))]
    for lower, upper in pairs:
        lines.append(f"{lower} {upper}")
    return "\n".join(lines) + "\n"


def brute_triples(limit):
    if BRUTE_STATE["limit"] >= limit:
        return BRUTE_STATE["triples"]
    triples = []
    top = int(limit / math.sqrt(2)) + 2
    for small in range(3, top + 1):
        for large in range(small + 1, limit + 1):
            square = small * small + large * large
            if square > limit * limit:
                break
            hyp = math.isqrt(square)
            if hyp * hyp == square:
                triples.append((small, hyp))
    BRUTE_STATE["limit"] = limit
    BRUTE_STATE["triples"] = triples
    return triples


def brute_answers(pairs):
    limit = max(upper for _, upper in pairs)
    triples = brute_triples(limit)
    answers = []
    for lower, upper in pairs:
        answers.append(sum(1 for small, hyp in triples if small >= lower and hyp <= upper))
    return answers


def tree_primitives(limit):
    if TREE_STATE["limit"] >= limit:
        return TREE_STATE["primitives"], TREE_STATE["hypotenuses"]
    primitives = []
    stack = [(3, 4, 5)]
    while stack:
        leg_one, leg_two, hyp = stack.pop()
        if hyp > limit:
            continue
        primitives.append((leg_one if leg_one < leg_two else leg_two, hyp))
        child = (leg_one - 2 * leg_two + 2 * hyp,
                 2 * leg_one - leg_two + 2 * hyp,
                 2 * leg_one - 2 * leg_two + 3 * hyp)
        if child[2] <= limit:
            stack.append(child)
        child = (leg_one + 2 * leg_two + 2 * hyp,
                 2 * leg_one + leg_two + 2 * hyp,
                 2 * leg_one + 2 * leg_two + 3 * hyp)
        if child[2] <= limit:
            stack.append(child)
        child = (-leg_one + 2 * leg_two + 2 * hyp,
                 -2 * leg_one + leg_two + 2 * hyp,
                 -2 * leg_one + 2 * leg_two + 3 * hyp)
        if child[2] <= limit:
            stack.append(child)
    primitives.sort(key=lambda item: item[1])
    TREE_STATE["limit"] = limit
    TREE_STATE["primitives"] = primitives
    TREE_STATE["hypotenuses"] = [hyp for _, hyp in primitives]
    return TREE_STATE["primitives"], TREE_STATE["hypotenuses"]


def free_answers(hypotenuses, upper):
    total = 0
    root = math.isqrt(upper)
    position = 0
    length = len(hypotenuses)
    while position < length and hypotenuses[position] <= root:
        total += upper // hypotenuses[position]
        position += 1
    block = 1
    while block <= upper // (root + 1):
        low = upper // (block + 1) + 1
        high = upper // block
        if low <= root:
            low = root + 1
        if high > upper:
            high = upper
        if high >= low:
            total += block * (bisect_right(hypotenuses, high)
                              - bisect_left(hypotenuses, low))
        block += 1
    return total


def tree_answers(pairs):
    limit = max(upper for _, upper in pairs)
    primitives, hypotenuses = tree_primitives(limit)
    answers = []
    for lower, upper in pairs:
        if 2 * lower * lower > upper * upper:
            answers.append(0)
            continue
        if lower == 1:
            answers.append(free_answers(hypotenuses, upper))
            continue
        total = 0
        for small, hyp in primitives:
            if hyp > upper:
                break
            first = (lower - 1) // small + 1
            last = upper // hyp
            if last >= first:
                total += last - first + 1
        answers.append(total)
    return answers


def stream_total(limit):
    total = 0
    stack = [(3, 4, 5)]
    while stack:
        leg_one, leg_two, hyp = stack.pop()
        if hyp > limit:
            continue
        total += limit // hyp
        child = (leg_one - 2 * leg_two + 2 * hyp,
                 2 * leg_one - leg_two + 2 * hyp,
                 2 * leg_one - 2 * leg_two + 3 * hyp)
        if child[2] <= limit:
            stack.append(child)
        child = (leg_one + 2 * leg_two + 2 * hyp,
                 2 * leg_one + leg_two + 2 * hyp,
                 2 * leg_one + 2 * leg_two + 3 * hyp)
        if child[2] <= limit:
            stack.append(child)
        child = (-leg_one + 2 * leg_two + 2 * hyp,
                 -2 * leg_one + leg_two + 2 * hyp,
                 -2 * leg_one + 2 * leg_two + 3 * hyp)
        if child[2] <= limit:
            stack.append(child)
    return total


def stream_answers(pairs):
    cache = {}
    answers = []
    for lower, upper in pairs:
        if 2 * lower * lower > upper * upper:
            answers.append(0)
            continue
        if lower != 1:
            raise ValueError("huge inputs must use N = 1")
        if upper not in cache:
            cache[upper] = stream_total(upper)
        answers.append(cache[upper])
    return answers


def oracle(text):
    pairs = parse_queries(text)
    limit = max(upper for _, upper in pairs)
    if limit <= BRUTE_LIMIT:
        values = brute_answers(pairs)
    elif limit > STREAM_LIMIT:
        values = stream_answers(pairs)
    else:
        values = tree_answers(pairs)
    return "".join(f"{value}\n" for value in values)


assert brute_answers([(1, 5)]) == [1]
assert brute_answers([(4, 10)]) == [1]
assert brute_answers([(10, 100)]) == [45]
assert brute_answers([(1, 100)]) == [52]
assert tree_answers([(1, 100)]) == [52]
assert tree_answers([(10, 100)]) == [45]
assert tree_answers([(1, 1000)]) == [881]
assert tree_answers([(1, 1200)]) == brute_answers([(1, 1200)])
assert free_answers(TREE_STATE["hypotenuses"], 100) == 52

suite = Suite("PYTRIP2", oracle, ROOT)
suite.sample("3\n1 5\n4 10\n10 100\n")

suite.add_many("02_tiny", [
    query_text([(1, 2)]),
    query_text([(1, 3)]),
    query_text([(1, 4)]),
    query_text([(1, 5)]),
    query_text([(2, 3)]),
    query_text([(4, 5)]),
    query_text([(1, 6), (2, 6), (3, 5)]),
    query_text([(5, 6)]),
])

suite.add_many("03_boundary", [
    query_text([(120999998, 120999999)]),
    query_text([(1222221, 1222222)]),
    query_text([(1, 12), (12, 13), (13, 24), (24, 25)]),
    query_text([(3, 5), (4, 5), (5, 6)]),
    query_text([(1, 1222222)]),
    query_text([(1, 1222222), (2, 1222222)] * 49),
])

suite.add_many("04_structured", [
    query_text([(1, 100 * step) for step in range(1, 21)]),
    query_text([(7, 700)] * 20),
    query_text([(1, 1100 - 50 * step) for step in range(20)]),
    query_text([(1, 1000 + step) for step in range(20)]),
    query_text([(1, 900), (899, 900)] * 10),
    query_text([(1, 120), (60, 120), (119, 120), (120, 121), (1, 120)]),
])

suite.add("05_adversarial", "single_max", query_text([(1, MAX_UPPER)]))
suite.add("05_adversarial", "full_product", query_text([(1, MAX_TOGETHER)] * 99))

def random_block(rng, count):
    cap = 60 if rng.random() < 0.4 else BRUTE_LIMIT
    pairs = []
    for _ in range(count):
        upper = rng.randint(5, cap)
        lower = rng.randint(1, upper - 1)
        pairs.append((lower, upper))
    return query_text(pairs)


suite.random_cases(random_block, seeds=16, per_seed=50)


def exhaustive_cases():
    pairs = [(lower, upper) for upper in range(2, 41) for lower in range(1, upper)]
    for start in range(0, len(pairs), 99):
        yield f"e{start:04d}", query_text(pairs[start:start + 99])


suite.exhaustive_cases(exhaustive_cases)

suite.add("08_max_input", "lines", query_text([(1222221, 1222222)] * 99))
suite.add("09_max_output", "widest",
          query_text([(1, MAX_TOGETHER - index) for index in range(99)]))

suite.add_many("10_format", [
    "3\r\n1 5\r\n4 10\r\n10 100\r\n",
    "3\n1  5\n4\t10\n10    100\n",
    "2\n1 5\n4 10\n\n",
    "2 \n 1 5 \n 4 10 \n",
    "1\n1 100",
])

suite.add_many("11_state", [
    query_text([(1, 100)] * 40),
    query_text([(1, 5)] * 20 + [(10, 100)] * 20),
    query_text([(1, 5000)] * 50 + [(1, 5001)] * 49),
    query_text([(3, 5), (1, 100), (3, 5), (1, 100)] * 10),
])

suite.add_many("12_numeric", [
    query_text([(1, 5000000)]),
    query_text([(70710, 99999), (70711, 100000), (1, 100000)]),
    query_text([(1, MAX_TOGETHER - 7 * index) for index in range(99)]),
    query_text([(999999, 1000000), (500000, 1000000), (1, 1000000)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
