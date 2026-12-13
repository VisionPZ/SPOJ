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

SAMPLE = "6 7\n2 1 3 4 0 6 5\n5 4\n5 3 0 1\n5 3\n1 5 0\n0 0\n"


def formula(n, values):
    reachable = [False] * (n + 1)
    reachable[0] = True
    for first in range(len(values)):
        for second in range(first + 1, len(values)):
            difference = abs(values[first] - values[second])
            if difference <= n:
                reachable[difference] = True
    return "Y" if all(reachable) else "N"


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    while position + 1 < len(tokens):
        n = int(tokens[position])
        b = int(tokens[position + 1])
        position += 2
        if n == 0 and b == 0:
            break
        values = [int(token) for token in tokens[position:position + b]]
        position += b
        lines.append(formula(n, values))
    return "\n".join(lines) + ("\n" if lines else "")


assert oracle(SAMPLE) == "Y\nY\nN\n"


def document(cases, terminator=True):
    text = ""
    for n, values in cases:
        text += f"{n} {len(values)}\n" + " ".join(map(str, values)) + "\n"
    if terminator:
        text += "0 0\n"
    return text


def random_case(rng):
    n = rng.randint(1, 90)
    b = rng.randint(2, n + 1)
    values = rng.sample(range(n + 1), b)
    rng.shuffle(values)
    return n, values


def alternating(n):
    low = 0
    high = n
    values = []
    while low <= high:
        values.append(low)
        low += 1
        if low <= high:
            values.append(high)
            high -= 1
    return values


generator = random.Random(20261213)
MAX_CASES = [random_case(generator) for _ in range(5000)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(1, [0, 1]) for _ in range(5000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("MBINGO", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, [0, 1])]),
    document([(1, [1, 0])]),
    document([(2, [0, 1])]),
    document([(2, [1, 2])]),
    document([(2, [0, 2])]),
    document([(2, [2, 0])]),
    document([(2, [2, 1, 0])]),
    document([(1, [0, 1]), (1, [1, 0])]),
    document([(2, [0, 1, 2]), (2, [2, 1, 0])]),
])
suite.add_many("03_boundary", [
    document([(90, list(range(91)))]),
    document([(90, [0, 90])]),
    document([(90, [89, 90])]),
    document([(90, list(range(90)))]),
    document([(90, list(range(1, 91)))]),
    document([(90, [0, 1, 90])]),
    document([(90, [0, 89, 90])]),
])
suite.add_many("04_structured", [
    document([(60, list(range(61)))]),
    document([(60, list(range(60, -1, -1)))]),
    document([(90, list(range(0, 91, 2)))]),
    document([(90, list(range(1, 91, 2)))]),
    document([(90, list(range(0, 91, 3)))]),
    document([(90, alternating(90))]),
])
suite.add_many("05_adversarial", [
    document([(10, [0, 1, 2, 10])]),
    document([(10, list(range(1, 10)))]),
    document([(90, [0, 1, 2, 3, 90])]),
    document([(90, [0, 2, 4, 6, 8, 10])]),
    document([(90, [0, 1, 2, 4, 8, 16, 32, 64])]),
])

suite.random_cases(lambda rng, count: document(
    [random_case(rng) for _ in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for n in range(2, 7):
        values = list(range(n + 1))
        for mask in range(1 << (n + 1)):
            subset = [value for value in values if mask >> value & 1]
            if len(subset) >= 2:
                cases.append((n, subset))
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "mixed_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_yes", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 6 \t 7 \n 2 1 3 4 0 6 5 \n5 4\n5 3 0 1\n5 3\n1 5 0\n 0 0 \n",
    "6 7\r\n2 1 3 4 0 6 5\r\n5 4\r\n5 3 0 1\r\n5 3\r\n1 5 0\r\n0 0\r\n",
    "006 007\n02 01 03 04 00 06 05\n0 0\n",
    "1 2\n0 1\n\n\n2 3\n2 1 0\n\n0 0\n",
])
suite.add_many("11_state", [
    document([(5, [0, 1, 2, 3, 5]), (5, [0, 1, 2, 3, 5])]),
    document([(5, [0, 1, 2, 3, 5]), (5, [5, 3, 2, 1, 0])]),
    document([(6, [0, 1, 2, 3, 4, 5]), (6, [1, 2, 3, 4, 5, 6]), (6, [0, 1, 2, 3, 4, 5])]),
])
shuffled = list(range(91))
random.Random(12).shuffle(shuffled)
suite.add_many("12_numeric", [
    document([(90, shuffled)]),
    document([(90, [90, 0])]),
    document([(90, [0, 45, 90])]),
    document([(90, [45, 90])]),
])
suite.add("13_long_run", "many_repeats", document([(45, list(range(46))) for _ in range(1000)]))
suite.add("13_long_run", "max_repeats", document([(90, list(range(91))) for _ in range(500)]))
suite.add_many("14_extreme", [
    document([(90, list(range(91))), (90, [0, 90])]),
    document([(90, list(range(91))), (90, list(range(90, -1, -1)))]),
])
suite.add("15_envelope", "no_final_newline", "1 2\n0 1\n0 0", raw=True)
suite.add("15_envelope", "tabs", "1 2\n0\t1\n0 0\n")
suite.add("15_envelope", "crlf_terminatorless", "6 7\r\n2 1 3 4 0 6 5\r\n", raw=True)
suite.add("15_envelope", "trailing_spaces", "1 2\n0 1 \n0 0   \n")
suite.skip("16_recursion", "the solution and the oracle enumerate ball pairs with two flat loops, so no recursion occurs")
suite.skip("17_memory", "the whole state is a 91-slot boolean table plus at most 91 ball values, far below any memory limit")
suite.skip("18_precision", "every operation is an integer subtraction of values at most 90, exact in all integer types")
suite.skip("19_collision", "no hashing is used: achievable differences are indexed directly in a fixed 91-slot array")
suite.add_many("20_heuristic_trap", [
    document([(8, [0, 1, 2, 4, 8])]),
    document([(10, [0, 2, 4, 6, 10])]),
    document([(9, [0, 1, 2, 3, 9])]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
