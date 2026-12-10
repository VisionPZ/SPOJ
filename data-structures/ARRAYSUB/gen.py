#!/usr/bin/env python3
import heapq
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

SAMPLE = "9\n1 2 3 1 4 5 2 3 6\n3\n"


def parse(text):
    tokens = text.split()
    count = int(tokens[0])
    values = [int(tokens[index + 1]) for index in range(count)]
    window = int(tokens[count + 1])
    return values, window


def oracle(text):
    values, window = parse(text)
    heap = []
    result = []
    for index, value in enumerate(values):
        heapq.heappush(heap, (-value, index))
        while heap[0][1] <= index - window:
            heapq.heappop(heap)
        if index + 1 >= window:
            result.append(-heap[0][0])
    return " ".join(str(value) for value in result) + "\n"


assert oracle(SAMPLE) == "3 3 4 5 5 5 6\n"

for trial in range(100):
    generator = random.Random(600 + trial)
    count = generator.randint(1, 30)
    values = [generator.randint(0, 10) for _ in range(count)]
    window = generator.randint(1, count)
    naive = [max(values[start:start + window]) for start in range(count - window + 1)]
    text = f"{count}\n" + " ".join(map(str, values)) + f"\n{window}\n"
    assert oracle(text).strip() == " ".join(map(str, naive)), (values, window)


def document(values, window):
    return f"{len(values)}\n" + " ".join(str(value) for value in values) + f"\n{window}\n"


generator = random.Random(20261210)
MAX_VALUES = [generator.randint(0, 10 ** 6) for _ in range(100000)]
MAX_INPUT = document(MAX_VALUES, 50000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([index % 1001 for index in range(100000)], 1)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ARRAYSUB", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([5], 1),
    document([5, 5], 1),
    document([1, 2], 2),
    document([2, 1], 2),
    document([7, 7, 7], 2),
])
suite.add_many("03_boundary", [
    document(list(range(100)), 100),
    document(list(range(100)), 1),
    document([10 ** 6] * 50, 25),
    document([0] * 50, 50),
])
suite.add_many("04_structured", [
    document(list(range(100)), 10),
    document(list(reversed(range(100))), 10),
    document([5] * 100, 7),
    document([index % 2 for index in range(100)], 9),
])
suite.add_many("05_adversarial", [
    document([index if index % 2 else 10 ** 6 - index for index in range(100)], 50),
    document([10 ** 6 - index for index in range(100)], 100),
    document([index for index in range(50)], 50),
])
suite.random_cases(lambda rng, count: document(
    [rng.randint(0, 10 ** 6) for _ in range(20)], rng.randint(1, 20)),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for values in ([1, 2, 3], [3, 2, 1], [2, 1, 2], [0, 0, 0]):
        for window in (1, 2, 3):
            cases.append(document(values, window))
    for start in range(0, len(cases), 6):
        yield f"g{start:03d}", "".join(cases[start:start + 6])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_thousand", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_thousand_windows", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 1 2 3 \n 2 \n",
    "3\r\n1 2 3\r\n2\r\n",
    "3\n1 2 3\n2",
])
suite.add_many("11_state", [
    document([3, 1, 2], 2),
    document([3, 1, 2], 2) + document([4, 5, 6], 3),
    document([4, 5, 6], 3) + document([3, 1, 2], 2),
])
suite.add("12_numeric", "largest_values", document([10 ** 6, 0, 10 ** 6], 2))
suite.add("13_long_run", "many_windows", document(MAX_VALUES[:50000], 3))
suite.add("14_extreme", "combined_maxima", document(MAX_VALUES, 100000))
suite.add("15_envelope", "no_final_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add("15_envelope", "tabs", "3\n1\t2\t3\n2\n")
suite.skip("16_recursion", "the deque loop is iterative with no recursion")
suite.skip("17_memory", "a deque and one array, linear in n")
suite.skip("18_precision", "all values are small integers compared exactly")
suite.skip("19_collision", "the deque stores indices, never hash values")
suite.skip("20_heuristic_trap", "the monotone deque is exact, with no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
