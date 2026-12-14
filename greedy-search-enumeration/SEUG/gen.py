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

SAMPLE = "2\n5 3 10 2\n6\n5 8 1 4 3 2\n12 6 22 8\n9\n2 5 4 2 3 1 2 3 1\n"


def needed(height, water, stones):
    level = water
    used = 0
    for weight in sorted(stones, reverse=True):
        if level > height:
            break
        level += weight
        used += 1
    return used


def brute(height, water, stones):
    for count in range(0, len(stones) + 1):
        for chosen in itertools.combinations(stones, count):
            if water + sum(chosen) > height:
                return count
    return len(stones)


for trial in range(300):
    generator = random.Random(9100 + trial)
    count = generator.randint(2, 6)
    stones = [generator.randint(1, 5) for _ in range(count)]
    height = generator.randint(1, 12)
    water = generator.randint(1, 12)
    assert needed(height, water, stones) == brute(height, water, stones), (height, water, stones)


def oracle(text):
    tokens = [int(token) for token in text.split()]
    position = 0
    caseCount = tokens[position]
    position += 1
    lines = []
    for _ in range(caseCount):
        _, _, height, water = tokens[position:position + 4]
        position += 4
        count = tokens[position]
        position += 1
        stones = tokens[position:position + count]
        position += count
        lines.append(str(needed(height, water, stones)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "2\n4\n"


def document(cases):
    text = f"{len(cases)}\n"
    for length, width, height, water, stones in cases:
        text += f"{length} {width} {height} {water}\n"
        text += f"{len(stones)}\n"
        text += " ".join(map(str, stones)) + "\n"
    return text


MAX_INPUT = document([(1000, 1000, 1000, 1000, [100] * 1000) for _ in range(10)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(1, 1, 1000, 1, [1] * 1000) for _ in range(10)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_INPUT.encode("ascii")) == 40253
assert MAX_OUTPUT_EXPECTED == "1000\n" * 10

suite = Suite("SEUG", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1, 1, 1, [1, 1])]),
    document([(1, 1, 2, 1, [1, 1])]),
    document([(1000, 1000, 1, 1000, [1, 1])]),
    document([(1, 1, 1, 1, [1, 100])]),
])
suite.add_many("03_boundary", [
    document([(1000, 1000, 1000, 1000, [1, 2])]),
    document([(1000, 1000, 1000, 999, [1, 1])]),
    document([(1, 1, 1000, 1, [100, 100])]),
    document([(1, 1, 1000, 1, [100] * 1000)]),
    document([(1, 1, 1000, 1, [1] * 999 + [100])]),
])
suite.add_many("04_structured", [
    document([(500, 500, 1000, 500, list(range(1, 101)) * 10)]),
    document([(500, 500, 1000, 500, list(range(100, 0, -1)) * 10)]),
    document([(777, 333, 100, 50, [7] * 1000)]),
    document([(12, 34, 500, 250, [100 if index % 2 else 1 for index in range(1000)])]),
    document([(999, 999, 999, 998, [5, 5, 5, 9, 9, 1, 100, 99, 98, 97])]),
])
suite.add_many("05_adversarial", [
    document([(1, 1, 100, 1, [1] * 50 + [100])]),
    document([(1, 1, 50, 1, list(range(1, 101)))]),
    document([(1, 1, 1000, 2, [1] * 999 + [100])]),
])


def random_block(rng, count):
    caseCount = rng.randint(1, min(10, count))
    cases = []
    for _ in range(caseCount):
        height = rng.randint(1, 1000)
        water = rng.randint(1, 1000)
        stoneCount = rng.randint(2, 1000)
        stones = [rng.randint(1, 100) for _ in range(stoneCount)]
        cases.append((rng.randint(1, 1000), rng.randint(1, 1000), height, water, stones))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for count in (2, 3):
        for height in (1, 2, 3):
            for water in (1, 2, 3):
                for stones in itertools.product((1, 2, 3), repeat=count):
                    cases.append((1, 1, height, water, list(stones)))
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_thousand", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 5  3  10  2 \n 6 \n 5  8  1  4  3  2 \n 12  6  22  8 \n 9 \n 2  5  4  2  3  1  2  3  1 \n",
    "1\r\n1 1 5 1\r\n2\r\n1 2\r\n",
    "1\n\n1 1 5 1\n\n2\n\n1 2\n",
])
suite.add_many("11_state", [
    document([(1, 1, 5, 2, [1, 2]), (1, 1, 5, 2, [1, 2])]),
    document([(1, 1, 5, 2, [2, 1]), (1, 1, 5, 2, [1, 2])]),
])
suite.add_many("12_numeric", [
    document([(1000, 1000, 1000, 1000, [100] * 1000)]),
    document([(1000, 1000, 1000, 1, [1] * 1000)]),
    document([(1, 1, 1000, 999, [1, 100])]),
])
suite.add("13_long_run", "ten_full_cases", document(
    [(index + 1, 1000 - index, 1000, 500,
      [(index * 7 + offset) % 100 + 1 for offset in range(1000)]) for index in range(10)]))
suite.add("14_extreme", "combined_maxima", document(
    [(1000, 1000, 1000, 1000, [99] * 999 + [100]) for _ in range(10)]))
suite.add("15_envelope", "no_final_newline", "1\n1 1 5 1\n2\n1 2", raw=True)
suite.add("15_envelope", "tabs", "1\n1\t1\t5\t1\n2\n1\t2\n")
suite.skip("16_recursion", "the solution is a flat sort followed by a prefix scan, with no recursion")
suite.skip("17_memory", "the largest allocation is a 1000-element array of stone weights")
suite.skip("18_precision", "all arithmetic is integer and the largest total is below 101001")
suite.skip("19_collision", "no hashing, maps or keyed lookups are used anywhere in the solution")
suite.skip("20_heuristic_trap", "taking the heaviest stone first is exchange-optimal, so no legal trap exists")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
