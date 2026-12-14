#!/usr/bin/env python3
import heapq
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

SAMPLE1 = "2 5\n1 1\n"
SAMPLE2 = "10 4\n3 3 3 3 2 3 1 1 1 3\n"


def solve_case(n, k, colors):
    memo = {}

    def go(left, right, attached):
        if left > right:
            return 0
        key = (left, right, attached)
        if key in memo:
            return memo[key]
        best = max(0, k - attached - 1) + go(left + 1, right, 0)
        for nxt in range(left + 1, right + 1):
            if colors[nxt] != colors[left]:
                continue
            middle = go(left + 1, nxt - 1, 0)
            merged = go(nxt, right, min(attached + 1, k - 1))
            if middle + merged < best:
                best = middle + merged
        memo[key] = best
        return best

    return go(0, n - 1, 0)


def merge_runs(runs, k):
    merged = []
    for color, count in runs:
        if merged and merged[-1][0] == color:
            merged[-1] = (color, min(merged[-1][1] + count, k))
        else:
            merged.append((color, min(count, k)))
    return tuple(merged)


def brute_case(colors, k):
    palette = sorted(set(colors))
    start = merge_runs([(value, 1) for value in colors], k)
    dist = {start: 0}
    heap = [(0, start)]
    while heap:
        cost, state = heapq.heappop(heap)
        if cost != dist[state]:
            continue
        if not state:
            return cost
        moves = []
        for index, (color, count) in enumerate(state):
            if count >= k:
                following = list(state)
                del following[index]
                moves.append((merge_runs(following, k), cost))
        for position in range(len(state) + 1):
            for color in palette:
                following = list(state)
                if position > 0 and following[position - 1][0] == color:
                    following[position - 1] = (color, following[position - 1][1] + 1)
                elif position < len(following) and following[position][0] == color:
                    following[position] = (color, following[position][1] + 1)
                else:
                    following.insert(position, (color, 1))
                moves.append((merge_runs(following, k), cost + 1))
        for following, ncost in moves:
            if following not in dist or ncost < dist[following]:
                dist[following] = ncost
                heapq.heappush(heap, (ncost, following))
    raise AssertionError("no way to clear the marbles")


for trial in range(120):
    generator = random.Random(4100 + trial)
    length = generator.randint(1, 4)
    vanish = generator.randint(2, 3)
    values = [generator.randint(1, 3) for _ in range(length)]
    assert solve_case(length, vanish, values) == brute_case(values, vanish), values


def document(n, k, colors):
    assert len(colors) == n
    return f"{n} {k}\n" + " ".join(map(str, colors)) + "\n"


def oracle(text):
    tokens = text.split()
    n = int(tokens[0])
    k = int(tokens[1])
    assert 1 <= n <= 100 and 2 <= k <= 5, (n, k)
    colors = [int(token) for token in tokens[2:2 + n]]
    assert len(colors) == n
    assert all(1 <= color <= 100 for color in colors), colors
    return f"{solve_case(n, k, colors)}\n"


assert oracle(SAMPLE1) == "3\n"
assert oracle(SAMPLE2) == "4\n"

MAX_INPUT = document(100, 5, [100] * 100)
MAX_OUTPUT = document(100, 5, list(range(1, 101)))
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "400\n"

suite = Suite("ZUMA", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE1)
suite.add("01_sample", "sample2", SAMPLE2)
suite.add_many("02_tiny", [
    document(1, 2, [1]),
    document(1, 5, [100]),
    document(2, 2, [1, 2]),
    document(2, 3, [1, 1]),
    document(3, 5, [1, 2, 1]),
    document(4, 5, [1, 2, 3, 4]),
])
suite.add_many("03_boundary", [
    document(100, 2, [1] * 100),
    document(100, 2, [100] * 100),
    document(100, 5, list(range(100, 0, -1))),
    document(1, 2, [100]),
    document(2, 5, [1, 2]),
    document(99, 5, [5] * 98 + [6]),
])
suite.add_many("04_structured", [
    document(100, 2, list(range(1, 101))),
    document(100, 3, [1, 2] * 50),
    document(100, 4, [7] * 100),
    document(100, 5, list(range(1, 51)) + list(range(50, 0, -1))),
    document(100, 2, [index % 3 + 1 for index in range(100)]),
    document(100, 3, [1] * 50 + [2] * 50),
])
suite.add_many("05_adversarial", [
    document(100, 5, [1, 2] * 50),
    document(100, 5, [index % 4 + 1 for index in range(100)]),
    document(99, 5, [index % 2 + 1 for index in range(99)]),
    document(100, 5, [1] + [2] * 98 + [1]),
])
def random_document(rng, count):
    length = rng.randint(1, 100)
    vanish = rng.randint(2, 5)
    palette = rng.choice([1, 2, 3, 5, 100])
    return document(length, vanish, [rng.randint(1, palette) for _ in range(length)])


suite.random_cases(random_document, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for vanish in (2, 3):
        for length in (1, 2, 3):
            for values in itertools.product((2, 3), repeat=length):
                cases.append(document(length, vanish, list(values)))
    for values in itertools.product((2, 3), repeat=4):
        cases.append(document(4, 2, list(values)))
    for index, text in enumerate(cases):
        yield f"g{index:03d}", text


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "all_hundred", MAX_INPUT)
suite.add("09_max_output", "all_distinct", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 4 \n 1  2   1 \n",
    "2 2\n\n1 1\n",
    "4 2\n1\t2 1 2\n",
])
suite.add_many("12_numeric", [
    document(100, 2, [100] * 99 + [99]),
    document(100, 5, [1] * 99 + [100]),
    document(2, 2, [100, 100]),
])
suite.add_many("13_long_run", [
    document(100, 5, [7] * 100),
    document(100, 2, [9] * 99 + [10]),
    document(99, 5, [3] * 99),
])
suite.add_many("14_extreme", [
    document(100, 5, [100, 1] * 50),
    document(100, 4, [100] * 50 + [1] * 50),
])
suite.add("15_envelope", "tabs", "5\t2\n1\t2\t1\t2\t1\n")
suite.add("15_envelope", "crlf", "6 2\r\n1 2 1 2 1 2\r\n")
suite.add("15_envelope", "leading_zeros", "004 02\n001 002 001 002\n")
suite.add("15_envelope", "trailing_spaces", "3 2\n1 2 1   \n")
suite.add("15_envelope", "no_final_newline", "5 2\n1 2 1 2 1", raw=False)
suite.add("16_recursion", "alternating_deep", document(100, 5, [index % 2 + 4 for index in range(100)]))
suite.add("17_memory", "memo_table", document(100, 3, [index * 7 % 100 + 1 for index in range(100)]))
suite.add_many("20_heuristic_trap", [
    document(3, 2, [1, 2, 1]),
    document(5, 3, [1, 2, 1, 2, 1]),
    document(7, 3, [1, 2, 3, 2, 1, 2, 3]),
    document(6, 2, [1, 2, 2, 1, 1, 2]),
])
suite.skip("11_state", "the problem is a single case, so no state can leak between cases")
suite.skip("18_precision", "the answer is a small integer and every operation is exact")
suite.skip("19_collision", "the solution uses no hashing, only direct array indexing")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
