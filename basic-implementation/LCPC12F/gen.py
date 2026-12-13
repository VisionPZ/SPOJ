#!/usr/bin/env python3
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "1\n10 3 1 5 9\n"


def pair_count(values, target):
    counts = Counter(values)
    total = 0
    for value, amount in counts.items():
        complement = target - value
        if complement > value or complement not in counts:
            continue
        if complement == value:
            total += amount * (amount - 1) // 2
        else:
            total += amount * counts[complement]
    return total


def brute(values, target):
    return sum(1 for left in range(len(values))
               for right in range(left + 1, len(values))
               if values[left] + values[right] == target)


for trial in range(200):
    generator = random.Random(4100 + trial)
    values = [generator.randint(0, 6) for _ in range(generator.randint(0, 6))]
    target = generator.randint(0, 8)
    assert pair_count(values, target) == brute(values, target), (values, target)


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    lines = []
    for case_index in range(1, case_count + 1):
        target = int(tokens[position])
        position += 1
        card_count = int(tokens[position])
        position += 1
        values = [int(tokens[position + offset]) for offset in range(card_count)]
        position += card_count
        lines.append(f"{case_index}. {pair_count(values, target)}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "1. 1\n"


def document(cases):
    text = f"{len(cases)}\n"
    for target, values in cases:
        text += f"{target} {len(values)} " + " ".join(map(str, values)) + "\n"
    return text


generator = random.Random(20261213)
MAX_INPUT = document([
    (generator.randint(0, 2000),
     [generator.randint(0, 1000) for _ in range(100000)])
    for _ in range(10)
])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(1000, [500] * 100000) for _ in range(10)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("LCPC12F", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(0, [0])]),
    document([(2000, [1000])]),
    document([(0, [1])]),
    document([(10, [5, 5])]),
    document([(0, [0, 0])]),
    document([(2000, [1000, 1000])]),
])
suite.add_many("03_boundary", [
    document([(2000, [1000] * 99999)]),
    document([(0, [0] * 99999)]),
    document([(2000, [0] * 99999)]),
    document([(2000, [1000, 0] * 49999 + [1000])]),
])
suite.add_many("04_structured", [
    document([(1000, list(range(1000)))]),
    document([(1000, list(range(999, -1, -1)))]),
    document([(1000, [500] * 1000)]),
    document([(500, [250] * 4)]),
    document([(1000, [0, 1000] * 500)]),
    document([(999, [999] * 500 + [0] * 500)]),
])
suite.add_many("05_adversarial", [
    document([(1000, [500] * 100000)]),
    document([(1000, [0, 1000] * 50000)]),
    document([(0, [1] * 100000)]),
    document([(1999, [1000] * 99999)]),
])

suite.random_cases(lambda rng, count: document(
    [(rng.randint(0, 2000),
      [rng.randint(0, 1000) for _ in range(rng.randint(1, 300))])
     for _ in range(rng.randint(1, 4))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    blocks = []
    for target in range(0, 7):
        for first in range(0, 4):
            for second in range(0, 4):
                blocks.append((target, [first, second]))
    for target in range(0, 5):
        for first in range(0, 3):
            for second in range(0, 3):
                for third in range(0, 3):
                    blocks.append((target, [first, second, third]))
    for index in range(0, len(blocks), 10):
        yield f"g{index:03d}", document(blocks[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_equal", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 10  3  1 5 9 \n",
    "1\r\n10 3 1 5 9\r\n",
    "1\n010 03 1 5 9\n",
    "2\n0 1 0\n0 2 0 0\n",
    "1\n\n10 3\n1 5 9\n\n",
])
suite.add_many("11_state", [
    document([(1000, [500, 500]), (1000, [500, 500])]),
    document([(1000, [500, 500]), (1000, [500, 0])]),
    document([(10, [5, 5]), (10, [5, 5, 5])]),
])
suite.add_many("12_numeric", [
    document([(2000, [1000] * 100000)]),
    document([(2000, [2000] + [0] * 99999)]),
    document([(1000, [2000] + [0] * 99999)]),
])
suite.add("13_long_run", "ten_full_cases",
          document([(2000, [1000] * 100000) for _ in range(10)]))
suite.add("14_extreme", "combined_maxima",
          document([(2000, [0, 1000] * 50000) for _ in range(10)]))
suite.add("15_envelope", "no_final_newline", "1\n10 3\n1 5 9", raw=True)
suite.add("15_envelope", "tabs", "1\n10\t3\t1\t5\t9\n")
suite.add("15_envelope", "trailing_spaces", "1 \n10 3 \n1 5 9 \n")
suite.skip("16_recursion", "no recursion; the program is one flat loop over the cards")
suite.skip("17_memory", "the only storage is a fixed 2001-slot counter array")
suite.skip("18_precision", "all arithmetic is exact integer counting in 64 bits")
suite.skip("19_collision", "values index a fixed array, so no hash container exists")
suite.skip("20_heuristic_trap", "the count is exact, with no greedy or heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
