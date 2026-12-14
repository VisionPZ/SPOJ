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

SAMPLE = "8\n3\n5\n1\n6\n8\n7\n2\n4\n"


def depths(values):
    n = len(values)
    time = [0] * (n + 1)
    for position, value in enumerate(values):
        time[value] = position
    left = [0] * (n + 1)
    right = [0] * (n + 1)
    stack = []
    for value in range(1, n + 1):
        last = 0
        while stack and time[stack[-1]] > time[value]:
            last = stack.pop()
        if stack:
            right[stack[-1]] = value
        if last:
            left[value] = last
        stack.append(value)
    depth = [0] * (n + 1)
    pending = [stack[0]]
    while pending:
        node = pending.pop()
        if left[node]:
            depth[left[node]] = depth[node] + 1
            pending.append(left[node])
        if right[node]:
            depth[right[node]] = depth[node] + 1
            pending.append(right[node])
    return depth


def oracle(text):
    tokens = text.split()
    n = int(tokens[0])
    values = [int(token) for token in tokens[1:1 + n]]
    depth = depths(values)
    total = 0
    lines = []
    for value in values:
        total += depth[value]
        lines.append(str(total))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "0\n1\n2\n4\n7\n11\n13\n15\n"


def document(values):
    return f"{len(values)}\n" + "\n".join(map(str, values)) + "\n"


generator = random.Random(20261210)
FULL = list(range(1, 300001))
generator.shuffle(FULL)
MAX_INPUT = document(FULL)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
SORTED = list(range(1, 300001))
SORTED_INPUT = document(SORTED)
SORTED_EXPECTED = oracle(SORTED_INPUT)

suite = Suite("BST", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(SORTED_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([1, 2]),
    document([2, 1]),
])
suite.add_many("03_boundary", [
    document([3, 1, 2]),
    document([1, 3, 2]),
    document([2, 3, 1]),
    document([3, 2, 1]),
])
suite.add_many("04_structured", [
    document(list(range(1, 1001))),
    document(list(range(1000, 0, -1))),
    document([1 + (index * 501) % 1000 for index in range(1000)]),
    document(list(range(501, 1001)) + list(range(1, 501))),
])
suite.add_many("05_adversarial", [
    document(list(range(1, 30001))),
    document([value for pair in zip(range(15000, 0, -1), range(15001, 30001))
              for value in pair]),
])


def random_block(rng, count):
    size = rng.choice([10, 20, 200, 2000])
    return document(rng.sample(range(1, size + 1), size))


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [[a, b, c, d] for a in (1, 2, 3, 4) for b in (1, 2, 3, 4)
             for c in (1, 2, 3, 4) for d in (1, 2, 3, 4)
             if len({a, b, c, d}) == 4]
    for index, case in enumerate(cases):
        yield f"p{index:03d}", document(case)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_random", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "full_sorted", SORTED_INPUT, expected=SORTED_EXPECTED)
suite.add_many("10_format", [
    " 8 \n 3 5 1 6 8 7 2 4 \n",
    SAMPLE.replace("\n", "\r\n"),
    "8\n3\t5\t1\t6\t8\t7\t2\t4\n",
    "8\n\n3 5 1 6 8 7 2 4\n\n",
])
suite.skip("11_state", "a judge file holds a single independent test case, so no state can leak between cases")
suite.add("12_numeric", "counter_over_32_bits", document(list(range(1, 100001))))
suite.add("13_long_run", "full_descending", document(list(range(300000, 0, -1))))
suite.add("14_extreme", "full_zigzag",
          document([value for pair in zip(range(1, 150001), range(300000, 150000, -1))
                    for value in pair]))
suite.add("15_envelope", "no_final_newline", "1\n1", raw=True)
suite.add_many("15_envelope", [
    "1\n\t1\t\n",
    "1\r\n1\r\n",
])
suite.add("16_recursion", "deep_chain", document(list(range(1, 200001))))
suite.skip("17_memory", "the full-size maximum input case already exercises the largest legal allocation")
suite.skip("18_precision", "the counter is an exact 64-bit integer sum with no rounding anywhere")
suite.add("19_collision", "clustered_keys",
          document([value for block in range(50)
                    for value in random.Random(9000 + block).sample(range(block * 1000 + 1, block * 1000 + 1001), 1000)]))
suite.add("20_heuristic_trap", "deeper_successor", document([5, 1, 9, 7, 6, 2, 8, 3, 4]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
