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

LIMIT_X = 2 ** 64
SAMPLE = "5\n15 3\n2147483647 2\n34 3\n231 2\n5 2\n"


def formula(items, cards):
    return items + (items - 1) // (cards - 1)


def simulate(items, cards):
    total = items
    hand = items
    while hand >= cards:
        hand -= cards - 1
        total += 1
    return total


for trial_items in range(2, 60):
    for trial_cards in range(2, trial_items + 1):
        assert formula(trial_items, trial_cards) == simulate(trial_items, trial_cards), (
            trial_items, trial_cards)


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        items = int(tokens[position])
        cards = int(tokens[position + 1])
        position += 2
        lines.append(str(formula(items, cards)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "22\n4294967293\n50\n461\n9\n"


def document(pairs):
    text = f"{len(pairs)}\n"
    for items, cards in pairs:
        text += f"{items} {cards}\n"
    return text


MAX_INPUT = document([(LIMIT_X - index, LIMIT_X - 1 - index) for index in range(99)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(LIMIT_X, 2)] * 99)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("CRAZYSK", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(2, 2)]),
    document([(3, 2)]),
    document([(3, 3)]),
    document([(2, 2), (3, 2), (3, 3)]),
])
suite.add_many("03_boundary", [
    document([(4, 2)]),
    document([(LIMIT_X, LIMIT_X)]),
    document([(LIMIT_X - 1, LIMIT_X - 1)]),
    document([(LIMIT_X - 1, LIMIT_X - 2)]),
])
suite.add_many("04_structured", [
    document([(items, 2) for items in range(2, 20)]),
    document([(items, items) for items in range(2, 20)]),
    document([(1000, cards) for cards in range(2, 11)]),
    document([(index % 7 + 2, 2) for index in range(50)]),
])
suite.add_many("05_adversarial", [
    document([(LIMIT_X - 1, 2)] * 99),
    document([(LIMIT_X, 3)] * 50),
    document([(10 ** 18, 2)]),
])
suite.add_many("08_max_input", [
    MAX_INPUT,
])
suite.add_many("09_max_output", [
    MAX_OUTPUT,
])
suite.add_many("10_format", [
    " 1 \n 5 \n 10   3 \n",
    "2\r\n10 3\r\n7 2\r\n",
    "1\n10\t3\n",
])
suite.add_many("11_state", [
    document([(100, 3), (100, 3)]),
    document([(100, 3), (100, 4)]),
    document([(LIMIT_X, 2), (LIMIT_X, 2)]),
])
suite.add_many("12_numeric", [
    document([(2 ** 63 - 1, 2)]),
    document([(2 ** 63, 2)]),
    document([(LIMIT_X - 1, 2)]),
    document([(LIMIT_X, 3)]),
])
suite.add_many("13_long_run", [
    document([(LIMIT_X - 5, 2)] * 99),
    document([(LIMIT_X - 2, 3)] * 99),
])
suite.add_many("14_extreme", [
    document([(LIMIT_X, 2), (LIMIT_X, LIMIT_X)] * 49 + [(LIMIT_X, 2)]),
])
suite.add_many("15_envelope", [
    "2\n10 3\n7 2",
    "1\n100\t3\n",
    "1\n0007 03\n",
    "1\n10 3 \n",
])
suite.add_many("18_precision", [
    document([(LIMIT_X, 2 ** 63 + 1)]),
    document([(LIMIT_X - 12345, 987654321)]),
])
suite.add_many("20_heuristic_trap", [
    document([(LIMIT_X, LIMIT_X - 1)]),
    document([(10 ** 19, 2)]),
])


def random_pair(generator):
    items = generator.choice([generator.randint(2, 100), generator.randint(2, LIMIT_X)])
    cards = generator.randint(2, items)
    return items, cards


suite.random_cases(lambda generator, count: document(
    [random_pair(generator) for _ in range(generator.randint(1, 99))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    pairs = [(items, cards) for items in range(2, 41) for cards in range(2, items + 1)]
    for index in range(0, len(pairs), 99):
        yield f"g{index:03d}", document(pairs[index:index + 99])


suite.exhaustive_cases(exhaustive_blocks)
suite.skip("16_recursion", "each case is a closed-form division, so there is nothing to recurse")
suite.skip("17_memory", "the solution stores two 128-bit numbers and one output buffer")
suite.skip("19_collision", "no hashing or lookup table is used, only one integer division")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
