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

SAMPLE = "2\n5 100\n50 10 20 30 40\n5 87\n21 45 30 12 14\n"


def parse(text):
    tokens = text.split()
    position = 1
    cases = []
    for _ in range(int(tokens[0])):
        count, limit = int(tokens[position]), int(tokens[position + 1])
        position += 2
        values = [int(tokens[position + offset]) for offset in range(count)]
        position += count
        cases.append((values, limit))
    return cases


def reachable(values, limit):
    best = {0}
    previous = {0}
    before = {0}
    for value in values:
        current = set(previous)
        for total in before:
            if total + value <= limit:
                current.add(total + value)
        before, previous = previous, current
    return max(previous)


def brute(values, limit):
    count = len(values)
    best = 0
    for mask in range(1 << count):
        if mask & (mask >> 1):
            continue
        total = sum(values[index] for index in range(count) if (mask >> index) & 1)
        if total <= limit:
            best = max(best, total)
    return best


def oracle(text):
    lines = []
    for index, (values, limit) in enumerate(parse(text), 1):
        answer = brute(values, limit) if len(values) <= 16 else reachable(values, limit)
        lines.append(f"Scenario #{index}: {answer}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "Scenario #1: 90\nScenario #2: 65\n"

for trial in range(150):
    generator = random.Random(7500 + trial)
    values = [generator.randint(1, 10) for _ in range(generator.randint(1, 12))]
    limit = generator.randint(1, 40)
    assert reachable(values, limit) == brute(values, limit), (values, limit)


def document(cases):
    text = f"{len(cases)}\n"
    for values, limit in cases:
        text += f"{len(values)} {limit}\n" + " ".join(map(str, values)) + "\n"
    return text


generator = random.Random(20261210)
MAX_CASES = [([generator.randint(1, 1000) for _ in range(1000)],
              generator.randint(1, 1000)) for _ in range(5)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([([999] * 1000, 1000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("RPLB", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([([1], 1)]),
    document([([2], 1)]),
    document([([1, 1], 5)]),
    document([([5, 1], 5)]),
])
suite.add_many("03_boundary", [
    document([([1000] * 1000, 1000)]),
    document([([1] * 1000, 1000)]),
    document([([1] * 1000, 1)]),
])
suite.add_many("04_structured", [
    document([([index % 10 + 1 for index in range(1000)], 500)]),
    document([([10 - index % 10 for index in range(1000)], 500)]),
    document([([1000 - index for index in range(1000)], 1000)]),
])
suite.add_many("05_adversarial", [
    document([([1000, 1, 1000, 1], 1000)]),
    document([([1, 1000, 1, 1000], 1000)]),
    document([([1000], 999)]),
])

suite.random_cases(lambda rng, count: document(
    [([rng.randint(1, 1000) for _ in range(rng.randint(1, 30))],
      rng.randint(1, 1000))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    import itertools
    cases = []
    for values in ([1], [2], [1, 2], [2, 1], [1, 1], [3, 1, 2]):
        for limit in (1, 2, 3, 5):
            cases.append((values, limit))
    for index in range(0, len(cases), 6):
        yield f"g{index:03d}", document(cases[index:index + 6])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "five_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_thousands", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2  5 \n 1  2 \n",
    "1\r\n2 5\r\n1 2\r\n",
])
suite.add_many("11_state", [
    document([([1, 2], 5), ([1, 2], 5)]),
    document([([1, 2], 5), ([2, 1], 5)]),
])
suite.add("12_numeric", "maximum_values", document([([1000] * 999 + [999], 1000)]))
suite.add("13_long_run", "many_bushes", document([([index % 1000 + 1 for index in range(1000)], 1000)]))
suite.add("14_extreme", "combined_maxima", document([([500] * 1000, 1000)]))
suite.add("15_envelope", "no_final_newline", "1\n2 5\n1 2", raw=True)
suite.add("15_envelope", "tabs", "1\n2\t5\n1\t2\n")
suite.skip("16_recursion", "the table is filled iteratively")
suite.skip("17_memory", "two rows of a thousand entries plus the input")
suite.skip("18_precision", "sums are below a thousand and exact")
suite.skip("19_collision", "sums index the table directly")
suite.skip("20_heuristic_trap", "the exact table leaves no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
