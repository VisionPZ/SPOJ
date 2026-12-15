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

SAMPLE = "2\n4\n1 2 4 8\n4\n1 3 4 5\n"


def formula(values):
    ordered = sorted(values)
    inner = 0
    hidden = 0
    for outer in range(len(ordered)):
        if inner < outer and 2 * ordered[inner] <= ordered[outer]:
            inner += 1
            hidden += 1
    return len(ordered) - hidden


def brute(values):
    ordered = tuple(sorted(values))
    memo = {}

    def solve(index, tops):
        if index == len(ordered):
            return len(tops)
        key = (index, tops)
        if key in memo:
            return memo[key]
        value = ordered[index]
        best = solve(index + 1, tuple(sorted(tops + (value,))))
        for position, top in enumerate(tops):
            if 2 * top <= value:
                following = list(tops)
                following[position] = value
                best = min(best, solve(index + 1, tuple(sorted(following))))
        memo[key] = best
        return best

    return solve(0, ())


for count in range(1, 7):
    for values in itertools.product(range(1, 8), repeat=count):
        assert formula(values) == brute(values), values


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for case in range(1, int(tokens[0]) + 1):
        count = int(tokens[position])
        position += 1
        values = [int(tokens[position + offset]) for offset in range(count)]
        position += count
        lines.append(f"Case {case}: {formula(values)}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "Case 1: 1\nCase 2: 3\n"


def document(cases):
    text = f"{len(cases)}\n"
    for values in cases:
        text += f"{len(values)}\n" + " ".join(map(str, values)) + "\n"
    return text


max_rng = random.Random(20261215)
MAX_CASES = [[max_rng.randint(1, 100000) for _ in range(100000)] for _ in range(50)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[1] * 100000 for _ in range(50)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("VISIBLEBOX", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[1]]),
    document([[1, 1]]),
    document([[1, 2]]),
    document([[2, 1]]),
    document([[1, 2, 3]]),
])
suite.add_many("03_boundary", [
    document([[100000]]),
    document([[1] * 100000]),
    document([[100000] * 100000]),
    document([[1, 100000]]),
    document([[50000, 100000]]),
    document([[49999, 100000]]),
])
suite.add_many("04_structured", [
    document([list(range(1, 1001))]),
    document([list(range(1000, 0, -1))]),
    document([[7] * 1000]),
    document([[1, 1, 2, 2, 4, 4, 8, 8]]),
    document([[1, 100000, 2, 99999, 3, 99998]]),
    document([[1, 2, 4, 8, 16, 32, 64, 128]]),
])
suite.add_many("05_adversarial", [
    document([[1, 2, 3, 4]]),
    document([[1, 2, 3, 6]]),
    document([[2, 3, 4, 6, 8]]),
    document([[1, 3, 4, 5]]),
    document([[1, 2, 4, 8, 16, 32, 64, 128, 100000]]),
])


def random_block(rng, count):
    cases = []
    for _ in range(rng.randint(1, 5)):
        size = rng.randint(1, 2000)
        cases.append([rng.randint(1, 100000) for _ in range(size)])
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for count in range(1, 4):
        for values in itertools.product(range(1, 6), repeat=count):
            cases.append(list(values))
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "fifty_full_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_visible", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n 1  2  3 \n",
    "1\r\n3\r\n1 2 3\r\n",
    "2\n\n3\n1 2 3\n\n1\n5\n",
    "1\n3\n1\t2\t3\n",
])
suite.add_many("11_state", [
    document([[1, 2], [1, 2], [1, 2]]),
    document([[1, 2], [2, 1]]),
    document([[100000], [1], [100000], [1]]),
    document([[1, 2, 4, 8], [8, 4, 2, 1]]),
])
suite.add_many("12_numeric", [
    document([[100000, 100000, 100000]]),
    document([[50001, 100000]]),
    document([[2, 100000]]),
    document([[99999, 100000]]),
])
suite.add("13_long_run", "full_sorted_run", document([list(range(1, 100001))]))
suite.add("13_long_run", "two_full_runs", document([[1] * 100000, [100000] * 100000]))
suite.add("14_extreme", "max_cases_with_one_full",
          document([list(range(1, 100001))] + [[index] for index in range(1, 50)]))
suite.add("15_envelope", "no_final_newline", "1\n3\n1 2 3", raw=True)
suite.add("15_envelope", "trailing_spaces", "1\n3\n1 2 3   \n")
suite.add("15_envelope", "leading_zeros", "1\n3\n001 002 003\n")
suite.add("15_envelope", "extra_blank_lines", "1\n3\n1 2 3\n\n\n")
suite.skip("16_recursion", "the two-pointer scan is iterative, with no recursion to exercise")
suite.add("17_memory", "largest_allocation", document([list(range(100000, 0, -1))]))
suite.skip("18_precision", "integer comparisons only, exact in 64-bit with no rounding")
suite.skip("19_collision", "no hashing or keyed lookup is used anywhere in the scan")
suite.add_many("20_heuristic_trap", [
    document([[1, 2, 4, 8, 16, 32, 64, 100000]]),
    document([[1, 2, 3, 100]]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
