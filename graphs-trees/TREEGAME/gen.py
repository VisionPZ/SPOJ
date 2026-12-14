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

SAMPLE = "3\n5 2 7 3 1 6 8 4\n"


def combine(left_status, left_rel, right_status, right_rel):
    if left_status == 0 or right_status == 0:
        return 1, 0
    if left_status == 1 and right_status == 1:
        return 0, 0
    return -1, (left_rel if left_status == -1 else 0) + \
        (right_rel if right_status == -1 else 0)


def answers(h, order):
    count = 1 << h
    status = [-1] * (2 * count)
    rel = [0] * (2 * count)
    for index in range(count, 2 * count):
        rel[index] = 1
    for index in range(count - 1, 0, -1):
        rel[index] = rel[2 * index] + rel[2 * index + 1]
    output = []
    for query in range(count - 1):
        leaf = count + order[query] - 1
        path = []
        node = leaf
        while True:
            path.append((node, status[node], rel[node]))
            if node == 1:
                break
            node //= 2
        results = {}
        for answer in (0, 1):
            status[leaf] = answer
            rel[leaf] = 0
            node = leaf
            while node > 1:
                parent = node // 2
                status[parent], rel[parent] = combine(
                    status[2 * parent], rel[2 * parent],
                    status[2 * parent + 1], rel[2 * parent + 1])
                node = parent
            results[answer] = rel[1]
            for node, saved_status, saved_rel in path:
                status[node] = saved_status
                rel[node] = saved_rel
        best = 1 if results[1] > results[0] else 0
        output.append(best)
        status[leaf] = best
        rel[leaf] = 0
        node = leaf
        while node > 1:
            parent = node // 2
            status[parent], rel[parent] = combine(
                status[2 * parent], rel[2 * parent],
                status[2 * parent + 1], rel[2 * parent + 1])
            node = parent
    return " ".join(map(str, output)) + "\n"


def oracle(text):
    tokens = text.split()
    h = int(tokens[0])
    order = [int(token) for token in tokens[1:1 + (1 << h)]]
    return answers(h, order)


assert oracle(SAMPLE) == "1 1 1 1 0 0 1\n"


def document(h, order):
    return f"{h}\n" + " ".join(map(str, order)) + "\n"


def identity(h):
    return list(range(1, (1 << h) + 1))


MAX_INPUT = document(15, identity(15))
MAX_OUTPUT_EXPECTED = oracle(MAX_INPUT)

suite = Suite("TREEGAME", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(1, [1, 2]),
    document(1, [2, 1]),
])
suite.add_many("03_boundary", [
    document(15, identity(15)[1:] + identity(15)[:1]),
    document(15, [2, 1] + identity(15)[2:]),
])
suite.add_many("04_structured", [
    document(10, identity(10)),
    document(10, identity(10)[::-1]),
    document(3, [item for pair in zip(identity(3)[:4], identity(3)[::-1][:4]) for item in pair]),
    document(8, identity(8)[0::2] + identity(8)[1::2]),
])
suite.add_many("05_adversarial", [
    document(8, identity(8)[:4] + identity(8)[4:]),
    document(8, identity(8)[4:] + identity(8)[:4]),
    document(5, identity(5)[1:] + identity(5)[:1]),
])
def random_block(rng, count):
    h = rng.randint(3, 15)
    order = identity(h)
    rng.shuffle(order)
    return document(h, order)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    import itertools
    for order in itertools.permutations(range(1, 5)):
        yield f"h2_{''.join(map(str, order))}", document(2, list(order))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "identity", MAX_INPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add("09_max_output", "reversed", document(15, identity(15)[::-1]))
suite.add_many("10_format", [
    " 3 \n5 2 7 3 1 6 8 4 \n",
    "3\r\n5\t2\t7\t3\t1\t6\t8\t4\r\n",
    "3\n5  2  7  3  1  6  8  4\n",
])
suite.skip("11_state", "single case per file, so no state can leak between cases")
suite.add("12_numeric", "largest_first",
          document(15, [1 << 15] + identity(15)[:-1]))
suite.add("13_long_run", "odds_then_evens", document(15, identity(15)[0::2] + identity(15)[1::2]))
suite.add("14_extreme", "max_depth_halves",
          document(15, identity(15)[1 << 14:] + identity(15)[:1 << 14]))
suite.add("15_envelope", "no_final_newline", "3\n5 2 7 3 1 6 8 4", raw=True)
suite.add_many("15_envelope", [
    ("tabs_trailing", "3 \n5\t2\t7\t3\t1\t6\t8\t4  \n", ""),
    ("leading_zeros", "3\n05 02 07 03 01 06 08 04\n", ""),
])
suite.add("16_recursion", "interleaved_max_depth",
          document(15, [item for pair in zip(identity(15)[:1 << 14], identity(15)[1 << 14:]) for item in pair]))
suite.add("17_memory", "rotated_three", document(15, identity(15)[3:] + identity(15)[:3]))
suite.skip("18_precision", "all arithmetic is on small integer indices, so precision cannot fail")
suite.skip("19_collision", "no hashing or keyed containers are used in the solution")
suite.add_many("20_heuristic_trap", [
    document(4, identity(4)),
    document(4, identity(4)[2:] + identity(4)[:2]),
    document(3, identity(3)[1:] + identity(3)[:1]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
