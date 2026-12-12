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

SAMPLE = "2 2 2 2\n2 2 2 1\n"


def fits(box, sides):
    order = sorted(sides, reverse=True)
    placed = []

    def rec(k):
        if k == 4:
            return True
        side = order[k]
        xs = {0}
        ys = {0}
        for px, py, pw in placed:
            xs.add(px + pw)
            ys.add(py + pw)
        for cx in sorted(xs):
            if cx + side > box:
                continue
            for cy in sorted(ys):
                if cy + side > box:
                    continue
                if any(cx < px + pw and px < cx + side and
                       cy < py + pw and py < cy + side for px, py, pw in placed):
                    continue
                placed.append((cx, cy, side))
                if rec(k + 1):
                    return True
                placed.pop()
        return False

    return rec(0)


def minimum_box(sides):
    low = max(sides)
    high = sum(sides)
    while low < high:
        mid = (low + high) // 2
        if fits(mid, sides):
            high = mid
        else:
            low = mid + 1
    return low


for combo in itertools.combinations_with_replacement(range(1, 9), 4):
    a, b, c, d = combo
    assert minimum_box(combo) == c + d, combo
for sides in [(1, 1, 1, 1), (5, 5, 5, 5), (2, 3, 4, 5), (1, 5, 5, 5)]:
    assert minimum_box(sides) == sorted(sides)[2] + sorted(sides)[3], sides


def document(cases):
    return "".join(" ".join(map(str, case)) + "\n" for case in cases)


def oracle(text):
    values = list(map(int, text.split()))
    lines = []
    for index in range(0, len(values), 4):
        sides = values[index:index + 4]
        lines.append(f"Case {index // 4 + 1}: {minimum_box(sides)}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "Case 1: 4\nCase 2: 4\n"

generator = random.Random(20261216)
MAX_INPUT = document([tuple(generator.randint(1, 10 ** 9) for _ in range(4))
                      for _ in range(5000)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(1, 1000000000, 1000000000, 1000000000)] * 5000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("TEAM2", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "1 1 1 1\n",
    "1 1 1 2\n",
    "2 1 2 1\n",
    "1 1000000000 1 1\n",
])
suite.add_many("03_boundary", [
    "1000000000 1000000000 1000000000 1000000000\n",
    "1 1 1 1000000000\n",
    "1 1 1000000000 1000000000\n",
    "1 999999999 1 999999999\n",
])
suite.add_many("04_structured", [
    document([(value, value, value, value) for value in range(1, 21)]),
    document([(1, 2, 3, 4), (4, 3, 2, 1), (2, 4, 1, 3)]),
    document([(value, 2 * value, 3 * value, 4 * value) for value in range(1, 21)]),
])
suite.add_many("05_adversarial", [
    "1 5 5 5\n",
    "1 1 2 1000000000\n",
    "1 1000000000 1000000000 1000000000\n",
    "2 3 999999999 1000000000\n",
])
suite.random_cases(lambda rng, count: document(
    [tuple(rng.randint(1, 10 ** 9) for _ in range(4)) for _ in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = list(itertools.combinations_with_replacement(range(1, 7), 4))
    for index in range(0, len(cases), 30):
        yield f"g{index:03d}", document(cases[index:index + 30])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "five_thousand", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "longest_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 2 2 2 \n",
    "2 2 2 2\r\n2 2 2 1\r\n",
    "2\t2\t2\t2\n",
])
suite.add_many("11_state", [
    "3 3 3 3\n3 3 3 3\n",
    "3 3 3 3\n3 3 3 4\n",
    "3 3 3 4\n3 3 3 3\n",
])
suite.add_many("12_numeric", [
    "1000000000 1000000000 1000000000 999999999\n",
    "1 2 1000000000 999999999\n",
    "999999937 999999937 999999937 999999937\n",
])
suite.add("13_long_run", "equal_large", document([(1000000000, 1000000000, 1000000000, 1000000000)] * 5000))
suite.add("14_extreme", "max_mixed", document([(999999999, 1000000000, 1000000000, 1)] * 5000))
suite.add("15_envelope", "no_final_newline", "2 2 2 2", raw=True)
suite.add("15_envelope", "blank_lines", "\n\n2 2 2 2\n\n")
suite.add("15_envelope", "spaces_and_tabs", "2 \t 2  2\t2 \n")
suite.skip("16_recursion", "the placement search has depth four, far from any stack limit")
suite.skip("17_memory", "at most four rectangles are stored, so no allocation grows")
suite.skip("18_precision", "all arithmetic is on integers, with no floating point")
suite.skip("19_collision", "no hash container or keyed lookup is used anywhere")
suite.skip("20_heuristic_trap", "the two-largest-sides answer is exact, so no heuristic exists")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
