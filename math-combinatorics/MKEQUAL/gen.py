#!/usr/bin/env python3
import itertools
import random
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "1\n4\n1 2 3 4\n"


def formula(values):
    count = len(values)
    return count if sum(values) % count == 0 else count - 1


def brute(values):
    total = sum(values)
    start = tuple(sorted(values))
    seen = {start}
    pending = deque([start])
    best = 0
    while pending:
        state = pending.popleft()
        counts = {}
        for value in state:
            counts[value] = counts.get(value, 0) + 1
        best = max(best, max(counts.values()))
        for first in range(len(state)):
            for second in range(len(state)):
                if first == second:
                    continue
                following = list(state)
                following[first] += 1
                following[second] -= 1
                if any(value < 0 or value > total for value in following):
                    continue
                following = tuple(sorted(following))
                if following not in seen:
                    seen.add(following)
                    pending.append(following)
    return best


for trial in range(200):
    generator = random.Random(6800 + trial)
    count = generator.randint(1, 4)
    values = [generator.randint(0, 4) for _ in range(count)]
    assert formula(values) == brute(values), values


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        count = int(tokens[position])
        position += 1
        values = [int(tokens[position + offset]) for offset in range(count)]
        position += count
        lines.append(str(formula(values)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "3\n"


def document(cases):
    text = f"{len(cases)}\n"
    for values in cases:
        text += f"{len(values)}\n" + " ".join(map(str, values)) + "\n"
    return text


generator = random.Random(20261210)
MAX_CASES = [[generator.randint(0, 100000) for _ in range(100000)] for _ in range(5)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[99999] * 100000])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("MKEQUAL", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[1]]),
    document([[1, 2]]),
    document([[1, 3]]),
    document([[2, 2]]),
])
suite.add_many("03_boundary", [
    document([[100000] * 100000]),
    document([[0] * 100000]),
    document([[1] * 100000]),
])
suite.add_many("04_structured", [
    document([list(range(1000))]),
    document([list(range(1000, 0, -1))]),
    document([[index % 3 for index in range(1000)]]),
])
suite.add_many("05_adversarial", [
    document([[100000, 0]]),
    document([[0, 100000]]),
    document([[1, 2, 3]]),
])

suite.random_cases(lambda rng, count: document(
    [[rng.randint(0, 100000) for _ in range(rng.randint(1, 50))]]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [[a, b] for a in range(0, 5) for b in range(0, 5)]
    cases += [[a, b, c] for a in range(0, 3) for b in range(0, 3) for c in range(0, 3)]
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "five_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_equal", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n 1  2  3 \n",
    "1\r\n3\r\n1 2 3\r\n",
])
suite.add_many("11_state", [
    document([[1, 2], [1, 2]]),
    document([[1, 2], [2, 1]]),
])
suite.add("12_numeric", "largest_values", document([[100000, 100000, 100000]]))
suite.add("13_long_run", "long_case", document([list(range(100000))]))
suite.add("14_extreme", "combined_maxima", document([[100000] * 99999 + [0]]))
suite.add("15_envelope", "no_final_newline", "1\n3\n1 2 3", raw=True)
suite.add("15_envelope", "tabs", "1\n3\n1\t2\t3\n")
suite.skip("16_recursion", "the state search is only in the oracle")
suite.skip("17_memory", "one 64-bit sum is the whole state")
suite.skip("18_precision", "the total is below 10^10 and exact in 64 bits")
suite.skip("19_collision", "no hashing is used anywhere in this arithmetic")
suite.skip("20_heuristic_trap", "the divisibility criterion is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
