#!/usr/bin/env python3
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

SAMPLE = """7 53
5 8 2
2 4 8
6 8 13
1 13 12
4 5 1
3 2 7
3 13 5
"""


def parse(text):
    tokens = text.split()
    if len(tokens) < 2:
        return 0, []
    count = int(tokens[0])
    budget = int(tokens[1])
    items = []
    position = 2
    for _ in range(count):
        if position + 3 > len(tokens):
            break
        items.append((int(tokens[position]), int(tokens[position + 1]),
                      int(tokens[position + 2])))
        position += 3
    return budget, items


def solve(budget, items):
    if budget < 0:
        return 0
    reachable = [-1] * (budget + 1)
    reachable[0] = 10 ** 9
    for kind in range(1, 7):
        choices = [(price, quality) for (item_type, price, quality) in items
                   if item_type == kind]
        updated = [-1] * (budget + 1)
        for cost in range(budget + 1):
            if reachable[cost] < 0:
                continue
            for price, quality in choices:
                if price < 0:
                    continue
                new_cost = cost + price
                if new_cost > budget:
                    continue
                candidate = min(reachable[cost], quality)
                if candidate > updated[new_cost]:
                    updated[new_cost] = candidate
        reachable = updated
    return max(0, max(reachable))


def oracle(text):
    budget, items = parse(text)
    return f"{solve(budget, items)}\n"


def brute(text):
    budget, items = parse(text)
    groups = [[] for _ in range(7)]
    for kind, price, quality in items:
        if 0 <= kind <= 6:
            groups[kind].append((price, quality))
    best = 0
    for combination in itertools.product(*[groups[kind] for kind in range(1, 7)]):
        price = sum(part[0] for part in combination)
        quality = min(part[1] for part in combination)
        if price <= budget and quality > best:
            best = quality
    return best


assert oracle(SAMPLE) == "1\n"
assert brute(SAMPLE) == 1
assert oracle("7 10\n1 2 3\n2 2 4\n3 2 5\n4 2 6\n5 2 7\n") == "0\n"
assert oracle("6 6\n1 1 1\n2 1 2\n3 1 3\n4 1 4\n5 1 5\n6 1 6\n") == "1\n"
assert oracle("6 1000\n1 1 999\n2 1 999\n3 1 999\n4 1 999\n5 1 999\n6 1 999\n") == "999\n"
assert oracle("") == "0\n"
assert oracle("7\n") == "0\n"
assert oracle("7 10\n1 2 3\n") == "0\n"

for trial in range(300):
    generator = random.Random(7100 + trial)
    budget = generator.randint(1, 12)
    count = generator.randint(0, 10)
    items = [(generator.randint(1, 6), generator.randint(1, 6),
              generator.randint(0, 8)) for _ in range(count)]
    text = f"{count} {budget}\n" + "".join(
        f"{kind} {price} {quality}\n" for kind, price, quality in items)
    assert int(oracle(text)) == brute(text), text


def document(items, budget):
    text = f"{len(items)} {budget}\n"
    for kind, price, quality in items:
        text += f"{kind} {price} {quality}\n"
    return text


MAX_INPUT = document([(kind, 999, 999) for kind in (list(range(1, 7)) * 17)[:100]],
                     1000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(kind, 1, 999) for kind in range(1, 7)] + [(1, 1, 1)] * 94,
                      1000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "999\n"
assert len(MAX_INPUT.encode("ascii")) == 1009

suite = Suite("SOLDIER", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)

full = [(kind, 1, 1) for kind in range(1, 7)]

suite.add_many("02_tiny", [
    document(full + [(1, 1, 1)], 6),
    document(full + [(1, 1, 1)], 5),
    document(full[:5] + [(1, 1, 1), (1, 1, 1)], 1000),
    "7 1000\n",
    "7 1000\n1 2 3\n",
])

suite.add_many("03_boundary", [
    document(full + [(6, 1, 1)], 2),
    document([(kind, 999, 999) for kind in range(1, 7)], 1000),
    document([(1, 167, 1), (2, 167, 2), (3, 167, 3), (4, 167, 4),
              (5, 166, 5), (6, 166, 6)], 1000),
    document(full + [(3, 500, 500)], 999),
])

suite.add_many("04_structured", [
    document([(kind, 10 * kind, kind) for kind in range(1, 7)], 200),
    document([(kind, 10 * kind, 7 - kind) for kind in range(1, 7)], 200),
    document([(kind, 5, 5) for kind in range(1, 7)] * 3, 30),
    document([(1, 1, 1), (1, 2, 2), (1, 3, 3), (2, 1, 9), (3, 1, 9),
              (4, 1, 9), (5, 1, 9), (6, 1, 9)], 6),
    document([(kind, 1 if kind % 2 else 9, 9 if kind % 2 else 1)
              for kind in range(1, 7)], 6),
])

