#!/usr/bin/env python3
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "3\n1/2\n3/4\n3/4\n"
LABEL = {1: "1/4", 2: "1/2", 3: "3/4"}


def formula(items):
    quarter = items.count(1)
    half = items.count(2)
    three = items.count(3)
    pizzas = three
    paired = min(quarter, three)
    quarter -= paired
    free = three - paired
    pizzas += half // 2
    if half % 2:
        pizzas += 1
        free += 2
    quarter = max(0, quarter - free)
    pizzas += (quarter + 3) // 4
    return pizzas + 1


def pack(items, index, remainders):
    if index == len(items):
        return True
    item = items[index]
    seen = set()
    for binIndex in range(len(remainders)):
        if remainders[binIndex] >= item and remainders[binIndex] not in seen:
            seen.add(remainders[binIndex])
            remainders[binIndex] -= item
            if pack(items, index + 1, remainders):
                remainders[binIndex] += item
                return True
            remainders[binIndex] += item
    return False


def brute(items):
    ordered = sorted(items, reverse=True)
    total = sum(ordered)
    if not ordered:
        return 1
    for bins in range((total + 3) // 4, len(ordered) + 1):
        if pack(ordered, 0, [4] * bins):
            return bins + 1
    return len(ordered) + 1


for quarter in range(0, 6):
    for half in range(0, 6):
        for three in range(0, 6):
            items = [1] * quarter + [2] * half + [3] * three
            assert formula(items) == brute(items), items


def document(items):
    return f"{len(items)}\n" + "".join(LABEL[item] + "\n" for item in items)


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    items = []
    for numerator, denominator in re.findall(r"(\d+)\s*/\s*(\d+)", text)[:count]:
        items.append(int(numerator) * 4 // int(denominator))
    return f"{formula(items)}\n"


assert oracle(SAMPLE) == "4\n"

generator = random.Random(20261214)
MAX_INPUT = document([3] * 10000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([2] * 10000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("EGYPIZZA", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1, 1, 1, 1]),
    document([2, 2, 2]),
    document([3, 3, 3]),
    document([1, 2, 3, 1, 2, 3]),
])
suite.add_many("03_boundary", [
    document([1] * 10000),
    document([3] * 9999 + [1]),
    document([1] * 9999 + [3]),
    document([2] * 9999 + [1]),
])
suite.add_many("04_structured", [
    document([1, 1, 2, 2, 3, 3]),
    document([3, 2, 1] * 100),
    document([1] * 100 + [3] * 100),
    document([2] * 101),
])
suite.add_many("05_adversarial", [
    document([3, 1]),
    document([3, 1, 1, 1, 1]),
    document([3] * 50 + [1] * 50),
    document([2] * 51 + [1] * 2),
])
suite.random_cases(lambda rng, count: document(
    [rng.randint(1, 3) for _ in range(count)]), seeds=32, per_seed=20)


def add_exhaustive():
    for quarter in range(0, 3):
        for half in range(0, 3):
            for three in range(0, 3):
                items = [1] * quarter + [2] * half + [3] * three
                try:
                    suite.add("07_exhaustive", f"q{quarter}h{half}t{three}", document(items))
                except ValueError:
                    pass


add_exhaustive()
suite.add("08_max_input", "all_three_quarters", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_halves", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 1/2 \n 3/4 \n 3/4 \n",
    "3\r\n1/2\r\n3/4\r\n3/4\r\n",
    "3\n1\t/\t2\n3/4\n3/4\n",
])
suite.add_many("11_state", [
    document([1, 1, 1, 2, 2, 2, 3, 3, 3]),
    document([3, 3, 3, 2, 2, 2, 1, 1, 1]),
    document([2, 2, 2, 1, 1, 1, 3, 3, 3]),
])
suite.add_many("12_numeric", [
    document([2] * 9998 + [1, 3]),
    document([3] * 9998 + [1, 2]),
])
suite.add("13_long_run", "mixed_many", document(
    [generator.randint(1, 3) for _ in range(10000)]))
suite.add("14_extreme", "max_three_with_one", document([3] * 9997 + [1, 2, 3]))
suite.add("15_envelope", "no_final_newline", "1\n3/4", raw=True)
suite.add("15_envelope", "leading_zeros", "2\n01/04\n03/04\n")
suite.add("15_envelope", "blank_lines", "1\n\n3/4\n\n")
suite.skip("16_recursion", "the packing is a fixed arithmetic sequence, with no recursion")
suite.skip("17_memory", "three counters hold the whole state, so no allocation grows")
suite.skip("18_precision", "all arithmetic is in quarter units, with no floating point")
suite.skip("19_collision", "no hash container or keyed lookup is used anywhere")
suite.skip("20_heuristic_trap", "the sizes are only quarters, halves and three quarters, so the greedy packing is exact")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
