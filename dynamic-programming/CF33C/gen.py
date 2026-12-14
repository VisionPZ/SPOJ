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

SAMPLE = "3\n3\n-1 -2 -3\n5\n-4 2 0 5 0\n5\n-1 10 -5 10 -2\n"


def formula(values):
    total = sum(values)
    best = 0
    current = 0
    for value in values:
        current += value
        if current > best:
            best = current
        if current < 0:
            current = 0
    return 2 * best - total


def brute(values):
    total = sum(values)
    best = None
    n = len(values)
    for left in range(n + 1):
        for right in range(n + 1 - left):
            middle = total - sum(values[:left]) - sum(values[n - right:])
            score = -sum(values[:left]) + middle - sum(values[n - right:])
            if best is None or score > best:
                best = score
    return best


for trial in range(300):
    generator = random.Random(3300 + trial)
    count = generator.randint(1, 6)
    values = [generator.randint(-5, 5) for _ in range(count)]
    assert formula(values) == brute(values), values


def document(cases):
    parts = [f"{len(cases)}\n"]
    for values in cases:
        parts.append(f"{len(values)}\n")
        parts.append(" ".join(map(str, values)))
        parts.append("\n")
    return "".join(parts)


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


assert oracle(SAMPLE) == "6\n11\n18\n"

generator = random.Random(20261214)
MAX_CASES = [[generator.randint(-10000, 10000) for _ in range(100000)]
             for _ in range(5)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[-10000]] * 100000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("CF33C", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))

added = {SAMPLE}
counters = {}


def add_unique(cls, text):
    if text in added:
        return
    added.add(text)
    index = counters.get(cls, 0)
    counters[cls] = index + 1
    suite.add(cls, f"c{index:03d}", text)


def add_many_unique(cls, texts):
    for text in texts:
        add_unique(cls, text)


suite.sample(SAMPLE)
add_many_unique("02_tiny", [
    document([[1]]),
    document([[0]]),
    document([[-1]]),
    document([[1, -1]]),
    document([[-1, 1]]),
    document([[10000, -10000]]),
])
add_many_unique("03_boundary", [
    document([[10000] * 100000]),
    document([[-10000] * 100000]),
    document([[0] * 100000]),
])
add_many_unique("04_structured", [
    document([list(range(-500, 500))]),
    document([list(range(500, -500, -1))]),
    document([[7] * 1000]),
    document([[1, -1] * 500]),
    document([[index % 7 - 3 for index in range(1000)]]),
])
add_many_unique("05_adversarial", [
    document([[-10000, 10000] * 500]),
    document([[10000, -10000] * 500]),
    document([[-1, 2, -1, 2, -1]]),
])

suite.random_cases(lambda rng, count: document(
    [[rng.randint(-10000, 10000) for _ in range(rng.randint(1, 60))]
     for _ in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for length in (1, 2, 3):
        for values in itertools.product(range(-2, 3), repeat=length):
            cases.append(list(values))
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


for label, text in exhaustive_blocks():
    add_unique("07_exhaustive", text)

suite.add("08_max_input", "five_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "wide_output", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
add_many_unique("10_format", [
    " 1 \n 3 \n 1  -2  3 \n",
    "2\r\n1\r\n5\r\n2\r\n-3 7\r\n",
    "1\n3\n+1 -2 +3\n",
])
add_many_unique("11_state", [
    document([[1, 2, 3], [1, 2, 3]]),
    document([[1, 2, 3], [3, 2, 1]]),
    document([[-5], [-5], [5], [5]]),
])
add_many_unique("12_numeric", [
    document([[10000, 10000]]),
    document([[-10000, -10000]]),
    document([[10000, -10000] * 5]),
    document([[-10000, 10000] * 5]),
])
add_unique("13_long_run", document([list(range(100000))]))
add_unique("14_extreme", document([[10000] * 99999 + [-10000]]))
suite.add("15_envelope", "no_final_newline", "1\n3\n1 2 3", raw=True)
suite.add("15_envelope", "tabs", "1\n3\n1\t2\t3\n")
suite.add("15_envelope", "trailing_spaces", "1\n3\n1 2 3   \n")
suite.skip("16_recursion", "the solution is one iterative Kadane pass, with no recursion or chain to deepen")
suite.skip("17_memory", "only a few scalars are kept, so memory is constant for any n")
suite.skip("18_precision", "every sum stays below 10^10 and is exact in signed 64-bit arithmetic")
suite.skip("19_collision", "no hashing or keyed container is used anywhere in the computation")
suite.add("20_heuristic_trap", "middle_negative", document([[5, -10, 5]]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