suite.add_many("05_adversarial", [
    document([(1, 1, 500)] * 100, 1000),
    document([(kind, 999, 999) for kind in (list(range(1, 7)) * 17)[:100]], 50),
    document(full[:5] + [(1, 1, 999)], 1000),
    document([(kind, 100, 999 - kind) for kind in range(1, 7)], 599),
])

suite.random_cases(lambda rng, _count: document(
    [(rng.randint(1, 6),
      rng.randint(1, max(1, rng.choice([rng.randint(1, 99) * 10,
                                       rng.randint(1, 9) * 100]))),
      rng.randint(1, 999)) for _ in range(rng.randint(7, 100))],
    rng.randint(2, 1000)), seeds=32, per_seed=20)


def exhaustive_blocks():
    for mask in range(64):
        items = [(kind, 1, 1 + ((mask >> (kind - 1)) & 1)) for kind in range(1, 7)]
        yield f"q{mask:03d}", document(items + [(1, 1, 2)], 6)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_items", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_quality_999", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "  7   53 \n 5  8  2 \n2 4 8\n6 8 13\n1 13 12\n4 5 1\n3 2 7\n3 13 5\n",
    "7 53\r\n5 8 2\r\n2 4 8\r\n6 8 13\r\n1 13 12\r\n4 5 1\r\n3 2 7\r\n3 13 5\r\n",
    "7\t53\n5\t8\t2\n2\t4\t8\n6\t8\t13\n1\t13\t12\n4\t5\t1\n3\t2\t7\n3\t13\t5\n",
    "007 053\n05 08 002\n002 004 08\n006 008 013\n001 013 012\n"
    "004 005 001\n003 002 007\n003 013 005\n",
])

state_items = [(1, 13, 12), (2, 4, 8), (3, 2, 7), (4, 5, 1), (5, 8, 2),
               (6, 8, 13), (3, 13, 5)]
suite.add_many("11_state", [
    document(state_items, 53),
    document(list(reversed(state_items)), 53),
])

suite.add_many("12_numeric", [
    document([(kind, 999, 999) for kind in range(1, 7)] + [(1, 1, 999)], 1000),
    document([(kind, 1, 999) for kind in range(1, 7)], 6),
    document([(1, 167, 7), (2, 167, 6), (3, 167, 5), (4, 167, 4),
              (5, 166, 3), (6, 166, 2)], 1000),
])

suite.add_many("13_long_run", [
    document([(kind, 1, kind) for kind in (list(range(1, 7)) * 17)[:100]], 6),
    document([(3, 2, 5)] * 100, 1000),
])

suite.add_many("14_extreme", [
    document([(kind, 1 if kind % 2 else 999, 999)
              for kind in (list(range(1, 7)) * 17)[:100]], 1000),
    document([(kind, 1, 999) for kind in range(1, 7)]
             + [(6, 999, 999)] * 94, 1000),
])

suite.add("15_envelope", "no_final_newline",
          "7 53\n5 8 2\n2 4 8\n6 8 13\n1 13 12\n4 5 1\n3 2 7\n3 13 5", raw=True)
suite.add_many("15_envelope", [
    "7 53\n5 8 2\n2 4 8\n6 8 13\n1 13 12\n4 5 1\n3 2 7\n3 13 5   ",
    "\n\n7 53\n\n5 8 2\n2 4 8\n\n6 8 13\n1 13 12\n4 5 1\n3 2 7\n3 13 5\n",
    "7 53\n5 8 2\n2 4 8\n6 8 13\n1 13 12\n4 5 1\n3 2 7\n3 13 5\n\n",
    "7 53",
])

suite.add_many("20_heuristic_trap", [
    document([(1, 900, 999), (1, 1, 10)] + [(kind, 1, 10) for kind in range(2, 7)],
             10),
    document([(1, 1, 1), (1, 2, 5)] + [(kind, 1, 1) for kind in range(2, 7)], 7),
])

suite.skip("16_recursion", "the input is a flat item list with no recursive structure")
suite.skip("17_memory", "at most one hundred items and a thousand budget slots are tiny")
suite.skip("18_precision", "all arithmetic is exact integer sums far below 32-bit range")
suite.skip("19_collision", "no hashing or keyed lookup appears anywhere in the algorithm")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
