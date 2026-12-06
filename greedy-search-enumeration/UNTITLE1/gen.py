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

import numpy as np

NEG_INF = -(1 << 62)


def oracle(text):
    tokens = [int(token) for token in text.split()]
    cursor = 0
    count = tokens[cursor]
    cursor += 1
    values = tokens[cursor:cursor + count]
    cursor += count
    operation_count = tokens[cursor]
    cursor += 1
    prefix = np.cumsum(np.asarray(values, dtype=np.int64))
    ramp = np.arange(1, count + 1, dtype=np.int64)
    answers = []
    for _ in range(operation_count):
        kind = tokens[cursor]
        cursor += 1
        if kind == 0:
            left = tokens[cursor] - 1
            right = tokens[cursor + 1] - 1
            increment = tokens[cursor + 2]
            cursor += 3
            length = right - left + 1
            prefix[left:right + 1] += increment * ramp[:length]
            if right + 1 < count:
                prefix[right + 1:] += increment * length
        else:
            left = tokens[cursor] - 1
            right = tokens[cursor + 1] - 1
            cursor += 2
            answers.append(str(int(prefix[left:right + 1].max())))
    return "\n".join(answers) + ("\n" if answers else "")


def brute(text):
    tokens = [int(token) for token in text.split()]
    cursor = 0
    count = tokens[cursor]
    cursor += 1
    values = tokens[cursor:cursor + count]
    cursor += count
    operation_count = tokens[cursor]
    cursor += 1
    answers = []
    for _ in range(operation_count):
        kind = tokens[cursor]
        cursor += 1
        if kind == 0:
            left = tokens[cursor] - 1
            right = tokens[cursor + 1] - 1
            increment = tokens[cursor + 2]
            cursor += 3
            for position in range(left, right + 1):
                values[position] += increment
        else:
            left = tokens[cursor] - 1
            right = tokens[cursor + 1] - 1
            cursor += 2
            running = 0
            best = NEG_INF
            for position in range(right + 1):
                running += values[position]
                if position >= left and running > best:
                    best = running
            answers.append(str(best))
    return "\n".join(answers) + ("\n" if answers else "")


SAMPLE_IN = """5
238 -9622 5181 202 -6943
5
1 3 4
0 5 5 4846
1 3 5
0 3 5 -7471
1 3 3
"""
SAMPLE_OUT = """-4001
-4001
-11674
"""
assert oracle(SAMPLE_IN) == SAMPLE_OUT
assert oracle("1\n-5\n1\n1 1 1\n") == "-5\n"
assert oracle("3\n-2 3 -1\n2\n0 1 3 4\n1 1 3\n") == "12\n"
assert oracle("4\n0 0 0 0\n3\n0 2 4 -2\n1 1 4\n1 3 4\n") == "0\n-4\n"
checker = random.Random(20267000)
for _ in range(300):
    size = checker.randint(1, 12)
    values = [checker.randint(-6, 6) for _ in range(size)]
    operations = []
    for _ in range(checker.randint(1, 15)):
        left = checker.randint(1, size)
        right = checker.randint(left, size)
        if checker.random() < 0.5:
            operations.append((0, left, right, checker.randint(-5, 5)))
        else:
            operations.append((1, left, right))
    block = (str(size) + "\n" + " ".join(map(str, values)) + "\n"
             + str(len(operations)) + "\n"
             + "".join(" ".join(map(str, operation)) + "\n" for operation in operations))
    assert oracle(block) == brute(block)


def render(values, operations):
    return (str(len(values)) + "\n"
            + " ".join(str(value) for value in values) + "\n"
            + str(len(operations)) + "\n"
            + "".join(" ".join(str(value) for value in operation) + "\n"
                      for operation in operations))


def random_operations(rng, count, length, query_share):
    operations = []
    for _ in range(count):
        left = rng.randint(1, length)
        right = rng.randint(left, length)
        if rng.random() < query_share:
            operations.append((1, left, right))
        else:
            operations.append((0, left, right, rng.randint(-10000, 10000)))
    return operations


def random_block(rng, per_seed):
    length = rng.randint(1, 400)
    values = [rng.randint(-10000, 10000) for _ in range(length)]
    operations = random_operations(rng, per_seed, length, 0.5)
    return render(values, operations)


def exhaustive_blocks():
    blocks = []
    for length in range(1, 4):
        for code in range(3 ** length):
            current = code
            values = []
            for _ in range(length):
                values.append((-1, 0, 1)[current % 3])
                current //= 3
            operations = []
            for left in range(1, length + 1):
                for right in range(left, length + 1):
                    operations.append((1, left, right))
                    operations.append((0, left, right, 1))
                    operations.append((1, left, right))
            blocks.append(render(values, operations))
    return [(f"b{index:03d}", block) for index, block in enumerate(blocks)]


max_values = [10000 - (index % 20001) for index in range(50000)]
max_operations = []
max_rng = random.Random(20267001)
for index in range(50000):
    if index % 2 == 0:
        left = max_rng.randint(1, 50000)
        right = max_rng.randint(left, 50000)
        max_operations.append((0, left, right, max_rng.randint(-10000, 10000)))
    else:
        left = max_rng.randint(1, 50000)
        right = max_rng.randint(left, 50000)
        max_operations.append((1, left, right))
max_input_text = render(max_values, max_operations)

output_operations = [(1, 1, 50000) for _ in range(50000)]
max_output_text = render([10000] * 50000, output_operations)
max_output_expected = oracle(max_output_text)

target_input = len(max_input_text.encode())
target_output = len(max_output_expected.encode())

suite = Suite("UNTITLE1", oracle, ROOT, level=2,
              max_input_bytes=target_input, max_output_bytes=target_output)
suite.sample(SAMPLE_IN)

