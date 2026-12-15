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

SAMPLE = "5\n0 2 6 4\n7\n1 2 3 4 5 8\n3\n-100000000000000 100000000000000\n-1\n"


def kinds(n, values):
    ordered = sorted(values)
    total = sum(ordered)
    k = (n - 1) // 2
    present = set(ordered)
    found = []
    high = n * ordered[k] - total
    if high > ordered[k] and high not in present:
        found.append("high")
    low = n * ordered[k - 1] - total
    if low < ordered[k - 1] and low not in present:
        found.append("low")
    if total % (n - 1) == 0:
        middle = total // (n - 1)
        if ordered[k - 1] < middle < ordered[k]:
            found.append("middle")
    return tuple(found)


def formula(n, values):
    return len(kinds(n, values))


def brute(n, values):
    span = max(abs(value) for value in values)
    bound = 2 * n * span + 10
    count = 0
    for x in range(-bound, bound + 1):
        if x in values:
            continue
        merged = sorted(list(values) + [x])
        if sum(merged) == n * merged[(n - 1) // 2]:
            count += 1
    return count


for trial in range(800):
    generator = random.Random(9100 + trial)
    n = generator.choice([3, 5, 7, 9])
    values = generator.sample(range(-20, 21), n - 1)
    assert formula(n, values) == brute(n, values), (n, values)


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    while position < len(tokens):
        n = int(tokens[position])
        position += 1
        if n == -1:
            break
        values = [int(tokens[position + offset]) for offset in range(n - 1)]
        position += n - 1
        lines.append(str(formula(n, values)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "3\n1\n3\n"


def document(cases, terminated=True):
    text = ""
    for n, values in cases:
        text += f"{n}\n" + " ".join(map(str, values)) + "\n"
    if terminated:
        text += "-1\n"
    return text


generator = random.Random(20261215)
MAX_INPUT_CASES = []
for index in range(300):
    MAX_INPUT_CASES.append((499, generator.sample(range(-10**14, 10**14 + 1), 498)))
MAX_INPUT = document(MAX_INPUT_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT_CASES = [(3, [-2 * index, 2 * index]) for index in range(1, 60001)]
MAX_OUTPUT = document(MAX_OUTPUT_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("EQUI", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    document([(3, [0, 1])]),
    document([(3, [-1, 1])]),
    document([(5, [0, 2, 3, 5])]),
])

suite.add_many("03_boundary", [
    document([(3, [-100000000000000, 100000000000000])]),
    document([(499, list(range(-249, 249)))]),
    document([(499, [-100000000000000 + index for index in range(498)])]),
])

suite.add_many("04_structured", [
    document([(499, list(range(498)))]),
    document([(499, list(range(497, -1, -1)))]),
    document([(499, [(-1) ** index * (index * 100000000000 + 1) for index in range(498)])]),
    document([(5, [0, 1, 2, 3])]),
    document([(7, [10, 20, 30, 40, 50, 60])]),
])

ADVERSARIAL = {}
for values in itertools.combinations(range(20, 40), 4):
    ADVERSARIAL.setdefault(kinds(5, list(values)), list(values))
suite.add_many("05_adversarial",
               [document([(5, ADVERSARIAL[pattern])]) for pattern in sorted(ADVERSARIAL)])


def random_block(rng, count):
    cases = []
    for _ in range(rng.randint(1, 5)):
        n = rng.choice([3, 5, 7, 9, 11])
        cases.append((n, rng.sample(range(-10**14, 10**14 + 1), n - 1)))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [(3, [first, second])
             for first in range(-2, 3) for second in range(first + 1, 4)]
    cases += [(5, list(values)) for values in itertools.combinations(range(0, 5), 4)]
    for index in range(0, len(cases), 8):
        yield f"g{index:03d}", document(cases[index:index + 8])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "many_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_three", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 5 \n 0  2 6  4 \n 3 \n -100000000000000   100000000000000 \n -1 \n",
    "5\r\n0 2 6 4\r\n3\r\n-100000000000000 100000000000000\r\n-1\r\n",
    document([(5, [0, 2, 6, 4]), (3, [5, 9])]),
])
suite.add_many("11_state", [
    document([(5, [0, 2, 6, 4]), (5, [0, 2, 6, 4])]),
    document([(5, [0, 2, 6, 4]), (3, [-1, 1])]),
    document([(3, [-1, 1]), (5, [0, 2, 6, 4])]),
])
suite.add_many("12_numeric", [
    document([(499, [100000000000000 - 2 * index for index in range(498)])]),
    document([(3, [-100000000000000, 99999999999999])]),
    document([(5, [-100000000000000, -99999999999999, 99999999999999, 100000000000000])]),
])
suite.add_many("13_long_run", [
    document([(499, list(range(1000, 1498)))]),
    document([(499, [index * 100000000000 for index in range(1, 499)])]),
])
suite.add_many("14_extreme", [
    document([(499, [(-1) ** index * (100000000000000 - index) for index in range(498)])]),
    document([(499, [-100000000000000 + index for index in range(249)] +
                    [100000000000000 - index for index in range(249)])]),
])
suite.add_many("15_envelope", [
    document([(5, [0, 2, 6, 4]), (3, [-1, 1])], terminated=False),
    "5\n0\t2\t6\t4\n-1\n",
    "0005\n0000 0002 0006 0004\n-1\n",
    "5 \n0 2 6 4   \n-1 \n",
])
suite.add("15_envelope", "no_final_newline", "5\n0 2 6 4\n3\n-1 1", raw=True)
suite.skip("16_recursion", "no recursion or chain structure: each case is one sort and one scan")
suite.skip("17_memory", "the largest allocation is a 499-element vector, far inside the limit")
suite.add_many("18_precision", [
    document([(499, [-100000000000000 + 2 * index for index in range(249)] +
                    [100000000000000 - 2 * index for index in range(249)])]),
    document([(3, [4, 10])]),
])
suite.skip("19_collision", "the solution uses sorted arrays and binary search, with no hashing")


def find_kind(pattern, start):
    for values in itertools.combinations(range(start, start + 20), 4):
        if kinds(5, list(values)) == pattern:
            return list(values)
    raise AssertionError(f"no case for {pattern} from {start}")


suite.add_many("20_heuristic_trap", [
    document([(5, find_kind(("middle",), 40))]),
    document([(5, find_kind((), 60))]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
