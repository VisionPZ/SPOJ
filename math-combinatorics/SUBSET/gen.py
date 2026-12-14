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

SAMPLE = "4\n1\n2\n3\n4\n"
LIMIT = 100000000


def half_groups(values):
    entries = [(0, 0)]
    for index, value in enumerate(values):
        bit = 1 << index
        entries = (entries
                   + [(difference + value, mask | bit) for difference, mask in entries]
                   + [(difference - value, mask | bit) for difference, mask in entries])
    groups = {}
    for difference, mask in entries:
        groups.setdefault(difference, set()).add(mask)
    return groups


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    values = [int(tokens[index + 1]) for index in range(count)]
    half = count // 2
    left = half_groups(values[:half])
    right = half_groups(values[half:])
    seen = set()
    for difference, masks in left.items():
        other = right.get(-difference)
        if not other:
            continue
        for first in masks:
            for second in other:
                seen.add(first | (second << half))
    seen.discard(0)
    return f"{len(seen)}\n"


def brute(values):
    total = 0
    for mask in range(1, 1 << len(values)):
        chosen = [values[index] for index in range(len(values)) if (mask >> index) & 1]
        summed = sum(chosen)
        if summed % 2:
            continue
        half = summed // 2
        reachable = {0}
        for value in chosen:
            reachable |= {partial + value for partial in reachable}
        if half in reachable:
            total += 1
    return total


def document(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


assert oracle(SAMPLE) == "3\n"

for trial in range(150):
    generator = random.Random(5300 + trial)
    values = [generator.randint(1, 7) for _ in range(generator.randint(2, 10))]
    assert int(oracle(document(values))) == brute(values), values

MAX_INPUT = document([LIMIT] * 20)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([2] * 20)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "524287\n"

suite = Suite("SUBSET", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([5, 5]),
    document([5, 6]),
    document([5, 5, 10]),
    document([2, 3, 5]),
])
suite.add_many("03_boundary", [
    document([1] * 20),
    document([LIMIT, LIMIT]),
    document([LIMIT, 1]),
])
suite.add_many("04_structured", [
    document(list(range(1, 21))),
    document(list(range(20, 0, -1))),
    document([1] * 10 + [2] * 10),
    document([1, 2] * 10),
])
suite.add_many("05_adversarial", [
    document([1] * 19 + [2]),
    document([LIMIT // 2] * 20),
    document([1, 2, 3] * 6 + [1, 2]),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, LIMIT) for _ in range(rng.randint(2, 20))]),
    seeds=32, per_seed=20)


def exhaustive_documents():
    index = 0
    for first in range(1, 5):
        for second in range(1, 5):
            yield f"g{index:03d}", document([first, second])
            index += 1
    for first in range(1, 4):
        for second in range(1, 4):
            for third in range(1, 4):
                yield f"g{index:03d}", document([first, second, third])
                index += 1


suite.exhaustive_cases(exhaustive_documents)
suite.add("08_max_input", "twenty_maximal", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_twos", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 4 \n 1  2  3  4 \n",
    "4\r\n1\r\n2\r\n3\r\n4\r\n",
])
suite.add("12_numeric", "crossing_int", document([1, LIMIT] * 10))
suite.add("13_long_run", "repeated_value", document([12345678] * 20))
suite.add("14_extreme", "combined_maxima", document([LIMIT] * 19 + [LIMIT - 1]))
suite.add("15_envelope", "no_final_newline", "4\n1\n2\n3\n4", raw=True)
suite.add("15_envelope", "tabs", "4\t1\t2\t3\t4\n")
suite.skip("11_state", "the statement has one case per run, so no state can leak")
suite.skip("16_recursion", "the meet-in-the-middle search is fully iterative")
suite.skip("17_memory", "two vectors of at most 59049 entries and a 1 MB mask table")
suite.skip("18_precision", "the largest total is below 2*10^9, exact in 64 bits")
suite.skip("19_collision", "entries are sorted by exact difference, never hashed")
suite.skip("20_heuristic_trap", "the meet-in-the-middle union is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