suite.add_many("02_tiny", [
    render([0], [(1, 1, 1)]),
    render([-5], [(0, 1, 1, 3), (1, 1, 1)]),
    render([1, 2], [(1, 1, 2), (1, 2, 2), (0, 1, 1, -3), (1, 1, 2)]),
    render([-1, -2, -3], [(1, 1, 3), (0, 2, 2, 5), (1, 1, 3)]),
])

suite.add_many("03_boundary", [
    render([10000], [(1, 1, 1), (0, 1, 1, -10000), (1, 1, 1)]),
    render([-10000], [(1, 1, 1)]),
    render([10000] * 50000, [(1, 1, 50000), (1, 50000, 50000)]),
    render([-10000] * 50000, [(1, 1, 50000), (0, 1, 50000, -10000), (1, 1, 50000)]),
    render([0] * 50000, [(0, 1, 50000, 10000), (1, 1, 50000)]),
])

structured = [
    render(list(range(1, 501)), [(1, 1, 500), (0, 1, 500, 3), (1, 1, 500)]),
    render(list(range(500, 0, -1)), [(1, 1, 500), (0, 250, 500, 7), (1, 1, 500)]),
    render([17] * 500, [(1, 1, 500), (0, 100, 400, -5), (1, 1, 500)]),
    render([(index % 2) * 200 - 100 for index in range(500)],
           [(1, 1, 500), (0, 1, 500, 1), (1, 250, 500)]),
    render([10000 if index % 3 else -10000 for index in range(500)],
           [(1, 1, 500), (0, 1, 500, -10000), (1, 1, 500)]),
    render(list(range(1, 501)), [(0, index, index, 2) for index in range(1, 501)]
           + [(1, 1, 500)]),
]
suite.add_many("04_structured", structured)

adversarial_rng = random.Random(20267002)
adversarial = []
adversarial.append(render([0] * 50000, [(0, index, index, 1) for index in range(1, 50001)]))
adversarial.append(render([0] * 50000, [(0, 1, 50000, 1)] * 50000))
adversarial.append(render([0] * 50000,
                          [(0, 1, 50000, 1), (1, 1, 50000)] * 25000))
adversarial.append(render([10000] * 50000,
                          [(0, index, min(50000, index + 511), 1)
                           for index in range(1, 50001)]))
suite.add_many("05_adversarial", adversarial)

for seed in range(32):
    rng = random.Random(20265000 + seed * 7919)
    suite.add("06_random", f"s{seed:02d}", random_block(rng, 200), seed=seed)

suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "max_mixed", max_input_text)
suite.add("09_max_output", "all_queries_max", max_output_text)

suite.add_many("10_format", [
    SAMPLE_IN.replace("\n", "\r\n"),
    "\n".join("  " + line + "   " for line in SAMPLE_IN.splitlines()) + "\n",
    "\n\n" + SAMPLE_IN.replace("\n", "\n\n"),
])

state_rng = random.Random(20267003)
state_block = render([5] * 200, [(0, 1, 200, 1), (1, 1, 200), (0, 50, 150, -2),
                                 (1, 1, 200)] * 5)
suite.add_many("11_state", [
    state_block * 20,
    "".join(render([index % 13 - 6 for index in range(60)],
                   [(0, 1, 60, 1), (1, 1, 60)]) for _ in range(30)),
    "".join(random_block(state_rng, 20) for _ in range(50)),
])

suite.add_many("12_numeric", [
    render([10000] * 50000, [(0, 1, 50000, 10000)] * 50000),
    render([-10000] * 50000, [(0, 1, 50000, -10000)] * 50000),
    render([10000, -10000] * 25000,
           [(1, 1, 50000), (0, 1, 50000, 10000), (1, 1, 50000)]),
])

long_operations = []
long_rng = random.Random(20267004)
for index in range(50000):
    if index % 3 == 0:
        long_operations.append((0, 1, 50000, 10000))
    elif index % 3 == 1:
        long_operations.append((1, 1, 50000))
    else:
        left = long_rng.randint(1, 50000)
        right = long_rng.randint(left, 50000)
        long_operations.append((1, left, right))
suite.add("13_long_run", "max_mixed_long", render([10000] * 50000, long_operations))
suite.add("14_extreme", "max_combined",
          render([10000] * 50000,
                 [(0, 1, 50000, 10000), (1, 1, 50000)] * 25000))

suite.add("15_envelope", "no_final_newline", SAMPLE_IN.rstrip("\n"), raw=True)
suite.add("15_envelope", "crlf_no_final_newline",
          SAMPLE_IN.rstrip("\n").replace("\n", "\r\n"), raw=True)
suite.add("15_envelope", "huge_leading_zeros",
          "0000000000000000005\n"
          "0000000000000000238 -00000000000009622 0000000000005181 "
          "0000000000000202 -0000000000006943\n"
          "0000000000000000002\n1 00003 00004\n0 00005 00005 "
          "0000000000004846\n", raw=True)
suite.add("15_envelope", "tabs_and_spaces",
          "5\n238\t-9622  5181\t 202 -6943\n2\n1\t3 4\n1 3  5\n", raw=True)

suite.add("17_memory", "max_arrays", render(
    [-10000 + (index % 20001) for index in range(50000)],
    [(1, 1, 50000)] * 50000))

suite.skip("16_recursion",
           "Every operation walks a block array iteratively with fixed nested loops; the statement and the program have no recursion.")
suite.skip("18_precision",
           "All sequence values, increments and answers are exact integers, so the statement has no rounding or precision edge.")
suite.skip("19_collision",
           "The program indexes flat integer arrays by position and never builds a hash table, so no key can collide.")
suite.skip("20_heuristic_trap",
           "The block decomposition evaluates every range exactly in order; there is no greedy or approximate decision to trap.")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
