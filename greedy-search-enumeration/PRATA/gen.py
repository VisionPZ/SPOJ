#!/usr/bin/env python3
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

SAMPLE = "3\n10\n4 1 2 3 4\n8\n1 1\n8\n8 1 1 1 1 1 1 1 1\n"


def max_pratas(rank, minutes):
    count = (math.isqrt(1 + 8 * minutes // rank) - 1) // 2
    while rank * (count + 1) * (count + 2) // 2 <= minutes:
        count += 1
    while count > 0 and rank * count * (count + 1) // 2 > minutes:
        count -= 1
    return count


def minimum_time(pratas, ranks):
    low = 0
    high = min(ranks) * pratas * (pratas + 1) // 2
    while low < high:
        middle = (low + high) // 2
        if sum(max_pratas(rank, middle) for rank in ranks) >= pratas:
            high = middle
        else:
            low = middle + 1
    return low


def brute(pratas, ranks):
    best = [None]

    def search(index, remaining, current):
        if best[0] is not None and current >= best[0]:
            return
        if index == len(ranks):
            if remaining <= 0:
                best[0] = current if best[0] is None else min(best[0], current)
            return
        rank = ranks[index]
        count = 0
        while count <= pratas:
            spent = rank * count * (count + 1) // 2
            search(index + 1, remaining - count, max(current, spent))
            count += 1

    search(0, pratas, 0)
    return best[0]


for trial in range(200):
    generator = random.Random(9100 + trial)
    count = generator.randint(1, 3)
    ranks = [generator.randint(1, 4) for _ in range(count)]
    pratas = generator.randint(1, 6)
    assert minimum_time(pratas, ranks) == brute(pratas, ranks), (pratas, ranks)


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        pratas = int(tokens[position])
        position += 1
        cook_count = int(tokens[position])
        position += 1
        ranks = [int(tokens[position + offset]) for offset in range(cook_count)]
        position += cook_count
        lines.append(str(minimum_time(pratas, ranks)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "12\n36\n1\n"


def document(cases):
    text = f"{len(cases)}\n"
    for pratas, ranks in cases:
        text += f"{pratas}\n{len(ranks)} " + " ".join(map(str, ranks)) + "\n"
    return text


generator = random.Random(20261210)
MAX_INPUT = document(
    [(1000, [generator.randint(1, 8) for _ in range(50)]) for _ in range(100)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(1000, [8]) for _ in range(100)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("PRATA", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, [1])]),
    document([(1, [8])]),
    document([(2, [1])]),
    document([(1, [1, 8])]),
    document([(2, [8, 1])]),
])
suite.add_many("03_boundary", [
    document([(1000, [8])]),
    document([(1000, [1])]),
    document([(1000, [8] * 50)]),
    document([(1, [1] * 50)]),
    document([(1000, [1] * 50)]),
])
suite.add_many("04_structured", [
    document([(100, [1, 2, 3, 4, 5, 6, 7, 8])]),
    document([(100, [8, 7, 6, 5, 4, 3, 2, 1])]),
    document([(100, [1] * 50)]),
    document([(100, [8] * 50)]),
    document([(100, [1, 8] * 25)]),
])
suite.add_many("05_adversarial", [
    document([(1000, [8, 1])]),
    document([(999, [8, 1])]),
    document([(1000, [7, 3])]),
    document([(1000, [8] + [1] * 49)]),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        ranks = [rng.randint(1, 8) for _ in range(rng.randint(1, 10))]
        cases.append((rng.randint(1, 300), ranks))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for pratas in range(1, 5):
        for first in range(1, 4):
            cases.append((pratas, [first]))
            for second in range(1, 4):
                cases.append((pratas, [first, second]))
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "fastest_cook", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 10 \n 4  1 2  3 4 \n 8 \n 1 1 \n 8 \n 8 1 1 1 1 1 1 1 1 \n",
    SAMPLE.replace("\n", "\r\n"),
    "1\n1\n2\t1\t2\n",
])
suite.add_many("11_state", [
    document([(7, [2]), (7, [2])]),
    document([(7, [2]), (2, [7])]),
])
suite.add_many("12_numeric", [
    document([(1000, [8, 8])]),
    document([(1000, [1, 1])]),
    document([(999, [8])]),
])
suite.add("13_long_run", "hundred_max", document([(1000, [8] * 50)] * 100))
suite.add("14_extreme", "combined", document(
    [(1000, [8] * 25 + [1] * 25)] * 50 + [(1, [1])] * 50))
suite.add_many("15_envelope", [
    " 1 \n 3 \n 2 1 2 \n",
    "1\r\n3\r\n2 1 2\r\n",
])
suite.skip("16_recursion", "the binary search is iterative over a bounded range")
suite.skip("17_memory", "fifty cook ranks are the entire per-case state")
suite.add_many("18_precision", [
    document([(500, [8])]),
    document([(45, [8])]),
    document([(55, [3])]),
])
suite.skip("19_collision", "no hashing or keyed container is used")
suite.add_many("20_heuristic_trap", [
    document([(10, [8, 1])]),
    document([(6, [4, 1])]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
