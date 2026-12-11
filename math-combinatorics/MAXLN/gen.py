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

SAMPLE = "1\n1\n"


def oracle(text):
    tokens = text.split()
    position = 0
    tests = int(tokens[position])
    position += 1
    lines = []
    for case in range(1, tests + 1):
        r = int(tokens[position])
        position += 1
        lines.append(f"Case {case}: {4 * r * r + 0.25:.2f}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "Case 1: 4.25\n"


def document(radii):
    return f"{len(radii)}\n" + "\n".join(map(str, radii)) + "\n"


generator = random.Random(20261217)
MAX_INPUT = document([generator.randint(1, 1000000) for _ in range(1000)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([1000000] * 1000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("MAXLN", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([2]),
    document([1, 1]),
    document([3, 2, 1]),
])
suite.add_many("03_boundary", [
    document([1000000]),
    document([1, 1000000]),
    document([999999, 1000000]),
])
suite.add_many("04_structured", [
    document(list(range(1, 1001))),
    document(list(range(1000, 0, -1))),
    document([7] * 1000),
    document([index % 2 + 1 for index in range(1000)]),
])
suite.add_many("05_adversarial", [
    document([1000000 - index % 2 for index in range(1000)]),
    document([999999] * 1000),
])
suite.random_cases(lambda rng, count: document(
    [rng.randint(1, 1000000) for _ in range(rng.randint(1, count))]),
    seeds=32, per_seed=100)


def exhaustive_blocks():
    groups = []
    for first in range(1, 5):
        groups.append([first])
    for first in range(1, 4):
        for second in range(1, 4):
            groups.append([first, second])
            groups.append([second, first])
    for index in range(0, len(groups), 10):
        yield f"g{index:03d}", document(
            [value for group in groups[index:index + 10] for value in group])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thousand_radii", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "thousand_max_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 1 \n 2 \n",
    "2\r\n1\r\n2\r\n",
    "2\n\t1\n\t2\n",
])
suite.add_many("11_state", [
    document([5, 5]),
    document([5, 6, 5]),
])
suite.add("12_numeric", "largest_radius", document([1000000, 999999]))
suite.add("13_long_run", "repeated_big", document([500000] * 1000))
suite.add("14_extreme", "combined_maxima",
          document([1000000] * 500 + [1] * 500))
suite.add("15_envelope", "no_final_newline", "2\n1\n2", raw=True)
suite.add("15_envelope", "leading_zeros", "2\n0001\n0002\n")
suite.skip("16_recursion", "one pass over the radii, with no recursion at all")
suite.skip("17_memory", "one double per case is the whole state")
suite.add("18_precision", "rounding_near_max",
          document([999998, 999999, 1000000, 1000000, 999999]))
suite.skip("19_collision", "there is no table, set or hash anywhere")
suite.add("20_heuristic_trap", "vertex_is_not_the_maximum", document([1, 2, 3]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
