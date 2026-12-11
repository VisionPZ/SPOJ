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

SAMPLE = "2\n2\n3\n"


def count_sextuples(values):
    left = sorted(a * b + c for a in values for b in values for c in values)
    right = sorted(d * (e + f) for d in values if d != 0
                   for e in values for f in values)
    total = 0
    i = 0
    j = 0
    while i < len(left) and j < len(right):
        if left[i] < right[j]:
            i += 1
        elif left[i] > right[j]:
            j += 1
        else:
            value = left[i]
            i2 = i
            j2 = j
            while i2 < len(left) and left[i2] == value:
                i2 += 1
            while j2 < len(right) and right[j2] == value:
                j2 += 1
            total += (i2 - i) * (j2 - j)
            i = i2
            j = j2
    return total


def oracle(text):
    tokens = text.split()
    n = int(tokens[0])
    values = [int(token) for token in tokens[1:1 + n]]
    return f"{count_sextuples(values)}\n"


assert oracle(SAMPLE) == "4\n"
assert oracle("1\n1\n") == "1\n"
assert oracle("2\n-1\n1\n") == "24\n"


def document(values):
    return f"{len(values)}\n" + "\n".join(map(str, values)) + "\n"


generator = random.Random(20261219)
MAX_VALUES = [generator.sample(range(-30000, 30001), 100)]
MAX_INPUT = document(MAX_VALUES[0])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(list(range(1, 101)))
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ABCDEF", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([-1]),
    document([0, 1]),
    document([-1, 1]),
])
suite.add_many("03_boundary", [
    document([-30000, 30000]),
    document([30000]),
    document([-30000]),
    document([0]),
])
suite.add_many("04_structured", [
    document(list(range(1, 21))),
    document(list(range(20, 0, -1))),
    document(list(range(-10, 11))),
    document([index if index % 2 == 0 else -index for index in range(1, 21)]),
])
suite.add_many("05_adversarial", [
    document([0] + list(range(1, 20))),
    document([-30000, -29999, 29999, 30000]),
    document([0, 1, -1, 2, -2]),
])
suite.random_cases(lambda rng, count: document(
    rng.sample(range(-30000, 30001), rng.randint(1, min(20, count)))),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    values = [-3, 2, 4]
    docs = [[value] for value in values]
    docs += [[first, second] for first in values for second in values if first != second]
    docs += [[first, second, third] for first in values for second in values
             for third in values if len({first, second, third}) == 3]
    for index, doc in enumerate(docs):
        yield f"g{index:03d}", document(doc)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_values", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "largest_answer", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 2 \n 3 \n",
    "2\r\n2\r\n3\r\n",
    "2\n\t2\n\t3\n",
])
suite.add_many("11_state", [
    document([2, 3, 5]),
    document([5, 3, 2]),
])
suite.add("12_numeric", "extreme_values", document([-30000, 0, 30000]))
suite.add("13_long_run", "consecutive_hundred", document(list(range(101, 201))))
suite.add("14_extreme", "combined_maxima",
          document([-30000, -29999, -15000, -1, 0, 1, 15000, 29999, 30000]
                   + list(range(2, 93))))
suite.add("15_envelope", "no_final_newline", "2\n2\n3", raw=True)
suite.add("15_envelope", "leading_zeros", "2\n0002\n0003\n")
suite.skip("16_recursion", "three nested loops with no recursive call")
suite.add("17_memory", "two_million_products", document(list(range(-50, 50))))
suite.skip("18_precision", "products stay below 2^31 but counts need 64 bits")
suite.add("19_collision", "many_equal_products",
          document([0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 6, -6]))
suite.add("20_heuristic_trap", "multiplicity_matters", document([2, 3, 6]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
