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

SAMPLE = "3\n1\n2\n3\n"


def formula(values):
    stack = []
    total = 0
    for value in values:
        while stack and stack[-1] < value:
            stack.pop()
            left = stack[-1] if stack else float("inf")
            total += min(left, value)
        stack.append(value)
    while len(stack) > 1:
        stack.pop()
        total += stack[-1]
    return total


def brute(values):
    count = len(values)
    if count == 0:
        return 0
    best = [[0] * count for _ in range(count)]
    for length in range(2, count + 1):
        for start in range(0, count - length + 1):
            end = start + length - 1
            peak = max(values[start:end + 1])
            best[start][end] = peak + min(
                best[start][split] + best[split + 1][end]
                for split in range(start, end))
    return best[0][count - 1]


for trial in range(300):
    generator = random.Random(6800 + trial)
    count = generator.randint(1, 6)
    values = [generator.randint(0, 5) for _ in range(count)]
    assert formula(values) == brute(values), values


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    values = [int(token) for token in tokens[1:1 + count]]
    return f"{formula(values)}\n"


assert oracle(SAMPLE) == "5\n"


def document(values):
    return f"{len(values)}\n" + " ".join(map(str, values)) + "\n"


generator = random.Random(20261213)
MAX_INPUT = document([1000000000] * 1000000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([1000000000] * 999999 + [0])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("BOI7SEQ", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([7]),
    document([1000000000]),
    document([7, 7]),
    document([9, 4]),
    document([4, 9]),
    document([5, 5]),
])
suite.add_many("03_boundary", [
    document([0] * 1000000),
    document([0, 1000000000]),
    document([1000000000, 0]),
    document([1000000000, 1000000000]),
])
suite.add_many("04_structured", [
    document(list(range(1000))),
    document(list(range(999, -1, -1))),
    document([777] * 1000),
    document([index % 2 * 1000000000 for index in range(1000)]),
    document([index % 7 for index in range(1000)]),
])
suite.add_many("05_adversarial", [
    document(list(range(1, 100001))),
    document(list(range(100000, 0, -1))),
    document(list(range(1, 50001)) + list(range(50000, 0, -1))),
    document(list(range(50000, 0, -1)) + list(range(1, 50001))),
    document([1000000000 if index % 2 == 0 else 0 for index in range(100000)]),
])

suite.random_cases(lambda rng, count: document([
    rng.randint(0, 3) if rng.random() < 0.5 else rng.randint(0, 1000000000)
    for _ in range(rng.randint(50, 300))]), seeds=32, per_seed=1)


def exhaustive_blocks():
    cases = [[a] for a in range(4)]
    cases += [[a, b] for a in range(4) for b in range(4)]
    cases += [[a, b, c] for a in range(4) for b in range(4) for c in range(4)]
    for index, case in enumerate(cases):
        yield f"g{index:03d}", document(case)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "all_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "max_then_zero", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 0 \n",
    "3\n1  2   3\n",
    "\n\n2\n\n5 1\n\n",
    "1\r\n0\r\n",
])
suite.add_many("11_state", [
    document([1000000000] * 100 + [0]),
    document([0] + [1000000000] * 100),
])
suite.add_many("12_numeric", [
    document([1000000000, 999999999, 1000000000]),
    document([0, 1000000000, 0]),
    document([1000000000] * 100000),
])
suite.add("13_long_run", "million_sevens", document([7] * 1000000))
suite.add("14_extreme", "alternating_maxima", document(
    [1000000000 if index % 2 == 0 else 0 for index in range(1000000)]))
suite.add("15_envelope", "no_final_newline", "1\n0", raw=True)
suite.add_many("15_envelope", [
    "3\n1\t2\t3\n",
    "3\n007 0008 0000000009\n",
    "2\n5 1   \n",
    "2\r\n5\r\n1\r\n",
])
suite.skip("16_recursion", "the algorithm is one iterative stack pass with no recursion")
suite.add("17_memory", "million_stack", document([999] * 1000000))
suite.skip("18_precision", "all arithmetic is exact integer addition inside signed 64-bit")
suite.skip("19_collision", "the stack compares plain values, so there is no hashing at all")
suite.add_many("20_heuristic_trap", [
    document([9, 1, 4]),
    document([10, 1, 2]),
    document([5, 1, 4, 1, 5]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
