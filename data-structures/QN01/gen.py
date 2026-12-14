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

SAMPLE = "1\n4\n"
SAMPLE_SECOND = "3\n1 2 3\n"
VALUE_LIMIT = 1000000000
BIT_WIDTH = 30


def document(values):
    return f"{len(values)}\n" + " ".join(map(str, values)) + "\n"


def parse(text):
    tokens = text.split()
    count = int(tokens[0])
    return [int(token) for token in tokens[1:1 + count]]


def oracle(text):
    values = parse(text)
    prefix = [0]
    for value in values:
        prefix.append(prefix[-1] ^ value)
    best = None
    for left in range(1, len(values) + 1):
        for right in range(left, len(values) + 1):
            current = prefix[right] ^ prefix[left - 1]
            if best is None or current > best[0] or (
                    current == best[0] and (left, right) < (best[1], best[2])):
                best = (current, left, right)
    if best is None:
        return "0\n0 0\n"
    return f"{best[0]}\n{best[1]} {best[2]}\n"


def direct_reference(values):
    best = None
    for left in range(1, len(values) + 1):
        for right in range(left, len(values) + 1):
            window = 0
            for position in range(left - 1, right):
                window ^= values[position]
            candidate = (-window, left, right)
            if best is None or candidate < best:
                best = candidate
    if best is None:
        return None
    return -best[0], best[1], best[2]


def trie_max_xor(values):
    nodes = [[-1, -1]]
    best = 0
    current = 0

    def insert(number):
        node = 0
        for bit in range(BIT_WIDTH - 1, -1, -1):
            side = (number >> bit) & 1
            if nodes[node][side] == -1:
                nodes.append([-1, -1])
                nodes[node][side] = len(nodes) - 1
            node = nodes[node][side]

    insert(0)
    for value in values:
        current ^= value
        node = 0
        candidate = 0
        for bit in range(BIT_WIDTH - 1, -1, -1):
            side = (current >> bit) & 1
            wanted = side ^ 1
            if nodes[node][wanted] != -1:
                candidate |= 1 << bit
                node = nodes[node][wanted]
            else:
                node = nodes[node][side]
        best = max(best, candidate)
        insert(current)
    return best


for trial in range(200):
    generator = random.Random(4100 + trial)
    size = generator.randint(1, 7)
    values = [generator.randint(0, 15) for _ in range(size)]
    expected = direct_reference(values)
    text = document(values)
    answer = oracle(text)
    assert answer == f"{expected[0]}\n{expected[1]} {expected[2]}\n", values
    assert trie_max_xor(values) == expected[0], values

assert oracle(SAMPLE) == "4\n1 1\n"
assert oracle(SAMPLE_SECOND) == "3\n1 2\n"
assert oracle(document([])) == "0\n0 0\n"

MAX_INPUT = document([VALUE_LIMIT] * 1000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([536870911] + [0] * 998 + [536870912])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_INPUT.encode("ascii")) == 11005
assert len(MAX_OUTPUT_EXPECTED.encode("ascii")) == 18
assert MAX_OUTPUT_EXPECTED == "1073741823\n1 1000\n"

suite = Suite("QN01", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add("01_sample", "second", SAMPLE_SECOND)

suite.add_many("02_tiny", [
    document([6]),
    document([VALUE_LIMIT]),
    document([5, 5]),
    document([0, 4]),
    document([4, 0, 4]),
    document([0, 0, 0, 0, 0]),
])

suite.add_many("03_boundary", [
    document([]),
    document([999999999]),
    document([VALUE_LIMIT, 0]),
    document([0, VALUE_LIMIT]),
    document([VALUE_LIMIT, 999999999]),
    document([0] * 1000),
    document([1] * 1000),
])

suite.add_many("04_structured", [
    document(list(range(1000))),
    document(list(range(999, -1, -1))),
    document([7] * 1000),
    document([VALUE_LIMIT, 0] * 500),
    document([3] * 500 + [5] * 500),
    document(sorted([(index * 37) % 100 for index in range(1000)])),
])

suite.add_many("05_adversarial", [
    document([536870911, 536870912]),
    document([1, 2, 4, 8, 16, 32]),
    document([1 << bit for bit in range(BIT_WIDTH)]),
    document([536870912, 536870911, 0]),
    document([123456789, 987654321, 555555555]),
    document([(index * 2654435761) % 1000000001 for index in range(1000)]),
])


def random_case(generator, count):
    size = generator.randint(4, 1000)
    ceiling = generator.choice((3, 15, 1000, VALUE_LIMIT))
    return document([generator.randint(0, ceiling) for _ in range(size)])


suite.random_cases(random_case, seeds=32, per_seed=20)


def exhaustive_blocks():
    for length in (1, 2, 3):
        for values in itertools.product(range(4), repeat=length):
            if values == (1, 2, 3):
                continue
            label = "n" + str(length) + "_" + "".join(map(str, values))
            yield label, document(list(values))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thousand_max_values", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "widest_answer", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)

suite.add_many("10_format", [
    " 1 \n 4 \n",
    "3\n1\t2\t3\n",
    "3\r\n1 2 3\r\n",
    "3\n1   2    3\n",
    "3\n\n1 2 3\n",
])

suite.skip("11_state", "the statement defines one test case per run, so no state can leak between cases")

suite.add_many("12_numeric", [
    document([VALUE_LIMIT, VALUE_LIMIT]),
    document([VALUE_LIMIT, VALUE_LIMIT, VALUE_LIMIT]),
    document([536870912, 536870911, VALUE_LIMIT]),
    document([999999999, 999999998]),
    document([536870912, 536870912, 536870911, 536870911]),
])

suite.add_many("13_long_run", [
    document([1, 2, 4, 8] * 250),
    document([999999999] * 1000),
    document([VALUE_LIMIT, 999999999] * 500),
])

suite.add_many("14_extreme", [
    document([VALUE_LIMIT - index for index in range(1000)]),
    document([(index * 999983) % (VALUE_LIMIT + 1) for index in range(1000)]),
    document([536870911] * 500 + [536870912] * 500),
])

suite.add("15_envelope", "no_final_newline", "3\n1 2 3", raw=True)
suite.add_many("15_envelope", [
    "0003\n001 002 003\n",
    "3\n1 2 3 \n",
    "3\t\n1\t2\t3\r\n",
    "1\n0000000004\n",
])

suite.skip("16_recursion", "the search is two nested loops with no recursion at all")
suite.skip("17_memory", "the solution stores only a prefix array of 1001 integers")
suite.skip("18_precision", "all arithmetic is exact integer XOR with no rounding step")
suite.skip("19_collision", "no hashing is used, XOR values are compared directly")

suite.add_many("20_heuristic_trap", [
    document([8, 7]),
    document([16, 15]),
    document([5, 9]),
    document([31, 16, 15]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
