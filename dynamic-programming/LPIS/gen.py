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

SAMPLE = "9\n5 1 5 6 2 3 8 7 4\n"


def brute(values):
    best = 0
    for mask in range(1, 1 << len(values)):
        chosen = [values[index] for index in range(len(values)) if mask >> index & 1]
        if all(chosen[index + 1] == chosen[index] + 1 for index in range(len(chosen) - 1)):
            best = max(best, len(chosen))
    return best


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    count = int(tokens[0])
    values = [int(token) for token in tokens[1:1 + count]]
    best = {}
    answer = 0
    for value in values:
        length = max(best.get(value, 0), best.get(value - 1, 0) + 1)
        best[value] = length
        if length > answer:
            answer = length
    return f"{answer}\n"


for trial in range(300):
    generator = random.Random(9100 + trial)
    values = [generator.randint(1, 5) for _ in range(generator.randint(1, 9))]
    document = f"{len(values)}\n" + " ".join(map(str, values)) + "\n"
    assert int(oracle(document)) == brute(values), values

assert oracle(SAMPLE) == "4\n"
assert oracle("8\n2 2 1 3 5 4 5 6\n") == "5\n"


def document(values):
    return f"{len(values)}\n" + " ".join(map(str, values)) + "\n"


generator = random.Random(20261213)
MAX_INPUT = document([1000000] * 100000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(list(range(1, 100001)))
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "100000\n"

suite = Suite("LPIS", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([1000000]),
    document([1, 2]),
    document([2, 1]),
])
suite.add_many("03_boundary", [
    document([1, 1000000]),
    document([1000000, 999999, 1000000]),
    document([1, 1, 1000000]),
])
suite.add_many("04_structured", [
    document(list(range(1, 1001))),
    document(list(range(1000, 0, -1))),
    document([1 + index % 2 for index in range(1000)]),
    document([7] * 1000),
    "8\n2 2 1 3 5 4 5 6\n",
])
suite.add_many("05_adversarial", [
    document([1, 2, 3, 2, 3, 4]),
    document([5, 1, 2, 3, 4]),
    document([4, 1, 2, 3]),
    document([2, 3, 4, 5, 1, 2, 3, 4, 5, 6]),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, 60) for _ in range(rng.randint(6, 40))]),
    seeds=32, per_seed=1)


def exhaustive_blocks():
    for first in range(1, 4):
        for second in range(1, 4):
            for third in range(1, 4):
                yield f"t{first}{second}{third}", document([first, second, third])
    for mask in range(32):
        values = [1 + (mask >> index & 1) for index in range(5)]
        yield f"b{mask:02d}", document(values)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "all_max_value", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "full_chain", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "  3  \n  1   2   3  \n",
    "3\r\n1 2 3\r\n",
])
suite.add_many("11_state", [
    document([2, 1, 2, 1]),
    document([1, 2, 1, 2]),
])
suite.add_many("12_numeric", [
    document([1000000, 1000000, 999999, 1000000, 999998]),
    document([1000000, 1, 2]),
])
suite.add("13_long_run", "one_value_repeated", document([500000] * 100000))
suite.add("14_extreme", "max_value_then_chain",
         document([1000000] + list(range(1, 100000))))
suite.add("15_envelope", "no_final_newline", "3\n1 2 3", raw=True)
suite.add_many("15_envelope", [
    ("leading_zeros", document([1, 2, 3]).replace("1 2 3", "01 02 03"), ""),
    ("trailing_spaces", "3\n1 2 3   \n", ""),
])
suite.skip("16_recursion", "the solution is one iterative pass over the sequence; nothing recurses")
suite.add("17_memory", "spread_values",
          document([10 * index + 1 for index in range(100000)]))
suite.skip("18_precision", "all arithmetic is integer chain lengths bounded by N; no rounding is involved")
suite.skip("19_collision", "the algorithm indexes a plain array by value; no hashing exists")
suite.add_many("20_heuristic_trap", [
    document([1, 2, 3, 2, 3, 4, 5]),
    document([2, 2, 3, 4]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
