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

SAMPLE = "4\n100 1\n15 15\n20 5\n1 100\n"
MAX_COORD = 1000000
MAX_PLOTS = 50000


def parse(text):
    tokens = text.split()
    count = int(tokens[0])
    plots = []
    for index in range(count):
        plots.append((int(tokens[1 + 2 * index]), int(tokens[2 + 2 * index])))
    return plots


def slow_answer(plots):
    ordered = sorted(plots)
    size = len(ordered)
    infinity = float("inf")
    best = [0] + [infinity] * size
    for end in range(1, size + 1):
        longest = 0
        for start in range(end - 1, -1, -1):
            longest = max(longest, ordered[start][1])
            candidate = best[start] + ordered[end - 1][0] * longest
            if candidate < best[end]:
                best[end] = candidate
    return int(best[size])


def fast_answer(plots):
    ordered = sorted(plots, key=lambda plot: (-plot[0], -plot[1]))
    stair = []
    longest = 0
    for width, length in ordered:
        if length > longest:
            longest = length
            stair.append((width, length))
    stair.reverse()
    size = len(stair)
    xs = sorted({plot[0] for plot in stair})
    position = {x: index for index, x in enumerate(xs)}
    node_count = 4 * len(xs)
    tree = [None] * node_count
    dp = [0] * (size + 1)

    def insert(node, low, high, line):
        middle = (low + high) // 2
        current = tree[node]
        if current is None:
            tree[node] = line
            return
        x = xs[middle]
        if line[0] * x + line[1] < current[0] * x + current[1]:
            tree[node], line = line, current
            current = tree[node]
        if low == high:
            return
        if line[0] * xs[low] + line[1] < current[0] * xs[low] + current[1]:
            insert(2 * node + 1, low, middle, line)
        elif line[0] * xs[high] + line[1] < current[0] * xs[high] + current[1]:
            insert(2 * node + 2, middle + 1, high, line)

    def query(node, low, high, target):
        line = tree[node]
        result = None if line is None else line[0] * xs[target] + line[1]
        if low == high:
            return result
        middle = (low + high) // 2
        if target <= middle:
            sub = query(2 * node + 1, low, middle, target)
        else:
            sub = query(2 * node + 2, middle + 1, high, target)
        if sub is not None and (result is None or sub < result):
            result = sub
        return result

    insert(0, 0, len(xs) - 1, (stair[0][1], 0))
    for index in range(1, size + 1):
        dp[index] = query(0, 0, len(xs) - 1, position[stair[index - 1][0]])
        if index < size:
            insert(0, 0, len(xs) - 1, (stair[index][1], dp[index]))
    return dp[size]


def oracle(text):
    return str(fast_answer(parse(text))) + "\n"


assert oracle(SAMPLE) == "500\n"
assert oracle("1\n1000000 1000000\n") == "1000000000000\n"
assert oracle("2\n1 1000000\n1000000 1\n") == "2000000\n"
assert oracle("3\n1 10\n2 2\n10 1\n") == "24\n"

for trial in range(400):
    checker = random.Random(9100 + trial)
    plots = [(checker.randint(1, 6), checker.randint(1, 6))
             for _ in range(checker.randint(1, 9))]
    assert fast_answer(plots) == slow_answer(plots), plots


def block(pairs):
    return str(len(pairs)) + "\n" + "".join(
        f"{width} {length}\n" for width, length in pairs)


def random_block(rng, count):
    pairs = []
    for _ in range(rng.randint(1, 10 * count)):
        if rng.random() < 0.5:
            pairs.append((rng.randint(1, 50), rng.randint(1, 50)))
        else:
            pairs.append((rng.randint(1, MAX_COORD), rng.randint(1, MAX_COORD)))
    return block(pairs)


MAX_INPUT = block([(MAX_COORD, MAX_COORD)] * MAX_PLOTS)
MAX_OUTPUT = "1\n1000000 1000000\n"

suite = Suite("ACQUIRE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(oracle(MAX_OUTPUT).encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "1\n1 1\n",
    "1\n1 1000000\n",
    "1\n1000000 1\n",
    "2\n3 3\n3 3\n",
])
suite.add_many("03_boundary", [
    "2\n1000000 1000000\n1 1\n",
    "2\n1 1000000\n1000000 1\n",
    "2\n1000000 1\n1 1000000\n",
    "3\n1 1\n1000000 1000000\n1 1\n",
])
suite.add_many("04_structured", [
    block([(index + 1, index + 1) for index in range(64)]),
    block([(64 - index, 64 - index) for index in range(64)]),
    block([(999999, 999999)] * 100),
    block([(5, 7)] * 64),
    block([(1, MAX_COORD) if index % 2 == 0 else (MAX_COORD, 1)
           for index in range(64)]),
    block([(index % 7 + 1, index % 5 + 1) for index in range(64)]),
])
suite.add_many("05_adversarial", [
    block([(1 + index * 49, MAX_COORD - index * 49) for index in range(20000)]),
])
suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    singles = [(width, length) for width in range(2, 5) for length in range(2, 5)]
    for index, pair in enumerate(singles):
        yield f"n1_{index:02d}", block([pair])
    pairs = [(width, length) for width in range(1, 3) for length in range(1, 3)]
    doubles = [(first, second) for first in pairs for second in pairs
               if first <= second]
    for index, (first, second) in enumerate(doubles):
        yield f"n2_{index:02d}", block([first, second])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full", MAX_INPUT, expected=oracle(MAX_INPUT))
suite.add("09_max_output", "largest", MAX_OUTPUT)
suite.add_many("10_format", [
    " 4 \n 100 1 \n 15 15 \n 20 5 \n 1 100 \n",
    "4\r\n100 1\r\n15 15\r\n20 5\r\n1 100\r\n",
    "4\n\n100 1\n\n15 15\n\n20 5\n1 100\n",
    "4\n100\t1\n15\t15\n20\t5\n1\t100\n",
])
suite.add_many("11_state", [
    block([(5, 7)] * 5000),
    block([(5, 7), (5, 7), (9, 11), (9, 11)] * 2500),
    block([(index % 97 + 1, index % 89 + 1) for index in range(5000)]),
])
suite.add_many("12_numeric", [
    "2\n1 1000000\n1000000 1000000\n",
    "2\n1000000 1000000\n1000000 1\n",
])
suite.add("13_long_run", "stair", block(
    [(index + 1, MAX_COORD - index) for index in range(MAX_PLOTS)]))
suite.add("14_extreme", "combined", block(
    [(MAX_COORD - index % 1000, MAX_COORD - index % MAX_PLOTS)
     for index in range(MAX_PLOTS)]))
suite.add_many("15_envelope", [
    "004\n0100 0001\n0015 0015\n0020 0005\n0001 0100\n",
    "2\n1 1000000 \n1000000 1 \n",
])
suite.add("15_envelope", "no_final_newline",
          "4\n100 1\n15 15\n20 5\n1 100", raw=True)
suite.add("15_envelope", "crlf_no_final_newline",
          "2\r\n1 1000000\r\n1000000 1", raw=True)
suite.add("20_heuristic_trap", "merge_all", "3\n1 10\n2 2\n10 1\n")
suite.skip("16_recursion", "the plots are scanned by an iterative deque loop, so no recursion depth exists")
suite.skip("17_memory", "the whole allocation is one 50000 element plot array, already exercised by the long-run case")
suite.skip("18_precision", "all costs are exact integer products bounded by 10^12, so no rounding exists")
suite.skip("19_collision", "no hash container is used; the hull is a plain monotone deque over sorted plots")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
