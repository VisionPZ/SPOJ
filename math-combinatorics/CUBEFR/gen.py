#!/usr/bin/env python3
import bisect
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

SAMPLE = "10\n1\n2\n3\n4\n5\n6\n7\n8\n9\n10\n"
LIMIT = 1000000

blocked = set()
base = 2
while base ** 3 <= LIMIT:
    cube = base ** 3
    for multiple in range(cube, LIMIT + 1, cube):
        blocked.add(multiple)
    base += 1
free_numbers = [value for value in range(1, LIMIT + 1) if value not in blocked]


def oracle(text):
    tokens = text.split()
    lines = []
    for index in range(1, int(tokens[0]) + 1):
        value = int(tokens[index])
        if value in blocked:
            lines.append(f"Case {index}: Not Cube Free")
        else:
            lines.append(f"Case {index}: {bisect.bisect_left(free_numbers, value) + 1}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == ("Case 1: 1\nCase 2: 2\nCase 3: 3\nCase 4: 4\n"
                          "Case 5: 5\nCase 6: 6\nCase 7: 7\nCase 8: Not Cube Free\n"
                          "Case 9: 8\nCase 10: 9\n")

for value in range(1, 200):
    is_free = True
    base = 2
    while base ** 3 <= value:
        if value % base ** 3 == 0:
            is_free = False
        base += 1
    assert (value not in blocked) == is_free, value


def document(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


generator = random.Random(20261210)
MAX_VALUES = [generator.randint(1, LIMIT) for _ in range(100000)]
MAX_INPUT = document(MAX_VALUES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(free_numbers[:100000])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("CUBEFR", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([8]),
    document([27]),
    document([1, 2, 8]),
])
suite.add_many("03_boundary", [
    document([2]),
    document([LIMIT]),
    document([LIMIT - 1]),
    document([LIMIT - 2]),
])
suite.add_many("04_structured", [
    document([base ** 3 for base in range(1, 101)]),
    document([value for value in range(1, 101)]),
    document([10 ** power for power in range(0, 7)]),
])
suite.add_many("05_adversarial", [
    document([8] * 100),
    document(free_numbers[:100]),
    document([LIMIT - index for index in range(100)]),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, LIMIT) for _ in range(5)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    for start in range(1, 501, 25):
        yield f"g{start:03d}", document(list(range(start, start + 25)))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_thousand", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_thousand_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 1 \n 2 \n 8 \n",
    "3\r\n1\r\n2\r\n8\r\n",
])
suite.add("12_numeric", "largest_values", document([LIMIT, LIMIT, LIMIT]))
suite.add("13_long_run", "many_values", document([8] * 50000 + [9] * 50000))
suite.add("14_extreme", "combined_maxima", document([LIMIT] * 100000))
suite.add("15_envelope", "no_final_newline", "1\n9", raw=True)
suite.add("15_envelope", "tabs", "1\t9\n")
suite.skip("11_state", "one run with a sieve computed once")
suite.skip("16_recursion", "the sieve is iterative")
suite.skip("17_memory", "two arrays of a million entries")
suite.skip("18_precision", "rank counts are exact integers")
suite.skip("19_collision", "values are indexed directly, never hashed")
suite.skip("20_heuristic_trap", "the sieve is exhaustive, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
