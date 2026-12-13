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

SAMPLE = "1\n4 50\n20 5 23 45\n"


def window(values, limit):
    best_length = 0
    best_sum = 0
    left = 0
    total = 0
    for right, value in enumerate(values):
        total += value
        while total > limit:
            total -= values[left]
            left += 1
        length = right - left + 1
        if length > best_length or (length == best_length and total < best_sum):
            best_length = length
            best_sum = total
    return best_sum, best_length


def brute(values, limit):
    best_length = 0
    best_sum = 0
    for start in range(len(values)):
        total = 0
        for end in range(start, len(values)):
            total += values[end]
            if total > limit:
                break
            length = end - start + 1
            if length > best_length or (length == best_length and total < best_sum):
                best_length = length
                best_sum = total
    return best_sum, best_length


for trial in range(300):
    generator = random.Random(4100 + trial)
    count = generator.randint(0, 8)
    values = [generator.randint(0, 6) for _ in range(count)]
    limit = generator.randint(0, 10)
    assert window(values, limit) == brute(values, limit), (values, limit)


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        planet_count = int(tokens[position])
        limit = int(tokens[position + 1])
        position += 2
        values = [int(token) for token in tokens[position:position + planet_count]]
        position += planet_count
        total, length = window(values, limit)
        lines.append(f"{total} {length}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "48 3\n"


def document(cases):
    text = f"{len(cases)}\n"
    for values, limit in cases:
        text += f"{len(values)} {limit}\n"
        if values:
            text += " ".join(map(str, values)) + "\n"
    return text


MAX_INPUT = document([([1000] * 50000, 1000000) for _ in range(20)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([([20] * 50000, 1000000) for _ in range(20)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("CODFURY", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([([], 5)]),
    document([([0], 7)]),
    document([([5], 5)]),
    document([([5], 4)]),
    document([([1000], 1000)]),
])
suite.add_many("03_boundary", [
    document([([0] * 50000, 0)]),
    document([([1] * 1000, 1000)]),
    document([([1000], 999)]),
    document([([0, 0, 0], 9)]),
])
suite.add_many("04_structured", [
    document([(list(range(1, 501)), 1000)]),
    document([(list(range(500, 0, -1)), 1000)]),
    document([([7] * 1000, 7000)]),
    document([([1000, 0] * 500, 1000)]),
    document([([5] * 5, 10)]),
])
suite.add_many("05_adversarial", [
    document([([500] * 10 + [1000] + [500] * 10, 1500)]),
    document([([1000] * 50000, 999999)]),
    document([(list(range(1000, 0, -1)), 5000)]),
    document([([3, 0, 1], 3)]),
    document([([4, 0, 2], 4)]),
])

suite.random_cases(lambda rng, count: document(
    [([rng.randint(0, 1000) for _ in range(rng.randint(0, 60))], rng.randint(0, 5000))
     for _ in range(count)]),
    seeds=32, per_seed=5)


def exhaustive_blocks():
    combos = [((values, limit)) for length, limit_max in ((1, 3), (2, 3), (3, 1))
              for values in itertools.product(range(3), repeat=length)
              for limit in range(limit_max + 1)]
    for index in range(0, len(combos), 10):
        chunk = combos[index:index + 10]
        yield f"g{index:03d}", document(chunk)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_document", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "full_window", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 4   50 \n 20  5  23 45 \n",
    "1\n4 50\r\n20 5 23 45\r\n",
    "01\n04 050\n020 005 023 045\n",
])
suite.add_many("11_state", [
    document([([9, 1, 9, 1], 10), ([9, 1, 9, 1], 10)]),
    document([([9, 1, 9, 1], 10), ([9, 1, 9, 1], 2)]),
])
suite.add_many("12_numeric", [
    document([([1000] * 50000, 0)]),
    document([([1000] * 50000, 1000000)]),
    document([([0] * 50000, 1000000)]),
])
suite.add("13_long_run", "twenty_max_cases",
           document([([999] * 50000, 999999) for _ in range(20)]))
suite.add("14_extreme", "mixed_maxima", document(
    [([(index * 37) % 1001 for index in range(50000)], 1000000)]
    + [([1000] * 50000, 1000000) for _ in range(19)]))
suite.add("15_envelope", "no_final_newline", "1\n4 50\n20 5 23 45", raw=True)
suite.add_many("15_envelope", [
    "1\n4\t50\n20\t5\t23\t45\n",
    "1 \n4 50 \n20 5 23 45 \n",
])
suite.add_many("20_heuristic_trap", [
    document([([6, 0, 2], 6)]),
    document([([7, 0, 3], 7)]),
])
suite.skip("16_recursion", "the sliding window is iterative, with no recursion anywhere")
suite.skip("17_memory", "one 50001-element prefix array is the whole state")
suite.skip("18_precision", "only exact integer sums are used, never floating point")
suite.skip("19_collision", "no hashing or keyed lookup is used by the sliding window")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
